/* Las cuatro vistas: ruta, nombre y clase de página (la clase decide qué hojas de estilo valen; ver vite.config.js) */
export const VISTAS = [
  { ruta: "/", nombre: "Ficha", clase: "pg-ficha", vieja: "index.html" },
  { ruta: "/mi-zona", nombre: "Mi zona", clase: "pg-vista pg-mizona", vieja: "agricultor.html" },
  { ruta: "/parte", nombre: "Parte del día", clase: "pg-vista pg-parte", vieja: "municipalidad.html" },
  { ruta: "/mapa", nombre: "Mapa vivo", clase: "pg-vista pg-mapa", vieja: "mapa.html" },
];
export const BASE = import.meta.env.BASE_URL;            // "/" (hasta el 7-dic, "/v2/")
export const recurso = p => BASE + p.replace(/^\//, "");  // marca/simbolo.svg → /marca/simbolo.svg
/* Dentro del aparato (iframe): ?marco=telefono|laptop */
export const marcoActual = () => { const m = new URLSearchParams(location.search).get("marco"); return m === "telefono" || m === "laptop" ? m : null; };
