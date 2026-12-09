"""
Núcleo real de Nina Willay: dos miembros de las submissions finales de Kaggle (#44 y #45).

  rht   U-Net sobre GFS especializada en RH y T  (peso en el #45: RH 0.27, T 0.10)
  vesp  U-Net sobre GFS especializada en U y V   (peso en el #45: U 0.20, V 0.09)

Las dos tienen la misma arquitectura, la misma entrada y la misma receta que t3c; solo cambian las variables
que entran en la pérdida (--vars). Por eso la entrada se prepara una vez y se pasa por las 10 redes
(5 semillas de cada miembro). El producto toma RH y T de rht, y U y V de vesp.

Entrada:  GFS 17×13 en unidades físicas, fila 0 = NORTE (como lo entrega gfs_forecast.py),
          horas en formato 'YYYYMMDDHH' UTC, con al menos 2 horas antes de la primera a predecir.
Salida:   mapas 70×35 a 3 km de RH (%), T (K), U y V (m/s), fila 0 = SUR (como en Kaggle).

Un solo punto de inferencia, predecir(), con dos contextos (el seam):
  "congelado"  constantes de models/t3c_contexto.npz. Es el que usa el producto. No abre data/.
  "data"       constantes leídas de data/ (train.npz). Es la referencia de --verificar.
Los pesos son models/f_rht_s{0..4}.pt y models/f_vesp_s{0..4}.pt. El código de la red es experiments/m7_unet_residual.py.
models/f_t3c_s{0..4}.pt (t3c, peso 0 en el #44 y el #45) queda solo para la puerta de equivalencia histórica.

Uso:
    python app/nucleo.py --verificar              # referencia: contexto desde data/ (t3c)
    python app/nucleo.py --verificar-congelado    # producto: contexto congelado, con data/ bloqueado (t3c)
    python app/nucleo.py --verificar-final        # rht + vesp contra sus predicciones del test de Kaggle
"""
from __future__ import annotations

import argparse
import contextlib
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
EXPERIMENTOS = RAIZ / "experiments"
PESOS_T3C = [RAIZ / "models" / f"f_t3c_s{s}.pt" for s in range(5)]
PESOS_DEFECTO = PESOS_T3C  # compatibilidad: un solo miembro con las 4 variables (puertas de equivalencia)
# Miembros del producto: variables que aporta cada uno y sus 5 semillas.
MIEMBROS = {
    "rht": (("RH", "T"), [RAIZ / "models" / f"f_rht_s{s}.pt" for s in range(5)]),
    "vesp": (("U", "V"), [RAIZ / "models" / f"f_vesp_s{s}.pt" for s in range(5)]),
}
MODELO = "Miembros rht (RH, T) y vesp (U, V) de las submissions finales #44 y #45, 5 semillas cada uno"
CONTEXTO = RAIZ / "models" / "t3c_contexto.npz"  # mismo contexto para t3c, rht y vesp (misma receta y features)

# Receta común de t3c, rht y vesp (experiments/oof/f_t3c_s0_log.txt): features, coordenadas, GFS 17×13 y mapa estático.
FEATS = ("gfs_ventana", "dem", "hora", "dem_desc", "viento_relieve", "dem_abrigo")
N_STATIC, N_GFS17, C_GFS17, BASE, DROP = 8, 16, 20, 48, 0.3
CIN = 37  # 20 (GFS t-2..t+2) + 1 (DEM) + 2 (hora) + 8 (descriptores) + 2 (viento-relieve) + 2 (abrigo) + 2 (coords)
LAGS = (-2, -1, 0, 1, 2)
TOLERANCIA = 1e-3  # unidades físicas (%, K, m/s); float32 y el orden de sumas explican diferencias mínimas
CONTEXTOS = ("congelado", "data")

if str(EXPERIMENTOS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTOS))

import datos as D  # noqa: E402
import m7_unet_residual as M  # noqa: E402


def geometria() -> dict:
    """Malla WRF y DEM desde el contexto congelado (no abre data/)."""
    C = np.load(CONTEXTO)
    return {k: C[k] for k in ("wrf_lats", "wrf_lons", "dem")}


def _cargar_red(ruta_pesos: Path):
    import torch
    red = M.UNet(CIN, base=BASE, drop=DROP, n_glob=0, n_static=N_STATIC, n_gfs17=N_GFS17,
                 c_gfs17=C_GFS17).to(M.DEV)
    estado = torch.load(ruta_pesos, map_location=M.DEV, weights_only=True)
    red.load_state_dict(estado, strict=True)
    red.eval()
    return red


