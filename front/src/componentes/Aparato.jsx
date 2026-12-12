/* El aparato (teléfono o laptop) donde se muestran Mi zona y el Parte del día en pantallas anchas.
   Tres modos de una misma vista (como prototipo/aparato.js):
   · ?marco=telefono|laptop → la app dentro del aparato (iframe), con su barra propia.
   · ventana principal y pantalla ancha (≥ 900 px) → el escenario: el aparato con su selector.
   · en un teléfono de verdad, o con ?marco=0 → la app tal cual.
   Movimiento: al cambiar de aparato, el teléfono sube a escena y la laptop abre la tapa; la caja cambia de tamaño
   con un resorte. Con «reducir movimiento» solo se funden. */
import { TituloEntra, Llega } from "./Entra.jsx";
import { useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore } from "react";
import { AnimatePresence, motion } from "motion/react";
import { flushSync } from "react-dom";
import { useNavigate } from "react-router";
import { Icono } from "../lib/iconos.jsx";
import { BASE, marcoActual } from "../lib/rutas.js";
import Segmentado from "./Segmentado.jsx";

const MEDIDA = { telefono: [416, 870], laptop: [1382, 806] };
const NOMBRE = { telefono: "Teléfono", laptop: "Laptop" };
const SALIDA = [0.16, 1, 0.3, 1];

const anchoMQ = () => matchMedia("(min-width: 900px)");
const suscribir = cb => { const m = anchoMQ(); m.addEventListener("change", cb); return () => m.removeEventListener("change", cb); };
/* ¿Esta vista se muestra en el escenario? */
export function useEscenario() {
  const ancho = useSyncExternalStore(suscribir, () => anchoMQ().matches, () => true);
  const marco = new URLSearchParams(location.search).get("marco");
  return !marco && window.self === window.top && ancho;
}
/* Sin el parámetro marco: para el enlace a pantalla completa y para el iframe */
export const sinMarco = search => { const q = new URLSearchParams(search); q.delete("marco"); return q.toString().replace(/=(?=&|$)/g, ""); };
/* Prefijo de las direcciones internas de la app: conserva el modo */
export const prefijoMarco = () => { const m = new URLSearchParams(location.search).get("marco"); return m ? `marco=${m}&` : ""; };
/* La app de adentro cambia su dirección sin recargar y avisa al escenario, para que el enlace se pueda copiar */
export function ponerDireccion(q) {
  history.replaceState(history.state, "", q ? "?" + q : location.pathname);
  if (marcoActual()) parent.postMessage({ nw: "marco", q: sinMarco(location.search) }, "*");
}

