/* Nina Willay · front en React.
   - Se sirve en / desde app/api.py (decisión del 8-dic; prototipo/ pasó a /v1/). En desarrollo, /api va al backend si está en :8000.
   - Datos: los mismos archivos que prototipo/ (generados por experiments/): semaforo.json se importa; paper.js
     (2.2 MB) se convierte en un módulo aparte que solo se descarga cuando una vista lo pide.
   - Estilos: cada hoja de prototipo/ se aplicaba a una sola página; aquí todas viven juntas, así que cada una
     se encierra en la clase de su página con :where() (sin cambiar la especificidad ni la cascada). */
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { readFileSync } from "node:fs";
import path from "node:path";

const DATOS = path.resolve(import.meta.dirname, "../prototipo/datos");
const API = process.env.NW_API || "http://127.0.0.1:8000";

/* Hoja → clase de la página donde vale */
const ALCANCE = {
  "estilo.css": ".pg-vista", "aparato.css": ".pg-vista",
  "ficha.css": ".pg-ficha", "mizona.css": ".pg-mizona", "parte.css": ".pg-parte", "mapa.css": ".pg-mapa",
};
function prefijar(sel, pre) {
  const s = sel.trim();
  if (/^(html|body|:root|\*)/.test(s)) return s;                 // globales: quedan igual
  const m = s.match(/^(\.en-marco|\.marco-telefono|\.marco-laptop)(\S*)\s+(.*)$/);
  if (m) return `${m[1]}${m[2]} :where(${pre}) ${m[3]}`;            // clases del <html> dentro del aparato
  return `:where(${pre}) ${s}`;
}
const alcance = () => ({
  postcssPlugin: "nw-alcance",
  Once(root) {
    const pre = ALCANCE[path.basename(root.source?.input.file || "")];
    if (!pre) return;
    root.walkRules(regla => {
      if (regla.parent?.type === "atrule" && /keyframes/i.test(regla.parent.name)) return;
      regla.selectors = regla.selectors.map(s => prefijar(s, pre));
    });
  },
});

/* paper.js → módulo ES (import("virtual:paper")) */
const paper = () => ({
  name: "nw-paper",
  resolveId: id => (id === "virtual:paper" ? "\0virtual:paper" : null),
  load(id) {
    if (id !== "\0virtual:paper") return null;
    const s = readFileSync(path.join(DATOS, "paper.js"), "utf8");
    return `export default ${s.slice(s.indexOf("{"), s.lastIndexOf("}") + 1)};`;
  },
});

/* Sin backend en desarrollo: /api responde 404, como un servidor estático (la app usa el archivo 2024) */
const sinBackend = () => ({
  name: "nw-sin-backend",
  configureServer(server) {
    if (process.env.NW_API) return;
    server.middlewares.use((req, res, next) => {
      if (req.url.startsWith("/api/")) { res.statusCode = 404; res.end("sin backend"); return; }
      next();
    });
  },
});

export default defineConfig({
  base: "/",
  plugins: [react(), paper(), sinBackend()],
  css: { postcss: { plugins: [alcance()] } },
  server: {
    port: 5173,
    fs: { allow: [path.resolve(import.meta.dirname, "..")] },
    proxy: process.env.NW_API ? { "/api": API } : undefined,
  },
  build: { outDir: "dist", assetsInlineLimit: 0, chunkSizeWarningLimit: 900 },
});