@contextlib.contextmanager
def _cache_datos(d: dict):
    """Pone d como caché de entrada de datos.py y restaura la anterior al salir (no deja estado global)."""
    anterior = D._CACHE.get("_ultimo")
    D._CACHE["_ultimo"] = d
    try:
        yield
    finally:
        D._CACHE["_ultimo"] = anterior


# ------------------------------------------------------------------ contexto 1: desde data/
def _entrada_desde_data(X_sur: np.ndarray, tiempos: np.ndarray, ruta_datos: str | None):
    """Contexto de referencia: train y static de data/ para normalizar y recortar, igual que en el entrenamiento."""
    base = D.cargar(ruta_datos)
    nuevo = {k: v for k, v in base.items() if not (k.startswith("_F") or k.startswith("_N"))}
    nuevo["Xte"] = X_sur
    nuevo["tte"] = tiempos
    D._CACHE["_ultimo"] = nuevo
    Dt = M.preparar("final", {}, list(FEATS), False, True, True, sobre="gfs", todas=True,
                    lags17=None, pseudo="", pseudo_peso=1.0, dann_obj="")
    return (np.asarray(Dt["mv"]["time"].to_numpy(), dtype=str), Dt["Xv"], Dt["rv"], Dt["Gv"], Dt["sdr"])


# ------------------------------------------------------------------ contexto 2: congelado (sin data/)
def _cache_congelado(X_sur: np.ndarray, tiempos: np.ndarray, contexto_path=None) -> dict:
    """Caché de datos.py construida solo con models/t3c_contexto.npz (sin filas de train)."""
    C = np.load(contexto_path or CONTEXTO)
    n_tr = int(C["n_train"])
    d = {
        "dem": C["dem"], "wrf_lats": C["wrf_lats"], "wrf_lons": C["wrf_lons"],
        "gfs_lats": C["gfs_lats"], "gfs_lons": C["gfs_lons"],
        "Xte": X_sur, "tte": tiempos,
        # Solo la longitud del train (lo usa datos._indices); ningún valor de entrenamiento.
        "ttr": np.zeros(n_tr, dtype="U1"),
        # recorte_fisico toma min/max de Ytr: se guardan los límites ya calculados en su forma (2, 1, 1, 4).
        "Ytr": np.stack([C["lo"], C["hi"]]).reshape(2, 1, 1, 4),
    }
    for nm in FEATS:
        if nm != "hora":
            d[("_N", nm, None, LAGS)] = (C[f"mu_{nm}"], C[f"sd_{nm}"])
    d["_C"] = C  # estadísticos del GFS y sdr para _entrada_congelada
    return d


def _entrada_congelada(X_sur: np.ndarray, tiempos: np.ndarray):
    """Mismas entradas que el adaptador de data/. Debe llamarse con _cache_congelado() activa."""
    import torch
    C = D._CACHE["_ultimo"]["_C"]
    Xv, _, _ = D.pedir("test", fold=None, features=list(FEATS), solo_eval=False, lags=LAGS)
    rv = D._feature("gfs", "test")[0]
    Gv = M.gfs_crudo("test", np.arange(len(tiempos)), LAGS)
    g = np.stack(np.meshgrid(np.linspace(-1, 1, 70), np.linspace(-1, 1, 35), indexing="ij"), -1)
    Xv = np.concatenate([Xv, np.broadcast_to(g, (len(Xv), 70, 35, 2)).astype(np.float32)], -1)
    Gv = ((Gv - C["mu_gfs17"][None, :, None, None]) / C["sd_gfs17"][None, :, None, None]).astype(np.float32)
    sdr = torch.from_numpy(C["sdr"].astype(np.float32)).view(1, 4, 1, 1)
    Xv_t = torch.from_numpy(np.ascontiguousarray(Xv.transpose(0, 3, 1, 2)))  # (n, c, 70, 35)
    return tiempos, Xv_t, rv, torch.from_numpy(Gv), sdr


