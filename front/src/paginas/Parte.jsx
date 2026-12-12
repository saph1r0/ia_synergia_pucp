/* Nina Willay · Parte del día (la Ing. Rosa). Porta prototipo/municipalidad.html con sus mismas reglas:
   solo distritos con señal (A2), lecturas y no intervalos (E12), riesgo y alternativa (A3), el borrador se conserva
   al cambiar de día (E8), un solo registro aunque se firme dos veces (E10), acierto ≠ confianza (E7), aviso de
   calibración si el parte pide avisar casi todos los días (D2). El envío es simulado.
   Movimiento: cambiar de día cruza el contenido; el día elegido se marca con una píldora que se desliza; la firma
   cae como un sello; en el teléfono, la notificación de las 5 p. m. sube y deja ver el parte. */
import { ViewTransition, startTransition, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import * as NW from "../lib/nw.js";
import { useDatos } from "../lib/useDatos.js";
import { Icono, Marca } from "../lib/iconos.jsx";
import { BASE, recurso, marcoActual } from "../lib/rutas.js";
import { COLOR, M } from "../lib/lienzo.js";
import EstadoDatos from "../componentes/EstadoDatos.jsx";
import Escenario, { useEscenario, prefijoMarco, ponerDireccion, VolverAlAparato } from "../componentes/Aparato.jsx";
import Segmentado from "../componentes/Segmentado.jsx";
import { useRunasimi, recargarRunasimi, avisoQu, partesQu, clavesQu, traducirQu } from "../lib/runasimi.js";
import { CabeceraApp } from "../componentes/Nav.jsx";

const ZONAS = [["Marcará", "Prov. Carhuaz"], ["Carhuaz", "Prov. Carhuaz"], ["Yungay", "Prov. Yungay"]];
const CLAVE = "nina-willay-historial";
const PER = "Guion de perifoneo";
/* Pedido del 7-dic: cada parte firmado sale siempre por los tres canales del agricultor (la app, SMS y WhatsApp).
   La brigada y el perifoneo se suman si la oficina los marca. El envío sigue simulado: no hay proveedor de SMS ni
   cuenta de WhatsApp Business conectados. */
const DIGITALES = [
  { id: "app", nombre: "App Nina Willay", icono: "app", que: "Notificación en el teléfono y el aviso abierto en Mi zona" },
  { id: "sms", nombre: "SMS", icono: "sms", que: "Texto corto: llega a cualquier celular, sin internet" },
  { id: "wa", nombre: "WhatsApp", icono: "chat", que: "El mensaje completo, al número del suscriptor" },
];
const EXTRAS = [["Grupo de brigadas (WhatsApp)", "Brigadas"], [PER, "Perifoneo"]];
/* Telegram es el canal real de la demo (8-dic, docs/producto/plan_integracion_react.md §2): sale de verdad si el servidor
   tiene el token del bot. Solo para partes del modelo registrados en el servidor; los del archivo 2024 no salen. */
const TELEGRAM = "Telegram";
/* Los canales llegan tras el sello como una ola: los huecos se acortan (80, 60, 40, 30 ms), nunca un metrónomo (choreograph) */
const OLA = [0, .08, .14, .18, .21];
const ola = k => OLA[Math.min(k, OLA.length - 1)];
const ESTADO_TG = { enviado: "enviado", ya_enviado: "ya enviado", sin_configurar: "sin configurar", fallo: "no salió", sin_aprobacion: "no salió" };
const estadoTg = x => typeof x?.telegram === "string" ? x.telegram : x?.telegram?.estado;
const salioTg = x => ["enviado", "ya_enviado"].includes(estadoTg(x));
/* Entrada de cada fila de canales al firmar: en ola, solo en la firma recién hecha */
const entrada = (recien, k) => ({ initial: recien ? { opacity: 0, x: -8 } : false, animate: { opacity: 1, x: 0 }, transition: { delay: recien ? .35 + ola(k) : 0, duration: .3 } });
const ROTULO_QU = "Runa shimipi (traducción automática, por validar)";
const NO_QUEMAR = /puedes?\s+quemar|puede\s+quemar|quema\s+permitida/i;
const iso = f => `${f.slice(0, 4)}-${f.slice(4, 6)}-${f.slice(6, 8)}`;
const nombresDe = filas => NW.yLista(filas.map(f => f.zona));
const horasDe = filas => [...new Set(filas.flatMap(f => f.r.senal.map(x => x.h)))].sort((a, b) => a - b);
const leerHistorial = () => { try { return JSON.parse(localStorage.getItem(CLAVE)) || []; } catch (e) { return []; } };

/* SMS: un mensaje cuesta por segmento. Con el alfabeto GSM (GSM 03.38) caben 160 caracteres (153 si se parte);
   una sola letra fuera de él (á, í, ó, ú) pasa todo a Unicode: 70 (67 si se parte). Por eso el SMS va sin esas tildes. */
const GSM = "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà";
const GSM_EXT = "^{}\\[~]|€";
export function medirSms(t) {
  let n = 0, gsm = true;
  for (const c of t) { if (GSM.includes(c)) n++; else if (GSM_EXT.includes(c)) n += 2; else gsm = false; }
  if (!gsm) n = [...t].length;
  const uno = gsm ? 160 : 70, parte = gsm ? 153 : 67;
  return { n, gsm, partes: n <= uno ? 1 : Math.ceil(n / parte), uno };
}
const sinTildes = t => t.replace(/[\u00a0\u202f\u2009]/g, " ").replace(/[–—]/g, "-").replace(/[áíóú]/g, c => ({ á: "a", í: "i", ó: "o", ú: "u" })[c]).replace(/[ÁÍÓÚ]/g, c => ({ Á: "A", Í: "I", Ó: "O", Ú: "U" })[c]);
/* En el SMS las horas se agrupan por mañana y tarde («10 a. m., 1 y 4 p. m.»): con «1 p. m. y 4 p. m.» el peor caso
   pasaba de 160 caracteres y costaba 2 SMS por persona (30-jul-2024: 161) */
const relojSms = hs => [hs.filter(h => h < 12), hs.filter(h => h >= 12).map(h => h % 12 || 12)]
  .map((g, k) => g.length ? `${NW.yLista(g)} ${k ? "p. m." : "a. m."}` : "").filter(Boolean).join(", ");
function textoSms(sel, fecha) {
  if (!sel.length) return "";
  const hs = horasDe(sel);
  return sinTildes(`Nina Willay: ${nombresDe(sel)}, el ${NW.diaSemana(fecha)} ${+fecha.slice(6)}, ${relojSms(hs)}: el fuego se escapa facil. No hagan fuego a esas horas; incorporen el rastrojo.`);
}

/* Textos propuestos */
function propuesto(sel, fecha) {
  if (!sel.length) return "";
  const hs = horasDe(sel);
  return `Vecinos de ${nombresDe(sel)}: el ${NW.fechaLarga(fecha)}, ${NW.lecturasReloj(hs)} ${hs.length > 1 ? "muestran" : "muestra"} aire seco y con viento: un fuego se escapa fácil. Eviten hacer fuego en esas horas; mejor, incorporen el rastrojo o hagan un cortafuego. No dejen ningún fuego solo. [Firma de la oficina de riesgo]`;
}
/* El guion se dice en voz alta: horas en palabras, frases cortas y la idea central repetida */
const PALABRA = { 7: "siete", 10: "diez", 13: "una", 16: "cuatro", 19: "siete" };
const periodo = h => h < 12 ? "de la mañana" : h < 19 ? "de la tarde" : "de la noche";
function horasHabladas(hs) {
  const grupos = [];
  hs.forEach(h => { const g = grupos[grupos.length - 1]; if (g && g.p === periodo(h)) g.h.push(h); else grupos.push({ p: periodo(h), h: [h] }); });
  return NW.yLista(grupos.map(g => `${NW.yLista(g.h.map(h => (h === 13 ? "a la " : "a las ") + PALABRA[h]))} ${g.p}`));
}
function guion(sel, fecha) {
  if (!sel.length) return "";
  const horas = horasHabladas(horasDe(sel)), dia = NW.fechaSinAnio(fecha);
  return `Atención, vecinos de ${nombresDe(sel)}. Atención.\nEste ${dia}, ${horas}, el fuego de una quema se escapa fácil.\nEviten hacer fuego a esas horas. Mejor, incorporen el rastrojo a la tierra o hagan un cortafuego.\nNunca dejen un fuego solo.\nRepetimos: este ${NW.diaSemana(fecha)}, ${horas}, el fuego se escapa fácil.\n[Firma de la oficina de riesgo]`;
}

export default function Parte() {
  const escenario = useEscenario();
  if (escenario) return (
    <Escenario pagina="parte" defecto="laptop" clave="nina-willay-aparato-parte" etiqueta="Ver el Parte del día en"
      titulos={{ telefono: "Parte del día en un teléfono", laptop: "Parte del día en una laptop" }}
      titulo={<>Así le llega el parte a <em>la Ing. Rosa.</em></>}
      bajada="En la oficina lo revisa en la laptop; en el campo lo firma desde el teléfono. Elige el aparato: dentro de la pantalla todo funciona." />
  );
  return <><VolverAlAparato /><App /></>;
}

function App() {
  const marco = marcoActual();
  const version = useDatos();   // sube cuando llega un aviso nuevo (nw.js, recargar())
  const fechas = useMemo(() => NW.fechasDisponibles(), [version]);
  const [fecha, setFecha] = useState(() => NW.fechaInicial(fechas, new URLSearchParams(location.search).get("fecha")));
  const [borradores, setBorradores] = useState({});        // mensaje editado por fecha (E8)
  const [borradoresPer, setBorradoresPer] = useState({});  // guion editado por fecha
  const [borradoresSms, setBorradoresSms] = useState({});  // SMS editado por fecha
  const [borradoresQu, setBorradoresQu] = useState({});    // mensaje pasado a quechua, por fecha: { qu, de } (de = el castellano traducido)
  const [elegidos, setElegidos] = useState({});            // distritos que reciben el aviso, por fecha
  const [extras, setExtras] = useState([EXTRAS[0][0]]);
  const o = NW.origen(fecha);
  const conTelegram = NW.API.servidor && o.tipo === "producto";   // el parte se registra en el servidor y puede salir por Telegram
  const canales = [...DIGITALES.map(c => c.nombre), ...(conTelegram ? [TELEGRAM] : []), ...extras];
  const [tab, setTab] = useState("msg");
  const [historial, setHistorial] = useState(leerHistorial);
  const [hist, setHist] = useState({ lista: [], donde: "en este navegador" });
  const [recien, setRecien] = useState(false);
  const [bloqueo, setBloqueo] = useState(marco === "telefono");
  const [conf, setConf] = useState({ abierto: false, enviando: false, error: null });
  const dialogo = useRef(null), firmaRef = useRef(null), telRef = useRef(null);
  const [telAbierto, setTelAbierto] = useState(false);   // el teléfono dibujado de Don Teodoro (las notificaciones)
  const abrirTel = () => { setTelAbierto(true); telRef.current?.showModal(); };
  const cerrarTel = () => { telRef.current?.close(); setTelAbierto(false); };

  const filasDia = ZONAS.map(([zona, prov]) => ({ zona, prov, r: NW.resumenDia(zona, fecha), c: NW.aciertoHistorico(zona) }));
  const conSenal = filasDia.filter(f => f.r && f.r.senal.length);
  const elegidosHoy = elegidos[fecha] ?? conSenal.map(f => f.zona);
  const sel = conSenal.filter(f => elegidosHoy.includes(f.zona));
  const mensaje = borradores[fecha] ?? propuesto(sel, fecha);
  const perifoneo = borradoresPer[fecha] ?? guion(sel, fecha);
  const sms = borradoresSms[fecha] ?? textoSms(sel, fecha);
  const medida = medirSms(sms.trim());

  useEffect(() => { ponerDireccion(`${prefijoMarco()}fecha=${fecha}`); }, [fecha]);
  const irA = f => startTransition(() => { setFecha(f); setRecien(false); });

  /* ---------- Firma: el estado del parte y su único botón ---------- */
  const duplicado = (fe, dist, txt) => { const k = [...dist].sort().join("|"); return historial.find(x => x.fecha === fe && [...(x.distritos || [])].sort().join("|") === k && x.texto === txt); };
  const txt = mensaje.trim(), per = perifoneo.trim(), corto = sms.trim();
  const quHoy = borradoresQu[fecha] || null, quTxt = (quHoy?.qu || "").trim();
  const txtEnvio = quTxt ? `${txt}\n\n${ROTULO_QU}:\n${quTxt}` : txt;   // lo que sale por la app, WhatsApp y Telegram
  let motivo = "", firmado = null;
  if (!conSenal.length) motivo = "Ningún distrito tiene señal este día: no hay aviso que firmar.";
  else if (!sel.length) motivo = "Activa al menos un distrito con señal.";
  else if (txt.length < 10) motivo = "Escribe el mensaje de la app y WhatsApp (mínimo 10 caracteres).";
  else if (txtEnvio.length > 1500) motivo = "Acorta el mensaje o su versión en quechua: el servidor acepta hasta 1500 caracteres.";
  else if (corto.length < 10) motivo = "Escribe el SMS (mínimo 10 caracteres).";
  else if ([...corto].length > 320) motivo = "Acorta el SMS: el servidor acepta hasta 320 caracteres (2 SMS).";
  else if (NO_QUEMAR.test(txt) || NO_QUEMAR.test(corto) || (canales.includes(PER) && NO_QUEMAR.test(per))) motivo = "El texto no puede pedir ni permitir quemar: usa lenguaje de riesgo.";
  else if (canales.includes(PER) && per.length < 10) motivo = "Escribe el guion de perifoneo o quita ese canal.";
  else firmado = duplicado(fecha, sel.map(f => f.zona), txtEnvio);
  const calma = !conSenal.length;
  const tgReal = canales.includes(TELEGRAM) && NW.API.telegram;
  const estado = firmado ? "firmado" : calma ? "calma" : motivo ? "bloqueado" : "listo";

  /* ---------- Registro (navegador + servidor si hay) ---------- */
  useEffect(() => {
    let vivo = true;
    (async () => {
      let h = historial.map(x => ({ ...x, donde: x.donde || "navegador" })), donde = "en este navegador";
      if (NW.API.servidor) {
        try {
          const srv = await fetch("/api/historial", { cache: "no-store" }).then(r => r.ok ? r.json() : []);
          const vistos = new Set(h.map(x => x.id_servidor).filter(Boolean));
          srv.filter(x => !vistos.has(x.id)).forEach(x => h.push({ cuando: new Date(x.creado_utc).toLocaleString("es-PE", { dateStyle: "short", timeStyle: "short" }), fecha: x.fecha_lima.replace(/-/g, ""), distritos: x.distritos, canales: x.canales || [], texto: x.texto, sms: x.sms || "", perifoneo: x.perifoneo || "", estado: x.estado, donde: "servidor", id_servidor: x.id, telegram: x.telegram || null }));
          donde = "en este navegador y en el servidor (app/salidas/nina.sqlite)";
        } catch (e) { donde = "en este navegador (el servidor no respondió)"; }
      }
      if (vivo) setHist({ lista: h, donde });
    })();
    return () => { vivo = false; };
  }, [historial]);

  const csv = () => {
    const rows = [["registrado", "dia_del_aviso", "distritos", "canales", "estado", "donde", "texto_app_whatsapp", "sms", "perifoneo"], ...hist.lista.map(x => [x.cuando, iso(x.fecha), (x.distritos || []).join(" / "), (x.canales || []).join(" / "), [salioTg(x) ? "telegram enviado" : null, ...(x.manuales || []).map(c => `${c} enviado a mano`)].filter(Boolean).join(" / ") || "firmado, sin envío confirmado", x.donde, x.texto, x.sms || "", x.perifoneo || ""])];
    const t = rows.map(r => r.map(v => `"${String(v).replace(/"/g, '""')}"`).join(",")).join("\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob(["﻿" + t], { type: "text/csv" }));
    a.download = "historial_aprobaciones_simuladas_nina_willay.csv"; a.click();
  };

  const abrirConf = () => { setConf({ abierto: true, enviando: false, error: null }); dialogo.current?.showModal(); };
  const cerrarConf = () => { dialogo.current?.close(); setConf(c => ({ ...c, abierto: false })); };
  const firmar = async () => {
    if (conf.enviando) return;                                   // doble clic: un solo registro (E10)
    const dist = sel.map(f => f.zona);
    if (duplicado(fecha, dist, txtEnvio)) { cerrarConf(); return; }
    setConf(c => ({ ...c, enviando: true, error: null }));
    let reg = { cuando: new Date().toLocaleString("es-PE", { dateStyle: "short", timeStyle: "short" }), fecha, distritos: dist, canales, texto: txtEnvio, sms: corto, perifoneo: canales.includes(PER) ? per : "", estado: "aprobado_simulado", donde: "navegador" };
    try {
      if (NW.API.servidor && o.tipo === "producto") {
        const r = await fetch("/api/avisos", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ fecha: iso(fecha), distritos: dist, texto: txtEnvio, canales, sms: corto, perifoneo: reg.perifoneo || null }) });
        const b = await r.json().catch(() => ({}));
        /* 422 de las reglas (A2, A3): un texto; 422 de forma (un SMS de más de 320 caracteres…): una lista */
        if (!r.ok) throw new Error(typeof b.detail === "string" ? b.detail
          : Array.isArray(b.detail) && b.detail[0]?.loc?.includes("sms") ? "El SMS es demasiado largo: el servidor acepta hasta 320 caracteres (2 SMS)."
          : "El servidor rechazó la aprobación");
        reg = { ...reg, donde: "servidor", id_servidor: b.id };
        reg.telegram = await enviarTelegram(b.id, iso(fecha));   // la firma ya quedó; si Telegram falla, se reintenta aparte
      }
      const h = [...leerHistorial(), reg]; localStorage.setItem(CLAVE, JSON.stringify(h));
      cerrarConf();
      setRecien(true); setHistorial(h);
      setConf({ abierto: false, enviando: false, error: null });
      requestAnimationFrame(() => firmaRef.current?.scrollIntoView({ block: "nearest", behavior: NW.quieto() ? "auto" : "smooth" }));
      setTimeout(abrirTel, NW.quieto() ? 200 : 1100);   // tras el sello: el teléfono de Don Teodoro recibe las notificaciones
    } catch (e) {
      /* Fallo: el borrador queda intacto y se puede reintentar sin duplicar (E10) */
      setConf({ abierto: true, enviando: false, error: e instanceof TypeError || !e.message ? "Sin conexión con el servidor" : e.message });
    }
  };

  /* Telegram: el resultado real del servidor. Un fallo no deshace la firma: queda «no salió» con su botón para reintentar. */
  /* Cambia una firma del historial (por su número en el servidor) y lo guarda en este navegador */
  const actualizarFirma = (id, cambio) => {
    const h = leerHistorial().map(y => y.id_servidor === id ? { ...y, ...cambio(y) } : y);
    try { localStorage.setItem(CLAVE, JSON.stringify(h)); } catch (e) {}
    setHistorial(h);
  };
  const reintentando = useRef(false);
  const reintentarTelegram = async x => {
    if (reintentando.current) return;
    reintentando.current = true;
    const t = await enviarTelegram(x.id_servidor, iso(x.fecha));
    reintentando.current = false;
    actualizarFirma(x.id_servidor, () => ({ telegram: t }));
  };

  /* Textos de WhatsApp y SMS del parte firmado, armados por el servidor con el mismo enlace a Mi zona que Telegram */
  const idFirmado = firmado?.id_servidor, fechaFirmado = firmado ? iso(firmado.fecha) : null;
  const [textos, setTextos] = useState(null);
  useEffect(() => {
    setTextos(null);
    if (!idFirmado || !NW.API.servidor) return;
    let vivo = true;
    fetch(`/api/avisos/${idFirmado}/mensaje?fecha=${fechaFirmado}`, { cache: "no-store" })
      .then(async r => { const b = await r.json().catch(() => ({})); if (!r.ok) throw new Error(typeof b.detail === "string" ? b.detail : "el servidor no respondió"); return b; })
      .then(b => vivo && setTextos(b), e => vivo && setTextos({ error: e instanceof TypeError ? "sin conexión con el servidor" : e.message }));
    return () => { vivo = false; };
  }, [idFirmado, fechaFirmado]);
  const marcarManual = async (x, canal) => {
    try {
      const r = await fetch(`/api/avisos/${x.id_servidor}/manual?fecha=${iso(x.fecha)}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ canal }) });
      if (!r.ok) return;
    } catch (e) { return; }
    actualizarFirma(x.id_servidor, y => ({ manuales: [...new Set([...(y.manuales || []), canal])] }));
  };

  const restaurar = cual => cual === "mensaje"
    ? setBorradores(b => { const n = { ...b }; delete n[fecha]; return n; })
    : cual === "sms" ? setBorradoresSms(b => { const n = { ...b }; delete n[fecha]; return n; })
    : setBorradoresPer(b => { const n = { ...b }; delete n[fecha]; return n; });

  return (
    <>
      {marco && <CabeceraApp vista="Parte del día · Carhuaz" />}
      <AnimatePresence>{bloqueo && <Bloqueo fecha={fecha} conSenal={conSenal} onAbrir={() => setBloqueo(false)} />}</AnimatePresence>

      <main className="pd">
        <div id="estado-datos"><EstadoDatos fecha={fecha} /></div>
        <SemanaPd fecha={fecha} fechas={fechas} onDia={irA} />
        <Pronostico fecha={fecha} o={o} onListo={irA} />

        <ViewTransition update="vt-cambio" default="none">
          <div className="pd-grid">
            <div className="pd-principal">
              <Decision fecha={fecha} o={o} conSenal={conSenal} filasDia={filasDia} />

              <section className="pd-dist" aria-labelledby="t-dist">
                <div className="sec-cab"><h2 id="t-dist">Distritos</h2><p>El modelo mira el aire cada 3 horas. El aviso cuenta las lecturas de 10&nbsp;a.&nbsp;m., 1 y 4&nbsp;p.&nbsp;m.</p></div>
                <div className="dist-cuerpo">
                  <MapaPd fecha={fecha} />
                  <ul className="filas">
                    {filasDia.map(({ zona, prov, r, c }) => {
                      if (!r) return <li key={zona} className="dfila apagada"><div className="f1"><div className="nom"><b>{zona}</b><small>{prov}</small></div><span className="nivel sin-dato">Sin lecturas este día</span></div></li>;
                      const ok = conSenal.some(f => f.zona === zona), on = ok && elegidosHoy.includes(zona);
                      return (
                        <li key={zona} className={`dfila${ok ? "" : " apagada"}`}>
                          <div className="f1">
                            <div className="nom"><b>{zona}</b><small>{prov}</small></div>
                            <span className={`nivel n${r.max}`}><Marca n={r.max} />{NW.nivelTexto(r.max)}</span>
                            <label className="recibe"><input type="checkbox" role="switch" checked={on} disabled={!ok}
                              onChange={e => setElegidos(el => ({ ...el, [fecha]: e.target.checked ? [...elegidosHoy, zona] : elegidosHoy.filter(z => z !== zona) }))} />
                              <span className="sw" aria-hidden="true" /><span>{ok ? "Recibe aviso" : "Sin señal: no se avisa"}</span></label>
                          </div>
                          <div className="f2">
                            <ol className="mini-pista" aria-label="Lecturas del día">{r.horas.map(x => (
                              <li key={x.h} className={x.falta ? "f" : "n" + x.nivel}><span className="pt" aria-hidden="true" /><span className="h">{NW.relojLista([x.h])}</span><span className="oculto">: {x.falta ? "sin lectura" : NW.nivelTexto(x.nivel).toLowerCase()}</span></li>))}</ol>
                            <span className="acierto num">{c ? <><b>{c.pct.toFixed(0)} %</b><small>acierto jun 2024</small></> : "—"}</span>
                          </div>
                        </li>
                      );
                    })}
                  </ul>
                </div>
                <p className="pie-sec"><b>Acierto</b>: lecturas de quema de junio de 2024 en que el aviso de 2 niveles coincidió con la simulación WRF (<code>experiments/logs/p2_zonas_piloto.txt</code>). Es una evaluación pasada, no la probabilidad de que este aviso acierte.</p>
                <details className="ojo">
                  <summary>En la cordillera, el modelo se queda corto con el viento fuerte</summary>
                  <p>Estos distritos están en la zona donde el paper base del reto (PUCP, 2025) reporta más error, sobre todo en el viento. NW-1 también acierta menos el viento que la humedad o la temperatura. Si la brigada reporta viento fuerte, trate la tarde como peligrosa aunque el parte no la marque. <a href={`${BASE}mapa#paper`} target="_top">Ver el contraste con el paper</a> (<code>experiments/logs/p7_contraste_paper.txt</code>).</p>
                </details>
              </section>

              <section className="aviso-pd" aria-labelledby="t-aviso">
                <div className="sec-cab"><h2 id="t-aviso">El aviso</h2><p>Ya está redactado. Toca el texto para cambiarlo.</p></div>
                <Pestanas tab={tab} onTab={setTab} />
                <div className="pd-panel" role="tabpanel" id="panel-msg" aria-labelledby="tab-msg" hidden={tab !== "msg"}>
                  <div className="burbuja">
                    <p className="b-de"><img src={recurso("marca/icono-app.svg")} alt="" /><span><b>Nina Willay</b> · en la app y por WhatsApp</span></p>
                    <label className="oculto" htmlFor="mensaje">Texto del mensaje</label>
                    <Texto id="mensaje" rows={4} valor={mensaje} visible={tab === "msg"} onCambio={v => setBorradores(b => ({ ...b, [fecha]: v }))} />
                  </div>
                  <Borrador mio={borradores[fecha] != null} onRestaurar={() => restaurar("mensaje")} />
                  <p className="borrador"><button type="button" className="enlace" onClick={() => setTab("qu")}><Icono n="idioma" />{quTxt ? "Ver la versión en quechua (sale debajo del castellano)" : "Pasar también a quechua"}</button></p>
                </div>
                <div className="pd-panel" role="tabpanel" id="panel-sms" aria-labelledby="tab-sms" hidden={tab !== "sms"}>
                  <div className="burbuja sms">
                    <p className="b-de"><span className="b-ic"><Icono n="sms" /></span><span><b>SMS</b> · llega a cualquier celular, aunque no tenga internet</span></p>
                    <label className="oculto" htmlFor="sms">Texto del SMS</label>
                    <Texto id="sms" rows={3} valor={sms} visible={tab === "sms"} onCambio={v => setBorradoresSms(b => ({ ...b, [fecha]: v }))} />
                    <p className={`sms-cuenta num${medida.partes > 1 ? " largo" : ""}`} aria-live="polite">
                      <b>{medida.n}</b> de {medida.uno} caracteres · {medida.partes === 1 ? "1 SMS" : `${medida.partes} SMS por persona`}
                      {!medida.gsm && <span> · tiene tildes o símbolos: cada SMS admite 70 caracteres</span>}
                    </p>
                  </div>
                  <Borrador mio={borradoresSms[fecha] != null} onRestaurar={() => restaurar("sms")} />
                </div>
                <div className="pd-panel" role="tabpanel" id="panel-per" aria-labelledby="tab-per" hidden={tab !== "per"}>
                  <div className="burbuja guion">
                    <p className="b-de"><span className="b-ic"><Icono n="parlante" /></span><span><b>Guion de perifoneo</b> · para leer por el altavoz, dos veces</span></p>
                    <label className="oculto" htmlFor="perifoneo">Guion de perifoneo</label>
                    <Texto id="perifoneo" rows={6} valor={perifoneo} visible={tab === "per"} onCambio={v => setBorradoresPer(b => ({ ...b, [fecha]: v }))} />
                  </div>
                  <Borrador mio={borradoresPer[fecha] != null} onRestaurar={() => restaurar("perifoneo")} />
                </div>
                <div className="pd-panel" role="tabpanel" id="panel-qu" aria-labelledby="tab-qu" hidden={tab !== "qu"}>
                  <QuechuaParte sel={sel} fecha={fecha} mensaje={txt} qu={quHoy} visible={tab === "qu"}
                    onQu={v => setBorradoresQu(b => { const n = { ...b }; if (v) n[fecha] = v; else delete n[fecha]; return n; })} />
                </div>
              </section>
            </div>

            <aside className="pd-lado" aria-label="Firma del parte">
              <div className="firma" data-estado={estado} ref={firmaRef}>
                <p className="f-estado">{{ firmado: <><Icono n="bien" /><span>Parte firmado</span></>, listo: <><Icono n="sello" /><span>Listo para firmar</span></>,
                  calma: <><Icono n="bien" /><span>Sin aviso que firmar</span></>, bloqueado: <><Icono n="pregunta" /><span>Falta un paso</span></> }[estado]}</p>
                <dl className="f-resumen">
                  {sel.length > 0 && <><div><dt>Avisa a</dt><dd>{nombresDe(sel)}</dd></div><div><dt>Lecturas</dt><dd>{NW.relojLista(horasDe(sel))}</dd></div></>}
                  <div><dt>Día</dt><dd>{NW.fechaSinAnio(fecha)}</dd></div>
                </dl>
                {!firmado && !calma && <div className="f-canales">
                  <p className="f-can-tit" id="t-can">Llega a los vecinos por {conTelegram ? "estos canales" : "los tres canales"}</p>
                  <ul className="f-tres" aria-labelledby="t-can">
                    {DIGITALES.map(c => <li key={c.id}><span className="f-ic"><Icono n={c.icono} /></span><span><b>{c.nombre}</b><small>{c.que}</small></span></li>)}
                    {conTelegram && <li className="f-real"><span className="f-ic"><Icono n="enviar" /></span><span><b>Telegram <em className="f-etq">{NW.API.telegram ? "envío real" : "sin configurar"}</em></b>
                      <small>{NW.API.telegram ? "Canal de la demo: el mensaje sale de verdad al chat del equipo" : "Canal de la demo: falta el token del bot en el servidor; no saldrá nada"}</small></span></li>}
                  </ul>
                  <fieldset>
                    <legend>Además</legend>
                    {EXTRAS.map(([v, t]) => <label key={v} className="chip"><input type="checkbox" value={v} checked={extras.includes(v)}
                      onChange={e => setExtras(cs => e.target.checked ? [...cs, v] : cs.filter(x => x !== v))} /><span>{t}</span></label>)}
                  </fieldset>
                </div>}
                {!firmado && !calma && <button className="boton principal ancho" id="aprobar" type="button" disabled={!!motivo} onClick={abrirConf}><Icono n="sello" />Firmar y enviar</button>}
                {!firmado && <p className="f-nota">{calma ? "Ningún distrito piloto tiene señal este día: el sistema no prepara aviso (regla A2). Mira otro día en la semana de arriba."
                  : motivo ? <b>{motivo}</b> : o.tipo === "producto" && NW.API.servidor ? `Al firmar, ${conTelegram && NW.API.telegram ? "el aviso sale solo por Telegram, y " : ""}WhatsApp y SMS quedan listos para que los envíes desde tu teléfono con un toque. La app queda simulada.`
                  : conTelegram && NW.API.telegram ? "Al firmar, el aviso sale de verdad por Telegram. App, SMS y WhatsApp quedan registrados como simulados."
                  : "Envío simulado: la firma queda registrada con sus canales, pero ningún mensaje sale del sistema."}</p>}
                {firmado && (() => { const manual = !!(firmado.id_servidor && NW.API.servidor); return <div className="f-sello">
                  <div className={`estampa${recien ? " golpe" : ""}`} aria-hidden="true"><span>Firmado</span><b className="num">{firmado.cuando}</b><small>{salioTg(firmado) ? "enviado por Telegram" : manual ? "listo para enviar" : "simulado · no enviado"}</small></div>
                  <ul className="f-salida" aria-label="Envío por canal">
                    {DIGITALES.map((c, k) => {
                      const anim = entrada(recien, k);
                      if (CANAL_MANUAL[c.id] && manual)
                        return <CanalManual key={c.id} c={c} firmado={firmado} textos={textos} onMarcar={marcarManual} anim={anim} />;
                      return <motion.li key={c.id} {...anim}>
                        <span className="f-ic"><Icono n={c.icono} /></span><b>{c.nombre}</b><span className="f-est">{c.id === "sms" ? `${medirSms(firmado.sms || "").partes} SMS c/u · ` : ""}simulado</span></motion.li>;
                    })}
                    {firmado.id_servidor && (firmado.canales || []).includes(TELEGRAM) && (() => {
                      const e = estadoTg(firmado) || "fallo", bien = salioTg(firmado);
                      return <motion.li key="tg" className={`f-tg ${bien ? "ok" : e}`} {...entrada(recien, DIGITALES.length)}>
                        <span className="f-ic"><Icono n="enviar" /></span><b>Telegram</b>
                        <span className="f-est">{bien ? <Icono n="bien" className="f-est-ic" /> : e === "fallo" ? <Icono n="alerta" className="f-est-ic" /> : null}{ESTADO_TG[e] || e}</span>
                        {e === "fallo" && <span className="f-tg-det">{firmado.telegram?.detalle} <button type="button" className="enlace" onClick={() => reintentarTelegram(firmado)}>Volver a intentar</button></span>}
                      </motion.li>;
                    })()}
                    {(firmado.canales || []).filter(x => EXTRAS.some(([v]) => v === x)).map(x => <li key={x}><span className="f-ic"><Icono n={x === PER ? "parlante" : "chat"} /></span><b>{EXTRAS.find(([v]) => v === x)[1]}</b><span className="f-est">simulado</span></li>)}
                  </ul>
                  <p>Registrado {firmado.donde === "servidor" ? "en el servidor" : "en este navegador"}. {manual
                    ? `${salioTg(firmado) ? "El aviso salió por Telegram al chat de la demo. " : ""}WhatsApp y SMS los envías tú desde tu teléfono: el envío automático por esos canales cuesta por mensaje. La app sigue simulada.`
                    : salioTg(firmado)
                    ? "El aviso salió por Telegram al chat de la demo. App, SMS y WhatsApp siguen simulados: falta un proveedor de SMS y una cuenta de WhatsApp Business."
                    : "Ningún mensaje salió del sistema: falta conectar un proveedor de SMS y una cuenta de WhatsApp Business."} Si cambias el texto o los distritos, puedes firmar otra versión.</p>
                  <button className="boton principal ancho" type="button" onClick={abrirTel}><Icono n="telefono" />Ver cómo le llega a Don Teodoro</button>
                  <button className="enlace" type="button" onClick={() => print()}><Icono n="imprimir" />Imprimir el parte</button>
                </div>; })()}
              </div>
            </aside>

            <section className="registro" aria-labelledby="t-reg">
              <div className="sec-cab reg-cab">
                <h2 id="t-reg">Registro de partes firmados</h2>
                <div className="reg-acciones">
                  <button className="boton secundario" type="button" onClick={() => print()}><Icono n="imprimir" />Imprimir el parte</button>
                  <button className="boton secundario" type="button" disabled={!hist.lista.length} onClick={csv}><Icono n="bajar" />Descargar CSV</button>
                </div>
              </div>
              <ol className="reg-lista">
                <AnimatePresence initial={false}>
                  {hist.lista.length ? hist.lista.slice().reverse().map((x, k) => (
                    <motion.li key={x.id_servidor || x.cuando + x.fecha + k} layout initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: .36, ease: [0.16, 1, 0.3, 1] }}>
                      <div className="r-cab"><b>Parte del {NW.fechaSinAnio(x.fecha)}</b><span className="sello mini">{salioTg(x) ? "Aprobado · Telegram enviado" : "Aprobado · simulado"}</span></div>
                      <p className="r-meta num">Firmado {x.cuando} · {(x.distritos || []).join(", ")} · {x.canales?.length ? (x.canales || []).map(c => EXTRAS.find(([v]) => v === c)?.[1] || c.replace("App Nina Willay", "App")).join(", ") + " · " : ""}{x.donde === "servidor" ? "servidor" : "navegador"}</p>
                      <p className="r-texto">{x.texto.slice(0, 150)}{x.texto.length > 150 ? "…" : ""}</p>
                    </motion.li>))
                    : <li key="vacio" className="vacio"><b>Todavía no firmaste ningún parte.</b> Cuando lo hagas, queda aquí con la fecha, los distritos y el texto: es tu prueba de que avisaste.</li>}
                </AnimatePresence>
              </ol>
              <p className="pie-sec">Ninguna fila prueba un envío ni una recepción: son aprobaciones simuladas. Se guardan {hist.donde}.</p>
            </section>
          </div>
        </ViewTransition>

        {/* Solo al imprimir: el texto del aviso, tal cual */}
        <div className="imp-texto" id="imp-texto" aria-hidden="true">{mensaje}</div>
        <p className="nota-pie">Prototipo, no afiliado a ninguna municipalidad. {o.texto} Lecturas cada 3 horas. Umbrales del semáforo por calibrar (D2). Coordenadas de las zonas aproximadas.</p>
      </main>

      <dialog ref={telRef} className="dlg-tel" aria-labelledby="t-tel" onClose={() => setTelAbierto(false)}>
        <div className="dlg-tel-cab"><h2 id="t-tel">Así le llega a Don Teodoro</h2><button className="enlace" type="button" onClick={cerrarTel}>Cerrar</button></div>
        {telAbierto && firmado && <TelefonoTeodoro firmado={firmado} />}
        {firmado && <p className="leyenda">{salioTg(firmado) ? <><b>Telegram: envío real.</b> Este mensaje salió de verdad al grupo de la demo.</> : <><b>Telegram</b> sale de verdad cuando el servidor tiene el token del bot; aquí, simulado.</>} <b>WhatsApp y SMS: simulados.</b> El envío automático por esos canales cuesta por mensaje. Toca una notificación para abrir Mi zona.</p>}
      </dialog>

      <dialog ref={dialogo} aria-labelledby="t-conf" onClose={() => setConf(c => ({ ...c, abierto: false }))}>
        <h2 id="t-conf">Revisa el parte antes de firmarlo</h2>
        {conf.abierto && <dl className="revisar">
          <dt>Día del aviso</dt><dd>{NW.fechaLarga(fecha)}</dd>
          <dt>Distritos</dt><dd>{sel.map(f => `${f.zona} (${NW.lecturasReloj(f.r.senal)})`).join(", ")}</dd>
          <dt>Canales</dt><dd>{canales.filter(c => c !== TELEGRAM).map(c => EXTRAS.find(([v]) => v === c)?.[1] || c).join(" · ")} <span className="leyenda">· simulado</span>
            {canales.includes(TELEGRAM) && <><br />Telegram <span className="leyenda">· {NW.API.telegram ? "envío real al chat de la demo" : "sin configurar: no saldrá nada"}</span></>}</dd>
          <dt>Datos</dt><dd>{o.corto}</dd>
          <dt>App y WhatsApp</dt><dd className="texto-rev">{mensaje}</dd>
          {quTxt && <><dt>Quechua</dt><dd className="texto-rev" lang="qu">{quTxt}<span className="leyenda"> · traducción automática, por validar</span></dd></>}
          <dt>SMS</dt><dd className="texto-rev">{sms}<span className="leyenda num"> · {medida.n} caracteres, {medida.partes === 1 ? "1 SMS" : `${medida.partes} SMS`} por persona</span></dd>
          {canales.includes(PER) && <><dt>Perifoneo</dt><dd className="texto-rev">{perifoneo}</dd></>}
        </dl>}
        <p className="leyenda">{tgReal
          ? <><b>Envío real por Telegram.</b> Al firmar, el aviso sale al chat de la demo. Para la app, SMS y WhatsApp queda registrado como «aprobado, simulado».</>
          : <><b>Simulación:</b> al firmar, el parte queda registrado como «aprobado, simulado» para la app, SMS y WhatsApp. No se envía ningún mensaje.</>}</p>
        {conf.error && <p className="leyenda error-envio" role="alert"><b>No se registró.</b> {conf.error}. Tu texto sigue aquí; puedes reintentar o volver a editar.</p>}
        <div className="acciones">
          <button className="boton" type="button" onClick={cerrarConf}>Volver a editar</button>
          <button className="boton rojo" type="button" disabled={conf.enviando} onClick={firmar}>{conf.enviando ? "Registrando…" : conf.error ? "Reintentar" : tgReal ? "Firmar y enviar" : "Firmar y enviar (simulado)"}</button>
        </div>
      </dialog>
    </>
  );
}

