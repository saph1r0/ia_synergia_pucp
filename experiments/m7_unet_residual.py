"""
M7/M8/M9 (Angelo) · U-Net residual sobre el ridge M1.
====================================================
Entrada (por hora, mapa 70×35): features de datos.pedir() normalizadas con el train del fold
(v0 del plan: GFS t−2..t+2 + altura + sen/cos de la hora). Opcional: predicción del ridge, coordenadas
y features de M8 (dem_desc, secuencia_dia, viento_relieve, dem_abrigo).
Salida: residuo sobre el ridge (4 canales, unidades físicas). Predicción = ridge + U-Net.
Arquitectura: U-Net chica con bloques residuales (Höhlein DeepRU + VDSR/EDSR); última capa en cero,
así que al empezar la red reproduce exactamente al ridge.
Pérdida alineada con la métrica: Σ_v RMSE_v(batch)/c_v.
Entrena con las 24 horas del train (ridge de 24 h, oof/ridge_M1_24h.npz) y se evalúa SOLO en las
horas oficiales del val. Épocas fijas, elegidas por la CV (igual que las iteraciones del LightGBM).

Uso:
    python experiments/m7_unet_residual.py                       # CV F1–F3 (v0)
    python experiments/m7_unet_residual.py --feats gfs_ventana,dem,hora,dem_desc --ridge-in --coords
    python experiments/m7_unet_residual.py --final --semillas 0,1,2   # + test y pesos en models/
"""
import argparse
import os
import sys
import time

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import datos as D  # noqa: E402

RIDGE24 = os.path.join(AQUI, "oof", "ridge_M1_24h.npz")
DEV = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
CONST = torch.tensor(D.CONST, dtype=torch.float32)
MASCARA_VARS = torch.ones(4)          # --vars U,V entrena un especialista (las demás variables no cuentan)


# ----------------------------------------------------------------------------- red
class Bloque(nn.Module):
    def __init__(self, c, drop=0.0):
        super().__init__()
        self.f = nn.Sequential(nn.Conv2d(c, c, 3, padding=1), nn.GroupNorm(8, c), nn.GELU(),
                               nn.Dropout2d(drop), nn.Conv2d(c, c, 3, padding=1), nn.GroupNorm(8, c))

    def forward(self, x):
        return F.gelu(x + self.f(x))


class UNet(nn.Module):
    def __init__(self, cin, base=48, drop=0.1, n_glob=0, n_static=0, n_gfs17=0, c_gfs17=20):
        super().__init__()
        c1, c2, c3 = base, 2 * base, 4 * base
        # mapa estático aprendido (C4): n_static canales propios de cada píxel, empiezan en cero
        self.static = nn.Parameter(torch.zeros(1, n_static, 70, 35)) if n_static else None
        cin = cin + n_static
        # B3: codificador convolucional sobre el GFS completo 17×13 (incluye el margen fuera del dominio WRF);
        # sus mapas se llevan a 70×35 con la misma interpolación bilineal de datos.gfs_interp (matriz fija)
        self.enc17 = None
        if n_gfs17:
            self.enc17 = nn.Sequential(nn.Conv2d(c_gfs17, 32, 3, padding=1), nn.GELU(),
                                       nn.Conv2d(32, 32, 3, padding=1), nn.GELU(), nn.Conv2d(32, n_gfs17, 1))
            self.register_buffer("M17", torch.from_numpy(matriz_interp()))      # (221, 2450)
            cin = cin + n_gfs17
        # rama global (opcional): GFS completo 17×13 (con el margen alrededor del dominio) -> FiLM
        self.glob = None
        if n_glob:
            self.glob = nn.Sequential(nn.Flatten(), nn.Dropout(0.2), nn.Linear(n_glob, 256), nn.GELU(),
                                      nn.Linear(256, 2 * c3))
            nn.init.zeros_(self.glob[-1].weight); nn.init.zeros_(self.glob[-1].bias)
        self.ent = nn.Conv2d(cin, c1, 3, padding=1)
        self.e1 = nn.Sequential(Bloque(c1), Bloque(c1))
        self.b1 = nn.Conv2d(c1, c2, 3, stride=2, padding=1)
        self.e2 = nn.Sequential(Bloque(c2), Bloque(c2))
        self.b2 = nn.Conv2d(c2, c3, 3, stride=2, padding=1)
        self.e3 = nn.Sequential(Bloque(c3, drop), Bloque(c3, drop), Bloque(c3, drop))
        self.s2 = nn.ConvTranspose2d(c3, c2, 2, stride=2)
        self.d2 = nn.Sequential(nn.Conv2d(2 * c2, c2, 1), Bloque(c2), Bloque(c2))
        self.s1 = nn.ConvTranspose2d(c2, c1, 2, stride=2)
        self.d1 = nn.Sequential(nn.Conv2d(2 * c1, c1, 1), Bloque(c1), Bloque(c1))
        self.sal = nn.Conv2d(c1, 4, 1)
        nn.init.zeros_(self.sal.weight); nn.init.zeros_(self.sal.bias)

    def forward(self, x, g=None):                           # x: (b, c, 70, 35); g: (b, 20, 17, 13)
        if self.enc17 is not None:
            z = self.enc17(g)                                   # (b, n, 17, 13)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x = F.pad(x, (0, 5, 0, 2), mode="replicate")        # -> 72 × 40 (divisible por 4)
        a = self.e1(self.ent(x))
        b = self.e2(self.b1(a))
        c = self.b2(b)
        if self.glob is not None:
            gam, bet = self.glob(g).chunk(2, 1)
            c = c * (1 + gam[..., None, None]) + bet[..., None, None]
        c = self.e3(c)
        b = self.d2(torch.cat([self.s2(c), b], 1))
        a = self.d1(torch.cat([self.s1(b), a], 1))
        return self.sal(a)[..., :70, :35]