# ------------------------------------------------------------------ inferencia común
def _inferir(entrada, pesos, por_semilla: bool = False):
    """Promedio de las semillas sobre la entrada ya preparada (cualquiera de los dos contextos).
    pesos=None: miembros del producto (MIEMBROS); cada uno aporta solo sus variables y la semilla s de la salida
    junta la semilla s de rht (RH, T) con la semilla s de vesp (U, V).
    Con por_semilla=True devuelve (promedio, Ps) con Ps (S, n, 70, 35, 4): la base de la confianza (app/confianza.py)."""
    if pesos is None:
        Ps = None
        for variables, rutas in MIEMBROS.values():
            _, Pm = _inferir(entrada, rutas, por_semilla=True)
            Ps = np.zeros_like(Pm) if Ps is None else Ps
            for v in variables:
                k = D.VARS.index(v)
                Ps[..., k] = Pm[..., k]
        P = Ps.mean(0).astype(np.float32)
        return (P, Ps) if por_semilla else P
    import torch
    # Precisión completa también en GPU: con TF32 la salida cambia hasta ~1e-2 entre corridas y no cumple la
    # tolerancia de 1e-3 (experiments/logs/nucleo_a7_local.txt). Así la GPU da lo mismo que la CPU.
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    _, Xv, rv, Gv, sdr = entrada
    Xv = torch.as_tensor(Xv).to(M.DEV)
    Gv = None if Gv is None else torch.as_tensor(Gv).to(M.DEV)
    sdr = torch.as_tensor(sdr, dtype=torch.float32)
    Ps = []
    for ruta in pesos:
        red = _cargar_red(Path(ruta))
        Ps.append(M.predecir(red, Xv, rv, Gv, sdr))
        del red
    P = np.mean(Ps, 0).astype(np.float32)
    return (P, np.stack(Ps).astype(np.float32)) if por_semilla else P


def _salida(tiempos, r, por_semilla: bool):
    return (tiempos, *r) if por_semilla else (tiempos, r)


def predecir(X_norte: np.ndarray, tiempos, contexto: str = "congelado", pesos=None,
             ruta_datos: str | None = None, contexto_path=None, por_semilla: bool = False):
    """Predice el WRF para todas las horas, con 2 horas de contexto antes de la primera.

    X_norte  (n, 17, 13, 4): RH %, T K, U m/s, V m/s; fila 0 = norte.
    tiempos  (n,) 'YYYYMMDDHH' UTC.
    contexto "congelado" (producto, sin data/) o "data" (referencia).
    pesos    None = miembros del producto (rht para RH y T, vesp para U y V); una lista = un solo miembro, 4 variables.
    Devuelve (tiempos, P) con P (n', 70, 35, 4), fila 0 = sur, promedio de las semillas.
    Con por_semilla=True devuelve (tiempos, P, Ps), con Ps (S, n', 70, 35, 4) la predicción de cada semilla.
    """
    if contexto not in CONTEXTOS:
        raise ValueError(f"contexto debe ser uno de {CONTEXTOS}")
    # La entrada siempre trae fila 0 = norte; datos.py y el modelo trabajan con fila 0 = sur: se voltea siempre.
    X_sur = np.ascontiguousarray(np.asarray(X_norte, dtype=np.float32)[:, ::-1])
    tiempos = np.asarray(tiempos, dtype=str)
    if contexto == "data":
        entrada = _entrada_desde_data(X_sur, tiempos, ruta_datos)
        return _salida(entrada[0], _inferir(entrada, pesos, por_semilla), por_semilla)
    # El contexto congelado debe estar activo durante toda la inferencia: la red lee sus estadísticos al construirse.
    with _cache_datos(_cache_congelado(X_sur, tiempos, contexto_path)):
        entrada = _entrada_congelada(X_sur, tiempos)
        return _salida(entrada[0], _inferir(entrada, pesos, por_semilla), por_semilla)


def predecir_t3c(X_norte, tiempos, pesos=None, ruta_datos: str | None = None, por_semilla: bool = False):
    """Compatibilidad: contexto desde data/."""
    return predecir(X_norte, tiempos, contexto="data", pesos=pesos, ruta_datos=ruta_datos, por_semilla=por_semilla)


def predecir_t3c_congelado(X_norte, tiempos, pesos=None, contexto_path=None, por_semilla: bool = False):
    """Compatibilidad: contexto congelado, sin data/."""
    return predecir(X_norte, tiempos, contexto="congelado", pesos=pesos, contexto_path=contexto_path,
                    por_semilla=por_semilla)