/* La semana: un día por ficha; tres cuadritos, uno por distrito, con su color. El día elegido lleva una píldora que se desliza. */
/* Lunes de la semana de calendario de una fecha AAAAMMDD: las semanas no mezclan julio de 2024 con diciembre de 2026 (ficha 01) */
const lunesDe = f => { const d = new Date(Date.UTC(+f.slice(0, 4), +f.slice(4, 6) - 1, +f.slice(6, 8))); d.setUTCDate(d.getUTCDate() - (d.getUTCDay() + 6) % 7); return d.toISOString().slice(0, 10); };
function SemanaPd({ fecha, fechas, onDia }) {
  const lun = lunesDe(fecha), ven = fechas.filter(f => lunesDe(f) === lun);
  const ini = fechas.indexOf(ven[0]), fin = fechas.indexOf(ven[ven.length - 1]);
  const meses = [...new Set(ven.map(NW.mesAnio))];
  const rotulo = meses.length > 1 ? `${meses[0].split(" ")[0]} y ${meses[1]}` : meses[0];
  let conAviso = 0;
  const dias = ven.map(f => {
    const rs = ZONAS.map(([z]) => NW.resumenDia(z, f)), n = rs.filter(r => r && r.senal.length).length;
    if (n) conAviso++;
    return { f, rs, n };
  });
  const muchos = ven.length >= 4 && conAviso / ven.length >= .7;
  return (
    <>
      <nav className="semana-pd" aria-label="Día del parte">
        <button className="sem-flecha atras" type="button" aria-label="Semana anterior" disabled={ini <= 0} onClick={() => onDia(fechas[ini - 1])}><Icono n="flecha" /></button>
        <ol className="sem-dias">{dias.map(({ f, rs, n }) => (
          <li key={f}><button type="button" className={`ds${n ? " p" : ""} con-pildora`} aria-label={`${NW.fechaLarga(f)}: ${n ? `aviso en ${n} de ${ZONAS.length} distritos` : "sin aviso"}`}
            aria-current={f === fecha ? "date" : undefined} onClick={() => onDia(f)}>
            {f === fecha && <motion.span layoutId="dia-pd" className="pildora" transition={{ type: "spring", stiffness: 420, damping: 38 }} aria-hidden="true" />}
            <span className="ds-dia">{NW.diaSemana(f).slice(0, 3)}</span><b className="num">{+f.slice(6)}</b>
            <span className="ds-mk" aria-hidden="true">{rs.map((r, k) => <i key={k} className={`mk ${r ? "n" + r.max : "falta"}`} />)}</span>
          </button></li>))}</ol>
        <button className="sem-flecha" type="button" aria-label="Semana siguiente" disabled={fin < 0 || fin >= fechas.length - 1} onClick={() => onDia(fechas[fin + 1])}><Icono n="flecha" /></button>
        <span className="sem-mes">{rotulo}</span>
      </nav>
      {muchos && <p className="calibra">Esta semana el parte pide avisar <b>{conAviso} de {ven.length} días</b>. Los umbrales del aviso todavía se calibran: un aviso diario deja de creerse.</p>}
    </>
  );
}

