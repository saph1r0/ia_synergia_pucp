"""
Módulo de datos · Equipo SynergIA · Hackathon IA PUCP 2026
==========================================================
Interfaz única para pedir datos (contrato de la sección 3 del plan). Los modelos SOLO consumen
estas funciones; así todos usan el mismo juez (folds + métrica oficial).

Convenciones
------------
- Todas las grillas tienen la fila 0 = SUR y la columna 0 = OESTE (el GFS se voltea al cargar).
- Variables en el último eje, en el orden VARS = RH, T, U, V.
- Horas en UTC, como strings 'YYYYMMDDHH' (igual que en los .npz).
- Solo se usa la data oficial de la competencia (regla de las bases).

Uso rápido
----------
    import datos as D
    d = D.cargar()                       # dict con Xtr, Ytr, ttr, Xte, tte, dem, coordenadas
    Itr = D.gfs_interp(d["Xtr"])         # (n, 70, 35, 4)
    Ftr = D.ventana(Itr, d["ttr"])       # (n, 70, 35, 20) con lags -2..+2
    for f in D.folds(): ...              # F1, F2, F3 con índices train/val/eval y embargo de 24 h
    D.score(P, Y)                        # RMSE por variable + score oficial (+ local si hay climatología)

`python datos.py` corre la autoverificación de D1: el ridge de Sophia debe dar 0.410 en CV.
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fase2_validacion import (CONST, EMBARGO_H, EVAL_H, FOLDS, VARS,  # noqa: E402  (reutilizadas)
                              bilinear_weights, find, interp)

# Días finales del train de cada fold que se reservan para early stopping (regla 6.2.2 del plan).
ES_DIAS = 5

_CACHE: dict = {}


# ----------------------------------------------------------------------------- carga
def cargar(ruta: str | None = None) -> dict:
    """Carga train, test y static. Devuelve un dict (cacheado) con:
        Xtr (n,17,13,4) GFS train, fila 0 = sur  · Ytr (n,70,35,4) WRF · ttr (n,) str
        Xte (m,17,13,4) GFS test,  fila 0 = sur  · tte (m,) str
        dem (70,35) · wrf_lats (70,) · wrf_lons (35,) · gfs_lats (17,) ascendente · gfs_lons (13,)
    `ruta`: carpeta de la data (por defecto busca en ../data, data/ o /kaggle/input)."""
    key = ruta or "_default"
    if key in _CACHE:
        return _CACHE[key]
    tr, te, st = (np.load(find(f, ruta)) for f in ["train.npz", "test.npz", "static.npz"])
    glat = st["gfs_lats"].astype(np.float64)
    flip = glat[0] > glat[-1]                      # en el .npz la fila 0 del GFS es el NORTE
    fx = (lambda X: X[:, ::-1].copy()) if flip else (lambda X: X)
    d = {
        "Xtr": fx(tr["X"].astype(np.float32)),
        "Ytr": tr["Y"].astype(np.float32),
        "ttr": tr["times"].astype(str),
        "Xte": fx(te["X"].astype(np.float32)),
        "tte": te["times"].astype(str),
        "dem": st["dem"].astype(np.float32),
        "wrf_lats": st["wrf_lats"].astype(np.float64),
        "wrf_lons": st["wrf_lons"].astype(np.float64),
        "gfs_lats": glat[::-1].copy() if flip else glat,
        "gfs_lons": st["gfs_lons"].astype(np.float64),
    }
    assert d["wrf_lats"][0] < d["wrf_lats"][-1], "se esperaba Y con fila 0 = sur"
    _CACHE[key] = d
    _CACHE["_ultimo"] = d
    return d


def _datos() -> dict:
    return _CACHE.get("_ultimo") or cargar()


def hora(t) -> np.ndarray:
    """Hora UTC (0–23) de cada string 'YYYYMMDDHH'."""
    return np.array([int(k[-2:]) for k in np.asarray(t, dtype=str)])


# ----------------------------------------------------------------------------- GFS -> grilla WRF
def gfs_interp(X: np.ndarray) -> np.ndarray:
    """Interpolación bilineal del GFS (n,17,13,c) a la grilla WRF -> (n,70,35,c) float32.
    Espera el GFS tal como lo devuelve cargar() (fila 0 = sur)."""
    d = _datos()
    if "_W" not in d:
        d["_W"] = bilinear_weights(d["gfs_lats"], d["gfs_lons"], d["wrf_lats"], d["wrf_lons"])
    return interp(X, d["_W"])


# ----------------------------------------------------------------------------- tiempo
def indice_lag(t, lag: int) -> tuple[np.ndarray, np.ndarray]:
    """Índice de la hora t+lag para cada t. Si t+lag no existe (hueco), usa la hora existente
    más cercana a t+lag en dirección a t (p. ej. lag=-2 sin t-2 -> t-1 -> t).
    Devuelve (idx, real) donde real[i] indica si t+lag existía de verdad."""
    ts = pd.to_datetime(np.asarray(t, dtype=str), format="%Y%m%d%H")
    pos = {k: i for i, k in enumerate(ts)}
    idx = np.arange(len(ts))
    real = np.zeros(len(ts), bool)
    paso = -1 if lag > 0 else 1
    for i, k in enumerate(ts):
        for L in range(lag, 0, paso) if lag != 0 else [0]:
            j = pos.get(k + pd.Timedelta(hours=L))
            if j is not None:
                idx[i] = j
                real[i] = L == lag
                break
        else:
            real[i] = lag == 0
    return idx, real


def ventana(I: np.ndarray, t, lags=(-2, -1, 0, 1, 2)) -> np.ndarray:
    """Concatena I en t+lag para cada lag en el eje de canales -> (n,70,35,c*len(lags)).
    Orden de canales: [lag0_RH, lag0_T, lag0_U, lag0_V, lag1_RH, ...]. Los huecos se rellenan
    con la hora disponible más cercana (ver indice_lag). Usar el GFS futuro no es leakage."""
    return np.concatenate([I[indice_lag(t, L)[0]] for L in lags], -1)


def secuencia_dia(I: np.ndarray, t) -> np.ndarray:
    """Resumen del GFS desde el reinicio diario del WRF (00 UTC) hasta t -> (n,70,35,12):
        [0:4]  GFS en la primera hora disponible del día (00 UTC salvo huecos)
        [4:8]  media del GFS entre las 00 UTC y t (inclusive)
        [8:12] tendencia: GFS(t) - GFS(00 UTC)
    Solo usa horas del mismo día UTC y <= t."""
    t = np.asarray(t, dtype=str)
    assert (t[1:] > t[:-1]).all(), "se esperan tiempos ordenados"
    dia = np.array([k[:8] for k in t])
    out = np.empty(I.shape[:3] + (3 * I.shape[-1],), np.float32)
    for d_ in np.unique(dia):
        ii = np.where(dia == d_)[0]
        S = I[ii].astype(np.float64)
        media = np.cumsum(S, 0) / np.arange(1, len(ii) + 1)[:, None, None, None]
        out[ii, ..., 0:4] = S[0]
        out[ii, ..., 4:8] = media
        out[ii, ..., 8:12] = S - S[0]
    return out


# ----------------------------------------------------------------------------- validación
def folds(t=None) -> list[dict]:
    """Los 3 bloques de validación (F1 17–31 may, F2 1–15 jun, F3 16–30 jun), ventana expansiva,
    embargo de 24 h. Cada dict tiene:
        nombre       'F1' | 'F2' | 'F3'
        trn          índices de entrenamiento (todo lo anterior al inicio del bloque - 24 h)
        trn_fit      trn sin los últimos ES_DIAS días (para modelos con early stopping)
        es           últimos ES_DIAS días de trn (early stopping; NUNCA usar val para eso)
        val          índices del bloque (todas las horas, útiles como contexto)
        val_eval     índices del bloque en horas evaluadas (00, 03, …, 21 UTC) -> con estos se puntúa
    `t`: tiempos del train (por defecto los de cargar())."""
    t = np.asarray(_datos()["ttr"] if t is None else t, dtype=str)
    h = hora(t)
    ts = pd.to_datetime(t, format="%Y%m%d%H")
    out = []
    for nm, v0, v1 in FOLDS:
        ini = pd.to_datetime(v0, format="%Y%m%d%H")
        corte = ini - pd.Timedelta(hours=EMBARGO_H)
        corte_es = corte - pd.Timedelta(days=ES_DIAS)
        val = np.where((t >= v0) & (t <= v1))[0]
        trn = np.where(ts < corte)[0]
        out.append({
            "nombre": nm.split()[0],
            "trn": trn,
            "trn_fit": np.where(ts < corte_es)[0],
            "es": np.where((ts >= corte_es) & (ts < corte))[0],
            "val": val,
            "val_eval": val[np.isin(h[val], EVAL_H)],
        })
    return out


# ----------------------------------------------------------------------------- features
# Cada feature dinámica se calcula una vez sobre TODO el train o TODO el test y se cachea;
# pedir() solo indexa. Las estáticas (dem, ...) se calculan una vez y se repiten por hora.
LAGS = (-2, -1, 0, 1, 2)


def _base(conjunto: str) -> str:
    return "test" if conjunto == "test" else "train"


def _feature(nombre: str, base: str, lags=LAGS) -> tuple[np.ndarray, list[str], bool]:
    """Devuelve (array, nombres_de_canales, es_estatica). Dinámicas: (n,70,35,c). Estáticas: (70,35,c)."""
    d = _datos()
    key = ("_F", nombre, base, tuple(lags))
    if key in d:
        return d[key]
    X, t = (d["Xtr"], d["ttr"]) if base == "train" else (d["Xte"], d["tte"])
    if nombre == "gfs":                                   # GFS interpolado en t (4)
        A, nm, est = gfs_interp(X), [f"gfs_{v}_t0" for v in VARS], False
    elif nombre == "gfs_ventana":                         # GFS interpolado en t+lag (4·len(lags))
        I = _feature("gfs", base)[0]
        A, nm, est = ventana(I, t, lags), [f"gfs_{v}_t{L:+d}" for L in lags for v in VARS], False
    elif nombre == "hora":                                # ciclo diario: sen/cos de la hora UTC (2)
        ang = 2 * np.pi * hora(t) / 24
        A = np.broadcast_to(np.stack([np.sin(ang), np.cos(ang)], -1)[:, None, None, :].astype(np.float32),
                            (len(t), *d["dem"].shape, 2))
        nm, est = ["hora_sin", "hora_cos"], False
    elif nombre == "gfs_hist":                            # historia más larga del GFS (24): t−12..t−3 y t+3
        I = _feature("gfs", base)[0]
        lh = (-12, -9, -6, -4, -3, 3)
        A, nm, est = ventana(I, t, lh), [f"gfs_{v}_t{L:+d}" for L in lh for v in VARS], False
    elif nombre == "forzamiento_dia":                     # 8.2 (backlog de Mauricio): forzamiento térmico del día (4)
        # Resúmenes del GFS del día UTC completo (el WRF corre de 00 a 23 UTC): amplitud de la T media del dominio,
        # RH media, velocidad media y contraste de T oeste (Pacífico) − este del GFS crudo 17×13. Solo GFS (entrada).
        I = _feature("gfs", base)[0]
        Xc = X                                            # GFS crudo (n, 17, 13, 4), fila 0 = sur, col 0 = oeste
        t_m = I[..., 1].astype(np.float64).mean((1, 2))
        rh_m = I[..., 0].astype(np.float64).mean((1, 2))
        vel_m = np.hypot(I[..., 2].astype(np.float64), I[..., 3].astype(np.float64)).mean((1, 2))
        contr = Xc[:, :, :3, 1].astype(np.float64).mean((1, 2)) - Xc[:, :, -3:, 1].astype(np.float64).mean((1, 2))
        df = pd.DataFrame({"dia": [k[:8] for k in t], "t": t_m, "rh": rh_m, "vel": vel_m, "c": contr})
        g = df.groupby("dia")
        resumen = np.stack([(g["t"].transform("max") - g["t"].transform("min")).to_numpy(),
                            g["rh"].transform("mean").to_numpy(), g["vel"].transform("mean").to_numpy(),
                            g["c"].transform("mean").to_numpy()], -1).astype(np.float32)
        A = np.broadcast_to(resumen[:, None, None, :], (len(t), *d["dem"].shape, 4))
        nm, est = ["dia_amp_T", "dia_rh_media", "dia_vel_media", "dia_contraste_T"], False
    elif nombre == "secuencia_dia":                       # GFS desde el reinicio de 00 UTC (12)
        I = _feature("gfs", base)[0]
        A = secuencia_dia(I, t)
        nm = ([f"sec_00utc_{v}" for v in VARS] + [f"sec_media_{v}" for v in VARS]
              + [f"sec_tend_{v}" for v in VARS])
        est = False
    elif nombre == "dem_desc":                            # descriptores del relieve (8), D8
        A, nm = descriptores_dem()
        est = True
    elif nombre == "dem_abrigo":                          # índice de abrigo este/oeste (2), D8 extra
        A, nm = descriptores_dem(abrigo=True)
        A, nm, est = A[..., -2:], nm[-2:], True
    elif nombre == "viento_relieve":                      # interacción viento GFS(t)–relieve (2), D11
        A = viento_relieve(_feature("gfs", base)[0])
        nm, est = ["flujo_pendiente", "viento_valle"], False
    elif nombre == "estabilidad":                         # G (plan v6): gradiente vertical de T del GFS en la hora t (1)
        A, nm, est = estabilidad_gfs(X), ["gamma_gfs_K_km"], False
    elif nombre == "sol":                                 # F (plan v6): sol directo y memoria del calentamiento (2)
        A, nm, est = sol_dinamico(t), ["sol_directo", "sol_memoria_6h"], False
    elif nombre == "cielo_visible":                       # F (plan v6): fracción de cielo visible (1)
        A, nm, est = _terreno_solar()["svf"][..., None].astype(np.float32), ["cielo_visible"], True
    elif nombre == "abrigo_dinamico":                     # I2: abrigo a barlovento y sotavento según GFS(t) (2)
        A = abrigo_dinamico(_feature("gfs", base)[0])
        nm, est = ["abrigo_barlovento", "abrigo_sotavento"], False
    elif nombre == "dem":                                 # altura del terreno en m (1)
        A, nm, est = d["dem"][..., None], ["dem"], True
    else:
        raise KeyError(f"feature desconocida: {nombre!r}. Disponibles: {FEATURES}")
    d[key] = (A, nm, est)
    return d[key]


FEATURES = ["gfs", "gfs_ventana", "gfs_hist", "forzamiento_dia", "secuencia_dia", "hora", "dem", "dem_desc", "dem_abrigo",
            "viento_relieve", "abrigo_dinamico", "sol", "cielo_visible", "estabilidad"]
# Features que NO se normalizan (ya están acotadas en [-1, 1]).
_SIN_NORMALIZAR = {"hora"}


def _indices(conjunto: str, fold) -> np.ndarray:
    d = _datos()
    if conjunto == "test":
        return np.arange(len(d["tte"]))
    if fold is None:
        if conjunto != "train":
            raise ValueError(f"conjunto={conjunto!r} requiere un fold")
        return np.arange(len(d["ttr"]))
    f = fold if isinstance(fold, dict) else {g["nombre"]: g for g in folds()}[fold]
    clave = {"train": "trn", "trn_fit": "trn_fit", "es": "es", "val": "val"}[conjunto]
    return f[clave]


def _filtro(sel, n_total: int, nombre: str, base: str = "train") -> np.ndarray:
    """Convierte un filtro (None, máscara booleana, índices o consulta de texto) en máscara.
    Las consultas de texto se evalúan con DataFrame.query sobre el catálogo correspondiente
    (horas: solo las filas del conjunto base, en orden de idx; píxeles: fila*35+col)."""
    if sel is None:
        return np.ones(n_total, bool)
    if isinstance(sel, str):
        if nombre == "horas":
            cat = catalogo_horas()
            cat = cat[cat["conjunto"] == base].sort_values("idx")
        else:
            cat = catalogo_pixeles().sort_values(["fila", "col"])
        assert len(cat) == n_total
        m = np.zeros(n_total, bool)
        m[np.flatnonzero(cat.eval(sel).to_numpy(bool))] = True
        return m
    sel = np.asarray(sel)
    if sel.dtype == bool:
        assert len(sel) == n_total, f"máscara de {nombre} con largo {len(sel)} != {n_total}"
        return sel
    m = np.zeros(n_total, bool); m[sel] = True
    return m


def pedir(conjunto: str = "train", fold=None, horas=None, pixeles=None,
          features=("gfs_ventana", "dem", "hora"), solo_eval: bool = True, normalizar: bool = True,
          formato: str = "grilla", lags=LAGS):
    """Pide datos listos para un modelo.

    conjunto   'train' | 'trn_fit' | 'es' | 'val' | 'test'. Con fold=None, 'train' es TODO el train.
    fold       None | 'F1' | 'F2' | 'F3' | dict de folds().
    horas      filtro de horas: None, máscara/índices sobre el conjunto base (train o test completo) o
               consulta sobre catalogo_horas(), p. ej. "regimen_viento == 'fuerte'".
    pixeles    filtro de píxeles: None, máscara/índices sobre los 2450 píxeles (fila*35+col) o consulta
               sobre catalogo_pixeles(), p. ej. "zona == 'cordillera'".
    features   nombres de FEATURES, en orden.
    solo_eval  True -> solo horas 00, 03, …, 21 UTC.
    normalizar True -> (x - media)/desv por canal con estadísticos SOLO del train del fold
               (o de todo el train si fold=None). Mismos estadísticos para train/val/test del fold.
    formato    'grilla' -> X (n,70,35,c), Y (n,70,35,4); los píxeles filtrados van como máscara en
                           meta.attrs['mascara_pixeles'] (70,35).
               'tabla'  -> X (n·p,c), Y (n·p,4), una fila por (hora, píxel) seleccionado.
    lags       lags de 'gfs_ventana'.

    Devuelve (X, Y, meta). Y es el WRF sin normalizar (None en test). meta es un DataFrame con una
    fila por muestra (idx, time, hora_utc[, fila, col]); meta.attrs tiene 'canales' y 'norm'
    (media y desv por canal)."""
    d = _datos()
    base = _base(conjunto)
    t_all = d["ttr"] if base == "train" else d["tte"]
    idx = _indices(conjunto, fold)
    m = np.zeros(len(t_all), bool); m[idx] = True
    if solo_eval:
        m &= np.isin(hora(t_all), EVAL_H)
    m &= _filtro(horas, len(t_all), "horas", base)
    idx = np.where(m)[0]
    H, W = d["dem"].shape
    mpx = _filtro(pixeles, H * W, "pixeles").reshape(H, W)

    # estadísticos de normalización: del train del fold (o de todo el train), sin importar el conjunto
    idx_norm = _indices("train", fold if base == "train" else None)
    bloques, canales, norm = [], [], {}
    for nm in features:
        A, cn, est = _feature(nm, base, lags)
        B = np.broadcast_to(A, (len(idx), *A.shape)) if est else A[idx]
        B = B.astype(np.float32, copy=True)
        if normalizar and nm not in _SIN_NORMALIZAR:
            fn = None if base == "test" or fold is None else (fold["nombre"] if isinstance(fold, dict) else fold)
            kn = ("_N", nm, fn, tuple(lags))
            if kn not in d:
                ref = A if est else _feature(nm, "train", lags)[0][idx_norm]
                ref = ref.reshape(-1, ref.shape[-1]).astype(np.float64)
                d[kn] = (ref.mean(0).astype(np.float32), (ref.std(0) + 1e-6).astype(np.float32))
            mu, sd = d[kn]
            B = (B - mu) / sd
            norm.update({c: (float(a), float(b)) for c, a, b in zip(cn, mu, sd)})
        bloques.append(B); canales += cn
    X = np.concatenate(bloques, -1)
    Y = d["Ytr"][idx] if base == "train" else None

    meta = pd.DataFrame({"idx": idx, "time": t_all[idx], "hora_utc": hora(t_all[idx])})
    if formato == "tabla":
        fi, co = np.where(mpx)
        X = X[:, fi, co].reshape(-1, X.shape[-1])
        Y = None if Y is None else Y[:, fi, co].reshape(-1, 4)
        meta = meta.loc[meta.index.repeat(len(fi))].reset_index(drop=True)
        meta["fila"] = np.tile(fi, len(idx)); meta["col"] = np.tile(co, len(idx))
    elif formato != "grilla":
        raise ValueError("formato debe ser 'grilla' o 'tabla'")
    meta.attrs.update({"canales": canales, "norm": norm, "mascara_pixeles": mpx,
                       "conjunto": conjunto, "fold": fold if not isinstance(fold, dict) else fold["nombre"]})
    return X, Y, meta


def a_grilla(P: np.ndarray, meta: pd.DataFrame) -> np.ndarray:
    """Inversa de formato='tabla': (n·p, k) -> (n,70,35,k) con NaN fuera de la máscara."""
    H, W = meta.attrs["mascara_pixeles"].shape
    n = meta["idx"].nunique()
    G = np.full((n, H, W, P.shape[-1]), np.nan, np.float32)
    h_pos = pd.factorize(meta["idx"])[0]
    G[h_pos, meta["fila"].to_numpy(), meta["col"].to_numpy()] = P
    return G


# ----------------------------------------------------------------------------- relieve (D8, D11)
def _paso_m() -> tuple[float, float]:
    """Tamaño de celda WRF en metros (dy norte-sur, dx oeste-este) ≈ 3 km."""
    d = _datos()
    dy = float(np.diff(d["wrf_lats"]).mean()) * 111_320
    dx = float(np.diff(d["wrf_lons"]).mean()) * 111_320 * np.cos(np.radians(d["wrf_lats"].mean()))
    return dy, dx


def _media_caja(z: np.ndarray, r: int) -> np.ndarray:
    """Media en una ventana cuadrada de (2r+1)² píxeles con bordes reflejados."""
    p = np.pad(z.astype(np.float64), r, mode="reflect")
    c = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    k = 2 * r + 1
    s = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]
    return s / k ** 2


def _gradiente(z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(dz/dx hacia el este, dz/dy hacia el norte) en m/m. Fila 0 = sur, así que el eje 0 crece al norte."""
    dy, dx = _paso_m()
    gy, gx = np.gradient(z.astype(np.float64), dy, dx)
    return gx, gy


