/* Nina Willay · Ficha (portada del pitch). Porta prototipo/index.html: mismas cifras, mismos datos, otro traje.
   Todo lo que dice el día de la escena sale del modelo (archivo 2024, 29 de julio), no se escribe a mano.
   Diseño (rama modern_v1): la gramática de las páginas de producto de Apple sobre negro. Portada centrada con el
   nombre, el titular y una acción; debajo, el parte real en una ventana y el aviso de Don Teodoro que llega.
   Movimiento (choreograph): la portada entra una vez (titular → texto y acciones → ventana → aviso, que llega
   cuando la ventana se asienta); dos momentos repartidos por design-taste-frontend: las cifras ruedan una vez
   (counter-rolls) y «Un parte. Un clic.» se queda fija mientras pasan sus tres pasos (pinned-chapters). */
import { ViewTransition, useEffect, useRef, useState } from "react";
import { Link } from "react-router";
import { animate, motion, useInView, useMotionValue, useMotionValueEvent } from "motion/react";
import * as NW from "../lib/nw.js";
import { useDatos } from "../lib/useDatos.js";
import { Icono } from "../lib/iconos.jsx";
import { recurso } from "../lib/rutas.js";
import { COLOR, M, FILAS, COLS, pintarDominio, posZona } from "../lib/lienzo.js";
import { useMomento } from "../lib/kit.js";
import Equipo from "../componentes/Equipo.jsx";
import EstadoDatos from "../componentes/EstadoDatos.jsx";
import Perfil from "../componentes/Perfil.jsx";
import { usePaper } from "../lib/paper.js";

const FECHA = "20240729", HORA_MAPA = 13, ZONAS = ["Marcará", "Carhuaz", "Yungay"];
const r0 = Math.round;
const R = (z, fuente = "modelo") => NW.resumenDia(z, FECHA, fuente, "archivo");
/* Qué hacer: alternativas, sin derivar una hora «segura» (no hay regla local validada) */
const CONSEJO = "Evita hacer fuego en esas horas. Mejor: incorpora el rastrojo o haz un cortafuego.";
const palabra = n => n === 2 ? "Rojo" : n === 1 ? "Ámbar" : "Sin señal";
const horaCorta = h => `${h % 12 || 12} ${h < 12 ? "a. m." : "p. m."}`;
const Nivel = ({ n }) => <span className={`nivel n${n}`}><i aria-hidden="true" />{palabra(n)}</span>;
const foto = n => recurso(`fotos/${n}`);
const FLECHA = <svg className="f-flecha" viewBox="0 0 12 12" aria-hidden="true"><path d="M1 6h8" /><path d="M4.5 2.5 8 6l-3.5 3.5" /></svg>;

