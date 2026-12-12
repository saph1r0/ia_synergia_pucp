/* Nina Willay · Mi zona (el agricultor). Porta prototipo/agricultor.html con las mismas reglas:
   «mañana» solo con un pronóstico real (E2), lecturas y no intervalos (E12), riesgo y alternativa, nunca permiso (A3),
   la zona elegida se conserva si la búsqueda falla (E5). En pantallas anchas se muestra dentro de un aparato.
   Movimiento: elegir la chacra o cambiar de día corre dentro de una transición: el contenido se cruza en lugar de saltar. */
import { ViewTransition, startTransition, useEffect, useMemo, useRef, useState } from "react";
import * as NW from "../lib/nw.js";
import { useDatos } from "../lib/useDatos.js";
import { Icono, Marca } from "../lib/iconos.jsx";
import { recurso } from "../lib/rutas.js";
import { useRunasimi, avisoQu, textoQu, partesQu, clavesQu } from "../lib/runasimi.js";
import { M, pintarRecorte } from "../lib/lienzo.js";
import EstadoDatos from "../componentes/EstadoDatos.jsx";
import Escenario, { useEscenario, prefijoMarco, ponerDireccion, VolverAlAparato } from "../componentes/Aparato.jsx";
import { CabeceraApp } from "../componentes/Nav.jsx";
import { marcoActual } from "../lib/rutas.js";

const CLAVE = "nina-willay-zona";
const CLAVE_IDIOMA = "nina-willay-idioma";
const NOMBRES = NW.PILOTOS.map(p => p.zona);
const COBERTURA = <>Por ahora Nina Willay cubre <b>Marcará, Carhuaz y Yungay</b>, en el Callejón de Huaylas (Áncash). Arequipa y otras regiones todavía no tienen cobertura: el modelo solo funciona en este dominio.</>;
const hay = r => !!(r && r.senal.length);
/* Sin peligro: las horas que se nombran son las de quema sin señal, o todas las leídas */
const horasSinPeligro = r => r.quemaSinSenal.length ? r.quemaSinSenal : r.leidas;
/* Horas como las dice la gente: 13 → «1 p. m.»; «1 y 4 p. m.» */
const suf = h => h < 12 ? "a. m." : "p. m.";
const reloj = h => `${h % 12 || 12} ${suf(h)}`;
const yL = a => a.length <= 1 ? a.join("") : `${a.slice(0, -1).join(", ")} y ${a[a.length - 1]}`;
const relojLista = hs => { const a = hs.map(x => typeof x === "number" ? x : x.h); return a.every(h => suf(h) === suf(a[0])) ? `${yL(a.map(h => h % 12 || 12))} ${suf(a[0])}` : yL(a.map(reloj)); };
const alas = h => `${(h % 12 || 12) === 1 ? "la" : "las"} ${reloj(h)}`;
/* «Mañana» solo si el dato es un pronóstico real para el día siguiente en Lima (E2) */
function esManana(f) {
  if (NW.origen(f).tipo !== "producto") return false;
  return new Date(Date.now() - 5 * 3600e3 + 864e5).toISOString().slice(0, 10).replace(/-/g, "") === f;
}

export default function MiZona() {
  const escenario = useEscenario();
  if (escenario) return (
    <Escenario pagina="mi-zona" defecto="telefono" clave="nina-willay-aparato" etiqueta="Ver Mi zona en"
      titulos={{ telefono: "Mi zona en un teléfono", laptop: "Mi zona en una laptop" }}
      titulo={<>Así le llega el aviso a <em>Don Teodoro.</em></>}
      bajada="La misma Mi zona en el teléfono y en la laptop. Elige el aparato; dentro de la pantalla puedes tocar y desplazarte." />
  );
  return <><VolverAlAparato /><App /></>;
}