class Par(nn.Module):
    """I5 (propuestas_sub10.md): dos U-Nets que se entrenan juntas con aprendizaje de correlación negativa.
    forward() = promedio del par (lo que se predice y se guarda); ambos() = las dos salidas apiladas (2, b, 4, H, W)."""

    def __init__(self, *args, **kw):
        super().__init__()
        self.redes = nn.ModuleList([UNet(*args, **kw), UNet(*args, **kw)])

    def ambos(self, x, g=None):
        return torch.stack([r(x, g) for r in self.redes])

    def forward(self, x, g=None):
        return self.ambos(x, g).mean(0)


def perdida_ncl(outs, obj, lam, w=None, wv=None):
    """I5 · NCL en su forma equivalente (Brown, Wyatt y Tiňo 2005): (1 − λ)·media_i L(p_i) + λ·L(p̄), con L = perdida.
    λ = 0: dos redes independientes; λ = 1: solo importa el promedio (cada red se especializa en lo que la otra
    erra). Con λ intermedio cada red es buena sola pero se equivoca distinto de la otra."""
    ind = sum(perdida(o, obj, w, wv) for o in outs) / len(outs)
    return (1 - lam) * ind + lam * perdida(outs.mean(0), obj, w, wv)


def bolsa_semanas(ma, n_bolsas, semilla):
    """I6: máscara de las horas de train que entran en la bolsa de esta semilla. Las semanas (bloques de 7 días
    desde el primer día del train) se reparten en n_bolsas grupos intercalados; la semilla s deja afuera el grupo
    s mod n_bolsas (~1/n del train, repartido en todo el período para no perder ninguna época del año)."""
    dias = pd.to_datetime(ma["time"].astype(str).str[:8], format="%Y%m%d")
    semana = ((dias - dias.min()).dt.days // 7).to_numpy()
    return (semana % n_bolsas) != (semilla % n_bolsas)


def agregar_pseudo(Dt, ruta, peso, contexto):
    """I7: agrega al train las horas del val (CV) o del test (final) con la predicción de un "profesor" como objetivo.
    El profesor (`ruta`, un .npz con oof_idx/oof_P y test_idx/test_P, p. ej. la mezcla guardada por
    m10 --guardar-npz) nunca vio la respuesta de esas horas: en CV, su OOF del fold salió de modelos entrenados antes
    del fold. Se usan solo las horas que el profesor predijo (las evaluadas). Peso de cada hora pseudo = `peso`
    (las reales pesan 1). La evaluación del val sigue siendo contra el WRF real."""
    R = np.load(ruta if os.path.isabs(ruta) else os.path.join(AQUI, ruta))
    clave = "test" if contexto == "final" else "oof"
    pos = {int(k): i for i, k in enumerate(R[f"{clave}_idx"])}
    filas = [i for i, k in enumerate(Dt["mv"]["idx"].to_numpy()) if int(k) in pos]
    if not filas:
        sys.exit(f"--pseudo: el profesor {ruta} no tiene predicciones para las horas de {contexto}")
    P = R[f"{clave}_P"][[pos[int(k)] for k in Dt["mv"]["idx"].to_numpy()[filas]]].astype(np.float32)
    t = lambda a: torch.from_numpy(np.ascontiguousarray(np.moveaxis(a, -1, 1))).float()
    base = Dt["rv"][filas]
    n0 = len(Dt["Xa"])
    Dt["Xa"] = torch.cat([Dt["Xa"], Dt["Xv"][filas]])
    Dt["Ra"] = torch.cat([Dt["Ra"], t(P - base)])
    Dt["Ba"] = torch.cat([Dt["Ba"], t(base[..., 2:4])])
    Dt["w_rec"] = torch.cat([Dt["w_rec"], torch.full((len(filas),), float(peso))])
    Dt["eval_a"] = torch.cat([Dt["eval_a"], torch.from_numpy(Dt["ev"][filas])])
    if Dt["Ga"] is not None:
        Dt["Ga"] = torch.cat([Dt["Ga"], Dt["Gv"][filas]])
    sin_attrs = lambda df: df.copy().pipe(lambda c: setattr(c, "attrs", {}) or c)   # attrs con arrays rompen concat
    Dt["ma"] = pd.concat([sin_attrs(Dt["ma"]), sin_attrs(Dt["mv"].iloc[filas])], ignore_index=True)
    Dt["n_pseudo"] = len(filas)
    print(f"I7: {len(filas)} horas pseudo-etiquetadas ({contexto}, peso {peso}) + {n0} reales", flush=True)
    return Dt


def perdida(pred, obj, w=None, wv=None):
    """Σ_v RMSE_v(batch) / c_v (alineada con el score oficial). w: peso por muestra (b,) opcional.
    wv: peso por píxel (b, 1, 70, 35) para los canales U y V (E2, rareza del viento), media ≈ 1."""
    d2 = (pred - obj) ** 2
    if wv is not None:
        d2 = torch.cat([d2[:, :2], d2[:, 2:] * wv], 1)
    e2 = d2.mean((2, 3))                                    # (b, 4)
    if w is not None:
        e2 = e2 * (w / w.mean())[:, None]
    rmse = torch.sqrt(e2.mean(0) + 1e-8)
    return (rmse / CONST.to(pred.device) * MASCARA_VARS.to(pred.device)).sum()


C_VEL = float(np.sqrt((D.CONST[2] ** 2 + D.CONST[3] ** 2) / 2))   # escala del viento (≈ c de U y V)


def perdida_vel_dir(pred_uv, obj_uv, base_uv, lam_vel, lam_dir):
    """S3 · términos auxiliares de viento (Dupuy et al. 2023, NPG): además del RMSE de U y V,
    (a) RMSE de la VELOCIDAD absoluta |base + pred| vs |Y|, que castiga la contracción de la amplitud, y
    (b) error de DIRECCIÓN: ‖û_pred − û_obs‖² ponderado por la velocidad observada (las calmas no cuentan).
    pred_uv, obj_uv: residuos (b,2,H,W); base_uv: predicción base (ridge) de U, V."""
    P = base_uv + pred_uv; Y = base_uv + obj_uv
    sp = torch.sqrt((P ** 2).sum(1) + 1e-6); so = torch.sqrt((Y ** 2).sum(1) + 1e-6)
    l_vel = torch.sqrt(((sp - so) ** 2).mean() + 1e-8) / C_VEL
    du = P / sp[:, None] - Y / so[:, None]
    l_dir = (so * (du ** 2).sum(1)).mean() / so.mean()
    return lam_vel * l_vel + lam_dir * l_dir


# ----------------------------------------------------------------------------- datos
def matriz_interp() -> np.ndarray:
    """Matriz (221, 2450) de la interpolación bilineal GFS 17×13 → WRF 70×35 de datos.gfs_interp
    (se obtiene pasando cada celda del GFS como imagen unitaria)."""
    base = np.eye(17 * 13, dtype=np.float32).reshape(17 * 13, 17, 13, 1)
    return D.gfs_interp(base).reshape(17 * 13, 70 * 35).astype(np.float32)


def gfs_crudo(base, idx, lags=D.LAGS):
    """GFS original 17×13 (fila 0 = sur) en t+lag -> (n, 4·len(lags), 17, 13)."""
    d = D._datos()
    X, t = D.gfs_bruto(base), (d["ttr"] if base == "train" else d["tte"])    # I3: con el desplazamiento activo
    W = np.concatenate([X[D.indice_lag(t, L)[0]] for L in lags], -1)[idx]
    return np.moveaxis(W, -1, 1).astype(np.float32)


def pesos_viento(Y, alfa, ref=None):
    """E2 · peso por rareza de la velocidad del viento real (DenseLoss, Steininger et al. 2021):
    w(s) = (densidad(s) / densidad media)^(−α), histograma con bins de 0.5 m/s, recorte [0.2, 10] y media 1.
    Se aplica por píxel a la pérdida de U y V. Usa Y del train (el objetivo), nunca del val."""
    s = np.hypot(Y[..., 2], Y[..., 3]).astype(np.float64)
    ref = s if ref is None else ref
    bins = np.arange(0, ref.max() + 1.0, 0.5)
    dens, _ = np.histogram(ref, bins=bins, density=True)
    dens = np.maximum(dens, 1e-4)
    k = np.clip(np.digitize(s, bins) - 1, 0, len(dens) - 1)
    w = np.clip((dens[k] / dens.mean()) ** (-alfa), 0.2, 10.0)
    return (w / w.mean()).astype(np.float32)


def preparar(contexto, R, feats, ridge_in, coords, glob=False, sobre="ridge", lead=False, vida_media=None,
             lags=D.LAGS, ctx=False, peso_regimen=None, todas=False, peso_viento=0.0, gnorm=None):
    # gnorm: (media, desv) del GFS 17×13 a usar en vez de calcularlas (I3: entradas con el GFS desplazado,
    # normalizadas como las originales).
    """Tensores de entrada/objetivo para un contexto (F1/F2/F3 o 'final').
    sobre='ridge': la red corrige la predicción del ridge (como en la sub #2).
    sobre='gfs'  : la red corrige el GFS(t) interpolado (C1); su salida se escala por la desviación del
                   residuo Y − GFS en el train (calculada en float64)."""
    fold = None if contexto == "final" else contexto
    val_conj = "test" if contexto == "final" else "val"
    Xa, Ya, ma = D.pedir("train", fold=fold, features=feats, solo_eval=False, lags=lags)
    Xv, Yv, mv = D.pedir(val_conj, fold=fold, features=feats, solo_eval=not todas, lags=lags)

    def ridge(clave, m):
        pos = {k: i for i, k in enumerate(R[f"{clave}_idx"])}
        return R[f"{clave}_P"][[pos[k] for k in m["idx"].to_numpy()]]

    extra_a, extra_v = [], []
    if sobre == "ridge" or ridge_in:
        ra, rv = ridge(f"{contexto}_trn", ma), ridge(f"{contexto}_val", mv)
    if ridge_in:                                            # ridge normalizado con el train
        mu, sd = ra.reshape(-1, 4).astype(np.float64).mean(0), ra.reshape(-1, 4).astype(np.float64).std(0)
        extra_a.append((ra - mu) / sd); extra_v.append((rv - mu) / sd)
    if sobre == "gfs":                                      # base = GFS(t) interpolado
        G = D._feature("gfs", "train")[0]
        ba = G[ma["idx"].to_numpy()]
        bv = (D._feature("gfs", "test")[0] if contexto == "final" else G)[mv["idx"].to_numpy()]
        sdr = (Ya - ba).reshape(-1, 4).astype(np.float64).std(0)
    else:
        ba, bv, sdr = ra, rv, np.ones(4)
    if coords:
        g = np.stack(np.meshgrid(np.linspace(-1, 1, 70), np.linspace(-1, 1, 35), indexing="ij"), -1)
        extra_a.append(np.broadcast_to(g, (len(Xa), 70, 35, 2))); extra_v.append(np.broadcast_to(g, (len(Xv), 70, 35, 2)))
    if lead:                                                # C2: horas desde el reinicio del WRF, en [-1, 1]
        for m, ex in ((ma, extra_a), (mv, extra_v)):
            hl = (m["hora_utc"].to_numpy(np.float32) / 23 * 2 - 1)[:, None, None, None]
            ex.append(np.broadcast_to(hl, (len(m), 70, 35, 1)))
    if ctx:                                                 # B2: medias del GFS de la hora en el dominio
        cat = D.catalogo_horas()
        cols = ["u_gfs", "v_gfs", "vel_gfs", "rh_gfs", "t_gfs"]
        ca = cat[cat.conjunto == "train"].set_index("idx").loc[ma["idx"].to_numpy(), cols].to_numpy(np.float64)
        cv = cat[cat.conjunto == ("test" if contexto == "final" else "train")].set_index("idx") \
            .loc[mv["idx"].to_numpy(), cols].to_numpy(np.float64)
        mu, sd = ca.mean(0), ca.std(0) + 1e-6
        extra_a.append(np.broadcast_to(((ca - mu) / sd)[:, None, None, :].astype(np.float32), (len(ma), 70, 35, 5)))
        extra_v.append(np.broadcast_to(((cv - mu) / sd)[:, None, None, :].astype(np.float32), (len(mv), 70, 35, 5)))
    Xa = np.concatenate([Xa] + extra_a, -1).astype(np.float32)
    Xv = np.concatenate([Xv] + extra_v, -1).astype(np.float32)
    # C3: peso por recencia = 0.5 ** (días antes del final del train / vida media), media 1
    w = np.ones(len(ma))
    if vida_media:
        ts = pd.to_datetime(ma["time"], format="%Y%m%d%H")
        w = 0.5 ** (np.asarray((ts.max() - ts) / pd.Timedelta(days=1), dtype=np.float64) / vida_media)
        w = w / w.mean()
    if peso_regimen:                                        # B1: reponderar hacia la mezcla de regímenes del test
        w = w * D.pesos_iw(ma["idx"].to_numpy(), lam=peso_regimen)   # (E1 de Sophia es la misma idea)
        w = w / w.mean()
    t = lambda a: torch.from_numpy(np.ascontiguousarray(np.moveaxis(a, -1, 1))).float()
    out = {"Xa": t(Xa), "Ra": t(Ya - ba), "Xv": t(Xv), "rv": bv, "Yv": Yv, "mv": mv, "ma": ma, "Ga": None, "Gv": None,
           "sdr": torch.tensor(sdr, dtype=torch.float32).view(1, 4, 1, 1),
           "w_rec": torch.from_numpy(w.astype(np.float32)),
           "wv": torch.from_numpy(pesos_viento(Ya, peso_viento)[:, None]) if peso_viento else None,
           "Ba": t(ba[..., 2:4]),                                  # base (ridge/GFS) de U, V en train (S3)
           "eval_a": torch.from_numpy(np.isin(ma["hora_utc"].to_numpy(), D.EVAL_H)),
           "ev": np.isin(mv["hora_utc"].to_numpy(), D.EVAL_H)}
    if glob:
        Ga = gfs_crudo("train", ma["idx"].to_numpy(), lags)
        Gv = gfs_crudo("test" if contexto == "final" else "train", mv["idx"].to_numpy(), lags)
        if gnorm is None:
            mu = Ga.astype(np.float64).mean((0, 2, 3), keepdims=True); sd = Ga.astype(np.float64).std((0, 2, 3), keepdims=True) + 1e-6
        else:
            mu, sd = gnorm
        out["gnorm"] = (mu, sd)
        out["Ga"] = torch.from_numpy(((Ga - mu) / sd).astype(np.float32))
        out["Gv"] = torch.from_numpy(((Gv - mu) / sd).astype(np.float32))
    return out


# ----------------------------------------------------------------------------- entrenamiento
def entrenar(Dt, args, semilla, evaluar=True):
    torch.manual_seed(semilla); np.random.seed(semilla)
    torch.backends.cudnn.benchmark = False; torch.backends.cudnn.deterministic = True
    Xa, Ra = Dt["Xa"].to(DEV), Dt["Ra"].to(DEV)
    Xv = Dt["Xv"].to(DEV)
    sdr = Dt["sdr"].to(DEV)
    Wa = ((1.0 + (args.peso_eval - 1.0) * Dt["eval_a"].float()) * Dt["w_rec"]).to(DEV)
    usar_w = (args.peso_eval != 1 or bool(args.vida_media) or bool(args.peso_regimen)
              or bool(Dt.get("n_pseudo")))                  # I7: las horas pseudo pesan distinto
    Wv = Dt["wv"].to(DEV) if Dt.get("wv") is not None else None
    Ga = Dt["Ga"].to(DEV) if Dt["Ga"] is not None else None
    Gv = Dt["Gv"].to(DEV) if Dt["Gv"] is not None else None
    n_glob = int(np.prod(Ga.shape[1:])) if (Ga is not None and args.glob) else 0
    ncl = getattr(args, "ncl", 0.0)                         # I5
    kw_red = dict(base=args.base, drop=args.drop, n_glob=n_glob, n_static=args.static,
                  n_gfs17=args.gfs17, c_gfs17=0 if Ga is None else Ga.shape[1])
    net = (Par(Xa.shape[1], **kw_red) if ncl > 0 else UNet(Xa.shape[1], **kw_red)).to(DEV)
    # I6: bolsa por semanas (cada semilla deja afuera un grupo de semanas distinto); sin la flag, todo el train
    nb = getattr(args, "bolsas_semanas", 0)
    sel = (torch.from_numpy(np.where(bolsa_semanas(Dt["ma"], nb, semilla))[0]) if nb > 1
           else torch.arange(len(Xa))).to(DEV)
    opt = torch.optim.AdamW(net.parameters(), lr=args.lr, weight_decay=args.wd)
    pasos = args.epocas * int(np.ceil(len(sel) / args.lote))
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=args.lr, total_steps=pasos, pct_start=0.1)
    g = torch.Generator(device="cpu").manual_seed(semilla)
    ema = None
    if args.ema > 0:                                  # promedio exponencial de los pesos (M9)
        ema = torch.optim.swa_utils.AveragedModel(
            net, multi_avg_fn=torch.optim.swa_utils.get_ema_multi_avg_fn(args.ema))
    curva = []
    usar_vd = getattr(args, "perdida_viento", "") == "vel_dir"
    Ba = Dt["Ba"].to(DEV) if usar_vd else None
    amp = getattr(args, "amp", False) and DEV != "cpu"
    trial = getattr(args, "trial", None)                     # Optuna (m5): reporte y poda por época
    for ep in range(args.epocas):
        net.train()
        perm = sel[torch.randperm(len(sel), generator=g).to(DEV)]
        for i in range(0, len(sel), args.lote):
            b = perm[i:i + args.lote]
            xb = Xa[b]
            if args.ruido > 0:                        # aumentación: ruido gaussiano en las entradas
                xb = xb + args.ruido * torch.randn_like(xb)
            with torch.autocast(DEV, dtype=torch.float16, enabled=amp):
                out = (net.ambos if ncl > 0 else net)(xb, None if Ga is None else Ga[b])
            out = out.float() * sdr
            if ncl > 0:                               # I5: out = (2, b, 4, H, W)
                loss = perdida_ncl(out, Ra[b], ncl, Wa[b] if usar_w else None, None if Wv is None else Wv[b])
                out = out.mean(0)
            else:
                loss = perdida(out, Ra[b], Wa[b] if usar_w else None, None if Wv is None else Wv[b])
            if usar_vd:
                loss = loss + perdida_vel_dir(out[:, 2:4], Ra[b][:, 2:4], Ba[b], args.lam_vel, args.lam_dir)
            opt.zero_grad(set_to_none=True); loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step(); sch.step()
            if ema is not None:
                ema.update_parameters(net)
        if evaluar and (ep + 1) % args.cada == 0 or ep + 1 == args.epocas:
            if Dt["Yv"] is not None:
                P = predecir(net if ema is None else ema.module, Xv, Dt["rv"], Gv, sdr)
                curva.append((ep + 1, D.score(P[Dt["ev"]], Dt["Yv"][Dt["ev"]])["score_oficial"]))
                if trial is not None:
                    import optuna
                    trial.report(curva[-1][1], ep + 1)
                    if trial.should_prune():
                        raise optuna.TrialPruned()
    return (net if ema is None else ema.module), curva


