"""Recetas de los miembros de una submission final (#44 o #45): peso por variable, archivo de test y argumentos de
entrenamiento leídos del log de cada miembro (experiments/oof/*_log.txt), como diferencias con la receta de t3c.
Uso: python experiments/recetas_final.py 45 > docs/modelo/RECETAS_FINAL.md"""
import ast, glob, json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
OOF = os.path.join(AQUI, "oof")


def args_de_log(ruta):
    with open(ruta, encoding="utf-8", errors="replace") as f:
        for linea in f:
            m = re.search(r"(\{'feats'.*\})", linea)
            if m:
                try:
                    return ast.literal_eval(m.group(1))
                except Exception:
                    return None
    return None


def buscar_log(test):
    base = os.path.basename(test).replace(".npz", "")
    raiz = re.sub(r"_test(_m)?$", "", base)
    cands = [f"{raiz}_log.txt", f"{raiz}_s0_log.txt", f"{raiz}_s0_test_log.txt"]
    cands += [os.path.basename(p) for p in sorted(glob.glob(os.path.join(OOF, f"{raiz}_s*_log.txt")))]
    for c in cands:
        if os.path.exists(os.path.join(OOF, c)):
            return c
    return None


def main(n):
    g = json.load(open(os.path.join(AQUI, "..", "submissions", f"sub_{n}_mezcla_global.json"), encoding="utf-8"))
    ref = args_de_log(os.path.join(OOF, "f_t3c_sol_log.txt")) or {}
    ignorar = {"semillas", "nombre", "ridge", "folds", "final", "cada"}
    print(f"# Recetas de los miembros de la submission #{n}\n")
    print("Generado con `python experiments/recetas_final.py " + str(n) + "`. Pesos: mezcla global por variable "
          f"(`submissions/sub_{n}_mezcla_global.json`, CV {g['cv']:.4f}). Argumentos: diferencias con la receta de t3c "
          "(`--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --epocas 25 --gfs17 16 --feats "
          "gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo`), leídas del log de entrenamiento del miembro. "
          "Todos se entrenan con `experiments/m7_unet_residual.py --final` salvo los núcleos lineales `nh24*` "
          "(`experiments/m12_nucleo_horas24.py`, CPU).\n")
    print("| Miembro | RH | T | U | V | Test | Log | Diferencias con t3c |")
    print("|---|---|---|---|---|---|---|---|")
    for m in g["modelos"]:
        nombre, rutas = m.split("=", 1)
        test = rutas.split(":")[1]
        w = [g["pesos"][v].get(nombre, 0) for v in ("RH", "T", "U", "V")]
        log = buscar_log(test)
        a = args_de_log(os.path.join(OOF, log)) if log else None
        if a:
            neutro = {"dann_objetivo": "test", "cmixup_alfa": 2.0, "pseudo_peso": 1.0, "vit_fichas": "18,10", "rn_escala": 2,
                      "horas_centro": 3.0, "lr_enc": 1.0, "rn_dec": "unet", "rn_pesos": "tv", "sr_canales": 64, "sr_bloques": 16}
            norm = lambda v: ",".join(v) if isinstance(v, (tuple, list)) else v
            dif = {k: v for k, v in a.items() if k not in ignorar and
                   (norm(ref.get(k)) != norm(v) if k in ref else v not in (0, 0.0, "", False, None) and neutro.get(k) != v)}
            txt = ", ".join(f"{k}={v}" for k, v in dif.items()) or "igual a t3c"
        else:
            txt = "sin log de m7 (ver `docs/modelo/registor.md`)"
        print(f"| `{nombre}` | " + " | ".join(f"{x:.3f}" if x else "·" for x in w) + f" | `{test}` | `{log or '—'}` | {txt} |")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "45")