def _abrigo(z: np.ndarray, sentido: int, dmax: int = 6) -> np.ndarray:
    """Índice de abrigo tipo Winstral (Sx) en grados: ángulo máximo del terreno visto desde cada píxel
    mirando a lo largo de la fila hacia el este (sentido=+1) o el oeste (sentido=-1), hasta dmax
    píxeles (~18 km). Positivo = el terreno de ese lado es más alto (resguardado del viento que
    viene de ahí); negativo = expuesto."""
    _, dx = _paso_m()
    H, W = z.shape
    out = np.full((H, W), -90.0)
    for k in range(1, dmax + 1):
        dz = np.full((H, W), np.nan)
        if sentido > 0:
            dz[:, :W - k] = z[:, k:] - z[:, :W - k]
        else:
            dz[:, k:] = z[:, :W - k] - z[:, k:]
        ang = np.degrees(np.arctan(dz / (k * dx)))
        out = np.where(np.isnan(ang), out, np.maximum(out, ang))
    return np.where(out == -90.0, 0.0, out)


def _celda_gfs() -> np.ndarray:
    """Para cada píxel WRF, el id de la celda GFS (0.25°) más cercana -> (70,35) int."""
    d = _datos()
    i = np.abs(d["wrf_lats"][:, None] - d["gfs_lats"][None]).argmin(1)
    j = np.abs(d["wrf_lons"][:, None] - d["gfs_lons"][None]).argmin(1)
    return i[:, None] * len(d["gfs_lons"]) + j[None, :]


