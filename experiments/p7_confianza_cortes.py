"""
P7 · Cortes de la confianza del aviso (acceptance A8) a partir de la dispersión entre las 5 semillas de t3c
=========================================================================================================
Solo lectura: data oficial, predicciones fuera de muestra ya guardadas (experiments/oof/t3c_5s.npz) y, en la parte 2,
los pesos del producto (models/f_t3c_s0..4.pt) sobre el test oficial. La regla vive en app/confianza.py.

1) Junio de 2024 (F2 + F3, hay WRF): por zona piloto y lectura de quema (10, 13 y 16 h de Lima):
   - dispersión de la zona (app/confianza.py) y acierto del aviso de 2 niveles (nivel de zona del modelo frente al del WRF);
   - corte del producto = tercil inferior de la dispersión en F2 + F3 (fijado ANTES de mirar los aciertos);
   - acierto por clase medido de forma cruzada: corte de F2 aplicado en F3 y al revés;
   - día: «alta» si las 3 lecturas son «alta»; acierto del día = (alguna lectura con señal) igual en modelo y WRF;
   - 3 clases por terciles, para justificar que el producto use 2;
   - diagnósticos de Haynes et al. (2023, AIES): razón dispersión/error (SSRAT) y prueba de descarte.
2) Julio–agosto de 2024 (test, sin WRF): dispersión con los pesos finales del producto (núcleo, contexto «data»).
   Dice qué % de lecturas quedaría en «alta» en la temporada (en junio, por construcción, ~33 %).
Escribe app/confianza_cortes.json.

Uso:  .venv/Scripts/python.exe experiments/p7_confianza_cortes.py | tee experiments/logs/p7_confianza_cortes.txt
"""
import json
import os
import sys
from datetime import date

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(RAIZ, "app"))
import datos as D  # noqa: E402
from confianza import ALTA, MEDIA, clase_dia, clase_lectura, dispersion_ffwi, dispersion_zona  # noqa: E402
from semaforo import ZONAS, caja, clase, ffwi, nivel_zona  # noqa: E402

PILOTO = ("Marcará", "Carhuaz", "Yungay")
HORAS_QUEMA_UTC = (15, 18, 21)  # 10, 13 y 16 h de Lima
SALIDA = os.path.join(RAIZ, "app", "confianza_cortes.json")


def hdr(s):
    print("\n" + "=" * 96 + f"\n{s}\n" + "=" * 96)


