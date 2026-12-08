/* Datos del contraste con el paper (prototipo/datos/paper.js, 2.2 MB, generado por experiments/p7_contraste_paper.py).
   Se descarga aparte y solo cuando una vista lo pide. */
import { useEffect, useState } from "react";
let P = null, promesa = null;
export function cargarPaper() {
  if (P) return Promise.resolve(P);
  if (!promesa) promesa = import("virtual:paper").then(m => (P = m.default), e => { promesa = null; throw e; });
  return promesa;
}
export const paperListo = () => P;
/* Hook: null mientras llega; { error } si no se pudo */
export function usePaper(pedir = true) {
  const [p, setP] = useState(P);
  useEffect(() => { if (!pedir || P) { if (P) setP(P); return; } let vivo = true; cargarPaper().then(x => vivo && setP(x), () => vivo && setP({ error: true })); return () => { vivo = false; }; }, [pedir]);
  return p;
}