@torch.no_grad()
def predecir(net, Xv, rv, Gv=None, sdr=None):
    """Predicción = base (ridge o GFS) + corrección de la red × sdr, con recorte físico."""
    net.eval()
    sdr = torch.ones(1, 4, 1, 1, device=Xv.device) if sdr is None else sdr.to(Xv.device)
    res = torch.cat([net(Xv[i:i + 64], None if Gv is None else Gv[i:i + 64]) * sdr
                     for i in range(0, len(Xv), 64)]).cpu().numpy()
    return D.recorte_fisico(rv + np.moveaxis(res, 1, -1))


def desplazamientos_tta(delta):
    """I3: los 4 corrimientos del GFS (filas = N/S, columnas = E/O, en celdas GFS) que se suman al original."""
    return [(delta, 0.0), (-delta, 0.0), (0.0, delta), (0.0, -delta)]


def deltas_tta(texto):
    """'0.25' o '0.25,0.125' -> [0.25, 0.125] (se ignoran los 0). El primero es el que va a oof_P / test_P."""
    return [float(x) for x in str(texto).split(",") if x.strip() and float(x) > 0]


def entradas_tta(contexto, R, feats, a, kw, Dt):
    """I3: {δ: [(Xv, rv, Gv) para cada corrimiento]} con el GFS desplazado. Se rearman con preparar() dentro de
    D.desplazado(); la normalización de las features (pedir) y del GFS 17×13 (gnorm) y la escala sdr son las del
    GFS original. La base de la predicción también se desplaza si es el GFS (--sobre gfs); el ridge precalculado, no."""
    extras = {}
    for delta in deltas_tta(a.tta):
        extras[delta] = []
        for dd in desplazamientos_tta(delta):
            with D.desplazado(*dd):
                Ds = preparar(contexto, R, feats, a.ridge_in, a.coords, a.glob or a.gfs17 > 0, gnorm=Dt.get("gnorm"),
                              **kw)
            extras[delta].append((Ds["Xv"], Ds["rv"], Ds["Gv"]))
            del Ds
    return extras


