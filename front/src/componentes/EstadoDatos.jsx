import * as NW from "../lib/nw.js";
import { useDatos } from "../lib/useDatos.js";
import { Icono } from "../lib/iconos.jsx";

/* Estado de los datos de una fecha: sin datos, sin conexión (caché), fuera de temporada. Lo dicen siempre (E2, E14, A6). */
export default function EstadoDatos({ fecha }) {
  useDatos();   // el estado cambia cuando una recarga vuelve a encontrar (o pierde) el servidor
  const { API } = NW, out = [];
  if (!NW.DATOS_OK && !Object.keys(API.meta).length)
    out.push(<p key="e" className="aviso-estado error" role="alert"><Icono n="alerta" className="ic-error" /><b>No se pudieron cargar los datos.</b> Falta <code>datos/semaforo.json</code> y no hay servidor de avisos.</p>);
  if (API.cache)
    out.push(<p key="c" className="aviso-estado" role="status"><b>Sin conexión con el servidor.</b> Se muestra la última consulta guardada en este navegador ({new Date(API.cache).toLocaleString("es-PE", { dateStyle: "long", timeStyle: "short" })}). No es una actualización reciente.</p>);
  else if (API.error && API.servidor === false && location.protocol.startsWith("http"))
    out.push(<p key="s" className="aviso-estado" role="status"><b>{API.error}</b> Se muestran los datos de validación de 2024.</p>);
  if (fecha && NW.fueraDeTemporada(fecha))
    out.push(<p key="t" className="aviso-estado temporada" role="status"><b>Fuera de temporada.</b> El modelo se entrenó con datos de febrero a junio; de diciembre a abril llueve y el aviso es menos confiable.</p>);
  return out.length ? <>{out}</> : null;
}