function App() {
  const version = useDatos();   // sube cuando llega un aviso nuevo (nw.js, recargar())
  const fechas = useMemo(() => NW.fechasDisponibles(), [version]);
  const params = new URLSearchParams(location.search);
  const [fecha, setFecha] = useState(() => NW.fechaInicial(fechas, params.get("fecha")));
  const [zona, setZona] = useState(() => {
    if (NOMBRES.includes(params.get("zona"))) return params.get("zona");
    if (!params.has("elegir")) { try { const g = localStorage.getItem(CLAVE); if (NOMBRES.includes(g)) return g; } catch (e) {} }
    return null;
  });
  /* Quechua: una preferencia, no un modo. Se recuerda en el teléfono y viaja en el enlace (&idioma=qu), para que
     quien recibió el aviso en quechua no tenga que volver a pedirlo (ficha 07: no obligar a recordar) */
  const [qu, setQu] = useState(() => {
    if (params.get("idioma")) return params.get("idioma") === "qu";
    try { return localStorage.getItem(CLAVE_IDIOMA) === "qu"; } catch (e) { return false; }
  });
  const cambiarQu = () => setQu(v => { try { localStorage.setItem(CLAVE_IDIOMA, v ? "es" : "qu"); } catch (e) {} return !v; });
  const [previa, setPrevia] = useState(null);   // zona elegida antes de «Cambiar»: se conserva si la nueva búsqueda falla (E5)
  const [nota, setNota] = useState("");
  const enMarco = !!marcoActual();

  /* La dirección sigue al estado (y avisa al escenario si está dentro del aparato) */
  useEffect(() => {
    ponerDireccion(prefijoMarco() + (zona ? `zona=${encodeURIComponent(zona)}&fecha=${fecha}` : `elegir&fecha=${fecha}`) + (qu ? "&idioma=qu" : ""));
    document.title = zona ? `${zona} · Mi zona · Nina Willay` : "¿Dónde está tu chacra? · Nina Willay";
    if ("speechSynthesis" in window) speechSynthesis.cancel();
  }, [zona, fecha, qu]);

  const elegir = (z, n) => {
    try { localStorage.setItem(CLAVE, z); } catch (e) {}
    startTransition(() => { setZona(z); setPrevia(null); setNota(n || ""); });
    window.scrollTo({ top: 0 });
  };
  const cambiar = () => startTransition(() => { setPrevia(zona); setZona(null); });
  const irDia = f => { startTransition(() => setFecha(f)); window.scrollTo({ top: 0, behavior: NW.quieto() ? "auto" : "smooth" }); };

  const o = NW.origen(fecha);
  return (
    <>
      {enMarco && <CabeceraApp vista="Mi zona" />}
      <main className="mz">
        {!zona && <EstadoDatos fecha={fecha} />}
        <ViewTransition key={zona ? "aviso" : "elegir"} enter="vt-entra" exit="vt-sale" update="none">
          <div>
            {zona
              ? <Aviso zona={zona} fecha={fecha} fechas={fechas} nota={nota} onCambiar={cambiar} onDia={irDia} qu={qu} onQu={cambiarQu} />
              : <Elegir fecha={fecha} previa={previa} onElegir={elegir} />}
          </div>
        </ViewTransition>
        <p className="nota-pie">{(o.tipo === "producto"
          ? `Calculado por el modelo a partir del pronóstico global (${o.meta.fuente}), en cuadros de 3 km.`
          : "Ejemplo con salidas reales del modelo para julio y agosto de 2024: no es un pronóstico en vivo.")
          + " Lecturas cada 3 horas. Los límites del aviso todavía se ajustan, y el texto de un día sin señal está por validar con agricultores."}</p>
      </main>
    </>
  );
}

