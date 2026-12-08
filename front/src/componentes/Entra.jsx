/* Entrada de cada vista, una sola vez al llegar: el título sube palabra por palabra desde su máscara y lo que
   sigue llega 12 px más abajo, ya visible por defecto si no hay script. Con movimiento reducido, Motion lo deja
   quieto (MotionConfig reducedMotion="user" en main.jsx). */
import { Children, cloneElement, isValidElement, useEffect, useState } from "react";
import { motion } from "motion/react";

export const CURVA = [0.22, 1, 0.36, 1];

/* Si la vista llega con la transición de página, la entrada espera a que termine el barrido: la foto de la vista
   nueva se toma en el primer cuadro y lo que se anime debajo no se vería */
function useListo() {
  const [listo, setListo] = useState(() => typeof document === "undefined" || !document.__reactViewTransition);
  useEffect(() => {
    if (listo) return;
    let vivo = true;
    const t = document.__reactViewTransition;
    const ya = () => vivo && setListo(true);
    t ? t.finished.then(ya, ya) : ya();
    const tope = setTimeout(ya, 900);
    return () => { vivo = false; clearTimeout(tope); };
  }, [listo]);
  return listo;
}


function partir(nodo, cuenta, listo) {
  if (typeof nodo === "string") {
    return nodo.split(/(\s+)/).map((w, k) => {
      if (!w.trim()) return w;
      const i = cuenta.i++;
      return (
        <span key={`${i}-${k}`} className="e-mascara">
          <motion.span initial={{ y: "112%" }} animate={{ y: listo ? "0%" : "112%" }} transition={{ duration: 0.66, ease: CURVA, delay: 0.06 + Math.min(i, 8) * 0.035 }}>{w}</motion.span>
        </span>
      );
    });
  }
  if (isValidElement(nodo)) return cloneElement(nodo, {}, Children.map(nodo.props.children, h => partir(h, cuenta, listo)));
  if (Array.isArray(nodo)) return nodo.map(h => partir(h, cuenta, listo));
  return nodo;
}

/* <TituloEntra as="h1" id="t">Así le llega el aviso a <em>Don Teodoro.</em></TituloEntra> */
export function TituloEntra({ as: Tag = "h1", children, ...p }) {
  const cuenta = { i: 0 }, listo = useListo();
  return <Tag {...p}>{Children.map(children, h => partir(h, cuenta, listo))}</Tag>;
}

export function Llega({ as = "div", i = 0, ...p }) {
  const C = motion[as], listo = useListo();
  return <C initial={{ opacity: 0, y: 12 }} animate={listo ? { opacity: 1, y: 0 } : { opacity: 0, y: 12 }} transition={{ duration: 0.5, ease: CURVA, delay: 0.32 + i * 0.06 }} {...p} />;
}
