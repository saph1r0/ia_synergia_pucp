/* Nina Willay · lógica común de las cuatro vistas (porta prototipo/comun.js sin cambiar sus reglas).
   Dos orígenes de datos, siempre rotulados en pantalla:
   - Archivo 2024: prototipo/datos/semaforo.json (generado por experiments/p2_zonas_piloto.py).
   - Producto: si la página la sirve app/api.py, lee /api/aviso (GFS de Open-Meteo → núcleo rht + vesp → semáforo).
     Para una misma fecha manda la salida del producto. Si la API falla, se usa la última consulta guardada y se dice así (E14).
   Niveles: 0 verde, 1 ámbar, 2 rojo (FFWI, umbrales 20/40 sin calibrar: D2). Hora de Lima = UTC − 5. */
import D from "../../../prototipo/datos/semaforo.json";
export { D };
const DATOS_OK = !!(D && D.zonas);
const HORAS_DIA = [7, 10, 13, 16, 19];
const HORAS_QUEMA = [10, 13, 16];            // lecturas de la ventana de quema: las mismas que usa app/producto.py
const TEXTO_BAJO = "Sin señal elevada en estas lecturas";   // D1: predeterminado del backend; el plan decía «SIN PELIGRO» (decisión abierta)
const PILOTOS = [
  { zona: "Marcará", prov: "provincia de Carhuaz" },
  { zona: "Carhuaz", prov: "provincia de Carhuaz" },
  { zona: "Yungay", prov: "provincia de Yungay" },
];
const DIAS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"];
const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];

function aLima(tUtc) {
  const d = new Date(Date.UTC(+tUtc.slice(0, 4), +tUtc.slice(4, 6) - 1, +tUtc.slice(6, 8), +tUtc.slice(8, 10)) - 5 * 3600e3);
  const fecha = `${d.getUTCFullYear()}${String(d.getUTCMonth() + 1).padStart(2, "0")}${String(d.getUTCDate()).padStart(2, "0")}`;
  return { fecha, hora: d.getUTCHours() };
}
function fechaObj(f) { return new Date(Date.UTC(+f.slice(0, 4), +f.slice(4, 6) - 1, +f.slice(6, 8))); }
function fechaLarga(f) { const d = fechaObj(f); return `${DIAS[d.getUTCDay()]} ${d.getUTCDate()} de ${MESES[d.getUTCMonth()]} de ${d.getUTCFullYear()}`; }
function fechaSinAnio(f) { const d = fechaObj(f); return `${DIAS[d.getUTCDay()]} ${d.getUTCDate()} de ${MESES[d.getUTCMonth()]}`; }
function fechaCorta(f) { const d = fechaObj(f); return `${d.getUTCDate()} ${MESES[d.getUTCMonth()].slice(0, 3)}`; }
function diaSemana(f) { return DIAS[fechaObj(f).getUTCDay()]; }
function mesAnio(f) { const d = fechaObj(f); return `${MESES[d.getUTCMonth()]} ${d.getUTCFullYear()}`; }

/* ---------- Origen «producto»: avisos de app/api.py ---------- */
const API = { servidor: false, telegram: false, dias: {}, meta: {}, cache: null, error: null, auto: null };   // telegram: el servidor tiene el token del bot
const NIV = { verde: 0, ambar: 1, rojo: 2 };
const CLAVE_CACHE = "nina-willay-api-cache";
function cargarAvisos(avisos) {
  /* Reemplaza todo lo del producto de una vez: lo que se lee entre dos recargas nunca queda a medias */
  for (const k in API.dias) delete API.dias[k];
  for (const k in API.meta) delete API.meta[k];
  for (const k in cache) delete cache[k];
  avisos.forEach(a => {
    const f = a.fecha_lima.replace(/-/g, "");
    API.meta[f] = { fuente: a.fuente, modelo: a.modelo, fuera_de_temporada: !!a.fuera_de_temporada, latencia: a.latencia_s, pendientes: a.pendientes || [], textos: {}, senal: {} };
    Object.entries(a.distritos || {}).forEach(([z, v]) => {
      API.meta[f].textos[z] = v.texto; API.meta[f].senal[z] = v["horas_señal"] || [];
      const dz = (API.dias[z] = API.dias[z] || {}), dia = (dz[f] = {});
      (v.lecturas || []).forEach(l => { dia[+l.hora.slice(0, 2)] = { modelo: NIV[l.nivel], gfs: null, rh: l.rh, t: l.t_c, v: l.viento_kmh }; });
    });
  });
}
/* Pide la lista de fechas y cada aviso. Primero se descarga todo y solo al final se reemplaza lo que ya había,
   así que una recarga que falla deja los datos anteriores en pantalla (E14). Devuelve true si el servidor respondió. */