def predecir_tta(net, Dt, extras):
    """Devuelve (predicción sin TTA, {δ: predicción con TTA de ese δ}). Sin `extras`, el dict queda vacío."""
    g = lambda G: None if G is None else G.to(DEV)
    P0 = predecir(net, Dt["Xv"].to(DEV), Dt["rv"], g(Dt["Gv"]), Dt["sdr"])
    con = {}
    for delta, extra in extras.items():
        Ps = [P0] + [predecir(net, Xv.to(DEV), rv, g(Gv), Dt["sdr"]) for Xv, rv, Gv in extra]
        con[delta] = np.mean(Ps, 0).astype(np.float32)
    return P0, con


def parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feats", default="gfs_ventana,dem,hora")
    ap.add_argument("--ridge-in", action="store_true")
    ap.add_argument("--coords", action="store_true")
    ap.add_argument("--glob", action="store_true", help="rama global con el GFS completo 17×13 (FiLM)")
    ap.add_argument("--epocas", type=int, default=40)
    ap.add_argument("--lote", type=int, default=16)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--wd", type=float, default=1e-4)
    ap.add_argument("--base", type=int, default=48)
    ap.add_argument("--drop", type=float, default=0.1)
    ap.add_argument("--cada", type=int, default=5, help="evaluar val cada N épocas (solo para la curva)")
    ap.add_argument("--semillas", default="0")
    ap.add_argument("--vars", default="RH,T,U,V", help="variables que entran en la pérdida (especialista)")
    ap.add_argument("--peso-eval", type=float, default=1.0, help="peso de las horas evaluadas (00,03,…,21) en la pérdida")
    ap.add_argument("--ruido", type=float, default=0.0, help="σ del ruido gaussiano en entradas (entrenamiento)")
    ap.add_argument("--ema", type=float, default=0.0, help="decaimiento EMA de pesos (p. ej. 0.999); 0 = sin EMA")
    ap.add_argument("--sobre", default="ridge", choices=["ridge", "gfs"], help="qué corrige la red (C1)")
    ap.add_argument("--ridge", default=RIDGE24, help="archivo del ridge de 24 h (p. ej. oof/ridge_M1w_24h.npz)")
    ap.add_argument("--lead", action="store_true", help="canal h/23 de horas desde el reinicio del WRF (C2)")
    ap.add_argument("--static", type=int, default=0, help="canales del mapa estático aprendido (C4)")
    ap.add_argument("--gfs17", type=int, default=0, help="B3: canales del codificador convolucional del GFS 17×13")
    ap.add_argument("--contexto", action="store_true", help="B2: medias del GFS de la hora como mapas constantes")
    ap.add_argument("--peso-regimen", type=float, default=None, help="B1: λ de los pesos de importancia por régimen")
    ap.add_argument("--pred-todas", action="store_true", help="8.4: predecir y guardar todas las horas del val/test")
    ap.add_argument("--vida-media", type=float, default=None, help="días; pondera por recencia la pérdida (C3)")
    ap.add_argument("--peso-viento", type=float, default=0.0,
                    help="E2: α del peso por rareza de la velocidad real en U, V (DenseLoss); 0 = sin peso")
    ap.add_argument("--perdida-viento", default="", choices=["", "vel_dir"],
                    help="S3: añade RMSE de la velocidad y error de dirección (Dupuy et al. 2023)")
    ap.add_argument("--lam-vel", type=float, default=0.5, help="peso del término de velocidad (S3)")
    ap.add_argument("--lam-dir", type=float, default=0.5, help="peso del término de dirección (S3)")
    ap.add_argument("--amp", action="store_true", help="autocast float16 en el forward (MPS/CUDA)")
    ap.add_argument("--lags", default="-2,-1,0,1,2", help="lags del GFS (C7: -2,-1,0 = sin horas futuras)")
    ap.add_argument("--tta", default="0",
                    help="I3: promedia la predicción con el GFS corrido ±δ celdas al N/S y al E/O (5 versiones). "
                         "Varios δ separados por coma se prueban con el mismo entrenamiento; el 1.º va a oof_P/test_P. "
                         "0 = no")
    ap.add_argument("--ncl", type=float, default=0.0,
                    help="I5: entrena un PAR de U-Nets con correlación negativa, pérdida (1−λ)·media L(p_i) + λ·L(p̄); 0 = no")
    ap.add_argument("--bolsas-semanas", type=int, default=0,
                    help="I6: cada semilla deja afuera 1 de N grupos intercalados de semanas del train (N ≥ 2); 0 = no")
    ap.add_argument("--pseudo", default="",
                    help="I7: .npz del profesor (oof_idx/oof_P, test_idx/test_P); sus predicciones del val/test se "
                         "agregan al train como objetivo")
    ap.add_argument("--pseudo-peso", type=float, default=0.5, help="I7: peso de cada hora pseudo-etiquetada")
    ap.add_argument("--folds", default="F1,F2,F3")
    ap.add_argument("--final", action="store_true", help="además entrena con todo el train y predice el test")
    ap.add_argument("--nombre", default="unet_M7")
    return ap