/* WhatsApp y SMS: la app redacta, la oficina envía (docs/producto/plan_integracion_react.md §5, opciones A y B).
   El enlace abre WhatsApp (wa.me, función oficial) o la app de mensajes con el aviso ya escrito; la persona elige el grupo y
   pulsa «Enviar» desde su número. Gratis y sin cuentas. El servidor no ve ese envío: la fila dice «listo para enviar» y solo
   pasa a «enviado» cuando la persona confirma «Ya lo envié». En la laptop el SMS se copia (sms: solo abre en un teléfono). */
const CANAL_MANUAL = { wa: "whatsapp", sms: "sms" };
const tactil = () => typeof matchMedia === "function" && matchMedia("(pointer: coarse)").matches;
function CanalManual({ c, firmado, textos, onMarcar, anim }) {
  const canal = CANAL_MANUAL[c.id];
  const hecho = (firmado.manuales || []).includes(canal) || (textos?.manuales || []).includes(canal);
  const [abierto, setAbierto] = useState(false), [copiado, setCopiado] = useState(false), [marcando, setMarcando] = useState(false);
  const t = textos?.[canal];
  const href = !t ? null : canal === "whatsapp" ? `https://wa.me/?text=${encodeURIComponent(t)}` : `sms:?&body=${encodeURIComponent(t)}`;
  const copiar = async () => {
    try { await navigator.clipboard.writeText(t); setCopiado(true); setAbierto(true); } catch (e) { setCopiado(false); }
  };
  const marcar = async () => { setMarcando(true); await onMarcar(firmado, canal); setMarcando(false); };
  return <motion.li {...anim} className={`f-man${hecho ? " ok" : ""}`}>
    <span className="f-ic"><Icono n={c.icono} /></span><b>{c.nombre}</b>
    <span className="f-est">{hecho ? <><Icono n="bien" className="f-est-ic" />enviado desde tu teléfono</>
      : `${c.id === "sms" ? `${medirSms(firmado.sms || "").partes} SMS c/u · ` : ""}listo para enviar`}</span>
    {!hecho && <span className="f-man-acc">
      {textos?.error ? <span className="f-tg-det">No se pudo preparar el texto: {textos.error}</span>
        : !t ? <span className="f-tg-det">Preparando el texto…</span>
        : canal === "sms" && !tactil() ? <button type="button" className="enlace" onClick={copiar}><Icono n="compartir" />{copiado ? "SMS copiado: pégalo en tu teléfono" : "Copiar el SMS"}</button>
        : <a className="enlace" href={href} target={canal === "whatsapp" ? "_blank" : "_top"} rel="noopener noreferrer" onClick={() => setAbierto(true)}>
            <Icono n={c.icono} />{canal === "whatsapp" ? "Abrir en WhatsApp" : "Abrir en Mensajes"}</a>}
      {abierto && <button type="button" className="enlace f-man-ya" disabled={marcando} onClick={marcar}><Icono n="bien" />Ya lo envié</button>}
    </span>}
  </motion.li>;
}

