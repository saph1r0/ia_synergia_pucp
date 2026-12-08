/* Nina Willay · las vistas se vuelven a dibujar cuando llegan avisos nuevos del servidor (nw.js, recargar()).
   Devuelve la versión de los datos: sirve de dependencia en useMemo (por ejemplo, la lista de fechas). */
import { useSyncExternalStore } from "react";
import { suscribir, versionDatos } from "./nw.js";

export const useDatos = () => useSyncExternalStore(suscribir, versionDatos, versionDatos);
