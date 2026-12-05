#!/bin/bash
# Final de nhw_lc4 (it. 94) y la 107 (nhw_vesp_lc4); después 103 y 104. Uso: PY=.venv/Scripts/python bash experiments/colas/cola_nhw.sh
cd "$(dirname "$0")/../.." || exit 1
P=${PY:-.venv/bin/python}; S=experiments/m7_unet_residual.py; L=experiments/oof
until grep -q FIN_COLA_AN_VESP $L/cola_an_vesp.out 2>/dev/null; do read -t 30 < /dev/zero 2>/dev/null || true; done
F="--feats gfs_ventana,dem,hora,dem_desc,viento_relieve,dem_abrigo --coords --wd 0.05 --drop 0.3 --ema 0.999 --static 8 --gfs17 16 --epocas 25 --lc 4 --sobre ridge --ridge-in"
corre () { echo "$(date +%H:%M) inicia $1"; $P $S $F "${@:2}" --nombre $1 > $L/$1_log.txt 2>&1; grep -E "^F[123]|Error|Traceback|Guardado" $L/$1_log.txt | cut -c1-220; }
B="3=oof/h0006x3.npz,oof/h0006x3_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz --nuevo lc4=oof/t3c_lc4.npz,oof/k_t3c_lc4_f1.npz --nuevo vesp_lc4=oof/k_vesp_lc4_m.npz,oof/k_vesp_lc4_f1_m.npz --nuevo an_lc4=oof/an_lc4.npz,oof/an_lc4_f1.npz --nuevo nh24w=oof/nh24w25.npz,oof/nh24w25_f1.npz --nuevo nh24vw=oof/nh24vw.npz,oof/nh24vw_f1.npz --nuevo nh24k6w=oof/nh24k6w.npz,oof/nh24k6w_f1.npz --nuevo nhw_lc4=oof/nhw_lc4.npz,oof/nhw_lc4_f1.npz"
corre nhw_lc4_fin --ridge oof/nhw25_24h.npz --folds "" --final --semillas 0,1,2,3,4
corre nhw_vesp_lc4 --ridge oof/nhw25_24h.npz --vars U,V --folds F2,F3 --semillas 0,1,2
corre nhw_vesp_lc4_f1 --ridge oof/nhw25_24h.npz --vars U,V --folds F1 --semillas 0,1,2
$P experiments/hacer_uv.py oof/nhw_vesp_lc4.npz oof/t3c_5s.npz oof/nhw_vesp_lc4_m.npz; $P experiments/hacer_uv.py oof/nhw_vesp_lc4_f1.npz oof/s_t3c_f1.npz oof/nhw_vesp_lc4_f1_m.npz
$P experiments/b7_especialistas_hora.py $B --nuevo nhw_vesp=oof/nhw_vesp_lc4_m.npz,oof/nhw_vesp_lc4_f1_m.npz 2>&1 | grep -v Warning | tee $L/nhw_vesp_regla.txt
echo "$(date +%H:%M) FIN_NHW_VESP"
for par in "an_rht_lc4:oof/analogos_v2_24h.npz:RH,T:rht" "rw_vesp_lc4:oof/ridge_M1w_24h.npz:U,V:uv"; do
  IFS=: read n r v m <<< "$par"
  corre $n --ridge $r --vars $v --folds F2,F3 --semillas 0,1,2
  corre ${n}_f1 --ridge $r --vars $v --folds F1 --semillas 0,1,2
  $P experiments/hacer_uv.py oof/$n.npz oof/t3c_5s.npz oof/${n}_m.npz $m; $P experiments/hacer_uv.py oof/${n}_f1.npz oof/s_t3c_f1.npz oof/${n}_f1_m.npz $m
  $P experiments/b7_especialistas_hora.py $B --nuevo $n=oof/${n}_m.npz,oof/${n}_f1_m.npz 2>&1 | grep -v Warning | tee $L/${n}_regla.txt
done
echo "$(date +%H:%M) FIN_COLA_NHW"