/* ---------- Paso 1: elegir dónde está la chacra ---------- */
function Elegir({ fecha, previa, onElegir }) {
  const [q, setQ] = useState("");
  const [ubicando, setUbicando] = useState(false);
  const [ubic, setUbic] = useState(null);
  const buscar = useRef(null);
  useEffect(() => { if (previa) buscar.current?.focus(); }, []);
  const lugares = NW.PILOTOS.map(p => ({ ...p, clave: NW.sinTildes(p.zona + " " + p.prov), r: NW.resumenDia(p.zona, fecha) }));
  const visibles = lugares.filter(l => !NW.sinTildes(q) || l.clave.includes(NW.sinTildes(q)));

  const usarUbicacion = () => {
    if (!("geolocation" in navigator)) { setUbic("Tu teléfono no permite usar la ubicación aquí. Elige tu distrito en la lista."); return; }
    setUbicando(true); setUbic(null);
    navigator.geolocation.getCurrentPosition(pos => {
      setUbicando(false);
      const { latitude: la, longitude: lo } = pos.coords;
      if (!NW.dentroDelDominio(la, lo)) { setUbic(<>Tu ubicación está fuera de la zona que cubre Nina Willay. {COBERTURA} Elige un distrito en la lista.</>); return; }
      const c = NW.pilotoCercano(la, lo), d = Math.round(c.km);
      onElegir(c.zona, d > 15 ? `Tu chacra está a unos ${d} km de ${c.zona}, el distrito con aviso más cercano. Allá el aviso puede no ser exacto.` : `Usamos tu ubicación: estás a unos ${d} km de ${c.zona}.`);
    }, err => {
      setUbicando(false);
      setUbic(err.code === 1 ? "No diste permiso para usar tu ubicación. Elige tu distrito en la lista." : "No pudimos saber tu ubicación. Elige tu distrito en la lista.");
    }, { timeout: 12000, maximumAge: 600000 });
  };

  return (
    <section className="elegir" aria-labelledby="t-chacra">
      <h1 className="zona-titulo" id="t-chacra">¿Dónde está tu chacra?</h1>
      <p className="guia">Elige tu distrito y mira en qué horas de la tarde el fuego de una quema se escapa fácil.</p>
      {previa && <p className="volver"><button className="enlace" type="button" onClick={() => onElegir(previa)}><Icono n="flecha" />Volver al aviso de {previa}</button></p>}
      <button className="boton negro ancho" type="button" onClick={usarUbicacion} disabled={ubicando}><Icono n="ubicacion" />{ubicando ? "Buscando tu ubicación…" : "Usar mi ubicación"}</button>
      <p className="leyenda" aria-live="polite">{ubic}</p>
      <label className="buscar"><Icono n="buscar" /><span className="oculto">Busca tu distrito</span>
        <input ref={buscar} type="search" placeholder="Escribe tu distrito" autoComplete="off" enterKeyHint="go" value={q}
          onChange={e => setQ(e.target.value)}
          onKeyDown={e => { if (e.key === "Enter" && visibles[0]) { e.preventDefault(); onElegir(visibles[0].zona); } }} />
      </label>
      <div className="lugares">
        {visibles.map(({ zona: z, prov, r }) => (
          <button key={z} className="lugar" type="button" onClick={() => onElegir(z)}>
            <span><b>{z}</b><small>{prov}</small></span>
            {!r ? <span className="nivel sin-dato">Sin lecturas</span>
              : hay(r) ? <span className="nivel n2"><Marca n={2} />Tarde peligrosa</span> : <span className="nivel n0"><Marca n={0} />Sin señal de peligro</span>}
            <Icono n="flecha" />
          </button>
        ))}
      </div>
      {!visibles.length && <p className="sin-lugar" aria-live="polite">No encontramos «{q.trim()}». {COBERTURA} Si tu chacra está cerca de uno de estos distritos, elige ese.</p>}
      <p className="leyenda">Por ahora Nina Willay avisa en estos 3 distritos del Callejón de Huaylas (Áncash); Arequipa todavía no tiene cobertura. El aviso de cada uno es para el {NW.fechaLarga(fecha)}.</p>
    </section>
  );
}

