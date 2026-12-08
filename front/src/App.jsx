/* Nina Willay · el armazón: barra, vista activa y transiciones entre vistas.
   Un clic en un enlace interno navega dentro de startTransition con el tipo «pagina»: React lo convierte en una
   transición de vista del navegador. La página (la raíz del documento) sale y la nueva llega; lo que tiene nombre,
   como la ventana del mapa o el subrayado de la barra, viaja a su nuevo lugar. La página no lleva su propio
   <ViewTransition>: una foto de 6000 px envolviendo al mapa lo dejaba vacío durante el viaje y tapaba la barra. */
import { ViewTransition, addTransitionType, startTransition, useLayoutEffect } from "react";
import { Routes, Route, Navigate, useLocation, useNavigate } from "react-router";
import Nav from "./componentes/Nav.jsx";
import Ficha from "./paginas/Ficha.jsx";
import MiZona from "./paginas/MiZona.jsx";
import Parte from "./paginas/Parte.jsx";
import MapaVivo from "./paginas/MapaVivo.jsx";
import { BASE, VISTAS, marcoActual } from "./lib/rutas.js";

const PAGINA = { "/": Ficha, "/mi-zona": MiZona, "/parte": Parte, "/mapa": MapaVivo };

export default function App() {
  const loc = useLocation();
  const vista = VISTAS.find(v => v.ruta === loc.pathname) || VISTAS[0];
  const enMarco = !!marcoActual();
  const navegar = useNavigate();

  /* Enlaces internos: misma pestaña, sin teclas modificadoras ni descarga */
  const alClic = e => {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target.closest("a[href]");
    if (!a || (a.target && a.target !== "_self") || a.hasAttribute("download")) return;
    const u = new URL(a.href, location.href);
    if (u.origin !== location.origin || !(u.pathname + "/").startsWith(BASE)) return;
    const ruta = u.pathname.slice(BASE.length - 1) || "/";
    /* Solo las cuatro vistas (y sus direcciones viejas) navegan dentro de la app: /v1/, /diseno/, /api y archivos
       como creditos.html los abre el navegador. Con la app en /, todo el sitio comparte el prefijo. */
    if (!VISTAS.some(v => v.ruta === ruta || "/" + v.vieja === ruta)) return;
    if (ruta === loc.pathname && u.search === loc.search) return;   // mismo lugar (o solo un ancla): que lo maneje el navegador
    e.preventDefault();
    startTransition(() => { addTransitionType("pagina"); navegar(ruta + u.search + u.hash); });
  };

  useLayoutEffect(() => { document.title = vista.ruta === "/" ? "Nina Willay · NW-1 · aviso de quema por distrito" : `${vista.nombre} · Nina Willay`; }, [vista]);

  return (
    <div className={`pg ${vista.clase}`} onClickCapture={alClic}>
      {!enMarco && <Nav />}
      {!enMarco && <i className="vt-brasa" aria-hidden="true" />}
      {/* Marcador fijo y sin tamaño: entra y sale con cada vista para que React inicie la transición del navegador */}
      <ViewTransition key={loc.pathname} enter="vt-marca" exit="vt-marca" update="none" default="none"><i className="vt-marca" aria-hidden="true" /></ViewTransition>
      <ViewTransition key={"c" + loc.pathname} enter="vt-barre" exit="vt-hunde" update="none" default="none"><div className="pg-cuerpo">
          <Arriba ruta={loc.pathname} ancla={loc.hash} />
          <Routes location={loc}>
            {Object.entries(PAGINA).map(([ruta, C]) => <Route key={ruta} path={ruta} element={<C />} />)}
            {/* Las direcciones de prototipo/ también sirven aquí */}
            {VISTAS.map(v => <Route key={v.vieja} path={"/" + v.vieja} element={<Navigate to={{ pathname: v.ruta, search: loc.search, hash: loc.hash }} replace />} />)}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
      </div></ViewTransition>
    </div>
  );
}

/* Cada vista empieza arriba, salvo que la dirección traiga un ancla (#paper). Va antes de las rutas: React corre sus
   efectos primero, así la vista nueva arranca (y la foto de la transición se toma) ya en su sitio. Sin animar: el
   desplazamiento suave de la página dejaría la foto corrida. */
function Arriba({ ruta, ancla }) {
  useLayoutEffect(() => { if (!ancla) window.scrollTo({ top: 0, behavior: "instant" }); }, [ruta]);
  return null;
}
