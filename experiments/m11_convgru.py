"""
M11 · I1 de propuestas_sub10.md · U-Net con memoria del día (ConvGRU desde el reinicio del WRF)
===============================================================================================
El WRF se reinicia a las 00 UTC e integra el día; su error frente al GFS crece con las horas (score 0.84 a las
00 UTC, ~0.44 entre 06 y 12). t3c ve cada hora por separado (GFS t−2..t+2). Aquí la muestra es un DÍA: la misma
U-Net de t3c (m7) codifica cada hora, una ConvGRU recorre las horas 00→23 en el cuello de botella (18×10) y el
decodificador de cada hora usa el estado acumulado. Los pesos se comparten entre horas, así que la capacidad no crece
con la longitud de la secuencia (lo que hacía sobreajustar a gfs_hist / secuencia_dia).

- Causal: el estado de la hora t solo vio las horas 00..t del día (cada una con su ventana t−2..t+2, como t3c).
- Cada día arranca con estado 0 (el WRF se reinicia). Las horas que faltan en la data no actualizan el estado ni
  cuentan en la pérdida.
- La salida de la GRU se suma al cuello con una capa 1×1 que empieza en cero: al iniciar, la red es exactamente la
  U-Net de m7 por hora y aprende a usar la memoria.
- Mismas entradas, normalización, base (--sobre gfs), escala sdr, pérdida, EMA y OneCycle que m7 (usa
  m7.preparar y m7.perdida). Mismo formato de salida: oof/<nombre>.npz con oof_idx, oof_P, oof_P_s{s}, test_*.

Uso (configuración de t3c + memoria):
    python experiments/m11_convgru.py --sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 \
        --epocas 25 --gfs17 16 --feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo \
        --folds F2,F3 --semillas 0,1,2 --nombre q_gru
Flags propias: --gru-canales (64), --lote-dias (1).
"""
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
import m7_unet_residual as M7  # noqa: E402

DEV = M7.DEV
HORAS = 24