def main():
    a = parser().parse_args()
    global MASCARA_VARS
    MASCARA_VARS = torch.tensor([float(v in a.vars.split(",")) for v in D.VARS])
    feats = tuple(a.feats.split(","))
    sem = [int(s) for s in a.semillas.split(",")]
    print(f"dispositivo {DEV} | feats {feats} | ridge_in {a.ridge_in} | coords {a.coords} | {vars(a)}", flush=True)
    if a.pseudo and a.peso_viento:
        sys.exit("--pseudo no se combina con --peso-viento (el peso por píxel sale del WRF real)")
    if a.ncl and a.perdida_viento:
        sys.exit("--ncl no se combina con --perdida-viento")
    D.cargar()
    R = dict(np.load(a.ridge if os.path.isabs(a.ridge) else os.path.join(AQUI, a.ridge)))
    lags = tuple(int(x) for x in a.lags.split(","))
    kw = dict(sobre=a.sobre, lead=a.lead, vida_media=a.vida_media, lags=lags, ctx=a.contexto,
              peso_regimen=a.peso_regimen, todas=a.pred_todas, peso_viento=a.peso_viento)
    oof_all_idx, oof_all_P = [], []
    oof_idx, oof_P, oof_Ps, filas = [], [], {s: [] for s in sem}, []
    dts = deltas_tta(a.tta)                                  # I3
    oof_P0, oof_Pd = [], {dl: [] for dl in dts}              # I3: OOF sin TTA y con cada δ (solo con --tta)
    for fo in [x for x in a.folds.split(",") if x]:
        t0 = time.time()
        Dt = preparar(fo, R, feats, a.ridge_in, a.coords, a.glob or a.gfs17 > 0, **kw)
        if a.pseudo:                                         # I7: horas del val con el objetivo del profesor
            Dt = agregar_pseudo(Dt, a.pseudo, a.pseudo_peso, fo)
        extras = entradas_tta(fo, R, feats, a, kw, Dt) if dts else {}
        Ps, P0s, Pds, curvas = [], [], {dl: [] for dl in dts}, []
        for s in sem:
            net, curva = entrenar(Dt, a, s)
            p0, con = predecir_tta(net, Dt, extras)
            Ps.append(con[dts[0]] if dts else p0); P0s.append(p0)
            for dl in dts:
                Pds[dl].append(con[dl])
            oof_Ps[s].append(Ps[-1]); curvas.append(curva)
        P = np.mean(Ps, 0)                                   # ensamble de semillas (M9)
        ev = Dt["ev"]                                        # se puntúa solo en las horas evaluadas
        if dts:                                              # I3: el mismo entrenamiento sin TTA, para comparar pareado
            P0 = np.mean(P0s, 0)
            oof_P0.append(P0[ev])
            txt = []
            for dl in dts:
                Pm = np.mean(Pds[dl], 0)[ev]
                oof_Pd[dl].append(Pm)
                txt.append(f"delta {dl:g}: {D.score(Pm, Dt['Yv'][ev])['score_oficial']:.4f}")
            print(f"{fo}: sin TTA {D.score(P0[ev], Dt['Yv'][ev])['score_oficial']:.4f} | con TTA " + " | ".join(txt),
                  flush=True)
        del extras
        if a.pred_todas:                                     # 8.4: predicciones de todas las horas del val
            oof_all_idx.append(Dt["mv"]["idx"].to_numpy()); oof_all_P.append(P)
            for s_ in sem:
                oof_Ps[s_][-1] = oof_Ps[s_][-1][ev]
        s_r = D.score(D.recorte_fisico(Dt["rv"][ev]), Dt["Yv"][ev])["score_oficial"]
        s_u = D.score(P[ev], Dt["Yv"][ev])
        s_sem = [round(D.score(p[ev], Dt["Yv"][ev])["score_oficial"], 4) for p in Ps]
        filas.append((fo, s_r, s_u))
        oof_idx.append(Dt["mv"]["idx"].to_numpy()[ev]); oof_P.append(P[ev])
        print(f"{fo}: base ({a.sobre}) {s_r:.4f} -> + U-Net {s_u['score_oficial']:.4f} | por semilla {s_sem} | RMSE "
              f"{[round(s_u[f'rmse_{v}'], 3) for v in D.VARS]} | curva {[(e, round(x, 4)) for e, x in curvas[0]]} "
              f"| {time.time() - t0:.0f}s", flush=True)
        del Dt; torch.cuda.empty_cache()
    out = {}
    if filas:
        sc = np.array([f[2]["score_oficial"] for f in filas])
        print(f"\nCV base {np.mean([f[1] for f in filas]):.4f} -> + U-Net {sc.mean():.4f} ± "
              f"{sc.std(ddof=1) if len(sc) > 1 else 0:.4f} | por fold {np.round(sc, 4).tolist()}", flush=True)
        out = {"oof_idx": np.concatenate(oof_idx), "oof_P": np.concatenate(oof_P),
               "folds": np.array([f[0] for f in filas]), "semillas": np.array(sem)}
        out.update({f"oof_P_s{s}": np.concatenate(v) for s, v in oof_Ps.items()})   # para comparar pareado (C6)
        if oof_all_idx:
            out.update(oof_all_idx=np.concatenate(oof_all_idx), oof_all_P=np.concatenate(oof_all_P))
        if oof_P0:
            Ytr = D._datos()["Ytr"]
            out["oof_P_sintta"] = np.concatenate(oof_P0)
            for nombre_, lst in [("sin TTA", oof_P0)] + [(f"TTA delta {dl:g}", oof_Pd[dl]) for dl in dts]:
                sc_ = [D.score(p, Ytr[i])["score_oficial"] for p, i in zip(lst, oof_idx)]
                print(f"CV {nombre_}: {np.mean(sc_):.4f} | por fold {np.round(sc_, 4).tolist()}", flush=True)
            out.update({f"oof_P_tta{dl:g}": np.concatenate(oof_Pd[dl]) for dl in dts})
            print(f"(oof_P = TTA con delta {dts[0]:g})", flush=True)
    if a.final:
        Dt = preparar("final", R, feats, a.ridge_in, a.coords, a.glob or a.gfs17 > 0, **kw)
        if a.pseudo:                                         # I7: horas del test con el objetivo del profesor
            Dt = agregar_pseudo(Dt, a.pseudo, a.pseudo_peso, "final")
        extras = entradas_tta("final", R, feats, a, kw, Dt) if dts else {}
        Ps, P0s, Pds = [], [], {dl: [] for dl in dts}
        os.makedirs(os.path.join(AQUI, "..", "models"), exist_ok=True)
        for s in sem:
            net, _ = entrenar(Dt, a, s, evaluar=False)
            p0, con = predecir_tta(net, Dt, extras)
            Ps.append(con[dts[0]] if dts else p0); P0s.append(p0)
            for dl in dts:
                Pds[dl].append(con[dl])
            torch.save(net.state_dict(), os.path.join(AQUI, "..", "models", f"{a.nombre}_s{s}.pt"))
        Pt, ev = np.mean(Ps, 0), Dt["ev"]
        out.update(test_idx=Dt["mv"]["idx"].to_numpy()[ev], test_P=Pt[ev])
        if dts:
            out["test_P_sintta"] = np.mean(P0s, 0)[ev]
            out.update({f"test_P_tta{dl:g}": np.mean(Pds[dl], 0)[ev] for dl in dts})
        if a.pred_todas:
            out.update(test_all_idx=Dt["mv"]["idx"].to_numpy(), test_all_P=Pt)
    sufijo = "" if filas else "_test"
    np.savez_compressed(os.path.join(AQUI, "oof", f"{a.nombre}{sufijo}.npz"), **out)
    print(f"Guardado oof/{a.nombre}{sufijo}.npz", flush=True)


if __name__ == "__main__":
    main()
