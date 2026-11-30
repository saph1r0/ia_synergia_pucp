"""SynergIA · trabajo en la GPU de Kaggle lanzado desde la terminal (experiments/kaggle_lanzar.sh).
Clona la rama, corre los TRABAJOS pedidos con las semillas en paralelo (experiments/paralelo.py) y deja en
/kaggle/working los .npz y los logs. `kaggle_lanzar.sh` reemplaza __TRABAJOS__ y __RAMA__ al subirlo."""
import glob
import os
import shutil
import subprocess
import sys
import time

TRABAJOS_PEDIDOS = "__TRABAJOS__".split(",")
RAMA = "__RAMA__"
POR_GPU = 3

F = "--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo"
G0 = f"--sobre gfs --static 8 --coords --wd 0.05 --drop 0.3 --ema 0.999 --gfs17 16 {F} --epocas 25 --rapido"
CV = "--folds F2,F3 --semillas 0,1,2"
FIN5 = "--folds F2,F3 --final --semillas 0,1,2,3,4"
TRABAJOS = {
    # cribado del plan v3 (todos con --rapido; la base se corre igual para que el pareo sea en la misma máquina)
    "k_base":  f"{G0} {CV}",
    "k_pglob": f"{G0} --perdida-global {CV}",
    "k_npix":  f"{G0} --norm-pixel {CV}",
    "k_swa":   f"{G0} --swa 5 --swa-lr 0.3 {CV}",
    "k_humo":  f"{G0} --folds F3 --semillas 0,1 --epocas 2 --cada 1",
    # B2 (proxy en F3): pasos del final (184/época × 25) frente a los de F3 (161 × 25)
    "k_pasos_final": f"{G0} --folds F3 --semillas 0,1,2 --pasos 4600",
    # extensión declarada de pglob (quedó en +0.0017 con 3 semillas): semillas 3 y 4 de la base y de pglob
    "k_base_34":  f"{G0} --folds F2,F3 --semillas 3,4",
    "k_pglob_34": f"{G0} --perdida-global --folds F2,F3 --semillas 3,4",
    # miembros de la mezcla con el final corregido (B2: 4025 pasos = 161 × 25, los de F3)
    "f_t3c":  f"{G0} --folds F2,F3 --final --semillas 0,1,2,3,4 --pasos-final 4025",
    "f_vesp": f"{G0} --vars U,V --folds F2,F3 --final --semillas 0,1,2,3,4 --pasos-final 4025",
    "f_rht":  f"{G0} --vars RH,T --folds F2,F3 --final --semillas 0,1,2,3,4 --pasos-final 4025",
    "f_t3c_pg":  f"{G0} --perdida-global --folds F2,F3 --final --semillas 0,1,2,3,4 --pasos-final 4025",
    "f_vesp_pg": f"{G0} --perdida-global --vars U,V --folds F2,F3 --final --semillas 0,1,2,3,4 --pasos-final 4025",
    "f_rht_pg":  f"{G0} --perdida-global --vars RH,T --folds F2,F3 --final --semillas 0,1,2,3,4 --pasos-final 4025",
}
for k in [k for k in os.environ.get("TRABAJOS_EXTRA", "").split(";") if "=" in k]:   # nombre=flags
    TRABAJOS[k.split("=", 1)[0]] = k.split("=", 1)[1]


def sh(cmd):
    print("$", cmd, flush=True)
    return subprocess.run(cmd, shell=True).returncode


sh("nvidia-smi --query-gpu=name,memory.total --format=csv")
REPO = "/tmp/ia_synergia_pucp"
# El repo de GitHub es privado: el código llega como dataset privado de Kaggle (synergia-codigo), que
# kaggle_lanzar.sh actualiza con los .py de la rama antes de lanzar. Si no está, se intenta clonar.
src = glob.glob("/kaggle/input/**/m7_unet_residual.py", recursive=True)
if src:
    os.makedirs(f"{REPO}/experiments", exist_ok=True)
    for f in glob.glob(os.path.join(os.path.dirname(src[0]), "*")):
        shutil.copy(f, f"{REPO}/experiments/")
    print("código del dataset:", os.path.dirname(src[0]), open(f"{REPO}/experiments/VERSION.txt").read()
          if os.path.exists(f"{REPO}/experiments/VERSION.txt") else "", flush=True)
elif not os.path.isdir(REPO):
    assert sh(f"git clone -q -b {RAMA} --depth 1 https://github.com/saph1r0/ia_synergia_pucp {REPO}") == 0
os.chdir(REPO)
os.makedirs("experiments/oof", exist_ok=True); os.makedirs("models", exist_ok=True)
print("data:", sorted(glob.glob("/kaggle/input/**/train.npz", recursive=True)), flush=True)
for t in TRABAJOS_PEDIDOS:
    t0 = time.time()
    flags = TRABAJOS[t]
    rc = sh(f"{sys.executable} experiments/paralelo.py --por-gpu {POR_GPU} -- {flags} --nombre {t}")
    print(f"== {t}: código {rc} · {time.time() - t0:.0f}s", flush=True)
    for r in glob.glob(f"experiments/oof/{t}*"):
        shutil.copy(r, "/kaggle/working/")
    for r in glob.glob(f"models/{t}_s*.pt"):
        shutil.copy(r, "/kaggle/working/")
print("FIN", flush=True)