/* ---------- Paso 2: el aviso, abierto ---------- */
function Aviso({ zona, fecha, fechas, nota, onCambiar, onDia, qu, onQu }) {
  const r = NW.resumenDia(zona, fecha), o = NW.origen(fecha);
  const rs = useRunasimi();
  const [porque, setPorque] = useState(false);
  const [estado, setEstado] = useState("");
  const [hablando, setHablando] = useState(false);
  useEffect(() => { setPorque(false); setHablando(false); }, [fecha, zona]);

  const aQu = r ? avisoQu(rs, { zonas: [zona], fecha, hs: hay(r) ? r.senal : horasSinPeligro(r), peligro: hay(r) }) : null;
  /* Texto para escuchar y compartir: fecha absoluta, horas y alternativa; nunca un permiso */
  const texto = () => {
    if (!r) return "";
    const f = NW.fechaLarga(fecha);
    if (!hay(r)) return `${zona}, ${f}: a las ${relojLista(horasSinPeligro(r))} no vemos peligro. Eso no significa que no haya riesgo: ten agua a la mano, limpia un cortafuego y nunca dejes un fuego solo.`;
    return `${zona}, ${f}: tarde peligrosa. A las ${relojLista(r.senal)}, un fuego se escapa fácil. Evita hacer fuego en ${r.senal.length > 1 ? "esas horas" : "esa hora"}. Mejor: incorpora el rastrojo o haz un cortafuego. Nunca dejes un fuego solo.`;
  };
  const escuchar = () => {
    if (!("speechSynthesis" in window)) { setEstado("Este navegador no puede leer en voz alta."); return; }
    if (speechSynthesis.speaking) { speechSynthesis.cancel(); setHablando(false); return; }
    const u = new SpeechSynthesisUtterance(texto());
    u.lang = "es-PE"; u.rate = 0.92;
    u.onend = u.onerror = () => setHablando(false);
    setHablando(true); speechSynthesis.speak(u);
    setEstado(`Leyendo el aviso en castellano con la voz del teléfono.${qu ? " El audio en quechua llegará cuando un hablante lo grabe." : ""}`);
  };
  const compartir = async () => {
    const ks = clavesQu(rs, hay(r));
    const tq = !qu ? "" : aQu ? textoQu(aQu) : ks.length ? `En quechua (traducción automática, por validar): ${ks.map(x => x.qu).join(". ")}.` : "";   // si la persona lee en quechua, comparte los dos idiomas
    const t = texto() + (tq ? `\n\n${tq}` : "") + (o.tipo === "archivo" ? " (Nina Willay, prototipo con datos de 2024)" : " (Nina Willay, prototipo)");
    try {
      if (navigator.share) { await navigator.share({ title: "Nina Willay", text: t }); return; }
      await navigator.clipboard.writeText(t);
      setEstado("Aviso copiado. Pégalo en el grupo de WhatsApp de tu familia o comunidad.");
    } catch (e) { if (e && e.name !== "AbortError") setEstado("No se pudo compartir desde este navegador."); }
  };

  return (
    <section className="mz-aviso" aria-label="Aviso de tu zona">
      <div className="mz-barra">
        <div className="mi-chacra"><Icono n="ubicacion" /><span>Tu chacra: <b>{zona}</b></span><button className="enlace" type="button" onClick={onCambiar}>Cambiar</button></div>
      </div>
      {nota && <p className="leyenda" aria-live="polite">{nota}</p>}

      <div className="mz-grid">
        <div className="mz-principal">
          <ViewTransition update="vt-cambio" default="none">
            <div aria-live="polite">
              <EstadoDatos fecha={fecha} />
              <Carta zona={zona} fecha={fecha} r={r} o={o} hablando={hablando} onEscuchar={escuchar} qu={qu} onQu={onQu} aQu={aQu} rs={rs} />
              {r && <Linea r={r} />}
              {r && <QueHacer r={r} />}
            </div>
          </ViewTransition>
          <div className="mz-acciones">
            <button className="boton principal" type="button" onClick={compartir} disabled={!r}><Icono n="compartir" />Compartir con mi familia</button>
            <button className="boton secundario" type="button" aria-expanded={porque} aria-controls="panel-porque" disabled={!r} onClick={() => setPorque(v => !v)}><Icono n="pregunta" />¿Por qué?</button>
          </div>
          <p className="leyenda" aria-live="polite">{estado}</p>
          {porque && r && <section className="porque" id="panel-porque" aria-label="Por qué"><Porque zona={zona} r={r} /></section>}
        </div>
        <aside className="mz-lado">
          <Quebrada zona={zona} fecha={fecha} />
          <Semana zona={zona} fecha={fecha} fechas={fechas} onDia={onDia} />
          <GrupoTelegram zona={zona} />
        </aside>
      </div>
    </section>
  );
}