# ----------------------------------------------------------------------------- red
class ConvGRU(nn.Module):
    def __init__(self, c, k=3):
        super().__init__()
        self.zr = nn.Conv2d(2 * c, 2 * c, k, padding=k // 2)
        self.hh = nn.Conv2d(2 * c, c, k, padding=k // 2)

    def forward(self, x, h):
        z, r = torch.sigmoid(self.zr(torch.cat([x, h], 1))).chunk(2, 1)
        hn = torch.tanh(self.hh(torch.cat([x, r * h], 1)))
        return (1 - z) * h + z * hn


class UNetGRU(M7.UNet):
    """La U-Net de m7 (mismos módulos y nombres) + ConvGRU en el cuello. forward(x, g, m):
    x (B, T, c, 70, 35) · g (B, T, cg, 17, 13) o None · m (B, T) 1 = hora presente · -> (B, T, 4, 70, 35)."""

    def __init__(self, cin, gru_canales=64, **kw):
        super().__init__(cin, **kw)
        c3 = self.e3[0].f[0].in_channels
        self.a_gru = nn.Conv2d(c3, gru_canales, 1)
        self.gru = ConvGRU(gru_canales)
        self.de_gru = nn.Conv2d(gru_canales, c3, 1)
        nn.init.zeros_(self.de_gru.weight); nn.init.zeros_(self.de_gru.bias)

    def codificar(self, x, g):                              # igual que UNet.forward hasta e3
        if self.enc17 is not None:
            z = self.enc17(g)
            z = (z.flatten(2) @ self.M17).view(z.shape[0], z.shape[1], 70, 35)
            x = torch.cat([x, z], 1)
        if self.static is not None:
            x = torch.cat([x, self.static.expand(x.shape[0], -1, -1, -1)], 1)
        x = F.pad(x, (0, 5, 0, 2), mode="replicate")
        a = self.e1(self.ent(x))
        b = self.e2(self.b1(a))
        c = self.b2(b)
        if self.glob is not None:
            gam, bet = self.glob(g).chunk(2, 1)
            c = c * (1 + gam[..., None, None]) + bet[..., None, None]
        return a, b, self.e3(c)

    def decodificar(self, a, b, c):                         # igual que UNet.forward desde e3
        b = self.d2(torch.cat([self.s2(c), b], 1))
        a = self.d1(torch.cat([self.s1(b), a], 1))
        return self.sal(a)[..., :70, :35]

    def forward(self, x, g=None, m=None):
        B, T = x.shape[:2]
        a, b, c = self.codificar(x.flatten(0, 1), None if g is None else g.flatten(0, 1))
        cs = c.view(B, T, *c.shape[1:])
        e = self.a_gru(c).view(B, T, -1, *c.shape[2:])
        h = torch.zeros_like(e[:, 0])
        estados = []
        for t in range(T):                                  # 00 → 23 UTC
            hn = self.gru(e[:, t], h)
            if m is not None:
                mt = m[:, t].view(B, 1, 1, 1).to(hn.dtype)
                hn = mt * hn + (1 - mt) * h                 # hora ausente: el estado no cambia
            h = hn
            estados.append(h)
        Hs = torch.stack(estados, 1).flatten(0, 1)
        c = (cs.flatten(0, 1) + self.de_gru(Hs))
        return self.decodificar(a, b, c).view(B, T, 4, 70, 35)


# ----------------------------------------------------------------------------- días
def indice_dias(meta: pd.DataFrame) -> np.ndarray:
    """(n_días, 24) con la posición de cada hora en `meta` (orden de las muestras de preparar), −1 si falta."""
    t = meta["time"].to_numpy().astype(str)
    dia = np.array([k[:8] for k in t]); h = np.array([int(k[8:10]) for k in t])
    dias = np.unique(dia)
    pos = {k: i for i, k in enumerate(dias)}
    M = np.full((len(dias), HORAS), -1, np.int64)
    M[[pos[k] for k in dia], h] = np.arange(len(t))
    return M


def lote(X, G, idx):
    """idx (B, 24) -> x (B, 24, c, 70, 35) con ceros en las horas ausentes, g, m (B, 24)."""
    m = idx >= 0
    j = idx.clamp(min=0)
    x = X[j] * m[..., None, None, None]
    g = None if G is None else G[j] * m[..., None, None, None]
    return x, g, m.float()


def entrenar(Dt, a, semilla, evaluar=True):
    torch.manual_seed(semilla); np.random.seed(semilla)
    torch.backends.cudnn.benchmark = False; torch.backends.cudnn.deterministic = True
    Xa, Ra, sdr = Dt["Xa"].to(DEV), Dt["Ra"].to(DEV), Dt["sdr"].to(DEV)
    Ga = Dt["Ga"].to(DEV) if Dt["Ga"] is not None else None
    Ia = torch.from_numpy(indice_dias(Dt["ma"])).to(DEV)
    n_glob = int(np.prod(Ga.shape[1:])) if (Ga is not None and a.glob) else 0
    net = UNetGRU(Xa.shape[1], gru_canales=a.gru_canales, base=a.base, drop=a.drop, n_glob=n_glob,
                  n_static=a.static, n_gfs17=a.gfs17, c_gfs17=0 if Ga is None else Ga.shape[1]).to(DEV)
    opt = torch.optim.AdamW(net.parameters(), lr=a.lr, weight_decay=a.wd)
    pasos = a.epocas * int(np.ceil(len(Ia) / a.lote_dias))
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=pasos, pct_start=0.1)
    gen = torch.Generator(device="cpu").manual_seed(semilla)
    ema = None
    if a.ema > 0:
        ema = torch.optim.swa_utils.AveragedModel(net, multi_avg_fn=torch.optim.swa_utils.get_ema_multi_avg_fn(a.ema))
    amp = a.amp and DEV != "cpu"
    curva = []
    for ep in range(a.epocas):
        net.train()
        perm = torch.randperm(len(Ia), generator=gen).to(DEV)
        for i in range(0, len(Ia), a.lote_dias):
            idx = Ia[perm[i:i + a.lote_dias]]
            x, g, m = lote(Xa, Ga, idx)
            with torch.autocast(DEV, dtype=torch.float16, enabled=amp):
                out = net(x, g, m)
            out = out.float().flatten(0, 1)[m.flatten() > 0] * sdr           # solo horas presentes
            loss = M7.perdida(out, Ra[idx.flatten()[m.flatten() > 0]])
            opt.zero_grad(set_to_none=True); loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step(); sch.step()
            if ema is not None:
                ema.update_parameters(net)
        if evaluar and Dt["Yv"] is not None and ((ep + 1) % a.cada == 0 or ep + 1 == a.epocas):
            P = predecir(net if ema is None else ema.module, Dt)
            ev = Dt["ev"]
            curva.append((ep + 1, D.score(P[ev], Dt["Yv"][ev])["score_oficial"]))
    return (net if ema is None else ema.module), curva


@torch.no_grad()
def predecir(net, Dt, dias_por_paso=4):
    """Predicción de todas las horas del val/test (orden de Dt['mv']) = base + corrección × sdr, con recorte."""
    net.eval()
    Xv = Dt["Xv"].to(DEV); Gv = None if Dt["Gv"] is None else Dt["Gv"].to(DEV); sdr = Dt["sdr"].to(DEV)
    Iv = torch.from_numpy(indice_dias(Dt["mv"])).to(DEV)
    res = torch.zeros(len(Xv), 4, 70, 35, device=DEV)
    for i in range(0, len(Iv), dias_por_paso):
        idx = Iv[i:i + dias_por_paso]
        x, g, m = lote(Xv, Gv, idx)
        out = net(x, g, m).flatten(0, 1) * sdr
        sel = m.flatten() > 0
        res[idx.flatten()[sel]] = out[sel]
    return D.recorte_fisico(Dt["rv"] + np.moveaxis(res.cpu().numpy(), 1, -1))


# ----------------------------------------------------------------------------- main
def parser():
    ap = M7.parser()
    ap.description = "M11: U-Net + ConvGRU sobre las horas del día (I1)"
    ap.add_argument("--gru-canales", type=int, default=64, help="canales del estado de la ConvGRU (cuello 18×10)")
    if "--lote-dias" in ap._option_string_actions:          # m7 ya la define (I1 de Angelo, --recurrente)
        ap.set_defaults(lote_dias=1)
    else:
        ap.add_argument("--lote-dias", type=int, default=1, help="días por lote (cada día = 24 horas)")
    return ap


def main():
    a = parser().parse_args()
    no_soportado = {"tta": a.tta not in ("0", "0.0", ""), "ridge-in/--sobre ridge": a.ridge_in or a.sobre == "ridge",
                    "peso-eval": a.peso_eval != 1, "vida-media": bool(a.vida_media), "peso-regimen": bool(a.peso_regimen),
                    "peso-viento": bool(a.peso_viento), "perdida-viento": bool(a.perdida_viento), "ruido": a.ruido > 0,
                    "pred-todas": a.pred_todas, "ncl": a.ncl > 0, "bolsas-semanas": a.bolsas_semanas > 1,
                    "pseudo": bool(a.pseudo)}
    if any(no_soportado.values()):
        sys.exit(f"m11 no soporta: {[k for k, v in no_soportado.items() if v]} (usar m7 para esas variantes)")
    M7.MASCARA_VARS = torch.tensor([float(v in a.vars.split(",")) for v in D.VARS])
    feats = tuple(a.feats.split(","))
    sem = [int(s) for s in a.semillas.split(",")]
    print(f"dispositivo {DEV} | m11 ConvGRU | {vars(a)}", flush=True)
    D.cargar()
    # el ridge (478 MB, fuera del repo) solo se abre si se usa: así corre en Kaggle sin ese archivo
    R = dict(np.load(a.ridge if os.path.isabs(a.ridge) else os.path.join(AQUI, a.ridge))) if a.sobre == "ridge" else {}
    lags = tuple(int(x) for x in a.lags.split(","))
    kw = dict(sobre=a.sobre, lead=a.lead, lags=lags, ctx=a.contexto, todas=True)   # todas: días completos en val/test
    glob = a.glob or a.gfs17 > 0
    oof_idx, oof_P, oof_Ps, filas = [], [], {s: [] for s in sem}, []
    for fo in [x for x in a.folds.split(",") if x]:
        t0 = time.time()
        Dt = M7.preparar(fo, R, feats, False, a.coords, glob, **kw)
        ev = Dt["ev"]
        Ps, curvas = [], []
        for s in sem:
            net, curva = entrenar(Dt, a, s)
            Ps.append(predecir(net, Dt)[ev]); curvas.append(curva)
            oof_Ps[s].append(Ps[-1])
        P, Yv = np.mean(Ps, 0), Dt["Yv"][ev]
        s_u = D.score(P, Yv)
        s_b = D.score(D.recorte_fisico(Dt["rv"][ev]), Yv)["score_oficial"]
        h = Dt["mv"]["hora_utc"].to_numpy()[ev]
        por_h = {k: round(D.score(P[h == k], Yv[h == k])["score_oficial"], 3) for k in D.EVAL_H if (h == k).any()}
        filas.append((fo, s_b, s_u))
        oof_idx.append(Dt["mv"]["idx"].to_numpy()[ev]); oof_P.append(P)
        print(f"{fo}: base ({a.sobre}) {s_b:.4f} -> + U-Net-GRU {s_u['score_oficial']:.4f} | por semilla "
              f"{[round(D.score(p, Yv)['score_oficial'], 4) for p in Ps]} | RMSE "
              f"{[round(s_u[f'rmse_{v}'], 3) for v in D.VARS]} | por hora {por_h} | curva "
              f"{[(e, round(x, 4)) for e, x in curvas[0]]} | {time.time() - t0:.0f}s", flush=True)
        del Dt
        if DEV == "cuda":
            torch.cuda.empty_cache()
    out = {}
    if filas:
        sc = np.array([f[2]["score_oficial"] for f in filas])
        print(f"\nCV base {np.mean([f[1] for f in filas]):.4f} -> + U-Net-GRU {sc.mean():.4f} ± "
              f"{sc.std(ddof=1) if len(sc) > 1 else 0:.4f} | por fold {np.round(sc, 4).tolist()}", flush=True)
        out = {"oof_idx": np.concatenate(oof_idx), "oof_P": np.concatenate(oof_P),
               "folds": np.array([f[0] for f in filas]), "semillas": np.array(sem)}
        out.update({f"oof_P_s{s}": np.concatenate(v) for s, v in oof_Ps.items()})
    if a.final:
        Dt = M7.preparar("final", R, feats, False, a.coords, glob, **kw)
        ev = Dt["ev"]
        Ps = []
        os.makedirs(os.path.join(AQUI, "..", "models"), exist_ok=True)
        for s in sem:
            net, _ = entrenar(Dt, a, s, evaluar=False)
            Ps.append(predecir(net, Dt)[ev])
            torch.save(net.state_dict(), os.path.join(AQUI, "..", "models", f"{a.nombre}_s{s}.pt"))
        out.update(test_idx=Dt["mv"]["idx"].to_numpy()[ev], test_P=np.mean(Ps, 0))
    sufijo = "" if filas else "_test"
    os.makedirs(os.path.join(AQUI, "oof"), exist_ok=True)
    np.savez_compressed(os.path.join(AQUI, "oof", f"{a.nombre}{sufijo}.npz"), **out)
    print(f"Guardado oof/{a.nombre}{sufijo}.npz", flush=True)


if __name__ == "__main__":
    main()