/* El teléfono de Don Teodoro (dibujado): la pantalla de bloqueo, como la del parte de la Ing. Rosa, y las tres
   notificaciones que llegan una tras otra con el texto firmado. Telegram dice «envío real» solo si salió de verdad;
   WhatsApp y SMS van rotulados «simulado». Tocar una notificación abre Mi zona, como haría el enlace del mensaje. */
function TelefonoTeodoro({ firmado }) {
  const ahora = new Date(), zona = (firmado.distritos || [])[0] || "Marcará";
  const hora = ahora.toLocaleTimeString("es-PE", { timeZone: "America/Lima", hour: "numeric", minute: "2-digit", hour12: false });
  const dia = ahora.toLocaleDateString("es-PE", { timeZone: "America/Lima", weekday: "long", day: "numeric", month: "long" });
  const enlace = `${BASE}mi-zona?zona=${encodeURIComponent(zona)}&fecha=${firmado.fecha}`;
  const real = salioTg(firmado);
  const notis = [
    { id: "tg", app: "Telegram", ic: "enviar", de: "Nina Willay · avisos", etq: real ? "envío real" : "simulado", txt: firmado.texto },
    { id: "wa", app: "WhatsApp", ic: "chat", de: `Comunidad de ${zona}`, etq: "simulado", txt: firmado.texto },
    { id: "sms", app: "Mensajes", ic: "sms", de: "SMS · Nina Willay", etq: "simulado", txt: firmado.sms || firmado.texto },
  ];
  return (
    <div className="tdt" role="img" aria-label={`Teléfono de Don Teodoro: le llegan el aviso por Telegram (${notis[0].etq}), WhatsApp y SMS (simulados)`}>
      <div className="tdt-pantalla">
        <div className="bl-reloj"><span>{dia}</span><b>{hora}</b></div>
        <div className="tdt-notis">
          {notis.map((n, k) => (
            <a key={n.id} className="bl-noti" href={enlace} target="_top" style={{ animationDelay: `${0.45 + k * 0.7}s` }}>
              <span className={`tdt-ic ${n.id}`} aria-hidden="true"><Icono n={n.ic} /></span>
              <span className="bl-txt"><span className="bl-app">{n.app}<small>ahora</small></span>
                <b>{n.de}<em className={`tdt-etq${n.etq === "envío real" ? " real" : ""}`}>{n.etq}</em></b>
                <span>{n.txt}</span></span>
            </a>))}
        </div>
      </div>
    </div>
  );
}