function Carta({ zona, fecha, r, o, hablando, onEscuchar, qu, onQu, aQu, rs }) {
  const fechaTxt = esManana(fecha) ? `Mañana, ${NW.fechaLarga(fecha)}` : `Aviso para el ${NW.fechaLarga(fecha)}`;
  const cab = <>
    <header className="c-cab"><span className="c-marca"><img src={recurso("marca/simbolo.svg")} alt="" /></span><span className="c-de"><b>Nina Willay</b><span>{zona}</span></span><span className="tag">{o.tipo === "producto" ? "Modelo" : "Archivo 2024"}</span></header>
    <h1 className="c-fecha">{fechaTxt}</h1>
  </>;
  if (!r) return <article className="carta vacia">{cab}<p className="c-palabra"><Icono n="reloj" />Sin lecturas para este día</p><p className="c-frase">El modelo no tiene datos de esta fecha en {zona}. Elige otro día de la semana.</p></article>;
  const falta = r.quemaFaltan.length ? <p className="c-falta">Falta {r.quemaFaltan.length > 1 ? "las lecturas" : "la lectura"} de {relojLista(r.quemaFaltan)}: no sabemos cómo estará el aire a esa hora.</p> : null;
  /* Dos botones, en el mismo lugar en los dos estados de la tarjeta (ficha 01): primero el audio en castellano
     (la prioridad) y al lado el quechua, que solo agrega su bloque debajo si la persona lo pide */
  const listoQu = !!rs?.completo;
  const escuchar = <div className="c-botones">
    <button className="boton c-escuchar" type="button" onClick={onEscuchar}><Icono n={hablando ? "pausa" : "play"} />{hablando ? "Detener" : "Escuchar el aviso"}</button>
    <button className={`boton c-qu${qu ? " activo" : ""}`} type="button" aria-pressed={qu} onClick={onQu}
      aria-label={listoQu ? `${rs.frases.boton.qu} (leer en quechua)` : "Leer en quechua"}>
      <Icono n="idioma" /><span lang={listoQu ? "qu" : undefined}>{listoQu ? rs.frases.boton.qu : "Quechua"}</span></button>
  </div>;
  /* Sin frases validadas: las palabras clave de Google Translate, cada una con su castellano debajo y el rótulo honesto */
  const claves = clavesQu(rs, hay(r));
  const bloqueQu = !qu ? null : aQu
    ? <div className="c-qu-bloque" lang="qu">{partesQu(aQu).map((t, k) => <p key={k} className={k ? undefined : "c-qu-nivel"}>{t}</p>)}</div>
    : claves.length ? <div className="c-qu-bloque c-qu-claves">
        <ul>{claves.map((x, k) => <li key={x.k}><b lang="qu" className={k ? undefined : "c-qu-nivel"}>{x.qu}</b><span>{x.es}</span></li>)}</ul>
        <p className="c-qu-fuente">Palabras clave en quechua · traducción automática (Google), por validar con hablantes de Áncash.</p>
      </div>
    : <p className="c-qu-pronto" role="status"><b>Quechua de Áncash: pronto.</b> Un hablante lo está traduciendo y validando.</p>;
  if (hay(r)) return (
    <article className="carta peligro">{cab}
      <p className="c-palabra"><Icono n="fuego" />Tarde peligrosa</p>
      <p className="c-horas num">{relojLista(r.senal)}</p>
      <p className="c-frase">A {r.senal.length > 1 ? "esas horas" : "esa hora"}, <b>un fuego se escapa fácil.</b></p>{falta}{bloqueQu}{escuchar}
    </article>
  );
  return (
    <article className="carta seguro">{cab}
      <p className="c-palabra"><Icono n="bien" />Sin señal de peligro</p>
      <p className="c-frase">A las {relojLista(horasSinPeligro(r))} no vemos peligro. <b>No significa que no haya riesgo:</b> el fuego siempre puede escaparse.</p>{falta}{bloqueQu}{escuchar}
    </article>
  );
}

/* Línea del día: 5 lecturas cada 3 horas, como puntos (no como un intervalo continuo, E12) */
const Linea = ({ r }) => (
  <section className="dia-linea" aria-labelledby="t-linea"><h2 id="t-linea">Tu día, lectura por lectura</h2>
    <div className="pista"><span className="quema" aria-hidden="true"><span>horas en que se suele quemar</span></span>
      <ol>{r.horas.map(x => {
        const cls = x.falta ? "f" : x.nivel >= 1 ? "p" : "x";
        return <li key={x.h} className={`est ${cls}`}><span className="punto">{x.falta ? null : <Icono n={x.nivel >= 1 ? "fuego" : "bien"} />}</span>
          <b className="num">{reloj(x.h)}</b><span className="pal">{x.falta ? "Sin dato" : x.nivel >= 1 ? "Peligro" : "Sin señal"}</span><span className="oculto">, {NW.momentoTexto(x.h)}</span></li>;
      })}</ol></div>
    <p className="leyenda">El modelo mira el aire cada 3 horas. El aviso cuenta las lecturas de 10 a. m. a 4 p. m.</p>
  </section>
);