# ------------------------------------------------------------------ puertas de equivalencia
def _verificar_con(contexto: str, ruta_datos: str | None = None, prefijo: str = "") -> int:
    """Con test.npz (fila 0 = norte, como el producto), el núcleo debe reproducir test_P de
    experiments/oof/f_t3c_s{s}.npz, hora a hora. Devuelve 0 si pasa."""
    refs = [EXPERIMENTOS / "oof" / f"f_t3c_s{s}.npz" for s in range(5)]
    faltan = [str(r.relative_to(RAIZ)) for r in refs if not r.exists()]
    if faltan:
        # Las referencias salen del entrenamiento final de t3c (no están en el repo: experiments/oof/ se ignora).
        print("No se puede verificar: faltan las predicciones de referencia " + ", ".join(faltan)
              + ". Salen del entrenamiento final de t3c (Kaggle, train/kaggle_cola.ipynb) junto con"
              " models/f_t3c_s*.pt: copiarlas de quien lo entrenó. Además se necesita data/test.npz.")
        return 2
    te = np.load(D.find("test.npz", ruta_datos))
    X_raw, t_raw = te["X"].astype(np.float32), te["times"].astype(str)
    mapa = {t: i for i, t in enumerate(t_raw)}
    codigo = 0
    for s in range(5):
        ref = np.load(EXPERIMENTOS / "oof" / f"f_t3c_s{s}.npz")
        t_out, P_s = predecir(X_raw, t_raw, contexto=contexto, pesos=[PESOS_DEFECTO[s]], ruta_datos=ruta_datos)
        filas = [mapa[t_raw[k]] for k in ref["test_idx"]]
        dif = np.abs(P_s[filas] - ref["test_P"])
        ok = dif.max() <= TOLERANCIA
        codigo |= 0 if ok else 1
        print(f"{prefijo}semilla {s}: horas={len(filas)} · máx |Δ| = {dif.max():.6g} · "
              f"media |Δ| = {dif.mean():.6g} · {'OK' if ok else 'FALLA'}")
    return codigo


def _verificar_final(ruta_datos: str | None = None) -> int:
    """rht + vesp con el contexto congelado contra sus predicciones del test de Kaggle (5 semillas, las mismas
    que entraron en la mezcla): experiments/oof/k_esp_rht_final_test.npz (RH, T) y f_vesp_final_test.npz (U, V)."""
    refs = {"rht": EXPERIMENTOS / "oof" / "k_esp_rht_final_test.npz", "vesp": EXPERIMENTOS / "oof" / "f_vesp_final_test.npz"}
    if not all(r.exists() for r in refs.values()):
        print("No se puede verificar: faltan " + ", ".join(str(r.relative_to(RAIZ)) for r in refs.values() if not r.exists()))
        return 2
    te = np.load(D.find("test.npz", ruta_datos))
    X_raw, t_raw = te["X"].astype(np.float32), te["times"].astype(str)
    t_out, P = predecir(X_raw, t_raw)
    mapa = {t: i for i, t in enumerate(t_out)}
    codigo = 0
    for nombre, (variables, _) in MIEMBROS.items():
        ref = np.load(refs[nombre])
        filas = [mapa[t_raw[k]] for k in ref["test_idx"]]
        for v in variables:
            k = D.VARS.index(v)
            dif = np.abs(P[filas][..., k] - ref["test_P"][..., k])
            ok = dif.max() <= TOLERANCIA
            codigo |= 0 if ok else 1
            print(f"{nombre} {v}: horas={len(filas)} · máx |Δ| = {dif.max():.6g} · media |Δ| = {dif.mean():.6g} · "
                  f"{'OK' if ok else 'FALLA'}")
    return codigo


def _verificar(ruta_datos: str | None = None) -> int:
    return _verificar_con("data", ruta_datos)


def _verificar_congelado() -> int:
    """El mismo chequeo con el contexto congelado y data/ bloqueado: si el núcleo toca data/, falla."""
    original = D.cargar

    def bloqueado(*_a, **_k):
        raise RuntimeError("El modo congelado intentó leer data/ (D.cargar)")

    D.cargar = bloqueado
    try:
        return _verificar_con("congelado", None, prefijo="[congelado] ")
    finally:
        D.cargar = original


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verificar", action="store_true", help="contexto desde data/: referencia")
    ap.add_argument("--verificar-congelado", action="store_true", help="contexto congelado, sin data/")
    ap.add_argument("--verificar-final", action="store_true", help="rht + vesp contra el test de Kaggle")
    a = ap.parse_args()
    if a.verificar_final:
        raise SystemExit(_verificar_final())
    if a.verificar:
        raise SystemExit(_verificar())
    if a.verificar_congelado:
        raise SystemExit(_verificar_congelado())
    ap.print_help()