DESC_DEM = ["altura", "pendiente", "orient_sin", "orient_cos", "curvatura", "tpi_r3", "tpi_r9",
            "desnivel_subcelda"]
DESC_ABRIGO = ["abrigo_este", "abrigo_oeste"]


def descriptores_dem(abrigo: bool = False) -> tuple[np.ndarray, list[str]]:
    """Descriptores del relieve (D8) -> ((70,35,k), nombres). En unidades físicas (pedir() normaliza):
        altura             m
        pendiente          grados
        orient_sin/cos     azimut hacia donde MIRA la ladera (bajada), 0° = norte, 90° = este
        curvatura          -Laplaciano del DEM (m/km²): >0 cresta (convexo), <0 valle (cóncavo)
        tpi_r3, tpi_r9     altura - media en ventana de radio 3 y 9 píxeles (≈9 y 27 km), en m:
                           <0 valle, >0 cresta
        desnivel_subcelda  altura - media de los píxeles de su celda GFS de 27 km, en m
    abrigo=True agrega abrigo_este y abrigo_oeste (índice Sx, ver _abrigo)."""
    d = _datos()
    z = d["dem"].astype(np.float64)
    gx, gy = _gradiente(z)
    pend = np.degrees(np.arctan(np.hypot(gx, gy)))
    asp = np.arctan2(-gx, -gy)                      # azimut de la bajada (desde el norte, horario)
    dy, dx = _paso_m()
    lap = (np.gradient(np.gradient(z, dy, axis=0), dy, axis=0)
           + np.gradient(np.gradient(z, dx, axis=1), dx, axis=1)) * 1e6     # m/km²
    celda = _celda_gfs()
    media_celda = pd.Series(z.ravel()).groupby(celda.ravel()).transform("mean").to_numpy().reshape(z.shape)
    capas = [z, pend, np.sin(asp), np.cos(asp), -lap, z - _media_caja(z, 3), z - _media_caja(z, 9),
             z - media_celda]
    nombres = list(DESC_DEM)
    if abrigo:
        capas += [_abrigo(z, +1), _abrigo(z, -1)]
        nombres += DESC_ABRIGO
    return np.stack(capas, -1).astype(np.float32), nombres


def viento_relieve(I: np.ndarray) -> np.ndarray:
    """D11: interacción viento GFS–relieve -> (n,70,35,2):
        [0] flujo pendiente arriba U·∂z/∂x + V·∂z/∂y (m/s): >0 el viento sube la ladera, <0 la baja
        [1] componente del viento a lo largo del valle: proyección sobre la dirección de las curvas de
            nivel del relieve suavizado (radio 3, ≈9 km), que sigue el eje de valles y crestas (m/s)."""
    z = _datos()["dem"].astype(np.float64)
    gx, gy = _gradiente(z)
    sx, sy = _gradiente(_media_caja(z, 3))
    n = np.hypot(sx, sy) + 1e-9
    tx, ty = -sy / n, sx / n                         # tangente a las curvas de nivel
    U, V = I[..., 2].astype(np.float64), I[..., 3].astype(np.float64)
    return np.stack([U * gx + V * gy, U * tx + V * ty], -1).astype(np.float32)


