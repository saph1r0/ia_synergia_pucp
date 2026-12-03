#!/bin/bash
# (Mauricio) Renombrada a cola_r_mau.sh en el merge: colas/cola_r.sh es la de Angelo (I5). El resultado de I4 con λ = 1 ya está en registor.md.
# Cola R (I4 de propuestas_sub10.md): pesos de la mezcla del #9 ajustados con el juez ponderado al test (IWCV).
# Solo CPU, minutos. Cada corrida imprime la mezcla sin IW y con IW, ambas con el juez normal y con el ponderado.
P=.venv/bin/python; S=experiments/m10_ensamble.py; L=experiments/oof
M9="t3c=oof/t3c_5s.npz:oof/t3c_10s_test.npz b3=oof/b3_gfs17.npz:oof/b3_final_test.npz u3=oof/t3a_5s.npz:oof/t3a_final_test.npz u2=oof/unet_ema_5s_full.npz vesp=oof/f_vesp_uv5.npz:oof/vesp_10s_uv_test.npz rht=oof/rht_5s_only.npz:oof/rht_10s_only_test.npz"
for lam in 0.5 1; do
  echo "$(date +%H:%M) --iw $lam"
  $P $S $M9 --iw $lam > $L/r_iw${lam}_log.txt 2>&1
  grep -E "ENSAMBLE|I4|Error|Traceback" $L/r_iw${lam}_log.txt
done
# Si pasa el criterio de registor.md (cola R), el CSV #10 sale con el λ elegido:
#   $P $S $M9 --iw <λ> --csv submissions/sub_10_9_con_iw.csv
echo "$(date +%H:%M) COLA_R_TERMINADA"
