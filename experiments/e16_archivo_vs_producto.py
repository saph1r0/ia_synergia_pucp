"""E16 · ¿El paso del archivo (prototipo/datos/semaforo.json) al producto (app/salidas/aviso_*.json) conserva el cálculo?
Compara, lectura por lectura (7, 10, 13, 16 y 19 h de Lima), el nivel y los valores de cada zona piloto.
Ojo: no son la misma entrada. El archivo usa el GFS oficial del reto (data de Kaggle); el producto, el GFS histórico de
Open-Meteo. Coincidir en nivel muestra que la cadena (núcleo -> FFWI -> umbrales -> nivel de zona) es la misma; las
diferencias de valores vienen sobre todo de la entrada.
Uso: python experiments/e16_archivo_vs_producto.py | tee experiments/logs/e16_archivo_vs_producto.txt"""
import json
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
NIVEL = {"verde": 0, "ambar": 1, "rojo": 2}
HORAS = [7, 10, 13, 16, 19]
QUEMA = [10, 13, 16]
arch = json.loads((RAIZ / "prototipo/datos/semaforo.json").read_text(encoding="utf-8"))["zonas"]
total = iguales = total_q = iguales_q = 0
for ruta in sorted((RAIZ / "app/salidas").glob("aviso_2024-*.json")):
    av = json.loads(ruta.read_text(encoding="utf-8"))
    fecha = av["fecha_lima"]
    print(f"== {fecha} · producto: {av['fuente']}")
    for zona in ("Marcará", "Carhuaz", "Yungay"):
        t = arch[zona]["temporada"]
        idx = {u: i for i, u in enumerate(t["t_utc"])}
        prod = {f["hora_lima"][11:13]: f for f in av["zonas"][zona] if f["hora_lima"].startswith(fecha)}
        filas = []
        for h in HORAS:
            utc = (datetime.strptime(fecha, "%Y-%m-%d") + timedelta(hours=h + 5)).strftime("%Y%m%d%H")
            p = prod.get(f"{h:02d}")
            if utc not in idx or p is None:
                filas.append(f"{h:>2} h: falta en {'archivo' if utc not in idx else 'producto'}")
                continue
            i = idx[utc]
            na, np_ = t["modelo"][i], NIVEL[p["nivel"]]
            total += 1; iguales += na == np_
            if h in QUEMA:
                total_q += 1; iguales_q += na == np_
            filas.append(f"{h:>2} h: nivel {na}->{np_}{'' if na == np_ else ' (DISTINTO)'} · RH {t['rh'][i]:.0f}->{p['rh_mediana']:.0f} % · "
                         f"T {t['t_c'][i]:.1f}->{p['t_c_mediana']:.1f} °C · viento {t['viento_kmh'][i]:.0f}->{p['viento_kmh_mediana']:.0f} km/h")
        print(f"  {zona} (archivo -> producto)")
        for f in filas:
            print("    " + f)
print(f"\nNivel igual: {iguales}/{total} lecturas ({100 * iguales / max(total, 1):.0f} %) · en las lecturas de quema (10, 13, 16 h): {iguales_q}/{total_q}")
print("Niveles: 0 verde, 1 ámbar, 2 rojo. Avisos de producto con fecha de 2024 en app/salidas/.")