def _micromet_terreno() -> dict:
    """Términos de relieve de MicroMet (Liston & Elder 2006, J. Hydrometeorol. 7:217-234), en la grilla WRF:
        beta    pendiente (rad); gx, gy gradiente (m/m); asp azimut de la bajada (rad, 0 = norte, horario)
        omc     curvatura de Liston normalizada a [-0.5, 0.5] (>0 cresta, <0 valle): media de (z − media de los dos
                vecinos opuestos) / (2·distancia) en las 4 direcciones (E–O, N–S y las 2 diagonales)."""
    d = _datos()
    if "_MM" in d:
        return d["_MM"]
    z = d["dem"].astype(np.float64)
    gx, gy = _gradiente(z)
    dy, dx = _paso_m()
    dd = np.hypot(dx, dy)
    p = np.pad(z, 1, mode="edge")
    c = p[1:-1, 1:-1]
    vec = lambda a, b: p[1 + a:p.shape[0] - 1 + a, 1 + b:p.shape[1] - 1 + b]
    curv = ((c - (vec(0, -1) + vec(0, 1)) / 2) / (2 * dx) + (c - (vec(-1, 0) + vec(1, 0)) / 2) / (2 * dy)
            + (c - (vec(-1, -1) + vec(1, 1)) / 2) / (2 * dd) + (c - (vec(-1, 1) + vec(1, -1)) / 2) / (2 * dd)) / 4
    d["_MM"] = {"beta": np.arctan(np.hypot(gx, gy)), "gx": gx, "gy": gy, "asp": np.arctan2(-gx, -gy),
                "omc": curv / (2 * np.abs(curv).max())}
    return d["_MM"]


def viento_micromet(I: np.ndarray, gs: float = 0.5, gc: float = 0.5, gd: float = 0.5) -> np.ndarray:
    """Viento del GFS interpolado ajustado al relieve con MicroMet (Liston & Elder 2006) -> (n,70,35,2) U, V.
        velocidad: s' = s · (1 + gs·Ωs + gc·Ωc), Ωs = pendiente en la dirección del viento (>0 sube la ladera,
                   barlovento), normalizada a [-0.5, 0.5]; Ωc = curvatura (>0 cresta)
        dirección: θ' = θ − gd·Ωs·sin(2(ξ − θ))  (Ryan 1977; ξ = azimut de la bajada, θ = de dónde viene)
    gs, gc, gd = 0.5 son los valores del paper; calibrar_micromet() los ajusta con el train."""
    m = _micromet_terreno()
    U, V = I[..., 2].astype(np.float32), I[..., 3].astype(np.float32)
    s = np.hypot(U, V) + 1e-6
    g = np.hypot(m["gx"], m["gy"]) + 1e-12
    oms = (m["beta"] * (U * m["gx"] + V * m["gy"]) / (s * g)).astype(np.float32)   # β·cos(viento, subida)
    oms = oms / (2 * float(m["beta"].max()))
    w = np.maximum(1 + gs * oms + gc * m["omc"].astype(np.float32), 0.0)
    theta = np.arctan2(-U, -V)                                # dirección meteorológica (de dónde viene)
    dl = -gd * oms * np.sin(2 * (m["asp"].astype(np.float32) - theta))
    cs, sn = np.cos(dl), np.sin(dl)                           # giro horario de dl radianes
    return np.stack([w * (U * cs + V * sn), w * (-U * sn + V * cs)], -1).astype(np.float32)


GRILLA_MICROMET = [(gs, gc, gd) for gs in (0, 0.25, 0.5, 0.75, 1.0) for gc in (0, 0.25, 0.5, 0.75, 1.0)
                   for gd in (-0.5, 0, 0.5)]


def calibrar_micromet(I: np.ndarray, Y: np.ndarray, grilla=GRILLA_MICROMET) -> tuple:
    """(gs, gc, gd) de la grilla que minimiza el error de U y V (Σ MSE_v / c_v²) frente a Y. Usar SOLO el train."""
    c2 = np.asarray(CONST[2:4], np.float64) ** 2
    mejor, arg = np.inf, None
    for gs, gc, gd in grilla:
        e = viento_micromet(I, gs, gc, gd) - Y[..., 2:4]
        f = float(((e.astype(np.float64) ** 2).mean((0, 1, 2)) / c2).sum())
        if f < mejor:
            mejor, arg = f, (gs, gc, gd)
    return arg


def _abrigo_azimut(z: np.ndarray, az: float, dmax: int = 6) -> np.ndarray:
    """Sx de Winstral (grados) mirando hacia el azimut `az` (0° = norte, 90° = este) hasta dmax pasos de ~3 km,
    con muestreo bilineal del DEM. Generaliza _abrigo (az = 90 ≈ sentido +1, az = 270 ≈ sentido −1).
    Los pasos que caen fuera del dominio no cuentan; sin ninguno válido, 0."""
    from scipy.ndimage import map_coordinates
    dy, dx = _paso_m()
    paso = (dx + dy) / 2
    H, W = z.shape
    fi, co = np.meshgrid(np.arange(H, dtype=np.float64), np.arange(W, dtype=np.float64), indexing="ij")
    out = np.full((H, W), -90.0)
    for k in range(1, dmax + 1):
        dist = k * paso
        f2, c2 = fi + np.cos(np.radians(az)) * dist / dy, co + np.sin(np.radians(az)) * dist / dx
        zk = map_coordinates(z.astype(np.float64), [f2, c2], order=1, mode="constant", cval=np.nan)
        ang = np.degrees(np.arctan((zk - z) / dist))
        out = np.where(np.isnan(ang), out, np.maximum(out, ang))
    return np.where(out == -90.0, 0.0, out)


SECTORES_ABRIGO = np.arange(0, 360, 45)


def abrigo_dinamico(I: np.ndarray) -> np.ndarray:
    """I2 (propuesta de Mauricio): abrigo según la dirección del viento GFS(t) de cada hora y píxel -> (n,70,35,2):
        [0] abrigo a barlovento: Sx mirando hacia DE DONDE viene el viento (>0 resguardado, <0 expuesto)
        [1] abrigo a sotavento: Sx mirando hacia donde va el viento
    Sx se calcula una vez en 8 azimuts y se interpola linealmente (en círculo) entre los 2 vecinos."""
    d = _datos()
    if "_SX8" not in d:
        z = d["dem"].astype(np.float64)
        d["_SX8"] = np.stack([_abrigo_azimut(z, a) for a in SECTORES_ABRIGO], 0)   # (8, 70, 35)
    S = d["_SX8"]
    U, V = I[..., 2].astype(np.float64), I[..., 3].astype(np.float64)
    az_de = np.degrees(np.arctan2(-U, -V)) % 360                  # azimut de donde viene el viento
    out = []
    for az in (az_de, (az_de + 180) % 360):
        x = az / 45.0
        k0 = np.floor(x).astype(int) % 8; k1 = (k0 + 1) % 8; f = x - np.floor(x)
        fi, co = np.indices(az.shape[1:])
        out.append((1 - f) * S[k0, fi, co] + f * S[k1, fi, co])
    return np.stack(out, -1).astype(np.float32)


# ----------------------------------------------------------------------------- forzamiento solar (plan v6, F)
RADIO_TIERRA = 6.371e6


def _horizonte(z: np.ndarray, az: float, dmax: int = 25) -> np.ndarray:
    """Ángulo del horizonte del terreno (grados, ≥ 0) mirando hacia el azimut `az` (0° = norte, 90° = este), hasta dmax
    pasos de ~3 km, con caída por curvatura terrestre. Fuera del dominio no cuenta (se asume abierto)."""
    from scipy.ndimage import map_coordinates
    dy, dx = _paso_m()
    paso = (dx + dy) / 2
    H, W = z.shape
    fi, co = np.meshgrid(np.arange(H, dtype=np.float64), np.arange(W, dtype=np.float64), indexing="ij")
    out = np.zeros((H, W))
    for k in range(1, dmax + 1):
        dist = k * paso
        f2, c2 = fi + np.cos(np.radians(az)) * dist / dy, co + np.sin(np.radians(az)) * dist / dx
        zk = map_coordinates(z, [f2, c2], order=1, mode="constant", cval=np.nan)
        ang = np.degrees(np.arctan((zk - z - dist ** 2 / (2 * RADIO_TIERRA)) / dist))
        out = np.where(np.isnan(ang), out, np.maximum(out, ang))
    return out


AZ_HORIZONTE = np.arange(0, 360, 10)


def _terreno_solar() -> dict:
    """Normal del terreno (E, N, U), horizonte en 36 azimuts y fracción de cielo visible. Se calcula una vez."""
    d = _datos()
    if "_TERRENO_SOL" not in d:
        z = d["dem"].astype(np.float64)
        gx, gy = _gradiente(z)
        n = np.stack([-gx, -gy, np.ones_like(z)], 0)
        n = n / np.linalg.norm(n, axis=0, keepdims=True)
        Hz = np.stack([_horizonte(z, a) for a in AZ_HORIZONTE], 0)                     # (36, 70, 35) grados
        svf = (np.cos(np.radians(Hz)) ** 2).mean(0)                                     # aprox. cielo visible
        d["_TERRENO_SOL"] = {"n": n, "Hz": Hz, "svf": svf}
    return d["_TERRENO_SOL"]


