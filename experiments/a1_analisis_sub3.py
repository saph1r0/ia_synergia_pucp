"""Análisis de vulnerabilidades del modelo de la sub #3 (T3a, 5 semillas) frente a la sub #2, con OOF de F2 y F3.
Uso: python experiments/a1_analisis_sub3.py  (requiere oof/t3a_5s.npz, oof/unet_ema_5s.npz y oof/t3a_final_test.npz)
"""
import sys; sys.path.insert(0,"experiments"); import numpy as np, pandas as pd, datos as D
d=D.cargar(); f={x["nombre"]:x["val_eval"] for x in D.folds()}
A=np.load("experiments/oof/t3a_5s.npz"); B=np.load("experiments/oof/unet_ema_5s.npz")
idx=np.concatenate([f["F2"],f["F3"]]); fold=np.array(["F2"]*len(f["F2"])+["F3"]*len(f["F3"]))
def al(o,key="oof_P"): p={k:i for i,k in enumerate(o["oof_idx"].tolist())}; return o[key][[p[i] for i in idx]]
P=D.recorte_fisico(al(A)); Q=D.recorte_fisico(al(B)); Y=d["Ytr"][idx]; t=d["ttr"][idx]; h=D.hora(t)
ch=D.catalogo_horas(); ch=ch[ch.conjunto=="train"].set_index("idx").loc[idx]; cp=D.catalogo_pixeles()
L=lambda E: np.sqrt((E**2).mean())
print("== 1. pérdida rmse/c por variable  T3a vs sub2")
for k,v in enumerate(D.VARS): print(f"  {v}: {L(P[...,k]-Y[...,k])/D.CONST[k]:.3f} vs {L(Q[...,k]-Y[...,k])/D.CONST[k]:.3f}")
print("== 2. sesgo medio por fold (RH,T,U,V)")
for k in ["F2","F3"]: m=fold==k; print(" ",k,"T3a",(P[m]-Y[m]).mean((0,1,2)).round(3).tolist(),"| sub2",(Q[m]-Y[m]).mean((0,1,2)).round(3).tolist())
print("== 3. calibración: pendiente de Y sobre P (1 = calibrado; >1 = el modelo se queda corto) por variable, cruzado")
for k,v in enumerate(D.VARS):
    s=[]
    for a,b in [("F2","F3"),("F3","F2")]:
        ma,mb=fold==a,fold==b; x=P[ma][...,k].ravel(); y=Y[ma][...,k].ravel(); c=np.polyfit(x,y,1)
        e0=L(P[mb][...,k]-Y[mb][...,k]); e1=L(np.polyval(c,P[mb][...,k])-Y[mb][...,k]); s.append((round(c[0],3),round((e0-e1)/D.CONST[k]/4,4)))
    print(f"  {v}: (pendiente, ganancia en score al aplicar en el otro fold) {s}")
print("== 4. score por hora UTC (T3a | sub2)")
for k in D.EVAL_H:
    m=h==k; sa=D.score(P[m],Y[m])["score_oficial"]; sb=D.score(Q[m],Y[m])["score_oficial"]; print(f"  {k:02d}: {sa:.3f} | {sb:.3f}")
print("== 5. score por vertiente y régimen de viento")
for col in ["vertiente"]:
    for g in ["este","oeste"]:
        mm=(cp[col]==g).to_numpy().reshape(70,35); sa=1-np.mean([L(P[:,mm][...,k]-Y[:,mm][...,k])/D.CONST[k] for k in range(4)]); sb=1-np.mean([L(Q[:,mm][...,k]-Y[:,mm][...,k])/D.CONST[k] for k in range(4)]); print(f"  {g}: {sa:.3f} | {sb:.3f}")
for g in ["calmo","moderado","fuerte"]:
    m=(ch.regimen_viento==g).to_numpy(); print(f"  viento {g} ({m.mean()*100:.0f}% val, test 53% fuerte): {D.score(P[m],Y[m])['score_oficial']:.3f} | {D.score(Q[m],Y[m])['score_oficial']:.3f}")
print("== 6. sesgo de velocidad por bins de velocidad real")
vy=np.hypot(Y[...,2],Y[...,3]); vp=np.hypot(P[...,2],P[...,3]); b=pd.cut(vy.ravel(),[0,2,4,6,8,10,40])
print(pd.DataFrame({"b":b,"s":(vp-vy).ravel()}).groupby("b",observed=True).s.mean().round(2).to_dict())
print("== 7. bordes: rmse viento medio por franja (fila 0=sur, col 0=oeste)")
E=np.sqrt(((P[...,2:]-Y[...,2:])**2).mean((0,3)))
print(f"  sur {E[:3].mean():.2f} | norte {E[-3:].mean():.2f} | oeste {E[:,:3].mean():.2f} | este {E[:,-3:].mean():.2f} | interior {E[5:-5,5:-5].mean():.2f}")
Et=np.sqrt(((P-Y)**2).mean((0)))/D.CONST; Eq=np.sqrt(((Q-Y)**2).mean(0))/D.CONST; dd=(Et-Eq).mean(-1)
print(f"  píxeles donde T3a empeora vs sub2: {(dd>0).mean()*100:.1f}% | peor empeora {dd.max():.3f} en fila/col {np.unravel_index(dd.argmax(),dd.shape)}")
print("== 8. deriva dentro de F3 (¿empeora hacia fines de junio?)")
m=fold=="F3"; dias=pd.to_datetime(t[m],format="%Y%m%d%H").day
for a,bb in [(16,20),(21,25),(26,30)]:
    mm=(dias>=a)&(dias<=bb); s=D.score(P[m][mm],Y[m][mm]); print(f"  {a}-{bb} jun: {s['score_oficial']:.3f} | sesgo RH {(P[m][mm][...,0]-Y[m][mm][...,0]).mean():+.2f}")
print("== 9. test: recortes físicos y dispersión entre semillas")
T=np.load("experiments/oof/t3a_final_test.npz")["test_P"]; lo,hi=d["Ytr"].min((0,1,2)),d["Ytr"].max((0,1,2))
print("  % valores fuera del rango del train antes del recorte (RH,T,U,V):",(((T<lo)|(T>hi)).mean((0,1,2))*100).round(3).tolist())
print("  RH test en 0 exacto:", round(float((D.recorte_fisico(T)[...,0]<=0.01).mean()*100),3),"% | en val:", round(float((P[...,0]<=0.01).mean()*100),3),"% | WRF train RH<1%:", round(float((d["Ytr"][...,0]<1).mean()*100),3),"%")
print("  T test media por mes vs GFS:", pd.Series(T[...,1].mean((1,2))).groupby(pd.to_datetime(d["tte"][np.load("experiments/oof/t3a_final_test.npz")["test_idx"]],format="%Y%m%d%H").month).mean().round(2).to_dict())