/* La fecha va con el número: si la base del servidor se reinició y el número es ahora de otro día, responde 409 */
async function enviarTelegram(id, fecha) {
  try {
    const r = await fetch(`/api/avisos/${id}/enviar?fecha=${fecha}`, { method: "POST" });
    const b = await r.json().catch(() => ({}));
    if (!r.ok) return { estado: "fallo", detalle: typeof b.detail === "string" ? b.detail : "El servidor no pudo enviarlo." };
    return { estado: b.estado, detalle: b.detalle };
  } catch (e) { return { estado: "fallo", detalle: "Sin conexión con el servidor." }; }
}

/* Pedir el aviso al servidor (POST /api/generar): GFS real de Open-Meteo → núcleo rht + vesp → semáforo por distrito.
   Tarda de 26 a 39 s (medido; casi todo es la descarga del GFS). Reglas de docs/producto/reglas-diseno:
   - 07: es una acción secundaria; la dominante de la pantalla sigue siendo firmar el parte.
   - 05: el estado y el error aparecen junto al botón; el error lleva su ícono y no usa el rojo de los niveles.
   - 08: verbos concretos; el avance muestra los segundos reales (no una barra inventada) y al terminar salta al día nuevo.
   Al terminar, recargar() trae el aviso nuevo a esta vista, a Mi zona dentro del aparato y a las otras pestañas. */
