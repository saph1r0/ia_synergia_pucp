/* Íconos dibujados (los mismos de prototipo/comun.js): un solo trazo de 2.2 px. Se guardan como texto SVG y se
 convierten una vez en atributos de React + contenido interno. */
const P = 'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"';
export const ICON = {
  fuego: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 22c4 0 7-2.8 7-6.8 0-3.6-2.4-5.6-3.6-8.4-.6 2-1.6 3-2.8 3.4C13 7 12 4.4 9.4 2c.2 3.6-1.6 5.4-3 7.2C5.3 10.6 5 12.4 5 15.2 5 19.2 8 22 12 22z"/></svg>`,
  bien: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="9.5"/><path d="M7.5 12.3l3 3 6-6.2"/></svg>`,
  reloj: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="13" r="8.5"/><path d="M12 8.5V13l3 2M9.5 2.5h5"/></svg>`,
  parlante: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 010 6M18 6.5a7.5 7.5 0 010 11"/></svg>`,
  pregunta: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="9.5"/><path d="M9.4 9.4a2.7 2.7 0 115.2 1c-.6 1.1-2.6 1.6-2.6 3.3"/><path d="M12 17.2v.1"/></svg>`,
  compartir: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 15V3.5M7.5 8L12 3.5 16.5 8"/><path d="M5 12.5V20h14v-7.5"/></svg>`,
  idioma: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 6h10M9 4v2M6.5 6c0 4 2.5 7 6 8.5M11.5 6c-.5 4-3.5 7.5-7.5 9"/><path d="M13 20l3.5-8 3.5 8M14.3 17.2h4.4"/></svg>`,
  casa: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 11l8-6.5 8 6.5"/><path d="M6 9.5V20h12V9.5"/><path d="M10 20v-5h4v5"/></svg>`,
  sello: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M9 3.5h6v4.5l-1.5 3h-3L9 8z"/><path d="M5 14.5h14v3H5zM6.5 20.5h11"/></svg>`,
  mapa: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M3.5 6.5l5.5-2.5 6 2.5 5.5-2.5v13.5l-5.5 2.5-6-2.5-5.5 2.5z"/><path d="M9 4v13.5M15 6.5V20"/></svg>`,
  flecha: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M9 5l7 7-7 7"/></svg>`,
  pieza: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><rect x="6" y="6" width="12" height="12"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/></svg>`,
  prueba: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>`,
  ojo: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>`,
  acierto: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1" fill="currentColor"/></svg>`,
  cuadros: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M3 19l5.5-9 3.5 5 2.5-3.5L21 19z"/><path d="M3 4h18M3 4v4M9 4v4M15 4v4M21 4v4"/></svg>`,
  ubicacion: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 21.5s-7-6.3-7-12a7 7 0 0114 0c0 5.7-7 12-7 12z"/><circle cx="12" cy="9.5" r="2.6"/></svg>`,
  buscar: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>`,
  manana: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M6.5 17a5.5 5.5 0 0111 0"/><path d="M2.5 20.5h19M12 7.5v2.5M5.3 10.3l1.8 1.8M18.7 10.3l-1.8 1.8"/></svg>`,
  tarde: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg>`,
  noche: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M19.5 14.5A8 8 0 019.5 4.5a8 8 0 1010 10z"/></svg>`,
  play: `<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M7 4.5v15l12.5-7.5z"/></svg>`,
  pausa: `<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M6.5 4.5h4v15h-4zM13.5 4.5h4v15h-4z"/></svg>`,
};
/* Símbolo de marca: medidor de peligro de 2 segmentos (hueco = sin señal elevada, lleno = tarde peligrosa). Un solo color: currentColor. */
ICON.medidor = `<svg class="medidor" viewBox="0 0 48 30" aria-hidden="true"><path d="M2 26A22 22 0 0 1 20.18 4.33L21.92 14.18A12 12 0 0 0 12 26Z" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M27.82 4.33A22 22 0 0 1 46 26L36 26A12 12 0 0 0 26.08 14.18Z" fill="currentColor"/><path d="M24 26L32.2 19.1" stroke="currentColor" stroke-width="3.2" stroke-linecap="square"/><circle cx="24" cy="26" r="3.4" fill="currentColor"/></svg>`;


