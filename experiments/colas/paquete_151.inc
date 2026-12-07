# Paquete vigente (it. 151, +0.008020 en 46 días sobre el #20): argumentos del juez b7_especialistas_hora.py.
# Uso: source experiments/colas/paquete_151.inc; $P experiments/b7_especialistas_hora.py $B
P=${PY:-.venv/Scripts/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25 --lc 4 --sobre ridge --ridge-in"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $F "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-220; }
B="3=oof/h0006x5nhw5s.npz,oof/h0006x5nhw5s_f1.npz 9=oof/h0612nhw.npz,oof/h0612nhw_f1.npz 12=oof/h0914nhw.npz,oof/h0914nhw_f1.npz 18=oof/k_h1521nhw.npz,oof/k_h1521nhw_f1.npz 21=oof/h1823nhw_l.npz,oof/h1823nhw_l_f1.npz --alfa-comun 9,12,18,21 --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz --nuevo lc4=oof/t3c_lc4_5s.npz,oof/t3c_lc4_5s_f1.npz --nuevo vesp_lc4=oof/vesp_lc4_5s_m.npz,oof/vesp_lc4_5s_f1_m.npz --nuevo an_lc4=oof/an_lc4_5s.npz,oof/an_lc4_5s_f1.npz --nuevo nh24w=oof/nh24w25.npz,oof/nh24w25_f1.npz --nuevo nh24vw=oof/nh24vw.npz,oof/nh24vw_f1.npz --nuevo nh24k6w=oof/nh24k6w.npz,oof/nh24k6w_f1.npz --nuevo nhw_lc4=oof/nhw_lc4_5s.npz,oof/nhw_lc4_5s_f1.npz"
export PYTHONUTF8=1
