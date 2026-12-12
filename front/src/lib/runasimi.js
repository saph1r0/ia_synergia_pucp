/* Quechua de Áncash: plantillas que tradujo y validó un hablante (app/plantillas/runasimi.json, GET /api/runasimi).
   El aviso siempre dice lo mismo; solo cambian el distrito, el día y las horas, y aquí se completan.
   Si falta una frase o quien la validó, completo = false y la interfaz dice «pronto»: nunca quechua a medias
   ni traducción automática. El castellano es la prioridad: el quechua va debajo y solo si la persona lo pide.
   12-dic: mientras no haya hablante, se muestran palabras clave traducidas con Google Translate (rs.claves) y la
   municipalidad puede pasar su mensaje a quechua (traducirQu). Siempre con el rótulo «traducción automática, por validar». */
import { useEffect, useState } from "react";
import * as NW from "./nw.js";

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

const q = (d, k) => d.frases[k].qu;
const llenar = (t, v) => t.replace(/\{(zona|dia|horas)\}/g, (_, k) => v[k]);
const lista = (d, xs) => NW.yLista(xs, q(d, "y"));
/* Horas agrupadas por mañana y tarde: «10 de la mañana, 1 y 4 de la tarde» con las palabras del hablante */
export function horasQu(d, hs) {
  hs = hs.map(x => typeof x === "number" ? x : x.h);
  return [hs.filter(h => h < 12), hs.filter(h => h >= 12).map(h => h % 12 || 12)]
    .map((g, k) => g.length ? `${lista(d, g.map(String))} ${q(d, k ? "tarde" : "manana")}` : "").filter(Boolean).join(", ");
}
/* El aviso armado, o null si la plantilla no está completa. hs: horas con peligro (o las leídas, si no hay peligro). */
export function avisoQu(d, { zonas, fecha, hs, peligro }) {
  if (!d?.completo) return null;
  const v = { zona: lista(d, zonas), dia: q(d, NW.sinTildes(NW.diaSemana(fecha))), horas: horasQu(d, hs) };
  return peligro
    ? { nivel: q(d, "nivel_peligro"), frase: llenar(q(d, "frase_peligro"), v), evitar: q(d, "evitar"), alternativa: q(d, "alternativa"), nunca: q(d, "nunca_solo") }
    : { nivel: q(d, "nivel_sin"), frase: llenar(q(d, "frase_sin"), v), alternativa: q(d, "alternativa"), nunca: q(d, "nunca_solo") };
}
/* Las partes del aviso en el orden en que se leen; la primera es el nivel. Mi zona, el Parte y el audio usan esta lista. */
export const partesQu = a => a ? [a.nivel, a.frase, a.evitar, a.alternativa, a.nunca].filter(Boolean) : [];
export const textoQu = a => partesQu(a).join(" ");

/* Palabras clave del aviso en quechua (Google Translate, por validar). peligro: qué lista mostrar. */
const CLAVES_PELIGRO = ["peligro", "escapa", "evitar", "rastrojo", "cortafuego", "nunca_solo"];
const CLAVES_SIN = ["sin_peligro", "agua", "cortafuego", "nunca_solo"];
export function clavesQu(d, peligro) {
  const l = d?.claves?.lista;
  if (!l) return [];
  return (peligro === undefined ? Object.keys(l) : peligro ? CLAVES_PELIGRO : CLAVES_SIN).filter(k => l[k]?.qu).map(k => ({ k, ...l[k] }));
}
/* El texto de la municipalidad pasado a quechua por el servidor (POST /api/traducir → Google Translate) */
export async function traducirQu(texto) {
  const r = await fetch("/api/traducir", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ texto }) });
  const b = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof b.detail === "string" ? b.detail : "El servidor no pudo traducir el texto.");
  return b;
}