const IC_EXTRA = {
  rastrojo: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M3 20.5h18"/><path d="M12 20.5V11"/><path d="M12 14c-3.6 0-6-2.2-6.5-6 3.6 0 6 2.2 6.5 6zM12 11.5c.4-3.6 2.8-6 6.5-6-.4 3.6-2.8 6-6.5 6z"/></svg>`,
  cortafuego: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><rect x="4" y="4" width="16" height="16" rx="2" stroke-dasharray="3.2 2.6"/><path d="M12 15.5c1.7 0 3-1.2 3-2.9 0-1.5-1-2.4-1.5-3.6-.3.9-.7 1.3-1.2 1.4-.2-1.3-.6-2.4-1.7-3.4.1 1.5-.7 2.3-1.3 3-.5.6-.6 1.4-.6 2.6 0 1.7 1.3 2.9 3.3 2.9z"/></svg>`,
  agua: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 3s6 6.6 6 11a6 6 0 01-12 0c0-4.4 6-11 6-11z"/></svg>`,
  imprimir: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M7 8.5V3.5h10v5"/><rect x="3.5" y="8.5" width="17" height="8" rx="2"/><path d="M7 14h10v6.5H7z"/></svg>`,
  bajar: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 3.5V15M7.5 10.5L12 15l4.5-4.5"/><path d="M4.5 19.5h15"/></svg>`,
  lapiz: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 20l1-4.5L15.5 5a2.1 2.1 0 013 3L8 18.5z"/><path d="M13.5 7l3 3"/></svg>`,
  telefono: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><rect x="6.5" y="2.5" width="11" height="19" rx="2.6"/><path d="M10.5 5.5h3"/></svg>`,
  sms: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 5.5h16v11H9.5L5 20v-3.5H4z"/><path d="M8 11h.01M12 11h.01M16 11h.01"/></svg>`,
  chat: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 3.5a8.5 8.5 0 00-7.4 12.7L3.5 20.5l4.4-1.1A8.5 8.5 0 1012 3.5z"/><path d="M9 9.2c0 3 2.6 5.6 5.8 5.8l1-1.3-1.9-1-.9.9a4 4 0 01-2.5-2.5l.9-.9-1-1.9z"/></svg>`,
  app: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><rect x="6.5" y="2.5" width="11" height="19" rx="2.6"/><path d="M10 18.5h4"/><path d="M12 13.5c1.6 0 2.7-1.1 2.7-2.6 0-1.4-.9-2.2-1.4-3.3-.3.8-.6 1.2-1.1 1.3-.2-1.2-.6-2.1-1.6-3 .1 1.4-.6 2.1-1.2 2.8-.4.6-.5 1.2-.5 2.2 0 1.5 1.1 2.6 3.1 2.6z"/></svg>`,
  enviar: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M21 3.5L3 10.8l7 2.7 2.7 7z"/><path d="M21 3.5l-11 10"/></svg>`,
  alerta: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 3.5L2.5 20h19z"/><path d="M12 10v4.5M12 17.4h.01"/></svg>`,
  actualizar: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M20 12a8 8 0 01-14.3 4.9M4 12a8 8 0 0114.3-4.9"/><path d="M18.5 3v4.2h-4.2M5.5 21v-4.2h4.2"/></svg>`,
  laptop: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><rect x="4.5" y="5" width="15" height="10.5" rx="1.4"/><path d="M2 18.5h20"/></svg>`,
};
Object.assign(ICON, IC_EXTRA);

const CAMEL = n => n === "class" ? "className" : n.startsWith("aria-") ? n : n.replace(/-([a-z])/g, (_, c) => c.toUpperCase());
const PIEZAS = {};
for (const [k, s] of Object.entries(ICON)) {
  const m = s.match(/^<svg([^>]*)>([\s\S]*)<\/svg>$/);
  const attrs = {};
  for (const [, n, v] of m[1].matchAll(/([\w:-]+)="([^"]*)"/g)) attrs[CAMEL(n)] = v;
  PIEZAS[k] = { attrs, html: m[2] };
}
/* <Icono n="fuego" /> */
export function Icono({ n, className }) {
  const p = PIEZAS[n];
  if (!p) return null;
  return <svg {...p.attrs} className={[p.attrs.className, className].filter(Boolean).join(" ") || undefined} dangerouslySetInnerHTML={{ __html: p.html }} />;
}
/* Marca de nivel: cuadro hueco (verde) o lleno (ámbar, rojo). Siempre va con su palabra. */
export const Marca = ({ n, extra = "" }) => <i className={`mk n${n}${extra ? " " + extra : ""}`} aria-hidden="true" />;