function QueHacer({ r }) {
  let hecho, items;
  if (hay(r)) {
    const antes = r.leidas.filter(x => x.h < r.desde && x.nivel === 0);
    hecho = antes.length ? `A ${alas(antes[antes.length - 1].h)} todavía no hay señal; desde ${alas(r.desde)}, sí.` : `La señal empieza desde ${alas(r.desde)}: mejor no hagas fuego este día.`;
    items = [["rastrojo", "Incorpora el rastrojo a la tierra en vez de quemarlo."], ["cortafuego", "Limpia un cortafuego alrededor de tu chacra."], ["ojo", "Nunca dejes un fuego solo, ni un momento."]];
  } else {
    hecho = "Que no veamos peligro no es un permiso.";
    items = [["agua", "Ten agua y herramientas a la mano."], ["cortafuego", "Limpia un cortafuego alrededor de tu chacra."], ["ojo", "Nunca dejes un fuego solo, ni un momento."]];
  }
  return (
    <section className="hacer" aria-labelledby="t-hacer"><h2 id="t-hacer">Qué hacer</h2><p className="h-hecho">{hecho}</p>
      <ul>{items.map(([i, t]) => <li key={t}><Icono n={i} /><span>{t}</span></li>)}</ul></section>
  );
}

function Porque({ zona, r }) {
  const p = r.peor || r.leidas.reduce((a, b) => (b.rh < a.rh ? b : a));
  const Med = ({ ico, et, pal, val, v }) => <li><Icono n={ico} /><span className="m-et">{et}</span><b className="m-pal">{pal}</b><span className="m-val num">{val}</span>
    {v != null && <span className="m-riel" aria-hidden="true"><i style={{ width: `${Math.max(4, Math.min(100, v))}%` }} /></span>}</li>;
  return <>
    <h2>Así estará el aire a {alas(p.h)} en {zona}</h2>
    <ul className="medidores">
      <Med ico="agua" et="Humedad del aire" pal={NW.palabrasRH(p.rh)} val={`${Math.round(p.rh)} %`} v={100 - p.rh} />
      <Med ico="tarde" et="Viento" pal={NW.palabrasViento(p.v)} val={`${Math.round(p.v)} km/h`} v={p.v / 40 * 100} />
      <Med ico="reloj" et="Temperatura" pal="" val={`${Number(p.t).toFixed(1)} °C`} v={null} />
    </ul>
    <p className="leyenda">Aire seco y viento: el fuego avanza rápido. Las barras de humedad muestran qué tan seco está el aire. Valores del modelo en el cuadro de 3 km del centro de tu distrito; el viento es el promedio, no las ráfagas.</p>
    <p className="leyenda"><b>Si sopla fuerte en tu chacra, el fuego se escapa más fácil aunque el aviso no lo marque:</b> el modelo se queda corto con el viento fuerte.</p>
    <p className="leyenda">Cómo se calcula: el pronóstico global se baja a cuadros de 3 km con IA, como propone el estudio de la PUCP (2025) que dio origen a este reto. Los umbrales del aviso todavía se están calibrando.</p>
  </>;
}

/* 12-dic · Promo: unirse al grupo de Telegram de Nina Willay, por donde sale el aviso firmado (gratis).
   El enlace lo da el servidor (TELEGRAM_INVITACION en .env, no en el repo); sin él, la tarjeta no aparece.
   QR para quien la ve en una laptop o un afiche; botón para quien ya está en el celular. */
let grupoPedido = null;
function GrupoTelegram({ zona }) {
  const [enlace, setEnlace] = useState(null);
  useEffect(() => {
    if (!location.protocol.startsWith("http")) return;
    grupoPedido = grupoPedido || fetch("/api/telegram/grupo", { cache: "no-store" }).then(r => r.ok ? r.json() : null).catch(() => null);
    let vivo = true;
    grupoPedido.then(b => vivo && setEnlace(b?.enlace || null));
    return () => { vivo = false; };
  }, []);
  if (!enlace) return null;
  return (
    <section className="grupo-tg" aria-labelledby="t-grupo">
      <span className="g-marca" aria-hidden="true"><Icono n="enviar" /></span>
      <p className="g-sobre">Gratis · por Telegram</p>
      <h2 id="t-grupo">Recibe el aviso en tu celular</h2>
      <p className="g-txt">Únete al grupo de <b>Telegram</b> de Nina Willay. Cuando la municipalidad firma el aviso de {zona}, te llega ahí.</p>
      <div className="g-qr-marco">
        <img className="g-qr" src="/api/telegram/qr.svg" width="168" height="168" alt="Código QR para unirse al grupo de Telegram de Nina Willay" />
        <span className="g-qr-logo" aria-hidden="true"><Icono n="enviar" /></span>
      </div>
      <p className="g-guia">Escanéalo con la cámara de tu celular</p>
      <a className="g-boton" href={enlace} target="_blank" rel="noopener noreferrer"><Icono n="enviar" />Unirme en Telegram</a>
    </section>
  );
}