export default function Escenario({ pagina, defecto, clave, titulos, titulo, bajada, etiqueta }) {
  const [aparato, setAparato] = useState(() => { try { const g = localStorage.getItem(clave); if (g in MEDIDA) return g; } catch (e) {} return defecto; });
  const [q, setQ] = useState(() => sinMarco(location.search));
  const [k, setK] = useState(0.6);
  const escena = useRef(null);
  /* q del iframe congelado por aparato: cambiar de aparato no recarga el otro con la dirección vieja */
  const fuente = tipo => `${BASE}${pagina}?marco=${tipo}${q ? "&" + q : ""}`;
  const [src, setSrc] = useState(() => fuente(aparato));

  const elegir = tipo => {
    if (tipo === aparato) return;
    try { localStorage.setItem(clave, tipo); } catch (e) {}
    setSrc(fuente(tipo)); setAparato(tipo);
  };

  useLayoutEffect(() => {
    const medir = () => {
      const el = escena.current; if (!el) return;
      const [w, h] = MEDIDA[aparato], arriba = el.getBoundingClientRect().top + scrollY;
      setK(Math.min(1, el.clientWidth / w, Math.max(aparato === "telefono" ? .62 : .5, (innerHeight - arriba - 64) / h)));
    };
    medir();
    const ro = new ResizeObserver(medir); ro.observe(escena.current);
    addEventListener("resize", medir);
    return () => { ro.disconnect(); removeEventListener("resize", medir); };
  }, [aparato]);

  useEffect(() => {
    const oir = e => {
      const m = e.data;
      if (!m || m.nw !== "marco" || typeof m.q !== "string") return;
      setQ(m.q);
      history.replaceState(history.state, "", m.q ? "?" + m.q : location.pathname);
    };
    addEventListener("message", oir);
    return () => removeEventListener("message", oir);
  }, []);

  const [w, h] = MEDIDA[aparato];
  const opciones = Object.keys(MEDIDA).sort((a, b) => (a === defecto ? -1 : b === defecto ? 1 : 0));
  return (
    <section className="escenario" aria-labelledby="t-esc">
      <div className="esc-cab">
        <div><TituloEntra as="h1" id="t-esc">{titulo}</TituloEntra><Llega as="p">{bajada}</Llega></div>
        <Llega i={1}><Segmentado className="aparato" etiqueta={etiqueta} grupo={`aparato-${clave}`} valor={aparato} onCambio={elegir}
          opciones={opciones.map(t => ({ valor: t, contenido: <><Icono n={t} />{NOMBRE[t]}</> }))} /></Llega>
      </div>
      <div className="esc-escena" ref={escena}>
        <motion.div className="caja" initial={false} animate={{ width: w * k, height: h * k }} transition={{ type: "spring", stiffness: 210, damping: 30 }}>
          <AnimatePresence mode="popLayout">
            {aparato === "telefono" ? (
              <motion.div key="telefono" className="aparato-capa" style={{ transformOrigin: "50% 100%" }}
                initial={{ opacity: 0, y: 70, rotate: -3 }} animate={{ opacity: 1, y: 0, rotate: 0 }}
                exit={{ opacity: 0, y: 30, scale: .97, transition: { duration: .2, ease: [.4, 0, 1, 1] } }}
                transition={{ type: "spring", stiffness: 170, damping: 22, mass: .9 }}>
                <div className="disp tel" style={{ transform: `scale(${k})` }}>
                  <span className="tel-botones" aria-hidden="true" />
                  <div className="tel-pantalla">
                    <div className="tel-estado" aria-hidden="true"><span className="isla" /></div>
                    <iframe title={titulos.telefono} src={src} />
                    <span className="tel-inicio" aria-hidden="true" />
                  </div>
                </div>
              </motion.div>
            ) : (
              <motion.div key="laptop" className="aparato-capa"
                initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 24, scale: .98, transition: { duration: .2, ease: [.4, 0, 1, 1] } }}
                transition={{ duration: .4, ease: SALIDA }}>
                <div className="disp lap" style={{ transform: `scale(${k})` }}>
                  <motion.div className="lap-tapa" style={{ transformOrigin: "50% 100%", transformPerspective: 2400 }}
                    initial={{ rotateX: -82 }} animate={{ rotateX: 0 }} transition={{ duration: .9, ease: SALIDA, delay: .08 }}>
                    <div className="lap-pantalla"><div className="lap-barra" aria-hidden="true" /><iframe title={titulos.laptop} src={src} /></div>
                    <span className="muesca" aria-hidden="true" />
                  </motion.div>
                  <div className="lap-base" aria-hidden="true"><span className="ranura" /></div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
      </div>
      <Interruptor activo={false} destino={() => `?marco=0${q ? "&" + q : ""}`} />
    </section>
  );
}

/* 12-dic · Interruptor «Pantalla completa». Fijo abajo a la derecha y en el mismo sitio en los dos modos (el escenario
   y la vista sola). Al tocarlo, la perilla se desliza y después la vista cambia sin recargar, con una transición del
   navegador: hacia la pantalla completa, el aparato se acerca y se funde; de vuelta, la vista se aleja. La barra y el
   interruptor se quedan quietos (llevan nombre propio). Con «reducir movimiento», cambio directo. */
function Interruptor({ activo, destino }) {
  const navegar = useNavigate();
  const [on, setOn] = useState(activo);
  const cambiar = () => {
    setOn(!activo);
    const ir = () => { navegar({ search: destino() }); window.scrollTo({ top: 0, behavior: "instant" }); };
    if (!document.startViewTransition || matchMedia("(prefers-reduced-motion: reduce)").matches) { setTimeout(ir, 60); return; }
    setTimeout(() => {
      const raiz = document.documentElement;
      raiz.dataset.vt = activo ? "sale" : "entra";
      document.startViewTransition(() => flushSync(ir)).finished.finally(() => { delete raiz.dataset.vt; });
    }, 220);   // lo que tarda la perilla en llegar al otro lado
  };
  return (
    <label className="int-completa">
      <span className="int-txt">Pantalla completa</span>
      <input type="checkbox" role="switch" checked={on} onChange={cambiar} />
      <span className="int-sw" aria-hidden="true" />
    </label>
  );
}
/* En la vista sola (?marco=0, ventana principal y pantalla ancha): el interruptor encendido, para volver al aparato */
export function VolverAlAparato() {
  const ancho = useSyncExternalStore(suscribir, () => anchoMQ().matches, () => false);
  const marco = new URLSearchParams(location.search).get("marco");
  if (marco !== "0" || window.self !== window.top || !ancho) return null;
  return <Interruptor activo destino={() => { const q = sinMarco(location.search); return q ? "?" + q : ""; }} />;
}