let esperaAuto = null;
/* El servidor calcula solo al arrancar y cada tarde (app/api.py). Mientras calcula, se pregunta solo /api/salud cada 20 s
   (no todos los avisos) y, cuando termina, se recarga todo una vez: el aviso nuevo aparece sin recargar la página.
   Un fallo de red no corta la espera. */
function esperarCalculo() {
  if (esperaAuto || !API.auto?.calculando) return;
  esperaAuto = setTimeout(async () => {
    esperaAuto = null;
    const s = await fetch("/api/salud", { cache: "no-store" }).then(r => r.ok ? r.json() : null).catch(() => null);
    if (s && !s.auto?.calculando) recargar(); else esperarCalculo();
  }, 20e3);
}
async function cargar() {
  try { return await cargarDelServidor(); } finally { esperarCalculo(); }
}
async function cargarDelServidor() {
  if (!location.protocol.startsWith("http")) return false;
  let r;
  try { r = await fetch("/api/salud", { cache: "no-store" }); }
  catch (e) { r = null; }
  if (r && r.status === 404) return false;               // servidor estático sin API: solo archivo 2024
  try {
    if (!r || !r.ok) throw new Error("API sin respuesta");
    const s = await r.json();
    const avisos = (await Promise.all((s.avisos_disponibles || []).map(f =>
      fetch("/api/aviso?fecha=" + f, { cache: "no-store" }).then(x => x.ok ? x.json() : null).catch(() => null)))).filter(Boolean);
    cargarAvisos(avisos);
    API.servidor = true; API.telegram = !!s.telegram; API.error = null; API.cache = null; API.auto = s.auto || null;
    try { localStorage.setItem(CLAVE_CACHE, JSON.stringify({ cuando: new Date().toISOString(), avisos })); } catch (e) {}
    return true;
  } catch (e) {
    API.error = "No hay conexión con el servidor de Nina Willay.";
    if (API.servidor) return false;                      // ya había datos frescos: se quedan, y la vista lo dice
    try {
      const c = JSON.parse(localStorage.getItem(CLAVE_CACHE));
      if (c && c.avisos) { cargarAvisos(c.avisos); API.cache = c.cuando; }
    } catch (e2) {}
    return false;
  }
}
export const preparado = cargar();
function listo(fn) { preparado.then(fn, fn); }

/* ---------- Recarga: un aviso nuevo aparece sin recargar la página ----------
   Las vistas se suscriben con useDatos() (lib/useDatos.js): cada recarga sube la versión y React vuelve a dibujar.
   Las demás pestañas y el aparato (un iframe es otra página) se enteran por un BroadcastChannel y recargan solas. */
let version = 0, enCurso = null;
const oyentes = new Set();
export const versionDatos = () => version;
export function suscribir(fn) { oyentes.add(fn); return () => oyentes.delete(fn); }
const canalDatos = typeof BroadcastChannel === "function" ? new BroadcastChannel("nina-willay-datos") : null;
export function recargar({ avisarOtras = true } = {}) {
  if (enCurso) return enCurso;                           // dos pedidos seguidos comparten la misma descarga
  enCurso = cargar().then(ok => {
    version++; oyentes.forEach(f => f());
    if (ok && avisarOtras && canalDatos) canalDatos.postMessage("recargar");
    return ok;
  }).finally(() => { enCurso = null; });
  return enCurso;
}
if (canalDatos) canalDatos.onmessage = e => { if (e.data === "recargar") recargar({ avisarOtras: false }); };