const hace = s => s < 90 ? `${s} s` : `${Math.round(s / 60)} min`;
const segs = x => x < 10 ? x.toFixed(1) : Math.round(x);   // 0.94 s del modelo no es «1 s»
function Pronostico({ fecha, o, onListo }) {
  const [st, setSt] = useState({ fase: "quieto" });   // quieto | pidiendo | listo | error
  const [seg, setSeg] = useState(0);
  useEffect(() => {
    if (st.fase !== "pidiendo") return;
    const t0 = Date.now(), id = setInterval(() => setSeg(Math.round((Date.now() - t0) / 1000)), 1000);
    return () => clearInterval(id);
  }, [st.fase]);
  /* Al cambiar de día el mensaje anterior se va solo (ficha 08: los modos vuelven al estado normal); lo que corre sigue */
  useEffect(() => { setSt(s => s.fase === "pidiendo" || (s.fase === "listo" && s.f === fecha) ? s : { fase: "quieto" }); }, [fecha]);
  if (!NW.API.servidor) return null;

  const pedir = async cual => {
    setSeg(0); setSt({ fase: "pidiendo", cual });
    const ctrl = new AbortController(), corte = setTimeout(() => ctrl.abort(), 180e3);
    try {
      const r = await fetch("/api/generar" + (cual === "dia" ? "?fecha=" + iso(fecha) : ""), { method: "POST", signal: ctrl.signal });
      const b = await r.json().catch(() => ({}));
      if (r.status === 429) throw new Error("Ya hay un aviso calculándose en el servidor. Espera un minuto y vuelve a intentar.");
      if (r.status === 502) throw new Error(`El servidor no pudo descargar el pronóstico o correr el modelo${typeof b.detail === "string" && b.detail.includes(": ") ? ` (${b.detail.split(": ").pop()})` : ""}.`);
      if (!r.ok) throw new Error(typeof b.detail === "string" ? b.detail : "El servidor no pudo calcular el aviso.");
      await NW.recargar();
      const f = b.fecha_lima.replace(/-/g, "");
      setSt({ fase: "listo", b, f });
      onListo(f);
    } catch (e) {
      setSt({ fase: "error", cual, msg: e.name === "AbortError" ? "El servidor tardó más de 3 minutos en responder." : e instanceof TypeError ? "Sin conexión con el servidor." : e.message });
    } finally { clearTimeout(corte); }
  };

  const pidiendo = st.fase === "pidiendo", b = st.b, lat = b?.latencia_s || {};
  return (
    <section className="pron" aria-labelledby="t-pron">
      <p className="pron-de" id="t-pron">{o.tipo === "producto"
        ? <>El parte de este día lo calculó el modelo con el <b>{o.meta.fuente}</b>.</>
        : <>El parte de este día viene del <b>archivo de validación de 2024</b>, no de un cálculo en vivo.</>}</p>
      <div className="pron-acc">
        {o.tipo !== "producto" && <button type="button" className="boton secundario" disabled={pidiendo} onClick={() => pedir("dia")}>
          <Icono n="actualizar" />Calcular este día con el GFS real</button>}
        <button type="button" className="boton pron-vivo" disabled={pidiendo} onClick={() => pedir("vivo")}>
          <span className="pron-punto" aria-hidden="true" /><Icono n="tarde" />Pedir el pronóstico en vivo</button>
      </div>
      {/* 12-dic: sin el texto del cálculo automático; solo se avisa mientras el servidor está calculando */}
      {st.fase === "quieto" && NW.API.auto?.calculando && <p className="pron-auto"><span className="pron-gira" aria-hidden="true" />El servidor está calculando el pronóstico de mañana. Aparece aquí al terminar, sin recargar.</p>}
      <div className="pron-estado" aria-live="polite">
        {pidiendo && <p className="pron-msg"><span className="pron-gira" aria-hidden="true" />
          <span>{st.cual === "dia" ? `Calculando el ${NW.fechaSinAnio(fecha)}` : "Calculando el pronóstico en vivo"}: descarga del GFS de Open-Meteo y luego el modelo. <b className="num">{seg} s</b> · suele tardar de 30 a 40 s.</span></p>}
        {st.fase === "listo" && <p className="pron-msg ok"><Icono n="bien" />
          <span>{b.reutilizado
            ? <>Este aviso ya se había calculado hace {hace(b.hace_s)}: se muestra el mismo para no repetir la descarga.</>
            : <>Aviso del <b>{NW.fechaLarga(st.f)}</b> calculado: descarga del GFS {segs(lat.gfs)} s, modelo {segs(lat.nucleo)} s.</>}</span></p>}
        {st.fase === "error" && <p className="pron-msg error" role="alert"><Icono n="alerta" className="ic-error" />
          <span><b>No se calculó el aviso.</b> {st.msg} El parte que ves no cambió.</span>
          <button type="button" className="enlace" onClick={() => pedir(st.cual)}>Volver a intentar</button></p>}
      </div>
    </section>
  );
}

