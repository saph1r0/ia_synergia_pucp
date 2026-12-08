/* Selector de opciones (aparato, idioma, capas…): la píldora oscura se desliza a la opción elegida (Motion, layoutId).
   El botón activo deja su fondo a la píldora (estilos/movimiento.css). */
import { motion } from "motion/react";

export default function Segmentado({ className, etiqueta, grupo, valor, onCambio, opciones, rol = "group", atributo = "aria-pressed", boton = "" }) {
  return (
    <div className={`${className} con-resalte`} role={rol} aria-label={etiqueta}>
      {opciones.map(o => {
        const activo = o.valor === valor;
        return (
          <button key={o.valor} type="button" className={boton || undefined} {...{ [atributo]: String(activo) }}
            role={rol === "radiogroup" ? "radio" : undefined} aria-label={o.aria} onClick={() => onCambio(o.valor)}>
            {activo && <motion.span layoutId={grupo} className="resalte" transition={{ type: "spring", stiffness: 420, damping: 36 }} aria-hidden="true" />}
            {o.contenido}
          </button>
        );
      })}
    </div>
  );
}