/* Por zona y día de Lima: { fecha: { hora: {gfs, modelo, rh, t, v} } }. origen "archivo" = solo datos/semaforo.js */
const cache = {};
function diasZona(zona, origen) {
  const k = zona + "|" + (origen || "");
  if (cache[k]) return cache[k];
  const out = {}, z = D.zonas[zona];
  if (z) z.temporada.t_utc.forEach((t, i) => {
    const { fecha, hora } = aLima(t), s = z.temporada;
    (out[fecha] = out[fecha] || {})[hora] = { gfs: s.gfs[i], modelo: s.modelo[i], rh: s.rh[i], t: s.t_c[i], v: s.viento_kmh[i] };
  });
  if (origen !== "archivo") Object.assign(out, API.dias[zona] || {});
  return (cache[k] = out);
}
/* Días con al menos una lectura de la ventana de quema (10, 13 o 16 h) en algún distrito piloto */
function fechasDisponibles(origen) {
  const set = new Set();
  PILOTOS.forEach(p => Object.entries(diasZona(p.zona, origen)).forEach(([f, hs]) => { if (HORAS_QUEMA.some(h => hs[h])) set.add(f); }));
  return [...set].sort();
}
function fechaInicial(fechas, pedida) {
  pedida = (pedida || "").replace(/-/g, "");   // el enlace del canal trae AAAA-MM-DD; aquí se usa AAAAMMDD
  if (fechas.includes(pedida)) return pedida;
  const vivas = fechas.filter(f => API.meta[f]);
  if (vivas.length) return vivas[vivas.length - 1];
  return fechas.includes("20240729") ? "20240729" : fechas[0];
}

/* Resumen de un día. Las lecturas que faltan quedan como faltantes (E3): no se rellenan.
   senal = lecturas de quema (10, 13, 16 h) con ámbar o rojo: es la regla del aviso (app/producto.py, A2). */
function resumenDia(zona, fecha, fuente = "modelo", origen) {
  const dia = diasZona(zona, origen)[fecha];
  if (!dia) return null;
  const horas = HORAS_DIA.map(h => dia[h] && dia[h][fuente] != null ? { h, ...dia[h], nivel: dia[h][fuente] } : { h, falta: true, nivel: null });
  const leidas = horas.filter(x => !x.falta);
  if (!leidas.length) return null;
  const peligro = leidas.filter(x => x.nivel >= 1);
  const senal = peligro.filter(x => HORAS_QUEMA.includes(x.h));
  const quema = horas.filter(x => HORAS_QUEMA.includes(x.h));
  const peor = arr => arr.length ? arr.reduce((a, b) => (b.nivel > a.nivel || (b.nivel === a.nivel && b.rh < a.rh) ? b : a)) : null;
  return {
    horas, leidas, peligro, senal,
    max: Math.max(...leidas.map(x => x.nivel)),
    faltan: horas.filter(x => x.falta).map(x => x.h),
    quemaSinSenal: quema.filter(x => !x.falta && x.nivel === 0).map(x => x.h),
    quemaFaltan: quema.filter(x => x.falta).map(x => x.h),
    desde: senal.length ? senal[0].h : null,
    hasta: senal.length ? senal[senal.length - 1].h : null,
    peor: peor(senal) || peor(peligro),
  };
}
/* «13 y 16 h», «10, 13 y 16 h»: lecturas, no un intervalo continuo (E12) */
function lecturasTexto(hs) {
  const a = hs.map(x => typeof x === "number" ? x : x.h);
  return a.length <= 1 ? `${a[0]} h` : `${a.slice(0, -1).join(", ")} y ${a[a.length - 1]} h`;
}
/* «la lectura de 16 h» o «las lecturas de 13 y 16 h»: concuerda con el número de lecturas */
const lecturasDe = hs => (hs.length > 1 ? "las lecturas de " : "la lectura de ") + lecturasTexto(hs);
/* Horas como las dice la gente: [13, 16] -> «1 y 4 p. m.»; [10, 13] -> «10 a. m. y 1 p. m.» */
/* «a, b y c». y: la conjunción (en quechua, la que dio el hablante) */
const yLista = (a, y = "y") => a.length <= 1 ? a.join("") : `${a.slice(0, -1).join(", ")} ${y} ${a[a.length - 1]}`;
const sufijo = h => h < 12 ? "a.\u00a0m." : "p.\u00a0m.";
function relojLista(hs) {
  const a = hs.map(x => typeof x === "number" ? x : x.h);
  return a.every(h => sufijo(h) === sufijo(a[0]))
    ? `${yLista(a.map(h => h % 12 || 12))}\u00a0${sufijo(a[0])}`
    : yLista(a.map(h => `${h % 12 || 12}\u00a0${sufijo(h)}`));
}
const lecturasReloj = hs => (hs.length > 1 ? "las lecturas de " : "la lectura de ") + relojLista(hs);

