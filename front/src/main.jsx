import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router";
import { MotionConfig } from "motion/react";
import "./estilos/base.css";
import "./estilos/estilo.css";
import "./estilos/mizona.css";
import "./estilos/aparato.css";
import "./estilos/parte.css";
import "./estilos/mapa.css";
import "./estilos/ficha.css";
import "./estilos/movimiento.css";
import "./estilos/apple.css";   // capa modern_v1: gramática de Apple sobre todas las vistas
import App from "./App.jsx";
import { preparado } from "./lib/nw.js";

/* Primero se averigua si hay servidor de avisos (app/api.py): las vistas leen esa salida si existe */
const montar = () => createRoot(document.getElementById("raiz")).render(
  <StrictMode>
    <BrowserRouter basename={import.meta.env.BASE_URL.replace(/\/$/, "")}>
      <MotionConfig reducedMotion="user">
        <App />
      </MotionConfig>
    </BrowserRouter>
  </StrictMode>
);
preparado.then(montar, montar);
