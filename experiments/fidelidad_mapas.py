"""Uso: .venv/bin/python experiments/fidelidad_mapas.py | tee experiments/logs/fidelidad_mapas.txt (8-dic-2026).
Regenera, con el núcleo del producto (t3c, 5 semillas, contexto congelado), los mapas de 13 h y las series por
zona que guarda prototipo/datos/semaforo.json, y los compara celda por celda. Solo lectura del repo."""
import json, sys, time
from pathlib import Path
import numpy as np
R = Path("/home/yizens/Documents/TRABAJOS_TEAM/ia_synergia_pucp")
sys.path[:0] = [str(R / "app"), str(R / "experiments")]
import nucleo, datos as D
from semaforo import ffwi, clase, caja, nivel_zona, ZONAS
S = json.loads((R / "prototipo/datos/semaforo.json").read_text())
te = np.load(R / "data/test.npz"); X, T = te["X"].astype(np.float32), te["times"].astype(str)
t0 = time.time(); tp, P = nucleo.predecir(X, T, contexto="congelado"); print(f"núcleo: {len(tp)} horas en {time.time()-t0:.0f} s")
tp = np.asarray(tp, dtype=str); idx = {t: i for i, t in enumerate(tp)}
Cm = clase(ffwi(P[..., 0], P[..., 1], P[..., 2], P[..., 3]))
d = D.cargar(); G = D.gfs_interp(d["Xte"]); ig = {t: i for i, t in enumerate(d["tte"].astype(str))}
Cg = clase(ffwi(G[..., 0], G[..., 1], G[..., 2], G[..., 3]))
st = np.load(R / "data/static.npz"); lats, lons = st["wrf_lats"], st["wrf_lons"]
m = S["mapa_13h"]
print("lats/lons del archivo = static.npz:", np.allclose(m["lats"], lats, atol=1e-3), np.allclose(m["lons"], lons, atol=1e-3))
tot = difm = difg = 0; peor = []
for dia, v in m["dias"].items():
    t = dia + "18"
    a, b = np.array(v["modelo"]), Cm[idx[t]]; difm += (a != b).sum(); tot += a.size
    difg += (np.array(v["gfs"]) != Cg[ig[t]]).sum()
    peor.append(((a != b).sum(), dia))
print(f"mapas 13 h: {len(m['dias'])} días · celdas {tot} · distintas modelo {difm} ({difm/tot*100:.3f} %) · distintas GFS {difg}")
print("días con más diferencias (modelo):", sorted(peor, reverse=True)[:4])
for z in ("Marcará", "Carhuaz", "Yungay"):
    zt = S["zonas"][z]["temporada"]; r, c = caja(lats, lons, *ZONAS[z])
    filas = [idx[t] for t in zt["t_utc"]]
    nm = np.array(nivel_zona(Cm[filas], r, c)); ng = np.array(nivel_zona(Cg[[ig[t] for t in zt["t_utc"]]], r, c))
    print(f"{z}: {len(filas)} horas · nivel de zona distinto modelo {(nm != np.array(zt['modelo'])).sum()} · GFS {(ng != np.array(zt['gfs'])).sum()}")
    sub = P[filas][:, r][:, :, c].reshape(len(filas), -1, 4); med = np.median(sub, axis=1)
    print(f"   RH máx |Δ| {np.abs(np.round(med[:,0]) - np.array(zt['rh'])).max():.0f} · T máx |Δ| {np.abs(np.round(med[:,1]-273.15,1) - np.array(zt['t_c'])).max():.1f}")