/* Acierto histórico por zona: aviso de 2 niveles en lecturas de quema, junio 2024 contra el WRF.
   Es evaluación histórica, no confianza de un aviso individual (E7). */
function aciertoHistorico(zona) {
  const m = D.metricas_junio[zona];
  return m ? { pct: m.acierto2_quema_modelo, gfs: m.acierto2_quema_gfs } : null;
}

/* Origen y estado de los datos de una fecha, para mostrarlos siempre (plan §4, E2, E14, A6) */
function origen(fecha) {
  const m = API.meta[fecha];
  if (m) return { tipo: "producto", corto: "Salida del modelo (app/producto.py)", texto: `${m.fuente}. ${m.modelo}.`, llano: `Pronóstico gratuito (${m.fuente}) llevado a cuadros de 3 km por el modelo NW-1.`, meta: m };
  return { tipo: "archivo", corto: "Archivo de validación 2024", texto: "Salida histórica del modelo (miembro t3c) para julio y agosto de 2024, generada por experiments/p2_zonas_piloto.py. No es un pronóstico en vivo.", llano: "Cálculo del modelo NW-1 para julio y agosto de 2024, guardado para esta demostración. No es un pronóstico en vivo." };
}
function fueraDeTemporada(fecha) {
  const m = API.meta[fecha];
  return m ? m.fuera_de_temporada : [12, 1, 2, 3, 4].includes(+fecha.slice(4, 6));
}
/* Distancia en km entre dos puntos (haversine) y zona piloto más cercana a una ubicación */
function km(lat1, lon1, lat2, lon2) {
  const r = Math.PI / 180, a = Math.sin((lat2 - lat1) * r / 2) ** 2 + Math.cos(lat1 * r) * Math.cos(lat2 * r) * Math.sin((lon2 - lon1) * r / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(a));
}
function dentroDelDominio(lat, lon) {
  const m = D.mapa_13h;
  return lat >= Math.min(...m.lats) && lat <= Math.max(...m.lats) && lon >= Math.min(...m.lons) && lon <= Math.max(...m.lons);
}
function pilotoCercano(lat, lon) {
  return PILOTOS.map(p => ({ ...p, km: km(lat, lon, D.zonas[p.zona].lat, D.zonas[p.zona].lon) })).sort((a, b) => a.km - b.km)[0];
}

function palabrasRH(rh) { return rh < 30 ? "muy seco" : rh < 45 ? "seco" : "húmedo"; }
function palabrasViento(v) { return v >= 20 ? "fuerte" : v >= 10 ? "moderado" : "suave"; }
function momento(h) { return h < 12 ? "manana" : h < 18 ? "tarde" : "noche"; }
function momentoTexto(h) { return h < 12 ? "mañana" : h < 18 ? "tarde" : "noche"; }
function sinTildes(s) { return s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim(); }

function nivelTexto(n) { return n === 2 ? "Rojo" : n === 1 ? "Ámbar" : "Verde"; }
function nivelFrase(n) { return n === 2 ? "se escapa muy fácil" : n === 1 ? "se escapa fácil" : "sin señal elevada"; }
const mayus = t => t.charAt(0).toUpperCase() + t.slice(1);
const quieto = () => typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;

export {
  DATOS_OK, API, HORAS_DIA, HORAS_QUEMA, TEXTO_BAJO, PILOTOS, aLima, fechaLarga, fechaSinAnio, fechaCorta, diaSemana, mesAnio,
  diasZona, fechasDisponibles, fechaInicial, resumenDia, lecturasTexto, lecturasDe, yLista, relojLista, lecturasReloj, aciertoHistorico, origen, fueraDeTemporada,
  km, dentroDelDominio, pilotoCercano, palabrasRH, palabrasViento, momento, momentoTexto, sinTildes, nivelTexto, nivelFrase, mayus, quieto,
};