/* La decisión, arriba */
function Decision({ fecha, o, conSenal, filasDia }) {
  const cab = <p className="d-fecha">Parte del {NW.fechaLarga(fecha)} <span className="tag">{o.tipo === "producto" ? "Modelo" : "Archivo 2024"}</span></p>;
  if (!conSenal.length) return (
    <header className="decision calma" aria-live="polite">{cab}<h1>No hay a quién avisar.</h1>
      <p className="d-sub">Ninguna lectura de quema (10&nbsp;a.&nbsp;m., 1 y 4&nbsp;p.&nbsp;m.) pasa el umbral en los distritos piloto. No significa que no haya riesgo: un fuego siempre puede escaparse.</p></header>
  );
  /* Distritos agrupados por sus lecturas con señal, en el orden de la lista */
  const grupos = new Map();
  conSenal.forEach(f => { const k = f.r.senal.map(x => x.h).join(","); grupos.set(k, [...(grupos.get(k) || []), f]); });
  const punto = t => /\.$/.test(t) ? t : t + ".";
  const horas = grupos.size === 1 ? punto(`Tarde peligrosa en ${NW.lecturasReloj(conSenal[0].r.senal)}`)
    : punto(`Tarde peligrosa: ${[...grupos.values()].map(g => `${nombresDe(g)} en ${NW.lecturasReloj(g[0].r.senal)}`).join("; ")}`);
  const sin = filasDia.filter(f => !(f.r && f.r.senal.length)).map(f => f.zona);
  const f = conSenal.reduce((a, b) => (b.r.peor.nivel > a.r.peor.nivel || (b.r.peor.nivel === a.r.peor.nivel && b.r.peor.rh < a.r.peor.rh) ? b : a));
  const p = f.r.peor;
  return (
    <header className="decision" aria-live="polite">{cab}<h1>Toca avisar a <em>{nombresDe(conSenal)}.</em></h1>
      <p className="d-sub">{horas}{sin.length ? ` ${NW.yLista(sin)} sin señal elevada.` : ""} El aviso ya está redactado: revísalo y fírmalo.</p>
      <p className="d-pico"><Icono n="fuego" /><span>Lo más fuerte: <b>{f.zona}, {NW.relojLista([p.h])}</b> · humedad {Math.round(p.rh)} % ({NW.palabrasRH(p.rh)}), viento {Math.round(p.v)} km/h ({NW.palabrasViento(p.v)}).</span></p>
    </header>
  );
}

/* Mapa: la 1 p. m. (el prototipo solo trae esa hora), con los distritos rotulados en el mismo lienzo */
function pintarCeldas(cv, dia) {
  const m = M, cx = cv.getContext("2d"), filas = m.lats.length, cols = m.lons.length, t = cv.width / cols;
  for (let i = 0; i < filas; i++) for (let j = 0; j < cols; j++) { cx.fillStyle = COLOR[dia.modelo[i][j]]; cx.fillRect(j * t, (filas - 1 - i) * t, Math.ceil(t), Math.ceil(t)); }
  return { cx, filas, cols, t };
}
function MapaPd({ fecha }) {
  const ref = useRef(null);
  useEffect(() => {
    const m = M, dia = m.dias[fecha], cv = ref.current, cx = cv.getContext("2d");
    cx.fillStyle = "#ECE7DF"; cx.fillRect(0, 0, cv.width, cv.height);
    if (!dia) {
      cx.fillStyle = "#4D4842"; cx.font = "500 22px Archivo, sans-serif";
      ["El mapa de la 1 p. m. solo", "existe para el archivo de 2024.", "", "La lista de distritos sí usa", "la salida del modelo de este día."].forEach((l, i) => cx.fillText(l, 26, 60 + i * 32));
      return;
    }
    const { filas, t } = pintarCeldas(cv, dia);
    const lat0 = m.lats[0], dLat = (m.lats[filas - 1] - lat0) / (filas - 1), lon0 = m.lons[0], dLon = (m.lons[m.lons.length - 1] - lon0) / (m.lons.length - 1);
    const dibujar = () => {
      cx.font = "700 19px Archivo, sans-serif";
      let abajo = -Infinity;
      ZONAS.map(([z]) => { const zz = NW.D.zonas[z]; return { z, px: ((zz.lon - lon0) / dLon + 0.5) * t, py: (filas - 1 - (zz.lat - lat0) / dLat + 0.5) * t }; })
        .sort((a, b) => a.py - b.py).forEach(({ z, px, py }) => {
          const tw = cx.measureText(z).width, ly = Math.max(py, abajo + 38); abajo = ly;
          const lx = Math.min(px + 30, cv.width - tw - 26);
          cx.strokeStyle = "rgba(236,232,225,.9)"; cx.lineWidth = 2; cx.beginPath(); cx.moveTo(px, py); cx.lineTo(lx, ly); cx.stroke();
          cx.fillStyle = "#F7F4EE"; cx.beginPath(); cx.arc(px, py, 8, 0, 7); cx.fill(); cx.strokeStyle = "rgba(15,19,22,.8)"; cx.lineWidth = 4; cx.stroke();
          cx.fillStyle = "rgba(15,19,22,.92)"; cx.beginPath(); cx.roundRect ? cx.roundRect(lx, ly - 17, tw + 20, 34, 8) : cx.rect(lx, ly - 17, tw + 20, 34); cx.fill();
          cx.fillStyle = "#F7F4EE"; cx.fillText(z, lx + 10, ly + 7);
        });
    };
    /* Los rótulos esperan a la fuente de la casa para no salir en la del sistema */
    (document.fonts ? document.fonts.load("700 19px Archivo") : Promise.resolve()).then(dibujar, dibujar);
  }, [fecha]);
  return (
    <figure className="mapa-pd">
      <div className="m-cab"><span>Cuadros de 3 km</span><span className="mono">1 p. m.</span></div>
      <ViewTransition name="nw-mapa" share="vt-mapa"><canvas ref={ref} width="420" height="840" role="img" aria-label="Mapa del dominio del modelo con el nivel de peligro por cuadro a la 1 p. m." /></ViewTransition>
      <figcaption><span><i className="mk n2" />Rojo</span><span><i className="mk n1" />Ámbar</span><span><i className="mk n0 sin" />Verde</span></figcaption>
    </figure>
  );
}

/* Pestañas del aviso: flechas para moverse; la píldora se desliza a la elegida */
function Pestanas({ tab, onTab }) {
  const T = [["msg", "App y WhatsApp", "panel-msg"], ["sms", "SMS", "panel-sms"], ["per", "Perifoneo", "panel-per"], ["qu", "Quechua", "panel-qu"]];
  const refs = useRef({});
  return (
    <div className="pestanas con-resalte" role="tablist" aria-label="Versión del aviso">
      {T.map(([k, t, panel], i) => (
        <button key={k} ref={el => (refs.current[k] = el)} type="button" role="tab" id={`tab-${k}`} aria-selected={tab === k} aria-controls={panel} tabIndex={tab === k ? 0 : -1}
          onClick={() => onTab(k)}
          onKeyDown={e => { const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (!d) return; e.preventDefault(); const n = T[(i + d + T.length) % T.length][0]; onTab(n); refs.current[n]?.focus(); }}>
          {tab === k && <motion.span layoutId="tab-pd" className="resalte" transition={{ type: "spring", stiffness: 420, damping: 36 }} aria-hidden="true" />}
          {t}
        </button>
      ))}
    </div>
  );
}

/* El texto crece con lo que tiene: nada de barras dentro de la burbuja */
function Texto({ id, rows, valor, visible, onCambio }) {
  const ref = useRef(null);
  const ajustar = () => { const t = ref.current; if (t && t.offsetParent) { t.style.height = "auto"; t.style.height = t.scrollHeight + "px"; } };
  useLayoutEffect(ajustar, [valor, visible]);
  useEffect(() => { addEventListener("resize", ajustar); return () => removeEventListener("resize", ajustar); }, []);
  return <textarea ref={ref} id={id} rows={rows} spellCheck="true" value={valor} onChange={e => onCambio(e.target.value)} />;
}
const Borrador = ({ mio, onRestaurar }) => (
  <p className="borrador" aria-live="polite">{mio && <><Icono n="lapiz" /><span>Texto tuyo, conservado aunque cambies de día. Revisa que nombre a los distritos correctos.</span> <button type="button" className="enlace" onClick={onRestaurar}>Usar el texto propuesto</button></>}</p>
);

/* Teléfono del escenario: la pantalla de bloqueo con la notificación de las 5 p. m. (simulada) */
function Bloqueo({ fecha, conSenal, onAbrir }) {
  const ref = useRef(null);
  const antes = new Date(Date.UTC(+fecha.slice(0, 4), +fecha.slice(4, 6) - 1, +fecha.slice(6, 8) - 1));
  const fAntes = `${antes.getUTCFullYear()}${String(antes.getUTCMonth() + 1).padStart(2, "0")}${String(antes.getUTCDate()).padStart(2, "0")}`;
  useEffect(() => { const dia = M.dias[fecha]; if (dia) pintarCeldas(ref.current, dia); }, []);
  useEffect(() => { document.documentElement.classList.add("bloqueado"); return () => document.documentElement.classList.remove("bloqueado"); }, []);
  return (
    <motion.div className="bloqueo" exit={{ y: "-100%", opacity: .6, transition: { duration: .56, ease: [.7, 0, .25, 1] } }}>
      <canvas className="bl-fondo" ref={ref} width="140" height="280" aria-hidden="true" />
      <div className="bl-reloj"><span>{NW.fechaSinAnio(fAntes)}</span><b>5:00</b></div>
      <button className="bl-noti" type="button" onClick={onAbrir}>
        <img src={recurso("marca/icono-app.svg")} alt="" />
        <span className="bl-txt"><span className="bl-app">Nina Willay<small>ahora</small></span><b>Tu parte del {NW.fechaSinAnio(fecha)} está listo</b>
          <span>{conSenal.length ? `Toca avisar a ${nombresDe(conSenal)}. Revísalo y fírmalo.` : "Ningún distrito piloto tiene señal: no hay aviso que firmar."}</span></span>
      </button>
      <p className="bl-pie">Notificación simulada · tócala para abrir el parte</p>
    </motion.div>
  );
}

