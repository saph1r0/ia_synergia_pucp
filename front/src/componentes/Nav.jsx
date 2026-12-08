import { NavLink, Link, useLocation } from "react-router";
import { Icono } from "../lib/iconos.jsx";
import { VISTAS, recurso } from "../lib/rutas.js";

/* Barra de navegación. El subrayado rojo de la vista activa es un solo elemento con nombre de transición:
   al cambiar de vista, el navegador lo desliza de un enlace al otro (ver estilos/movimiento.css). */
export default function Nav() {
  const { pathname } = useLocation();
  return (
    <header className="nav">
      <div className="envoltura">
        <Link className="logo" to="/" aria-label="Nina Willay, inicio"><img src={recurso("marca/simbolo.svg")} alt="" />Nina Willay <small>NW-1</small></Link>
        <nav aria-label="Vistas">
          {VISTAS.map(v => (
            <NavLink key={v.ruta} to={v.ruta} end>
              {({ isActive }) => <>{v.nombre}{isActive && <span className="subrayado" aria-hidden="true" />}</>}
            </NavLink>
          ))}
        </nav>
        {pathname !== "/mi-zona" && <Link className="boton principal" to="/mi-zona"><Icono n="ubicacion" />Ver mi zona</Link>}
      </div>
    </header>
  );
}

/* Barra propia de la app dentro del aparato (sin la navegación del sitio) */
export const CabeceraApp = ({ vista }) => (
  <header className="app-cab"><img src={recurso("marca/simbolo.svg")} alt="" /><b>Nina Willay</b><span>{vista}</span></header>
);