/* Entrada de la portada: el titular sube palabra por palabra desde su máscara; lo demás llega después */
const CURVA = [0.22, 1, 0.36, 1];
const Sube = ({ children, i }) => (
  <span className="f-mascara"><motion.span initial={{ y: "112%" }} animate={{ y: "0%" }} transition={{ duration: 0.7, ease: CURVA, delay: 0.08 + i * 0.035 }}>{children}</motion.span></span>
);
const Llega = ({ as = "div", i = 0, ...p }) => {
  const C = motion[as];
  return <C initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.52, ease: CURVA, delay: 0.42 + i * 0.06 }} {...p} />;
};
export default function Ficha() {
  const mj = NW.D.metricas_junio, diaTxt = NW.fechaSinAnio(FECHA);
  const m = R("Marcará"), mg = R("Marcará", "gfs");
  const veGlobal = mg && mg.senal.length ? `El pronóstico que todos usan marca señal en ${NW.lecturasReloj(mg.senal)}.` : "El pronóstico que todos usan no marca peligro ese día.";
  const vispera = new Date(Date.UTC(+FECHA.slice(0, 4), +FECHA.slice(4, 6) - 1, +FECHA.slice(6, 8) - 1)).toISOString().slice(0, 10).replace(/-/g, "");
  const gMax = Math.max(...ZONAS.map(z => mj[z].peligro_detectado_gfs));
  const mods = ZONAS.map(z => mj[z].peligro_detectado_modelo);
  const enPeligro = ZONAS.filter(z => R(z).senal.length).length, globalPeligro = ZONAS.filter(z => R(z, "gfs").senal.length).length;
  const P = usePaper();
  const peligroM = !!(m && m.senal.length);
  const rc = R("Carhuaz");
  const cifras = useRef(null), capitulos = useRef(null);
  useMomento(cifras);
  useMomento(capitulos);
  const palabras = ["Que", "una", "quema", "no", "se", "vuelva"];

  return (
    <>
      <main className="f">
        {/* 1 · La escena: portada centrada sobre el Huascarán; el producto (el parte real) aparece debajo */}
        <section className="f-portada a-portada" aria-labelledby="t-portada">
          <div className="f-fondo" aria-hidden="true">
            <picture data-phone-fill>
              <source media="(max-width: 639px)" srcSet={foto("photo-f6163528-780x975.webp")} />
              <motion.img src={foto("photo-f6163528-1280.webp")} srcSet={`${foto("photo-f6163528-960.webp")} 960w, ${foto("photo-f6163528-1280.webp")} 1280w, ${foto("photo-f6163528.webp")} 1920w`} sizes="100vw"
                alt="" fetchPriority="high" data-source="library" data-subject="El Huascarán al atardecer, Cordillera Blanca"
                initial={{ scale: 1.05, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ duration: 1.6, ease: CURVA }} />
            </picture>
          </div>
          <div className="envoltura a-portada-texto">
            <motion.p className="a-producto" initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.6, delay: 0.05 }}>
              <img src={recurso("marca/simbolo.svg")} alt="" />Nina Willay</motion.p>
            <h1 id="t-portada">{palabras.map((w, i) => <span key={w}><Sube i={i}>{w}</Sube>{" "}</span>)}<em><Sube i={6}>incendio.</Sube></em></h1>
            <Llega as="p" i={0} className="escena">
              Aviso de quemas para Carhuaz y Yungay, en Áncash. {NW.mayus(NW.fechaLarga(FECHA))}, Marcará: Don Teodoro piensa quemar el rastrojo de su chacra. {veGlobal}
              {peligroM && <> <b>Nina Willay sí: en {NW.lecturasReloj(m.senal)}, el fuego se escapa fácil.</b></>}
            </Llega>
            <Llega i={1} className="acciones">
              <Link className="boton principal" to="/mi-zona">Ver el aviso de mi zona</Link>
              <Link className="enlace" to={`/parte?fecha=${FECHA}`}>Abrir el parte del día<Icono n="flecha" /></Link>
            </Llega>
            <Llega as="dl" i={2} className="f-hechos">
              <div><dt>Cuadros de</dt><dd><span className="num">3</span> km</dd></div>
              <div><dt>Lecturas</dt><dd>cada hora</dd></div>
              <div><dt>Acierto, Marcará</dt><dd><span className="num">{r0(mj["Marcará"].acierto2_quema_modelo)}</span> %</dd></div>
            </Llega>
          </div>
          <div className="a-arte" role="img" aria-label={`El parte del día de la municipalidad para el ${diaTxt}, con Marcará, Carhuaz y Yungay en aviso, y el aviso que recibe Don Teodoro la víspera.`}>
            {/* La ventana es el producto: llega con un resorte sin rebote, después del titular */}
            <motion.div className="f-ventana claro" aria-hidden="true" initial={{ opacity: 0, y: 70, scale: 0.96 }} animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ type: "spring", bounce: 0, duration: 1.1, delay: 0.32 }}>
              <div className="fv-barra"><span className="fv-puntos"><i /><i /><i /></span><span>Nina Willay · Parte del día · Municipalidad provincial</span></div>
              <div className="fv-cuerpo">
                <div className="fv-lado">
                  <span className="activo"><i />Parte</span><span><i />Mi zona</span><span><i />Mapa vivo</span><span><i />Historial</span>
                  <span className="fv-et">Distritos</span>{ZONAS.map(z => <span key={z}><i />{z}</span>)}
                </div>
                <div className="fv-main">
                  <div className="fv-cab"><h4>{NW.mayus(NW.fechaLarga(FECHA))}</h4><span className="fv-btn">Revisar y firmar</span></div>
                  <p className="fv-decision">Toca avisar a {enPeligro === 3 ? "Marcará, Carhuaz y Yungay" : `${enPeligro} de 3 distritos`}.</p>
                  <div className="fv-filas">
                    <div className="fv-fila fv-horas"><span />{NW.HORAS_DIA.map(h => <b key={h}>{h} h</b>)}<span>Acierto</span></div>
                    {ZONAS.map(z => { const r = R(z), k = NW.aciertoHistorico(z);
                      return <div key={z} className="fv-fila"><span className="fv-z">{z}</span>{r.horas.map(x => <i key={x.h} className={`c n${x.nivel}`} />)}<span className="num">{k.pct.toFixed(0)} %</span></div>; })}
                  </div>
                  <p className="fv-msg"><b>Mensaje listo</b>Vecinos de Marcará, Carhuaz y Yungay: el {diaTxt}, {peligroM ? `en ${NW.lecturasReloj(m.senal)}, el fuego se escapa fácil…` : NW.TEXTO_BAJO.toLowerCase()}</p>
                </div>
              </div>
            </motion.div>
            {/* El aviso llega cuando la ventana se asienta: causa y efecto (un poco de rebote: algo que llega) */}
            <motion.article className="aviso claro f-nota" aria-hidden="true" initial={{ opacity: 0, y: 36, scale: 0.94 }} animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ type: "spring", bounce: 0.22, duration: 0.8, delay: 1.05 }}>
              <p className="de"><img src={recurso("marca/simbolo.svg")} alt="" /><span><b>Nina Willay</b> · Marcará</span><time>{NW.fechaSinAnio(vispera)}, 6 p. m.</time></p>
              {peligroM
                ? <><p className="titulo">El {diaTxt}, en {NW.lecturasReloj(m.senal)}, <em>el fuego se escapa fácil.</em></p><span className="chip"><i />Tarde peligrosa</span></>
                : <p className="titulo">El {diaTxt}: {NW.TEXTO_BAJO.toLowerCase()}.</p>}
            </motion.article>
          </div>
          <p className="envoltura credito">Historia ilustrativa: Don Teodoro es un personaje, no un usuario entrevistado. Salida real del modelo, temporada 2024; el envío de las 6&nbsp;p.&nbsp;m. es simulado · <code>experiments/logs/p2_zonas_piloto.txt</code></p>
        </section>

        {/* 2 · El tamaño, junto al pasto seco del Callejón */}
        <section className="seccion f-tamano" style={{ "--h": 1 }} id="tamano" aria-labelledby="t-tamano">
          <div className="f-foto-lado" aria-hidden="true"><picture><source media="(max-width: 639px)" srcSet={foto("photo-f150904616-780x975.webp")} /><img src={foto("photo-f150904616-1600.webp")} alt="" loading="lazy" data-source="library" data-subject="Pasto seco frente al Huascarán, desde Yungay" /></picture></div>
          <div className="envoltura">
            <div className="cab"><h2 id="t-tamano">Los incendios de Áncash no son un caso <em>aislado.</em></h2></div>
            <ul className="cifras" ref={cifras} data-moment="counter-rolls" data-moment-opts='{"duration": 1500, "stagger": 110}'>
              <li><b className="num" data-count>396</b><span>incendios forestales en Áncash en 2024</span></li>
              <li><b className="num" data-count>95&nbsp;%</b><span>tienen causa humana, sobre todo la quema de pastos y rastrojo</span></li>
              <li><b className="num" data-count>4</b><span>personas murieron en esos incendios</span></li>
            </ul>
            <p className="remate">La pregunta no es si habrá quemas. Es <em>en qué tarde el fuego se escapa.</em></p>
            <p className="fuente">COER Áncash (2024) y SERFOR, vía la Defensoría del Pueblo. En 2026 ya van 224 incendios hasta el 20 de octubre, un 24&nbsp;% más que en 2025: <code>docs/producto/analisis/producto_analisis_economico.md</code> §1.2.</p>
          </div>
        </section>

        {/* 3 · El vacío, bajo la Cordillera Blanca */}
        <section className="seccion f-corte" style={{ "--h": 2 }} id="corte" aria-labelledby="t-corte">
          <span className="f-encaje" aria-hidden="true" />
          <div className="f-foto-arriba" aria-hidden="true"><img src={foto("photo-f19485991-1600.webp")} alt="" loading="lazy" data-source="library" data-subject="La Cordillera Blanca desde Huaraz" /></div>
          <div className="envoltura">
            <div className="cab">
              <h2 id="t-corte">El pronóstico global no vio <em>ni una hora</em> de peligro en el Callejón.</h2>
              <p>{gMax === 0
                ? "En junio de 2024, en Marcará, Carhuaz y Yungay, marcó 0 % de las horas de peligro. Mira el Callejón en cuadros de 27 km: para él, valle, ladera y puna son un mismo punto. Por eso ve una montaña que no existe."
                : `En junio de 2024, en Marcará, Carhuaz y Yungay, marcó como mucho el ${r0(gMax)} % de las horas de peligro. Mira el Callejón en cuadros de 27 km: para él, valle, ladera y puna son un mismo punto.`}</p>
            </div>
            <div className="claro f-papel"><Perfil P={P} /></div>
            <p className="fuente">Es el mismo corte de Áncash que estudia el artículo de la PUCP que dio origen al reto: de la costa a la vertiente oriental, pasando por Marcará. Relieve del DEM del reto y del GFS a lo largo del corte A→B: <code>experiments/p7_contraste_paper.py</code> → <code>experiments/logs/p7_contraste_paper.txt</code>. Los extremos A y B y los límites entre R1, R2 y R3 se leyeron a ojo de la figura 1 del paper [SUPUESTO].</p>
          </div>
        </section>

        {/* 4 · La revelación: el titular líquido (momento del kit) y la cortina del mapa */}
        <section className="seccion revela" style={{ "--h": 2 }} id="prueba-s" aria-labelledby="t-revela">
          <span className="f-encaje" aria-hidden="true" />
          <div className="f-brillo" aria-hidden="true" />
          <div className="envoltura">
            <div className="cab centro">
              <h2 id="t-revela">Presentamos <em>Nina Willay.</em></h2>
              <p>Baja el pronóstico global a cuadros de 3 km, hora por hora, con un modelo de IA entrenado solo con la data del reto. Y ve lo que el otro no ve.</p>
            </div>
            <div className="cifra-mayor">
              <div><b className="num">{r0(gMax)}&nbsp;%</b><span>de las horas de peligro que vio el pronóstico global</span></div>
              <i aria-hidden="true">{FLECHA}</i>
              <div className="nw"><b className="num">{r0(Math.min(...mods))}–{r0(Math.max(...mods))}&nbsp;%</b><span>las que vio Nina Willay en Marcará, Carhuaz y Yungay</span></div>
            </div>
            <Revelacion enPeligro={enPeligro} globalPeligro={globalPeligro} />
            <p className="fuente limites"><b>Cómo leer estas cifras.</b> Junio de 2024, medido contra el WRF (una simulación física del clima a 3 km), no contra incendios reales; validación hecha con t3c, miembro de la misma receta que el núcleo en vivo (rht + vesp). Los umbrales del semáforo vienen de EE. UU. y falta calibrarlos: en julio y agosto, Marcará tiene señal en el 46.5&nbsp;% de las lecturas de quema, y un aviso casi diario pierde credibilidad. El viento fuerte es lo que peor predice el modelo. Fuentes: <code>experiments/logs/p2_zonas_piloto.txt</code>, <code>experiments/logs/p5_senal_julio_agosto.txt</code>.</p>
          </div>
        </section>

        {/* 5 · Cómo se siente: la sección se queda fija mientras pasan sus tres pasos (pinned-chapters).
             Sin el momento (teléfono, pantalla baja, movimiento reducido) cada paso queda con su pantalla al lado. */}
        <section className="seccion a-demo" ref={capitulos} data-moment="pinned-chapters" id="demo" aria-labelledby="t-dos">
          <div className="envoltura mo-pc__grid">
            <div className="mo-pc__text">
              <div className="cab">
                <h2 id="t-dos">Un parte. Un clic. <em>Un aviso a tiempo.</em></h2>
                <p>Personajes ficticios: aún no hay usuarios entrevistados.</p>
              </div>
              <ol className="mo-pc__steps">
                <li className="mo-pc__step">
                  <h3>La víspera, la Ing. Rosa revisa el parte</h3>
                  <p>Ve tres colores y el acierto histórico de cada distrito, revisa el texto y lo firma. <Link className="enlace" to={`/parte?fecha=${FECHA}`}>Abrir el parte del día<Icono n="flecha" /></Link></p>
                  <figure className="mo-pc__visual mo-pc__visual--lit"><div className="escritorio claro">
                    <div className="e-cab"><b>Parte del día · {NW.fechaLarga(FECHA)}</b><span>Municipalidad provincial</span></div>
                    <table><thead><tr><th scope="col">Distrito</th><th scope="col">Peor nivel</th><th scope="col">Lecturas con señal</th><th scope="col">Acierto histórico</th></tr></thead>
                      <tbody>{ZONAS.map(z => { const r = R(z), k = NW.aciertoHistorico(z);
                        return <tr key={z}><td className="zona">{z}</td><td><Nivel n={r.max} /></td><td className="num">{r.senal.length ? NW.lecturasTexto(r.senal) : "ninguna"}</td><td className="num">{k.pct.toFixed(0)} %</td></tr>; })}</tbody></table>
                    <div className="e-pie"><span>Acierto histórico: junio de 2024 contra el WRF; no es la probabilidad de este aviso.</span><b aria-hidden="true">Revisar y aprobar</b></div>
                  </div></figure>
                </li>
                <li className="mo-pc__step">
                  <h3>A las 6&nbsp;p.&nbsp;m., el aviso llega al teléfono</h3>
                  <p>Don Teodoro recibe una sola respuesta: en qué horas el fuego se escapa fácil y qué hacer. <Link className="enlace" to={`/mi-zona?zona=${encodeURIComponent("Marcará")}&fecha=${FECHA}`}>Abrir Mi zona<Icono n="flecha" /></Link></p>
                  <figure className="mo-pc__visual mo-pc__visual--lit"><div className="telefono claro">
                    <p className="t-cab"><span>Mi zona</span><span>{NW.fechaCorta(FECHA)} 2024</span></p>
                    <p className="t-zona">Tu chacra: Marcará</p>
                    <div className={`t-veredicto${peligroM ? "" : " sin"}`}><b>{peligroM ? "Tarde peligrosa" : "Sin señal elevada"}</b>
                      <span>{peligroM ? `Señal elevada en ${NW.lecturasReloj(m.senal)}: el fuego se escapa fácil.` : "No significa que no haya peligro."}</span></div>
                    <p className="t-hacer">{peligroM ? CONSEJO : "Ten agua y cortafuego a la mano, y nunca dejes un fuego solo."}</p>
                    <div className="t-botones" aria-hidden="true"><span>Escuchar</span><span>¿Por qué?</span><span>Compartir</span></div>
                  </div></figure>
                </li>
                <li className="mo-pc__step">
                  <h3>Al día siguiente, decide con tiempo</h3>
                  <p>Evita el fuego en las horas del aviso. El aviso habla de riesgo, nunca da permiso. El envío es simulado; el quechua y el audio están por validar con hablantes.</p>
                  <figure className="mo-pc__visual mo-pc__visual--lit"><div className="a-alternativas claro">
                    <p className="a-alt-tit">En vez de quemar en esas horas</p>
                    <ul>
                      <li><Icono n="rastrojo" /><span><b>Incorpora el rastrojo</b>a la tierra, sin fuego</span></li>
                      <li><Icono n="cortafuego" /><span><b>Haz un cortafuego</b>alrededor de la chacra</span></li>
                      <li><Icono n="agua" /><span><b>Nunca dejes un fuego solo</b>y ten agua a la mano</span></li>
                    </ul>
                  </div></figure>
                </li>
              </ol>
            </div>
            <div className="mo-pc__visuals frame" aria-hidden="true"></div>
          </div>
        </section>

        {/* 6 · Es real: el modelo corre hoy, y cómo funciona por dentro */}
        <section className="seccion vivo f-vivo" style={{ "--h": 1 }} id="en-vivo" aria-labelledby="t-vivo">
          <div className="envoltura">
            <div className="f-vivo-grid">
            <div className="f-vivo-izq">
            <div className="cab">
              <h2 id="t-vivo">Nina Willay corre hoy <em>en una computadora común.</em></h2>
              <p>Con el pronóstico real: descarga el pronóstico global, lo pasa por el mismo modelo que entregamos en Kaggle (los mismos pesos) y calcula el aviso. El pronóstico solo entra: nunca se usa para reentrenar.</p>
            </div>
            {P && P.cifras?.nuestro?.latencia_cpu_s_72h != null &&
              <p className="cifra-sola"><b className="num">{P.cifras.nuestro.latencia_cpu_s_72h.toFixed(1)}&nbsp;s</b><span>para calcular 72 horas de todo el dominio, en CPU y sin tarjeta gráfica</span></p>}
            </div>
            <EnVivo />
            </div>
            <details className="como">
              <summary>Ver cómo funciona por dentro</summary>
              <ol className="pasos">
                <li>
                  <figure className="vista"><Recorte grid={M.dias[FECHA].gfs} /><figcaption>Pronóstico global alrededor de Carhuaz, 29 jul, 1&nbsp;p.&nbsp;m.</figcaption></figure>
                  <h3><span className="n">1</span>Entra el pronóstico global</h3>
                  <p>El GFS, el modelo mundial que usan las apps del clima, llega en cuadros de 27 km, junto con el relieve y las horas vecinas.</p>
                </li>
                <li>
                  <figure className="vista"><Recorte grid={M.dias[FECHA].modelo} /><figcaption>Nina Willay en la misma zona y hora, cuadros de 3 km</figcaption></figure>
                  <h3><span className="n">2</span>Nina Willay lo baja a 3 km</h3>
                  <p>Nuestro modelo (NW-1) calcula humedad, calor y viento cada hora, quebrada por quebrada, y el índice de fuego que sale de ahí.</p>
                </li>
                <li>
                  <figure className="vista mini-aviso"><p className="claro">{rc.senal.length
                    ? <><b>Carhuaz · {diaTxt}</b>Señal elevada en {NW.lecturasReloj(rc.senal)}: el fuego se escapa fácil. {CONSEJO}</>
                    : <><b>Carhuaz · {diaTxt}</b>{NW.TEXTO_BAJO}.</>}</p><figcaption>El aviso que sale para Carhuaz ese día</figcaption></figure>
                  <h3><span className="n">3</span>Sale el aviso</h3>
                  <p>La víspera, el agricultor recibe la hora de peligro y qué hacer; la municipalidad, el parte de sus distritos para aprobar y enviar.</p>
                </li>
              </ol>
              <Link className="enlace" to="/mapa#paper">Ver el contraste completo con el paper<Icono n="flecha" /></Link>
            </details>
            <p className="fuente">Backend: <code>app/producto.py</code> (GFS → <code>app/nucleo.py</code> → semáforo) y <code>app/api.py</code>. Latencia medida en CPU, sin tarjeta gráfica: <code>experiments/logs/p3_latencia.txt</code>; el producto la vuelve a medir en cada corrida.</p>
          </div>
        </section>

        {/* 7 · Una cosa más: la cuenta del servicio, en dos columnas */}
        <section className="seccion una-mas" style={{ "--h": 1 }} aria-labelledby="t-mas">
          <div className="envoltura f-mas">
            <div className="f-mas-texto">
              <h2 id="t-mas">Evitar 2 o 3 incendios al año <em>paga el servicio.</em></h2>
              <p>Avisar a 1&nbsp;000 personas cada tarde de la temporada seca cuesta unos S/&nbsp;15&nbsp;700 al año. Áncash tuvo 396 incendios en 2024.</p>
              <Link className="boton secundario" to="/parte">Ver el parte de la municipalidad{FLECHA}</Link>
              <p className="fuente">Estimación propia: supone el mismo daño por incendio y una tarifa de WhatsApp por confirmar con Meta. <code>docs/producto/analisis/producto_analisis_economico.md</code> §4.3.</p>
            </div>
            <dl className="f-mas-cifras">
              <div><dt>Costo del aviso, al año</dt><dd><span className="num">S/&nbsp;15&nbsp;700</span></dd></div>
              <div><dt>Personas avisadas cada tarde</dt><dd><span className="num">1&nbsp;000</span></dd></div>
              <div><dt>Incendios en Áncash, 2024</dt><dd><span className="num">396</span></dd></div>
              <div><dt>Incendios que pagan el servicio</dt><dd><span className="num">2 o 3</span></dd></div>
            </dl>
          </div>
        </section>

        {/* 9 · El equipo: quiénes hicieron el producto, al final de la portada */}
        <Equipo />
      </main>

      {/* 8 · La invitación y el pie, en la última pantalla, sobre un rastrojo quemado */}
      <footer className="pie f-cierre" aria-labelledby="t-cierre">
        <div className="f-foto-cierre" aria-hidden="true"><picture><source media="(max-width: 639px)" srcSet={foto("photo-f196169885-780x975.webp")} /><img src={foto("photo-f196169885-1600.webp")} alt="" loading="lazy" data-source="library" data-subject="Rastrojo quemado en una chacra después de la cosecha" /></picture></div>
        <div className="envoltura f-cierre-envoltura">
          <div className="f-cierre-cta">
            <h2 id="t-cierre">Carhuaz, la provincia que avisa <em>antes del humo.</em></h2>
            <p>Empieza en Carhuaz y Yungay. Crece al Callejón de Huaylas y al COER Áncash. Arequipa necesita su propio entrenamiento: hoy el modelo no cubre esa región.</p>
            <Link className="boton principal" to="/mi-zona">Ver el aviso de mi zona{FLECHA}</Link>
            <nav className="quien" aria-label="Entrar según quién eres">
              <Link to="/parte"><Icono n="sello" /><b>Trabajo en la municipalidad</b><small>Revisa el parte del día y aprueba el aviso</small></Link>
              <Link to="/mapa"><Icono n="mapa" /><b>Quiero ver la evidencia</b><small>El pronóstico global frente a Nina Willay</small></Link>
            </nav>
          </div>
          <div className="f-cierre-pie">
            <span className="etiqueta">Prototipo</span>
            <span>SynergIA · Hackathon IA PUCP 2026. No es un servicio oficial: el aviso se aprueba en simulación y no se envía. Cada pantalla dice si sus datos son del archivo de 2024 o del modelo corrido con el GFS. No afiliado a ninguna institución.</span>
            <nav aria-label="Vistas al pie"><Link to="/mi-zona">Mi zona</Link><Link to="/parte">Parte del día</Link><Link to="/mapa">Mapa vivo</Link></nav>
            <a className="creditos" href={recurso("creditos.html")}>Fotos de referencia vía Wikimedia Commons</a>
          </div>
        </div>
      </footer>
    </>
  );
}