def main():
    d = D.cargar()
    lats, lons = d["wrf_lats"], d["wrf_lons"]
    z = np.load(os.path.join(AQUI, "oof", "t3c_5s.npz"))
    idx = z["oof_idx"]
    Y = d["Ytr"][idx]
    Ps = np.stack([z[f"oof_P_s{k}"] for k in range(5)])
    M = z["oof_P"]
    t = d["ttr"][idx]
    h = D.hora(t)
    dia = np.array([k[:8] for k in t])
    fo = {f["nombre"]: f for f in D.folds()}
    fold = np.where(np.isin(idx, fo["F2"]["val_eval"]), "F2", np.where(np.isin(idx, fo["F3"]["val_eval"]), "F3", "?"))
    assert (fold != "?").all()

    Dsp = dispersion_ffwi(Ps)
    Cw, Cm = clase(ffwi(Y[..., 0], Y[..., 1], Y[..., 2], Y[..., 3])), clase(ffwi(M[..., 0], M[..., 1], M[..., 2], M[..., 3]))
    quema = np.isin(h, HORAS_QUEMA_UTC)

    filas = []  # una por zona y lectura de quema
    for zona in PILOTO:
        r, c = caja(lats, lons, *ZONAS[zona])
        nm, nw = np.array(nivel_zona(Cm, r, c)), np.array(nivel_zona(Cw, r, c))
        dz = dispersion_zona(Dsp, r, c)
        for i in np.where(quema)[0]:
            filas.append((zona, dia[i], fold[i], h[i], dz[i], (nm[i] >= 1) == (nw[i] >= 1), nm[i] >= 1, nw[i] >= 1))
    zona_, dia_, fold_, h_, dz_, ok_, sm_, sw_ = map(np.array, zip(*filas))

    hdr("1. Junio de 2024 · zonas piloto · lecturas de quema (10, 13 y 16 h de Lima)")
    corte = float(np.quantile(dz_, 1 / 3))
    print(f"Lecturas: {len(dz_)} (3 zonas × {len(dz_) // 3}). Dispersión de zona: mediana {np.median(dz_):.2f}, "
          f"p10 {np.quantile(dz_, .1):.2f}, p90 {np.quantile(dz_, .9):.2f}.")
    print(f"Corte del producto (tercil inferior en F2 + F3): {corte:.3f} unidades de FFWI")

    def cruzado(etiquetar):
        acc = {}
        for fit, app in (("F2", "F3"), ("F3", "F2")):
            sel_f, sel_a = fold_ == fit, fold_ == app
            lab = etiquetar(dz_[sel_f], dz_[sel_a])
            for k in np.unique(lab):
                a, n = acc.get(k, (0, 0))
                acc[k] = (a + int(ok_[sel_a][lab == k].sum()), n + int((lab == k).sum()))
        return acc

    acc2 = cruzado(lambda df, da: clase_lectura(da, np.quantile(df, 1 / 3)))
    print("\n2 clases (corte de un fold aplicado en el otro): acierto del aviso de 2 niveles por lectura")
    for k in (ALTA, MEDIA):
        a, n = acc2[k]
        print(f"  {k:5s}: {100 * a / n:5.1f} % (n = {n})")
    acc3 = cruzado(lambda df, da: np.digitize(da, np.quantile(df, [1 / 3, 2 / 3])).astype(str))
    print("3 clases (terciles), como control:")
    for k, nom in (("0", "alta"), ("1", "media"), ("2", "baja")):
        a, n = acc3[k]
        print(f"  {nom:5s}: {100 * a / n:5.1f} % (n = {n})")
    print(f"  Total sin confianza: {100 * ok_.mean():5.1f} % (n = {len(ok_)})")

    # día: regla de app/confianza.clase_dia (mayoría de lecturas «alta»), con el corte del otro fold.
    # La primera versión (las 3 lecturas «alta») dio n = 0 en junio: se cambió a mayoría antes de mirar aciertos por clase.
    print("\nDía (alta si la mayoría de las lecturas de quema son «alta»; corte del otro fold): acierto de «¿hay señal en la tarde?»")
    accd = {ALTA: [0, 0], MEDIA: [0, 0]}
    for fit, app in (("F2", "F3"), ("F3", "F2")):
        c_f = np.quantile(dz_[fold_ == fit], 1 / 3)
        for zona in PILOTO:
            for dd in np.unique(dia_[(fold_ == app) & (zona_ == zona)]):
                s = (zona_ == zona) & (dia_ == dd)
                if s.sum() != 3:
                    continue
                cl = clase_dia(clase_lectura(dz_[s], c_f).tolist())
                ok = bool(sm_[s].any() == sw_[s].any())
                accd[cl][0] += ok
                accd[cl][1] += 1
    for k in (ALTA, MEDIA):
        a, n = accd[k]
        print(f"  {k:5s}: {100 * a / max(n, 1):5.1f} % (n = {n} zona·días)")

    # Haynes et al. (2023): SSRAT y prueba de descarte, por celda, lecturas de quema, zonas piloto
    hdr("1b. Diagnósticos de Haynes et al. (2023): celdas de las zonas piloto en lecturas de quema")
    m = np.zeros(Dsp.shape[1:], bool)
    for zona in PILOTO:
        r, c = caja(lats, lons, *ZONAS[zona])
        m[np.ix_(r, c)] = True
    Fm = ffwi(M[..., 0], M[..., 1], M[..., 2], M[..., 3])[quema][:, m].ravel()
    Fw = ffwi(Y[..., 0], Y[..., 1], Y[..., 2], Y[..., 3])[quema][:, m].ravel()
    sp = Dsp[quema][:, m].ravel()
    err = Fm - Fw
    print(f"SSRAT = dispersión media / RMSE = {np.sqrt((sp ** 2).mean()):.2f} / {np.sqrt((err ** 2).mean()):.2f} = "
          f"{np.sqrt((sp ** 2).mean()) / np.sqrt((err ** 2).mean()):.2f} (1 = bien calibrada; < 1 = las semillas "
          "subestiman el error: por eso se usan clases y no la dispersión como ± del pronóstico)")
    orden = np.argsort(sp)
    print("Prueba de descarte: RMSE del FFWI al quitar la fracción más dispersa")
    for f in (0.0, 0.1, 0.2, 0.33, 0.5):
        keep = orden[: int(len(orden) * (1 - f))]
        print(f"  descartar {int(100 * f):2d} % → RMSE {np.sqrt((err[keep] ** 2).mean()):5.2f}")

    # ---------------------------------------------------------------- 2. temporada con los pesos del producto
    hdr("2. Julio–agosto de 2024 (test, sin WRF) · pesos del producto (models/f_t3c_s0..4.pt)")
    pct_alta_test = None
    try:
        import nucleo
        te = np.load(D.find("test.npz"))
        tt, _, Ps_te = nucleo.predecir(te["X"], te["times"].astype(str), contexto="data", por_semilla=True)
        Dte = dispersion_ffwi(Ps_te)
        hte = D.hora(tt)
        qte = np.isin(hte, HORAS_QUEMA_UTC)
        vals = []
        for zona in PILOTO:
            r, c = caja(lats, lons, *ZONAS[zona])
            vals.append(dispersion_zona(Dte, r, c)[qte])
        vals = np.concatenate(vals)
        pct_alta_test = float(100 * (vals < corte).mean())
        print(f"Lecturas de quema: {len(vals)}. Dispersión de zona: mediana {np.median(vals):.2f}, "
              f"p10 {np.quantile(vals, .1):.2f}, p90 {np.quantile(vals, .9):.2f} (junio: mediana {np.median(dz_):.2f}).")
        print(f"Con el corte de junio, {pct_alta_test:.1f} % de las lecturas de jul–ago quedan en «alta» (junio: 33.3 %).")
    except Exception as e:  # noqa: BLE001  (sin pesos o sin torch: se informa y se sigue)
        print(f"No se pudo correr el núcleo: {type(e).__name__}: {e}")

    out = {
        "regla": "app/confianza.py",
        "corte_dispersion_ffwi": round(corte, 4),
        "acierto_lectura": {k: {"acierto_pct": round(100 * a / n, 1), "n": n} for k, (a, n) in acc2.items()},
        "acierto_dia": {k: {"acierto_pct": round(100 * a / max(n, 1), 1), "n": n} for k, (a, n) in accd.items()},
        "acierto_sin_confianza_pct": round(100 * float(ok_.mean()), 1),
        "pct_alta_temporada_jul_ago": None if pct_alta_test is None else round(pct_alta_test, 1),
        "medido_en": "junio de 2024 (F2 + F3), zonas piloto, lecturas de 10, 13 y 16 h de Lima, contra el WRF; "
                     "acierto por clase con el corte de una quincena aplicado en la otra",
        "fuente": "experiments/p7_confianza_cortes.py -> experiments/logs/p7_confianza_cortes.txt",
        "generado": date.today().isoformat(),
    }
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"\nEscrito {os.path.relpath(SALIDA, RAIZ)}")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