/* La ventana del mapa de esta vista: la quebrada alrededor de la chacra, a la 1 p. m. (archivo de 2024) */
function Quebrada({ zona, fecha }) {
  const dm = M.dias[fecha], R = 10, N = 2 * R + 1, ref = useRef(null);
  useEffect(() => { if (dm) pintarRecorte(ref.current, dm.modelo, zona, R); }, [dm, zona]);
  return (
    <figure className="quebrada">
      <div className="q-barra"><span>Tu quebrada</span><span className="q-fecha">{NW.fechaCorta(fecha)} · 1 p. m.</span></div>
      {!dm ? <p className="q-vacio">El mapa de este día no está en el archivo. El aviso de la izquierda sí sale del modelo.</p> : <>
        <div className="q-pozo"><ViewTransition name="nw-mapa" share="vt-mapa"><div className="q-lienzo"><canvas ref={ref} width={N} height={N} aria-hidden="true" /><span className="q-pin"><b>{zona}</b></span></div></ViewTransition></div>
        <div className="q-ley" aria-hidden="true"><span><i className="n0" />Sin señal</span><span><i className="n1" />Ámbar</span><span><i className="n2" />Rojo</span></div>
        <figcaption>Cuadros de 3 km alrededor de tu chacra (unos 60 km de lado), según el modelo. Ámbar: el fuego se escapa fácil; rojo: muy fácil.</figcaption>
      </>}
    </figure>
  );
}

/* Esta semana: 7 días seguidos alrededor del día elegido; los días sin lectura se dicen así */
function Semana({ zona, fecha, fechas, onDia }) {
  const aFecha = d => d.toISOString().slice(0, 10).replace(/-/g, "");
  const deFecha = f => new Date(Date.UTC(+f.slice(0, 4), +f.slice(4, 6) - 1, +f.slice(6, 8)));
  const primero = deFecha(fechas[0]), ultimo = deFecha(fechas[fechas.length - 1]);
  let ini = new Date(deFecha(fecha) - 3 * 864e5);
  if (ini < primero) ini = primero;
  if (new Date(+ini + 6 * 864e5) > ultimo) ini = new Date(Math.max(+primero, ultimo - 6 * 864e5));
  const n = Math.min(7, Math.round((ultimo - primero) / 864e5) + 1);
  let pel = 0, leidos = 0;
  const dias = Array.from({ length: n }, (_, k) => aFecha(new Date(+ini + k * 864e5))).map(f => {
    const rr = fechas.includes(f) ? NW.resumenDia(zona, f) : null, p = hay(rr), ds = NW.diaSemana(f).slice(0, 2), num = +f.slice(6);
    if (!rr) return <li key={f}><span className="d sin" aria-label={`${NW.fechaSinAnio(f)}: sin lecturas`}><span className="ds">{ds}</span><b className="num">{num}</b><span className="di">—</span></span></li>;
    leidos++; if (p) pel++;
    return <li key={f}><a href={`?${prefijoMarco()}zona=${encodeURIComponent(zona)}&fecha=${f}`} className={`d ${p ? "p" : "x"}${f === fecha ? " hoy" : ""}`}
      aria-label={`${NW.fechaSinAnio(f)}: ${p ? "tarde peligrosa" : "sin señal de peligro"}`} aria-current={f === fecha ? "date" : undefined}
      onClick={e => { e.preventDefault(); onDia(f); }}><span className="ds">{ds}</span><b className="num">{num}</b><span className="di"><Icono n={p ? "fuego" : "bien"} /></span></a></li>;
  });
  return (
    <section className="semana-mz" aria-labelledby="t-semana">
      <h2 id="t-semana">Esta semana en {zona}</h2><ul className="dias">{dias}</ul>
      {leidos > 0 && pel / leidos >= .7 && <p className="leyenda">Con los umbrales de hoy, el aviso sale casi todos los días ({pel} de {leidos}). Todavía se están calibrando para que avise solo cuando de verdad importa.</p>}
    </section>
  );
}