/* Recorte de 15 × 15 cuadros alrededor de Carhuaz, misma hora */
function Recorte({ grid }) {
  const ref = useRef(null);
  useEffect(() => {
    const cv = ref.current, pc = NW.D.zonas.Carhuaz, cx = cv.getContext("2d");
    const ci = M.lats.reduce((a, v, k) => Math.abs(v - pc.lat) < Math.abs(M.lats[a] - pc.lat) ? k : a, 0), cj = M.lons.reduce((a, v, k) => Math.abs(v - pc.lon) < Math.abs(M.lons[a] - pc.lon) ? k : a, 0);
    for (let a = 0; a < 15; a++) for (let b = 0; b < 15; b++) {
      const i = Math.min(FILAS - 1, Math.max(0, ci + 7 - a)), j = Math.min(COLS - 1, Math.max(0, cj - 7 + b));
      cx.fillStyle = COLOR[grid[i][j]]; cx.fillRect(b, a, 1, 1);
    }
  }, [grid]);
  return <canvas ref={ref} width="15" height="15" aria-hidden="true" />;
}

/* La revelación: mapa con cortina (pronóstico global ↔ Nina Willay), franja de horas y prueba por zona */
function Revelacion({ enPeligro, globalPeligro }) {
  const dm = M.dias[FECHA], mj = NW.D.metricas_junio;
  const lienzo = useRef(null), cGratis = useRef(null), cNw = useRef(null), rango = useRef(null);
  const quieto = NW.quieto();
  const corte = useMotionValue(quieto ? 100 : 0);
  const [lado, setLado] = useState(quieto ? "nw" : "gratis");
  const visto = useInView(lienzo, { once: true, amount: .35 });
  const anim = useRef(null);

  /* La cortina se pinta directo en el DOM (60 cuadros por segundo, sin volver a renderizar la página) */
  const aplicar = v => {
    const L = lienzo.current; if (!L) return;
    L.style.setProperty("--corte", v + "%");
    cNw.current.style.clipPath = `inset(0 ${100 - v}% 0 0)`;
    L.classList.toggle("solo-nw", v > 85); L.classList.toggle("solo-gratis", v < 15);
    if (rango.current) rango.current.value = v;
    setLado(v >= 50 ? "nw" : "gratis");
  };
  useMotionValueEvent(corte, "change", aplicar);
  useEffect(() => { pintarDominio(cGratis.current, dm.gfs); pintarDominio(cNw.current, dm.modelo); aplicar(corte.get()); }, []);
  const ir = (destino, dur = 1.3) => { anim.current?.stop(); anim.current = animate(corte, destino, quieto ? { duration: 0 } : { duration: dur, ease: [0.16, 1, 0.3, 1] }); };
  /* Momento de la página: al llegar, se descubre Nina Willay */
  useEffect(() => { if (!visto || quieto) return; const t = setTimeout(() => ir(100, 1.6), 500); return () => clearTimeout(t); }, [visto]);

  const celdas = a => a.flat().filter(v => v >= 1).length, total = FILAS * COLS;
  return (
    <>
      <div className="ventana">
        <div className="v-barra">
          <Link className="v-titulo v-ir" to="/mapa" title="Abrir el Mapa vivo"><img src={recurso("marca/simbolo.svg")} alt="" />Mapa vivo<Icono n="flecha" /></Link>
          <span className="v-fecha">{NW.fechaLarga(FECHA)} · {horaCorta(HORA_MAPA)}</span>
          <div className="interruptor" role="group" aria-label="Qué pronóstico ver en el mapa">
            <button type="button" aria-pressed={lado === "gratis"} onClick={() => ir(0)}>Pronóstico global</button>
            <button type="button" aria-pressed={lado === "nw"} onClick={() => ir(100)}>Nina Willay</button>
          </div>
        </div>
        <div className="v-cuerpo">
          <div className="v-mapa">
            <ViewTransition name="nw-mapa" share="vt-mapa">
              <div className="lienzo" ref={lienzo}>
                <canvas ref={cGratis} width="35" height="70" aria-hidden="true" />
                <canvas ref={cNw} width="35" height="70" aria-hidden="true" />
                <span className="lado izq">Nina Willay</span><span className="lado der">Global</span>
                <div>{ZONAS.map(z => { const p = posZona(z); return <span key={z} className={`pin${z === "Marcará" ? " abajo" : ""}`} style={{ left: p.x + "%", top: p.y + "%" }}><b>{z}</b></span>; })}</div>
                <div className="divisor" aria-hidden="true"><span /></div>
                <input className="rango" ref={rango} type="range" min="0" max="100" defaultValue={quieto ? 100 : 0}
                  aria-label="Deslizar entre Nina Willay, a la izquierda, y el pronóstico global, a la derecha"
                  onInput={e => { anim.current?.stop(); corte.set(+e.target.value); }} />
              </div>
            </ViewTransition>
            <p className="v-pie">A la 1 p. m., el pronóstico global ve señal en el {r0(celdas(dm.gfs) / total * 100)} % del área que cubre el modelo; Nina Willay, en el {r0(celdas(dm.modelo) / total * 100)} %.</p>
          </div>
          <div className="v-lado">
            <div className="franja">
              <h3>Ese día, lectura por lectura</h3>
              <p className="sub">{globalPeligro === 0
                ? `El pronóstico global no marcó señal en ninguna lectura de estos 3 distritos. Nina Willay vio la tarde peligrosa en ${enPeligro} de 3.`
                : `Nina Willay vio la tarde peligrosa en ${enPeligro} de 3 distritos; el pronóstico global, en ${globalPeligro}.`}</p>
              <div className="tabla-horas" role="table" aria-label="Nivel de peligro por distrito y hora">
                <div role="row" style={{ display: "contents" }}><span role="columnheader"><span className="oculto">Distrito</span></span>
                  {NW.HORAS_DIA.map(h => <span key={h} role="columnheader" className={`h${h === HORA_MAPA ? " ahora" : ""}`}>{h} h</span>)}</div>
                {ZONAS.map(z => (
                  <div key={z} role="row" style={{ display: "contents" }}><span role="rowheader" className="z">{z}</span>
                    {R(z).horas.map(x => <span key={x.h} role="cell" className={`celda n${x.nivel}${x.h === HORA_MAPA ? " ahora" : ""}`} title={`${z}, ${x.h} h: ${palabra(x.nivel)}`}>
                      <span className="larga">{palabra(x.nivel)}</span><span className="corta" aria-hidden="true">{["Sin", "Ámbar", "Rojo"][x.nivel]}</span></span>)}</div>
                ))}
              </div>
              <div className="leyenda-v" aria-hidden="true"><span><i className="n0" />Sin señal elevada</span><span><i className="n1" />Ámbar: el fuego se escapa fácil</span><span><i className="n2" />Rojo: se escapa muy fácil</span></div>
            </div>
            <div className="franja">
              <h3>Todo junio de 2024, distrito por distrito</h3>
              <table className="prueba">
                <thead><tr><th scope="col">Zona</th><th scope="col">Horas de peligro vistas</th><th scope="col">Avisos correctos de 10 a 16 h</th></tr></thead>
                <tbody>{["Marcará", "Carhuaz", "Yungay", "Huaraz"].map(z => (
                  <tr key={z} className={z === "Huaraz" ? "ref" : undefined}><td className="zona">{z}{z === "Huaraz" && <small>referencia, no piloto</small>}</td>
                    <td data-et="Horas de peligro vistas" className="num">{r0(mj[z].peligro_detectado_gfs)} % → <b className="nw">{r0(mj[z].peligro_detectado_modelo)} %</b></td>
                    <td data-et="Avisos correctos" className="num">{r0(mj[z].acierto2_quema_gfs)} → <b>{r0(mj[z].acierto2_quema_modelo)}</b> de 100</td></tr>))}</tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

/* Hoy, con el pronóstico real: lo que dice el backend (app/api.py), sin inventar nada si no responde */
function EnVivo() {
  useDatos();   // si se genera un aviso en otra pestaña o en el Parte del día, aparece aquí
  const vivas = Object.keys(NW.API.meta).sort();
  if (!vivas.length) return (
    <div className="vivo-caja" aria-live="polite">
      <p className="vivo-off"><b>Esta página se abrió sin el servidor de avisos</b>, así que muestra el archivo de validación de 2024. Para la corrida en vivo, desde la raíz del repositorio:</p>
      <pre className="vivo-cmd"><code>{"python app/producto.py --fecha 2024-07-29   # o sin --fecha: pronóstico de hoy\npython -m uvicorn app.api:app --port 8000"}</code></pre>
      <p className="vivo-off">Luego abre <code>http://127.0.0.1:8000/</code>. En diciembre el aviso sale marcado «fuera de temporada»: el modelo se entrenó con febrero a junio.</p>
    </div>
  );
  const f = vivas[vivas.length - 1], mt = NW.API.meta[f];
  return (
    <div className="vivo-caja" aria-live="polite">
      <div className="vivo-cab"><span className="tag vivo-tag">{NW.API.cache ? "Última consulta guardada" : "Salida del producto"}</span><b>{NW.fechaLarga(f)}</b></div>
      <EstadoDatos fecha={f} />
      <table className="vivo-tabla"><thead><tr><th scope="col">Distrito</th><th scope="col">Nivel</th><th scope="col">Aviso calculado por app/producto.py</th></tr></thead>
        <tbody>{ZONAS.map(z => {
          const r = NW.resumenDia(z, f), hs = (mt.senal[z] || []).map(x => +x.slice(11, 13));
          const t = hs.length ? `Señal elevada en ${hs.length > 1 ? "las lecturas" : "la lectura"} de ${NW.lecturasTexto(hs)}` : (mt.textos[z] || "—");
          return <tr key={z}><td className="zona">{z}</td><td>{r ? <Nivel n={r.senal.length ? Math.max(...r.senal.map(x => x.nivel)) : 0} /> : "—"}</td><td>{t}</td></tr>;
        })}</tbody></table>
      <dl className="vivo-meta"><dt>Fuente</dt><dd>{mt.fuente}</dd><dt>Modelo</dt><dd>{mt.modelo}</dd>
        {mt.latencia && <><dt>Latencia</dt><dd className="num">GFS {mt.latencia.gfs} s · modelo {mt.latencia.nucleo} s · {mt.latencia.horas} horas predichas</dd></>}
        <dt>Pendiente</dt><dd>{mt.pendientes.join(" · ")}</dd></dl>
      <p className="vivo-acc"><Link className="boton principal" to={`/parte?fecha=${f}`}>Abrir el parte de ese día</Link> <Link className="boton secundario" to={`/mi-zona?fecha=${f}`}>Ver Mi zona</Link></p>
    </div>
  );
}