/* ---------- Quechua en el Parte del día ----------
   Solo lectura: la oficina ve qué le llega en quechua a quien lo pida, pero no lo edita, porque puede no hablarlo y un
   cambio rompería la validación (y podría cambiar el sentido de riesgo, regla A3). Las frases las traduce un hablante
   en «Reglas del quechua». El castellano sigue siendo el aviso principal. */
function QuechuaParte({ sel, fecha, mensaje, qu, visible, onQu }) {
  const rs = useRunasimi();
  const ref = useRef(null);
  const [st, setSt] = useState({ fase: "quieto" });
  const a = sel.length ? avisoQu(rs, { zonas: sel.map(f => f.zona), fecha, hs: horasDe(sel), peligro: true }) : null;
  const claves = clavesQu(rs);
  const pasar = async () => {
    setSt({ fase: "traduciendo" });
    try { const b = await traducirQu(mensaje); onQu({ qu: b.qu, de: mensaje }); setSt({ fase: "quieto" }); }
    catch (e) { setSt({ fase: "error", msg: e instanceof TypeError ? "Sin conexión con el servidor." : e.message }); }
  };
  const traduciendo = st.fase === "traduciendo", viejo = qu && qu.de !== mensaje;
  return (
    <div className="qu-parte">
      <section className="qu-pasar" aria-labelledby="t-qu-pasar">
        <h3 id="t-qu-pasar">Tu mensaje, también en quechua</h3>
        <p className="qu-de">Toma lo que escribiste en «App y WhatsApp» y lo pasa a quechua. Sale debajo del castellano por la app, WhatsApp y Telegram; el SMS va solo en castellano, para que quepa.</p>
        <div className="qu-acc">
          <button className="boton secundario" type="button" disabled={!mensaje || traduciendo || !NW.API.servidor} onClick={pasar}>
            <Icono n="idioma" />{traduciendo ? "Traduciendo…" : qu ? "Volver a pasar a quechua" : "Pasar a quechua"}</button>
          {qu && <button className="enlace" type="button" onClick={() => onQu(null)}>Quitar el quechua</button>}
        </div>
        {!NW.API.servidor && <p className="aviso-estado">Para traducir hace falta el servidor de Nina Willay.</p>}
        {st.fase === "error" && <p className="pron-msg error" role="alert"><Icono n="alerta" className="ic-error" />
          <span><b>No se tradujo.</b> {st.msg}</span><button type="button" className="enlace" onClick={pasar}>Volver a intentar</button></p>}
        {qu && <div className="burbuja">
          <p className="b-de"><span className="b-ic"><Icono n="idioma" /></span><span><b>Quechua</b> · traducción automática (Google), por validar con un hablante</span></p>
          <label className="oculto" htmlFor="mensaje-qu">Mensaje en quechua</label>
          <Texto id="mensaje-qu" rows={4} valor={qu.qu} visible={visible} onCambio={v => onQu({ ...qu, qu: v })} />
        </div>}
        {viejo && <p className="borrador"><Icono n="lapiz" /><span>Cambiaste el castellano después de traducir: vuelve a pasarlo a quechua para que los dos digan lo mismo.</span></p>}
      </section>
      {a && <section className="qu-pasar">
        <p className="qu-de">Así lo lee quien pide el quechua en Mi zona. Lo tradujo y validó <b>{rs.validado_por}</b>{rs.fecha_validacion ? ` (${rs.fecha_validacion})` : ""}.</p>
        <div className="qu-texto" lang="qu">{partesQu(a).map((t, k) => <p key={k}>{k ? t : <b>{t}</b>}</p>)}</div>
      </section>}
      {claves.length > 0 && <section className="qu-pasar" aria-labelledby="t-qu-claves">
        <h3 id="t-qu-claves">Palabras clave que ve el agricultor en Mi zona</h3>
        <ul className="qu-claves">{claves.map(x => <li key={x.k}><b lang="qu">{x.qu}</b><small>{x.es}</small></li>)}</ul>
        <p className="qu-de">{rs.claves.fuente}. {rs.claves.estado}.</p>
      </section>}
      <button type="button" className="boton secundario qu-reglas" onClick={() => ref.current?.showModal()}><Icono n="idioma" />Reglas del quechua</button>
      <ReglasQuechua dlg={ref} rs={rs} />
    </div>
  );
}

/* Las reglas de diseño (docs/producto/reglas-diseno) que guían las partes en quechua, y las frases para el hablante */
const REGLAS_QU = [
  ["El castellano va primero.", "El quechua aparece debajo y solo si la persona lo pide. La acción principal sigue siendo una sola.", "07"],
  ["Solo lo importante.", "El nivel, las horas, la frase de riesgo y la alternativa. El resto de la pantalla no se traduce.", "06"],
  ["Frases cortas y palabras de todos los días.", "Nada de palabras técnicas como «lectura», «señal» o «modelo».", "06"],
  ["Riesgo, nunca permiso.", "Ninguna frase puede sonar a un permiso para quemar, y siempre va una alternativa.", "A3"],
  ["Mismo lugar, mismo estilo.", "El botón de quechua está siempre al lado del audio, en todas las tarjetas.", "01"],
  ["Nunca solo el color.", "Cada nivel lleva su palabra y su ícono, también en quechua.", "04"],
  ["El audio suena solo al tocarlo.", "Nunca suena solo; mientras suena, el botón dice «Detener».", "05"],
  ["Lo valida un hablante de quechua de Áncash.", "Mientras tanto, las palabras clave y el mensaje de la oficina salen de Google Translate, siempre con el rótulo «traducción automática, por validar». Las frases del aviso completo solo se muestran con el nombre de quien las validó.", "datos"],
];
function ReglasQuechua({ dlg, rs }) {
  const [form, setForm] = useState(null);
  const [st, setSt] = useState({ fase: "quieto" });
  const abrir = () => { if (rs) setForm({ frases: Object.fromEntries(Object.entries(rs.frases).map(([k, f]) => [k, f.qu || ""])), validado_por: rs.validado_por || "" }); setSt({ fase: "quieto" }); };
  const guardar = async e => {
    e.preventDefault();
    setSt({ fase: "guardando" });
    try {
      const r = await fetch("/api/runasimi", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(form) });
      const b = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(typeof b.detail === "string" ? b.detail : "El servidor no guardó la traducción.");
      await recargarRunasimi();
      setSt({ fase: "listo", completo: b.completo, faltan: b.faltan.length });
    } catch (err) { setSt({ fase: "error", msg: err instanceof TypeError ? "Sin conexión con el servidor." : err.message }); }
  };
  return (
    <dialog ref={dlg} className="dlg-qu" aria-labelledby="t-reglas-qu" onToggle={e => e.newState === "open" && abrir()}>
      <form method="dialog" className="dlg-qu-cab"><h2 id="t-reglas-qu">Reglas del quechua</h2><button className="enlace" aria-label="Cerrar">Cerrar</button></form>
      <section aria-labelledby="t-rq-reglas"><h3 id="t-rq-reglas">Reglas de diseño</h3>
        <ol className="rq-lista">{REGLAS_QU.map(([t, d, f]) => <li key={t}><b>{t}</b> {d} <span className="rq-ficha">{f === "A3" ? "Regla A3" : f === "datos" ? "Cero datos inventados" : `Ficha ${f}`}</span></li>)}</ol>
        <p className="rq-pie">Las nueve fichas completas están en <code>docs/producto/reglas-diseno</code>.</p>
      </section>
      {form && <form className="rq-form" onSubmit={guardar} aria-labelledby="t-rq-frases">
        <h3 id="t-rq-frases">Frases para el hablante</h3>
        <p className="rq-pie">Variedad: {rs.variedad}. Deja <code>{"{zona}"}</code>, <code>{"{dia}"}</code> y <code>{"{horas}"}</code> tal cual: la app los completa. Solo se guarda desde la computadora del servidor.</p>
        {Object.entries(rs.frases).map(([k, f]) => <div className="rq-fila" key={k}>
          <label htmlFor={`rq-${k}`}><span className="rq-es">{f.es}</span>{f.nota && <span className="rq-nota">{f.nota}</span>}</label>
          <input id={`rq-${k}`} lang="qu" value={form.frases[k]} onChange={e => setForm(x => ({ ...x, frases: { ...x.frases, [k]: e.target.value } }))} placeholder="En quechua de Áncash" />
        </div>)}
        <div className="rq-fila"><label htmlFor="rq-quien"><span className="rq-es">Lo tradujo y validó</span><span className="rq-nota">Nombre del hablante. Sin este nombre, el quechua no se muestra.</span></label>
          <input id="rq-quien" value={form.validado_por} onChange={e => setForm(x => ({ ...x, validado_por: e.target.value }))} /></div>
        <div className="rq-acc" aria-live="polite">
          <button className="boton principal" type="submit" disabled={st.fase === "guardando"}>Guardar la traducción</button>
          {st.fase === "listo" && <p className="pron-msg ok"><Icono n="bien" /><span>{st.completo ? "Guardado. El quechua ya aparece en Mi zona para quien lo pida." : st.faltan ? `Guardado. Faltan ${st.faltan} frases para mostrarlo.` : "Guardado. Falta el nombre de quien validó para mostrarlo."}</span></p>}
          {st.fase === "error" && <p className="pron-msg error" role="alert"><Icono n="alerta" className="ic-error" /><span>{st.msg}</span></p>}
        </div>
      </form>}
    </dialog>
  );
}
