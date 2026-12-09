# Configuración tipo #24 para el juez b7 (it. 183+, cuarta tanda): mezcla global del #20 + lc4, vesp_lc4, an_lc4 (5 semillas),
# núcleos nh24w25, nh24vw, nh24k6w; 00 UTC con n00; 03 UTC con α del promedio h0006x3. Sin α común (#25/#26 no se trasladaron).
# Uso: source experiments/colas/paquete_24.inc; $P experiments/b7_especialistas_hora.py $B24 [--nuevo x=...]
P=${PY:-.venv/Scripts/python}; L=experiments/oof
B24="3=oof/h0006x3.npz,oof/h0006x3_f1.npz --solo-alfa --mas00 oof/n00.npz,oof/n00_f1.npz --nuevo lc4=oof/t3c_lc4_5s.npz,oof/t3c_lc4_5s_f1.npz --nuevo vesp_lc4=oof/vesp_lc4_5s_m.npz,oof/vesp_lc4_5s_f1_m.npz --nuevo an_lc4=oof/an_lc4_5s.npz,oof/an_lc4_5s_f1.npz --nuevo nh24w=oof/nh24w25.npz,oof/nh24w25_f1.npz --nuevo nh24vw=oof/nh24vw.npz,oof/nh24vw_f1.npz --nuevo nh24k6w=oof/nh24k6w.npz,oof/nh24k6w_f1.npz"
NHW="--nuevo nhw_lc4=oof/nhw_lc4_5s.npz,oof/nhw_lc4_5s_f1.npz"
export PYTHONUTF8=1