def _sol_en(ts: pd.DatetimeIndex) -> np.ndarray:
    """Sol directo de cielo despejado sobre cada ladera (n, 70, 35), adimensional en [0, 1]. Posición solar con las
    fórmulas de NOAA (declinación y ecuación del tiempo); latitud y longitud de cada píxel; sombras por el horizonte."""
    d = _datos(); T = _terreno_solar()
    lat = np.radians(d["wrf_lats"])[:, None]; lon = d["wrf_lons"][None, :]
    doy = ts.dayofyear.to_numpy(np.float64); hr = (ts.hour + ts.minute / 60).to_numpy(np.float64)
    g = 2 * np.pi / 365 * (doy - 1 + (hr - 12) / 24)
    eqt = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g) - 0.014615 * np.cos(2 * g)
                    - 0.040849 * np.sin(2 * g))
    dec = (0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g) - 0.006758 * np.cos(2 * g) + 0.000907 * np.sin(2 * g)
           - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g))
    out = np.zeros((len(ts), *d["dem"].shape), np.float32)
    for i in range(len(ts)):
        ha = np.radians((hr[i] * 60 + eqt[i] + 4 * lon) / 4 - 180)                      # ángulo horario (1, 35)
        E = -np.cos(dec[i]) * np.sin(ha) * np.ones_like(lat)
        N = np.cos(lat) * np.sin(dec[i]) - np.sin(lat) * np.cos(dec[i]) * np.cos(ha)
        U = np.sin(lat) * np.sin(dec[i]) + np.cos(lat) * np.cos(dec[i]) * np.cos(ha)
        if U.max() <= 0:
            continue                                                                    # de noche en todo el dominio
        elev = np.degrees(np.arcsin(np.clip(U, -1, 1)))
        az = np.degrees(np.arctan2(E, N)) % 360
        x = az / 10.0; k0 = np.floor(x).astype(int) % 36; k1 = (k0 + 1) % 36; f = x - np.floor(x)
        fi, co = np.indices(az.shape)
        horiz = (1 - f) * T["Hz"][k0, fi, co] + f * T["Hz"][k1, fi, co]
        cos_i = T["n"][0] * E + T["n"][1] * N + T["n"][2] * U
        masa = 1 / np.maximum(U, 0.05)
        out[i] = np.where((U > 0) & (elev > horiz), np.maximum(cos_i, 0) * 0.75 ** masa, 0)
    return out


def sol_dinamico(t, tau_h: float = 6.0) -> np.ndarray:
    """F (plan v6) -> (n, 70, 35, 2): [0] sol directo en la hora t; [1] memoria del calentamiento = sol directo de las
    24 h previas (pasos de 15 min) con decaimiento exponencial de tau_h horas, en horas-equivalentes de sol pleno."""
    ts = pd.to_datetime(np.asarray(t, dtype=str), format="%Y%m%d%H")
    paso = pd.Timedelta(minutes=15)
    eje = pd.date_range(ts.min() - pd.Timedelta(hours=24), ts.max(), freq=paso)
    I = _sol_en(eje)                                                                     # (m, 70, 35)
    a = np.exp(-0.25 / tau_h)
    C = np.zeros_like(I)
    for k in range(1, len(eje)):
        C[k] = C[k - 1] * a + I[k] * 0.25
    pos = ((ts - eje[0]) / paso).astype(int)
    return np.stack([I[pos], C[pos]], -1).astype(np.float32)


def estabilidad_gfs(X: np.ndarray) -> np.ndarray:
    """G (plan v6; Dutra et al. 2020, Dupuy et al. 2021): gradiente vertical efectivo de la temperatura del GFS en cada
    hora (K/km), por regresión de T2 del GFS contra la altura media del DEM de cada celda GFS que cubre el dominio WRF.
    Negativo y grande = mezcla (día); cerca de 0 o positivo = estable / inversión (noche). -> (n, 70, 35, 1)."""
    d = _datos()
    cel = _celda_gfs()
    z = d["dem"].astype(np.float64)
    ids = np.unique(cel)
    zc = np.array([z[cel == i].mean() for i in ids]) / 1000.0                     # km
    T = X[..., 1].reshape(len(X), -1)[:, ids].astype(np.float64)                   # (n, celdas)
    zc_c = zc - zc.mean()
    gam = ((T - T.mean(1, keepdims=True)) * zc_c).sum(1) / (zc_c ** 2).sum()       # K/km
    return np.broadcast_to(gam[:, None, None, None].astype(np.float32), (len(X), *z.shape, 1))


# ----------------------------------------------------------------------------- catálogos
CAT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalogos")


