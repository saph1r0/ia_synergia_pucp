/* Quechua de Áncash: plantillas que tradujo y validó un hablante (app/plantillas/runasimi.json, GET /api/runasimi).
   El aviso siempre dice lo mismo; solo cambian el distrito, el día y las horas, y aquí se completan.
   Si falta una frase o quien la validó, completo = false y la interfaz dice «pronto»: nunca quechua a medias
   ni traducción automática. El castellano es la prioridad: el quechua va debajo y solo si la persona lo pide. */
import { useEffect, useState } from "react";

let datos = null, pedido = null;
const oyentes = new Set();
export function recargarRunasimi() {
  if (!location.protocol.startsWith("http")) return Promise.resolve(null);
  pedido = fetch("/api/runasimi", { cache: "no-store" }).then(r => r.ok ? r.json() : null).catch(() => null)
    .then(d => { datos = d; oyentes.forEach(f => f(d)); return d; });
  return pedido;
}
export function useRunasimi() {
  const [d, setD] = useState(datos);
  useEffect(() => {
    oyentes.add(setD);
    if (!pedido) recargarRunasimi(); else pedido.then(setD);
    return () => oyentes.delete(setD);
  }, []);
  return d;
}

const diaDe = f => new Date(Date.UTC(+f.slice(0, 4), +f.slice(4, 6) - 1, +f.slice(6, 8))).getUTCDay();   // f: AAAAMMDD
const DIAS = ["domingo", "lunes", "martes", "miercoles", "jueves", "viernes", "sabado"];
const q = (d, k) => d.frases[k].qu;
const llenar = (t, v) => t.replace(/\{(zona|dia|horas)\}/g, (_, k) => v[k]);
function lista(d, xs) {
  return xs.length < 2 ? xs.join("") : `${xs.slice(0, -1).join(", ")} ${q(d, "y")} ${xs[xs.length - 1]}`;
}
/* Horas agrupadas por mañana y tarde: «10 de la mañana, 1 y 4 de la tarde» con las palabras del hablante */
export function horasQu(d, hs) {
  hs = hs.map(x => typeof x === "number" ? x : x.h);
  return [hs.filter(h => h < 12), hs.filter(h => h >= 12).map(h => h % 12 || 12)]
    .map((g, k) => g.length ? `${lista(d, g.map(String))} ${q(d, k ? "tarde" : "manana")}` : "").filter(Boolean).join(", ");
}
/* El aviso armado, o null si la plantilla no está completa. hs: horas con peligro (o las leídas, si no hay peligro). */
export function avisoQu(d, { zonas, fecha, hs, peligro }) {
  if (!d?.completo) return null;
  const v = { zona: lista(d, zonas), dia: q(d, DIAS[diaDe(fecha)]), horas: horasQu(d, hs) };
  return peligro
    ? { nivel: q(d, "nivel_peligro"), frase: llenar(q(d, "frase_peligro"), v), evitar: q(d, "evitar"), alternativa: q(d, "alternativa"), nunca: q(d, "nunca_solo") }
    : { nivel: q(d, "nivel_sin"), frase: llenar(q(d, "frase_sin"), v), alternativa: q(d, "alternativa"), nunca: q(d, "nunca_solo") };
}
export const textoQu = a => a ? [a.nivel, a.frase, a.evitar, a.alternativa, a.nunca].filter(Boolean).join(" ") : "";
