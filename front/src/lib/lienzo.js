/* Pintado de los mapas de 3 km (35 × 70 cuadros) en <canvas>. Fila 0 del dato = sur: se dibuja de abajo arriba. */
import { D } from "./nw.js";
export const COLOR = ["#1F3A31", "#D6A243", "#C04F47"];
export const M = D.mapa_13h;
export const FILAS = M.lats.length, COLS = M.lons.length;

/* Mapa entero, un píxel por cuadro (el CSS lo agranda sin suavizar) */
export function pintarDominio(cv, grid) {
  if (!cv || !grid) return;
  const cx = cv.getContext("2d");
  for (let i = 0; i < FILAS; i++) for (let j = 0; j < COLS; j++) { cx.fillStyle = COLOR[grid[i][j]]; cx.fillRect(j, FILAS - 1 - i, 1, 1); }
}
/* Recorte de n × n cuadros centrado en una zona; fuera del dominio, piedra */
export function pintarRecorte(cv, grid, zona, radio) {
  if (!cv || !grid) return;
  const N = 2 * radio + 1, pz = D.zonas[zona], cx = cv.getContext("2d");
  const ci = M.lats.reduce((a, v, k) => Math.abs(v - pz.lat) < Math.abs(M.lats[a] - pz.lat) ? k : a, 0);
  const cj = M.lons.reduce((a, v, k) => Math.abs(v - pz.lon) < Math.abs(M.lons[a] - pz.lon) ? k : a, 0);
  for (let a = 0; a < N; a++) for (let b = 0; b < N; b++) {
    const i = ci + radio - a, j = cj - radio + b;
    cx.fillStyle = i < 0 || i >= FILAS || j < 0 || j >= COLS ? "#ECE7DF" : COLOR[grid[i][j]];
    cx.fillRect(b, a, 1, 1);
  }
}
/* Posición de una zona en % del mapa */
export function posZona(z) {
  const p = D.zonas[z], latMin = Math.min(...M.lats), latMax = Math.max(...M.lats), lonMin = Math.min(...M.lons), lonMax = Math.max(...M.lons);
  return { x: (p.lon - lonMin) / (lonMax - lonMin) * 100, y: (latMax - p.lat) / (latMax - latMin) * 100 };
}