def _sector(dir_deg: np.ndarray) -> np.ndarray:
    """Sector de DONDE VIENE el viento (convención meteorológica): N [315,45), E [45,135),
    S [135,225), O [225,315)."""
    return np.array(["N", "E", "S", "O"])[(((dir_deg + 45) % 360) // 90).astype(int)]


def _terciles(x: np.ndarray, ref: np.ndarray, etiquetas) -> np.ndarray:
    q1, q2 = np.quantile(ref, [1 / 3, 2 / 3])
    return np.where(x < q1, etiquetas[0], np.where(x < q2, etiquetas[1], etiquetas[2]))


def catalogo_horas(regenerar: bool = False) -> pd.DataFrame:
    """Una fila por hora (train + test), con la columna `idx` = posición dentro de su conjunto.
    Columnas del plan (sección 3.1) + extras: rh_gfs, t_gfs, horas_del_dia, cambio_viento_gfs.
    Los terciles (regímenes) se calculan con el train. Se guarda en catalogos/horas.parquet."""
    d = _datos()
    if "_cat_horas" in d and not regenerar:
        return d["_cat_horas"]
    ruta = os.path.join(CAT_DIR, "horas.parquet")
    if os.path.exists(ruta) and not regenerar:
        d["_cat_horas"] = pd.read_parquet(ruta)
        return d["_cat_horas"]

    partes = []
    for conj, t in [("train", d["ttr"]), ("test", d["tte"])]:
        I = _feature("gfs", conj)[0].astype(np.float64)          # GFS interpolado al dominio WRF
        u, v = I[..., 2].mean((1, 2)), I[..., 3].mean((1, 2))
        vel = np.sqrt(I[..., 2] ** 2 + I[..., 3] ** 2).mean((1, 2))
        ts = pd.to_datetime(t, format="%Y%m%d%H")
        h = hora(t)
        prev, real_prev = indice_lag(t, -1)
        _, real_next = indice_lag(t, +1)
        df = pd.DataFrame({
            "time": t, "conjunto": conj, "idx": np.arange(len(t)),
            "hora_utc": h, "hora_lima": (h - 5) % 24, "h_desde_reinicio": h,   # reinicio WRF = 00 UTC
            "fecha": ts.normalize(), "mes": ts.month, "fold": "ninguno",
            "evaluada": np.isin(h, EVAL_H),
            "falta_t-1": ~real_prev, "falta_t+1": ~real_next,
            "vel_gfs": vel, "u_gfs": u, "v_gfs": v,
            "dir_gfs": (270 - np.degrees(np.arctan2(v, u))) % 360,
            "rh_gfs": I[..., 0].mean((1, 2)), "t_gfs": I[..., 1].mean((1, 2)),
        })
        # cambio de la velocidad respecto a t-1 (NaN si t-1 no existe)
        df["cambio_viento_gfs"] = np.where(real_prev, vel - vel[prev], np.nan)
        df["horas_del_dia"] = df.groupby("fecha")["time"].transform("size")
        if conj == "train":
            for f in folds(t):
                df.loc[f["val"], "fold"] = f["nombre"]
        partes.append(df)
    cat = pd.concat(partes, ignore_index=True)
    tr = cat["conjunto"] == "train"
    cat["sector_viento"] = _sector(cat["dir_gfs"].to_numpy())
    cat["regimen_viento"] = _terciles(cat["vel_gfs"], cat.loc[tr, "vel_gfs"], ["calmo", "moderado", "fuerte"])
    cat["regimen_humedad"] = _terciles(cat["rh_gfs"], cat.loc[tr, "rh_gfs"], ["seco", "medio", "humedo"])
    for v in VARS:                                   # se llenan en D12 con las OOF del ridge (M2)
        cat[f"err_ridge_{v}"] = np.nan
    os.makedirs(CAT_DIR, exist_ok=True)
    cat.to_parquet(ruta, index=False)
    d["_cat_horas"] = cat
    return cat


def _linea_cresta() -> np.ndarray:
    """Columna de la divisoria principal (Cordillera Blanca) en cada fila: argmax del DEM suavizado
    (radio 3), suavizado entre filas con una mediana móvil de 11 filas."""
    zs = _media_caja(_datos()["dem"], 3)
    c = zs.argmax(1).astype(float)
    return pd.Series(c).rolling(11, center=True, min_periods=1).median().to_numpy()


def catalogo_pixeles(regenerar: bool = False) -> pd.DataFrame:
    """Una fila por píxel (2450), ordenado por (fila, col). Columnas del plan (sección 3.2) +
    abrigo_este/oeste, vertiente y celda_gfs. Se guarda en catalogos/pixeles.parquet.
        zona          costa / cordillera / selva (R1/R2/R3 del paper, aproximadas): píxeles < 2000 m
                      al oeste de la divisoria = costa (vertiente del Pacífico); < 2000 m al este =
                      selva (vertiente amazónica); el resto = cordillera.
        banda_altura  <2000 | 2000-3500 | 3500-4500 | >4500
        tipo_relieve  valle (tpi_r3 < -0.5·sd) | cresta (> +0.5·sd) | ladera
        tpi           = tpi_r3"""
    d = _datos()
    if "_cat_px" in d and not regenerar:
        return d["_cat_px"]
    ruta = os.path.join(CAT_DIR, "pixeles.parquet")
    if os.path.exists(ruta) and not regenerar:
        d["_cat_px"] = pd.read_parquet(ruta)
        return d["_cat_px"]
    A, nm = descriptores_dem(abrigo=True)
    H, W = d["dem"].shape
    fi, co = np.meshgrid(np.arange(H), np.arange(W), indexing="ij")
    cat = pd.DataFrame({"pixel": np.arange(H * W), "fila": fi.ravel(), "col": co.ravel(),
                        "lat": d["wrf_lats"][fi].ravel(), "lon": d["wrf_lons"][co].ravel()})
    for k, n in enumerate(nm):
        cat[n] = A[..., k].ravel()
    z = cat["altura"].to_numpy()
    cat["banda_altura"] = pd.cut(z, [-np.inf, 2000, 3500, 4500, np.inf],
                                 labels=["<2000", "2000-3500", "3500-4500", ">4500"]).astype(str)
    cresta = _linea_cresta()[cat["fila"].to_numpy()]
    oeste = cat["col"].to_numpy() < cresta
    cat["zona"] = np.where(z >= 2000, "cordillera", np.where(oeste, "costa", "selva"))
    # el dominio no llega a la Amazonía (ningún píxel < 2000 m al este): para distinguir los dos lados
    # de la cordillera se agrega la vertiente respecto a la divisoria
    cat["vertiente"] = np.where(oeste, "oeste", "este")
    cat["tpi"] = cat["tpi_r3"]
    sd = cat["tpi"].std()
    cat["tipo_relieve"] = np.where(cat["tpi"] < -0.5 * sd, "valle",
                                   np.where(cat["tpi"] > 0.5 * sd, "cresta", "ladera"))
    cat["celda_gfs"] = _celda_gfs().ravel()
    for v in VARS:                                   # se llenan en D12 con las OOF del ridge
        cat[f"err_ridge_{v}"] = np.nan
    os.makedirs(CAT_DIR, exist_ok=True)
    cat.to_parquet(ruta, index=False)
    d["_cat_px"] = cat
    return cat


def figuras_dem(carpeta: str | None = None) -> list[str]:
    """D8: una figura por descriptor (norte arriba) en experiments/figs/dem/."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    carpeta = carpeta or os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs", "dem")
    os.makedirs(carpeta, exist_ok=True)
    d = _datos()
    A, nm = descriptores_dem(abrigo=True)
    cat = catalogo_pixeles()
    ext = [d["wrf_lons"][0], d["wrf_lons"][-1], d["wrf_lats"][0], d["wrf_lats"][-1]]
    divergentes = {"curvatura", "tpi_r3", "tpi_r9", "desnivel_subcelda", "abrigo_este", "abrigo_oeste",
                   "orient_sin", "orient_cos"}
    rutas = []
    capas = [(n, A[..., k]) for k, n in enumerate(nm)]
    for col, orden in [("zona", ["costa", "cordillera", "selva"]), ("tipo_relieve", ["valle", "ladera", "cresta"]),
                       ("banda_altura", ["<2000", "2000-3500", "3500-4500", ">4500"])]:
        capas.append((col, cat[col].map({k: i for i, k in enumerate(orden)}).to_numpy().reshape(A.shape[:2])))
    for n, a in capas:
        fig, ax = plt.subplots(figsize=(4, 6.5))
        if n in divergentes:
            v = np.nanpercentile(np.abs(a), 98)
            im = ax.imshow(a, origin="lower", extent=ext, cmap="RdBu_r", vmin=-v, vmax=v)
        else:
            im = ax.imshow(a, origin="lower", extent=ext, cmap="terrain" if n == "altura" else "viridis")
        ax.contour(np.linspace(ext[0], ext[1], A.shape[1]), np.linspace(ext[2], ext[3], A.shape[0]),
                   d["dem"], levels=[2000, 4000, 5000], colors="k", linewidths=0.4)
        if n in ("zona", "tipo_relieve", "banda_altura"):
            orden = {"zona": "0 costa · 1 cordillera · 2 selva", "tipo_relieve": "0 valle · 1 ladera · 2 cresta",
                     "banda_altura": "0 <2000 · 1 2000–3500 · 2 3500–4500 · 3 >4500"}[n]
            ax.set_xlabel(orden, fontsize=7)
        ax.set_title(n, fontsize=10)
        fig.colorbar(im, ax=ax, shrink=0.7)
        fig.tight_layout()
        r = os.path.join(carpeta, f"{n}.png")
        fig.savefig(r, dpi=110); plt.close(fig); rutas.append(r)
    return rutas


def llenar_err_ridge(oof: str | dict) -> None:
    """D12: llena err_ridge_RH..V en ambos catálogos con predicciones fuera de fold (OOF) del ridge.
    `oof`: ruta a un .npz o dict con 'idx' (índices del train) y 'P' (n,70,35,4).
        catálogo por hora:  RMSE espacial de esa hora (NaN fuera de los bloques de validación)
        catálogo por píxel: RMSE de ese píxel sobre todas las horas OOF"""
    o = dict(np.load(oof)) if isinstance(oof, str) else oof
    d = _datos()
    idx, P = o["idx"], o["P"]
    E = P - d["Ytr"][idx]
    ch, cp = catalogo_horas(), catalogo_pixeles()
    fila_h = ch.index[(ch.conjunto == "train")].to_numpy()[idx]
    for k, v in enumerate(VARS):
        ch[f"err_ridge_{v}"] = np.nan
        ch.loc[fila_h, f"err_ridge_{v}"] = np.sqrt((E[..., k] ** 2).mean((1, 2)))
        cp[f"err_ridge_{v}"] = np.sqrt((E[..., k] ** 2).mean(0)).ravel()
    ch.to_parquet(os.path.join(CAT_DIR, "horas.parquet"), index=False)
    cp.to_parquet(os.path.join(CAT_DIR, "pixeles.parquet"), index=False)
    d["_cat_horas"], d["_cat_px"] = ch, cp


# ----------------------------------------------------------------------------- métrica
def climatologia(Y: np.ndarray, t) -> dict:
    """Media por (hora UTC, píxel) — la referencia del score 0. Devuelve {hora: (70,35,4)}."""
    h = hora(t)
    return {k: Y[h == k].mean(0) for k in np.unique(h)}


CELDAS_IW = ("regimen_viento", "regimen_humedad")


def pesos_iw(idx_train, lam: float = 1.0, celdas=CELDAS_IW, clip=(0.1, 10.0)) -> np.ndarray:
    """Pesos de importancia (Sugiyama et al. 2007) para horas del TRAIN (índices en Xtr): cuánto más (o menos)
    frecuente es su régimen del GFS en las horas evaluadas del TEST que en este conjunto de horas.
    w = (p_test(celda) / p_conjunto(celda)) ** lam, con suavizado +1 por celda, recorte `clip` y media 1.
    Solo usa el GFS (entrada oficial); nunca la respuesta del test."""
    cat = catalogo_horas()
    tr = cat[cat.conjunto == "train"].set_index("idx").loc[np.asarray(idx_train)]
    te = cat[(cat.conjunto == "test") & cat.evaluada]
    clave = lambda df: df[list(celdas)].astype(str).agg("|".join, axis=1)
    k_tr, k_te = clave(tr), clave(te)
    todas = sorted(set(k_tr) | set(k_te))
    n_tr = k_tr.value_counts().reindex(todas, fill_value=0) + 1
    n_te = k_te.value_counts().reindex(todas, fill_value=0) + 1
    ratio = (n_te / n_te.sum()) / (n_tr / n_tr.sum())
    w = np.clip(ratio.loc[k_tr].to_numpy(np.float64) ** lam, *clip)
    return w / w.mean()


def score(P: np.ndarray, Y: np.ndarray, P_clim: np.ndarray | None = None, w: np.ndarray | None = None) -> dict:
    """Métrica oficial sobre arrays alineados (n,70,35,4) (pasar solo horas evaluadas).
    Devuelve RMSE por variable, la pérdida por variable (RMSE/c_v), el score oficial y, si se da
    P_clim (predicción de la climatología del fold), el score local.
    w (n,) opcional: peso por hora (p. ej. pesos_iw) → score ponderado a la mezcla de días del test (IWCV)."""
    e2 = ((P.astype(np.float64) - Y) ** 2).mean(axis=(1, 2))           # (n, 4)
    r = np.sqrt(e2.mean(0) if w is None else (e2 * w[:, None]).sum(0) / w.sum())
    out = {f"rmse_{v}": float(x) for v, x in zip(VARS, r)}
    out.update({f"loss_{v}": float(x) for v, x in zip(VARS, r / CONST)})
    out["score_oficial"] = float(1 - (r / CONST).mean())
    if P_clim is not None:
        rc = np.sqrt(((P_clim.astype(np.float64) - Y) ** 2).mean(axis=(0, 1, 2)))
        out["score_local"] = float(1 - (r / rc).mean())
    return out


# ----------------------------------------------------------------------------- autoverificación D1
def _verifica_d1():
    """Aceptación de D1: el ridge de Sophia (GFS t-1,t,t+1, lam=5) debe reproducir 0.410 en CV."""
    from fase2_validacion import fit_mos, pred_mos
    d = cargar()
    Itr = gfs_interp(d["Xtr"])
    # 1) la interpolación con el GFS volteado debe ser idéntica a la de fase2 (GFS sin voltear)
    tr0 = np.load(find("train.npz")); st = np.load(find("static.npz"))
    W0 = bilinear_weights(*(st[k].astype(np.float64) for k in ["gfs_lats", "gfs_lons", "wrf_lats", "wrf_lons"]))
    dif = np.abs(interp(tr0["X"][:50].astype(np.float32), W0) - Itr[:50]).max()
    print(f"interp volteado vs fase2: max|dif| = {dif:.2e}")
    assert dif < 1e-4
    # 2) CV del ridge
    F = ventana(Itr, d["ttr"], lags=(-1, 0, 1))
    h = hora(d["ttr"])
    filas = []
    for f in folds():
        tr, ev = f["trn"], f["val_eval"]
        P = pred_mos(fit_mos(d["Ytr"][tr], F[tr], h[tr], lam=5.0), F[ev], h[ev])
        P[..., 0] = np.clip(P[..., 0], 0, 100)
        clim = climatologia(d["Ytr"][tr], d["ttr"][tr])
        Pc = np.stack([clim[k] for k in h[ev]])
        s = score(P, d["Ytr"][ev], Pc)
        filas.append({"fold": f["nombre"], "n_trn": len(tr), "n_es": len(f["es"]), "n_eval": len(ev), **s})
    R = pd.DataFrame(filas).set_index("fold")
    cols = [f"rmse_{v}" for v in VARS] + ["score_oficial", "score_local"]
    print(R[["n_trn", "n_es", "n_eval"] + cols].round(4).to_string())
    m = R["score_oficial"].mean()
    print(f"\nCV medio = {m:.4f} ± {R['score_oficial'].std():.4f} | F3 = {R.loc['F3', 'score_oficial']:.4f}")
    assert abs(m - 0.4098) < 5e-4, "no reproduce el 0.410 de Sophia"
    print("D1 OK: reproduce el ridge de Sophia.")


def _verifica_d2():
    """Aceptación de D2: pedir() devuelve tensores con las formas documentadas, normaliza solo con
    el train del fold y reproduce el ridge."""
    from fase2_validacion import fit_mos, pred_mos
    print("\n--- D2: formas")
    for kw in [dict(conjunto="train", fold="F3"), dict(conjunto="val", fold="F3"),
               dict(conjunto="es", fold="F3"), dict(conjunto="test"), dict(conjunto="test", solo_eval=False)]:
        X, Y, meta = pedir(**kw)
        print(f"{str(kw):55s} X{X.shape} Y{None if Y is None else Y.shape} canales={len(meta.attrs['canales'])}")
    X, _, meta = pedir(conjunto="test")
    assert X.shape == (264, 70, 35, 23) and meta.attrs["canales"][-3:] == ["dem", "hora_sin", "hora_cos"]

    print("\n--- D2: normalización solo con el train del fold")
    Xa, _, ma = pedir("train", fold="F3", solo_eval=False)
    Xb, _, mb = pedir("val", fold="F3", solo_eval=False)
    assert ma.attrs["norm"] == mb.attrs["norm"]
    # OJO: en float32, numpy.std sobre millones de valores con media grande (T ~ 280 K) es muy
    # impreciso (da 15.5 en vez de 5.5). Por eso todos los estadísticos se calculan en float64.
    Xa64 = Xa[..., :20].reshape(-1, 20).astype(np.float64)
    mu_tr, sd_tr = Xa64.mean(0), Xa64.std(0)
    print(f"train F3: |media| máx {np.abs(mu_tr).max():.2e}, desv en [{sd_tr.min():.3f}, {sd_tr.max():.3f}]")
    print(f"val   F3: media de canales en [{Xb[..., :20].reshape(-1, 20).mean(0).min():+.2f}, "
          f"{Xb[..., :20].reshape(-1, 20).mean(0).max():+.2f}] (≠0: no hay fuga)")
    assert np.abs(mu_tr).max() < 1e-3 and np.allclose(sd_tr, 1, atol=1e-3)

    print("\n--- D2: tabla <-> grilla")
    Xg, Yg, _ = pedir("val", fold="F2")
    Xt, Yt, mt = pedir("val", fold="F2", formato="tabla")
    assert Xt.shape == (Xg.shape[0] * 2450, Xg.shape[-1]) and np.array_equal(a_grilla(Xt, mt), Xg)
    sub = np.arange(0, 2450, 7)
    Xs, _, ms = pedir("val", fold="F2", formato="tabla", pixeles=sub)
    assert Xs.shape[0] == Xg.shape[0] * len(sub) and np.array_equal(Xs[0], Xg[0, 0, 0])
    print(f"tabla {Xt.shape} == grilla {Xg.shape} reordenada ✓ | filtro de {len(sub)} píxeles -> {Xs.shape}")

    print("\n--- D2: el ridge con pedir() reproduce D1")
    s = []
    for f in ["F1", "F2", "F3"]:
        Xtr, Ytr, mtr = pedir("train", fold=f, features=("gfs_ventana",), lags=(-1, 0, 1), normalizar=False)
        Xv, Yv, mv = pedir("val", fold=f, features=("gfs_ventana",), lags=(-1, 0, 1), normalizar=False)
        P = pred_mos(fit_mos(Ytr, Xtr, mtr["hora_utc"].values, lam=5.0), Xv, mv["hora_utc"].values)
        P[..., 0] = np.clip(P[..., 0], 0, 100)
        s.append(score(P, Yv)["score_oficial"])
    print(f"folds {np.round(s, 4)} -> CV {np.mean(s):.4f}")
    assert abs(np.mean(s) - 0.4098) < 5e-4
    print("D2 OK.")


def _verifica_d3():
    print("\n--- D3: catálogo por hora")
    c = catalogo_horas(regenerar=True)
    g = c.groupby("conjunto")
    assert len(c) == 3727 and g["evaluada"].sum().to_dict() == {"test": 264, "train": 980}
    assert (c.loc[c.conjunto == "train", "fold"].value_counts()[["F1", "F2", "F3"]].values == [335, 360, 336]).all()
    assert c[["vel_gfs", "dir_gfs", "rh_gfs", "t_gfs"]].notna().all().all()
    print(f"{c.shape} filas×columnas | huecos t-1 train/test: "
          f"{g['falta_t-1'].sum().to_dict()} | guardado en catalogos/horas.parquet")
    print("D3 OK.")


def _verifica_d4():
    print("\n--- D4: secuencia_dia")
    d = _datos()
    t = d["ttr"]
    I = _feature("gfs", "train")[0]
    S = _feature("secuencia_dia", "train")[0]
    rng = np.random.default_rng(0)
    for i in rng.choice(len(t), 200, replace=False):        # comparación contra cálculo directo
        mismos = np.where((np.char.ljust(t, 8).astype("U8") == t[i][:8]) & (t <= t[i]))[0]
        assert np.allclose(S[i, ..., 0:4], I[mismos[0]], atol=1e-4)
        assert np.allclose(S[i, ..., 4:8], I[mismos].mean(0), atol=1e-3)
        assert np.allclose(S[i, ..., 8:12], I[i] - I[mismos[0]], atol=1e-4)
    h = hora(t)
    assert np.allclose(S[h == 0][..., 8:12], 0) or (h == 0).sum() == 0
    sin00 = sorted({k[:8] for k in t} - {k[:8] for k in t if k.endswith("00")})
    print(f"200 horas al azar coinciden con el cálculo directo ✓ | días sin 00 UTC (usan la 1.ª hora): {sin00}")
    X, _, m = pedir("val", fold="F3", features=("secuencia_dia",))
    print(f"pedir(features=('secuencia_dia',)) -> {X.shape}")
    print("D4 OK.")


# ----------------------------------------------------------------------------- submission
def recorte_fisico(P: np.ndarray, Y_ref: np.ndarray | None = None) -> np.ndarray:
    """RH en [0, 100]; T, U, V dentro del rango observado del WRF en train (como sub1_moslin)."""
    Y_ref = _datos()["Ytr"] if Y_ref is None else Y_ref
    lo, hi = Y_ref.min((0, 1, 2)), Y_ref.max((0, 1, 2))
    lo[0], hi[0] = max(lo[0], 0), min(hi[0], 100)
    return np.clip(P, lo, hi)


def armar_submission(P: np.ndarray, t=None, ruta_csv: str | None = None, ruta_data: str | None = None) -> pd.DataFrame:
    """Arma el DataFrame del submission en el MISMO orden de ids que sample_submission.csv.
    P: (n,70,35,4) con las horas `t` (por defecto todas las del test, 792; basta con que estén las
    evaluadas). Hace los chequeos de formato y, si se da ruta_csv, lo guarda."""
    t = np.asarray(_datos()["tte"] if t is None else t, dtype=str)
    sample = pd.read_csv(find("sample_submission.csv", ruta_data))
    pos = {k: i for i, k in enumerate(t)}
    p = sample["id"].str.split("_", expand=True)
    ti = p[0].map(pos)
    assert ti.notna().all(), "faltan horas evaluadas en P"
    ti, r, c = ti.to_numpy(int), p[1].astype(int).to_numpy(), p[2].astype(int).to_numpy()
    sub = pd.DataFrame({"id": sample["id"]})
    for k, v in enumerate(VARS):
        sub[v] = P[ti, r, c, k].round(3)
    assert len(sub) == len(sample) == 646_800 and (sub["id"] == sample["id"]).all()
    assert np.isfinite(sub[VARS].to_numpy()).all(), "hay NaN/Inf"
    assert sub["RH"].between(0, 100).all() and sub["T"].between(240, 320).all()
    if ruta_csv:
        sub.to_csv(ruta_csv, index=False)
    return sub


def sanidad() -> dict:
    """D6: pruebas de sanidad del módulo. Lanza AssertionError si algo falla."""
    d = _datos()
    res = {}
    # 1) orientación: la T media del WRF anticorrelaciona con el DEM (fila 0 = sur en ambos)
    Tm = d["Ytr"][..., 1].mean(0)
    res["corr_dem_T"] = float(np.corrcoef(d["dem"].ravel(), Tm.ravel())[0, 1])
    res["corr_dem_T_volteado"] = float(np.corrcoef(d["dem"][::-1].ravel(), Tm.ravel())[0, 1])
    assert res["corr_dem_T"] < -0.9 and res["corr_dem_T_volteado"] > -0.5
    # el GFS volteado también: su T media debe parecerse a la del WRF promediada en la celda
    Tg = gfs_interp(d["Xtr"][:200])[..., 1].mean(0)
    res["corr_gfsinterp_wrf_T"] = float(np.corrcoef(Tg.ravel(), d["Ytr"][:200, ..., 1].mean(0).ravel())[0, 1])
    assert res["corr_gfsinterp_wrf_T"] > 0.3
    # 2) sin NaN/Inf
    for k in ["Xtr", "Ytr", "Xte", "dem"]:
        assert np.isfinite(d[k]).all(), f"NaN/Inf en {k}"
    assert (d["Ytr"][..., 0] >= 0).all() and (d["Ytr"][..., 0] <= 100).all()
    # 3) sin fuga entre folds: train termina >= 24 h antes de val; es dentro de trn; val disjuntos
    ts = pd.to_datetime(d["ttr"], format="%Y%m%d%H")
    vistos = set()
    for f in folds():
        gap = (ts[f["val"]].min() - ts[f["trn"]].max()) / pd.Timedelta(hours=1)
        assert gap >= EMBARGO_H + 1, f"{f['nombre']}: embargo de solo {gap} h"
        assert set(f["es"]) <= set(f["trn"]) and not set(f["es"]) & set(f["trn_fit"])
        assert not vistos & set(f["val"]); vistos |= set(f["val"])
        res[f"embargo_{f['nombre']}_h"] = float(gap)
    # 4) el test no se solapa con el train
    assert min(d["tte"]) > max(d["ttr"])
    # 5) submission: misma cantidad y orden de ids que el sample
    sample = pd.read_csv(find("sample_submission.csv"))
    pos = {k: i for i, k in enumerate(d["tte"])}
    p = sample["id"].str.split("_", expand=True)
    clim = np.full((len(d["tte"]), 70, 35, 4), np.nan, np.float32)
    clim[p[0].map(pos).to_numpy(int), p[1].astype(int), p[2].astype(int)] = sample[VARS].to_numpy()
    sub = armar_submission(clim)                         # reconstruir el sample debe ser exacto
    assert np.allclose(sub[VARS].to_numpy(), sample[VARS].to_numpy(), atol=1e-3)
    res["submission_filas"] = len(sub)
    return res


def _verifica_d5():
    print("\n--- D5: filtros por consulta del catálogo")
    c = catalogo_horas()
    casos = [("val", "F3", "regimen_viento == 'fuerte'"),
             ("train", "F2", "sector_viento == 'E' and regimen_humedad == 'seco'"),
             ("test", None, "regimen_viento == 'fuerte'"),
             ("val", "F1", "`falta_t-1` == False and hora_utc in [9, 12]")]
    for conj, f, q in casos:
        X, Y, m = pedir(conj, fold=f, horas=q, features=("gfs",))
        base = "test" if conj == "test" else "train"
        ref = c[(c.conjunto == base)].query(q)
        ref = ref[ref["idx"].isin(_indices(conj, f)) & ref["evaluada"]]
        assert np.array_equal(np.sort(m["idx"].to_numpy()), np.sort(ref["idx"].to_numpy()))
        print(f"{conj:5s} {str(f):4s} {q:55s} -> {X.shape[0]} horas")
    print("D5 OK (filtro de píxeles por texto se verifica en D9, cuando exista catalogo_pixeles).")


def _verifica_d8_d9_d11():
    print("\n--- D8: descriptores del DEM")
    d = _datos()
    A, nm = descriptores_dem()
    assert A.shape == (70, 35, 8) and nm == DESC_DEM and np.isfinite(A).all()
    gx, gy = _gradiente(d["dem"])
    # orientación: en una ladera que baja hacia el este (gx<0) el azimut debe estar cerca de 90°
    az = np.degrees(np.arctan2(A[..., 2], A[..., 3])) % 360
    m = (gx < -0.05) & (np.abs(gy) < 0.01)
    assert m.any() and np.all(np.abs(az[m] - 90) < 15)
    c = catalogo_pixeles()
    assert np.corrcoef(c.curvatura, c.tpi_r3)[0, 1] > 0.5           # mismo signo: >0 cresta
    assert c.groupby("tipo_relieve").altura.mean()["valle"] < c.groupby("tipo_relieve").altura.mean()["cresta"]
    ws = np.hypot(d["Ytr"][..., 2], d["Ytr"][..., 3]).mean(0).ravel()
    r = {n: np.corrcoef(ws, A[..., k].ravel())[0, 1] for k, n in enumerate(nm)}
    print("corr(velocidad media del WRF, descriptor): " + ", ".join(f"{k} {v:+.2f}" for k, v in r.items()))
    rutas = figuras_dem()
    print(f"{len(rutas)} figuras en experiments/figs/dem/")
    print("D8 OK.")

    print("\n--- D9: catálogo por píxel")
    assert len(c) == 2450 and (c.pixel.to_numpy() == c.fila * 35 + c.col).all()
    print(c.groupby(["vertiente", "zona"]).size().to_string())
    X, _, m = pedir("val", fold="F3", pixeles="zona == 'costa' and tipo_relieve == 'valle'", formato="tabla",
                    features=("gfs",))
    n_px = len(c.query("zona == 'costa' and tipo_relieve == 'valle'"))
    assert X.shape[0] == 112 * n_px and m.attrs["mascara_pixeles"].sum() == n_px
    print(f"pedir(pixeles=\"zona == 'costa' and tipo_relieve == 'valle'\") -> {n_px} píxeles, X{X.shape}")
    print("D9 OK (y el filtro de píxeles por texto de D5).")

    print("\n--- D11: interacción viento–relieve")
    X, _, m = pedir("val", fold="F3", features=("viento_relieve",), normalizar=False)
    I = _feature("gfs", "train")[0][m["idx"].to_numpy()]
    assert np.allclose(X[..., 0], I[..., 2] * gx + I[..., 3] * gy, atol=1e-4)
    print(f"viento_relieve {X.shape}: flujo pendiente arriba en [{X[..., 0].min():.2f}, {X[..., 0].max():.2f}] m/s, "
          f"viento a lo largo del valle en [{X[..., 1].min():.2f}, {X[..., 1].max():.2f}] m/s")
    print("D11 OK.")


if __name__ == "__main__":
    _verifica_d1()
    _verifica_d2()
    _verifica_d3()
    _verifica_d4()
    _verifica_d5()
    print("\n--- D6: sanidad")
    for k, v in sanidad().items():
        print(f"{k:24s} {v}")
    print("D6 OK.")
    _verifica_d8_d9_d11()
