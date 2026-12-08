/* Nina Willay · el equipo. Sección final de la portada (antes del pie): quiénes hicieron el producto.
   Solo nombres y fotos; sin roles ni biografías que el repo no respalde. Mismas clases de sección que el resto de la
   Ficha (.seccion, .envoltura, .cab), para que no cambie la estructura de la página. */
import { recurso } from "../lib/rutas.js";

const INTEGRANTES = [
  { nombre: "Angelo Josue Quispe Suarez", foto: "equipo/angelo-quispe.webp" },
  { nombre: "Mauricio Andres Cornejo Alvarez", foto: "equipo/mauricio-cornejo.webp" },
  { nombre: "Jesús Alberto Alfaro Buiza", foto: "equipo/jesus-alfaro.webp" },
  { nombre: "Sophia Alejandra Esteba Feria", foto: "equipo/sophia-esteba.webp" },
];

export default function Equipo() {
  return (
    <section className="seccion equipo" style={{ "--h": 1 }} id="equipo" aria-labelledby="t-equipo">
      <div className="envoltura">
        <div className="cab centro">
          <h2 id="t-equipo">El equipo <em>SynergIA.</em></h2>
          <p>Equipo SynergIA, Hackathon IA PUCP 2026.</p>
        </div>
        <ul className="equipo-lista">
          {INTEGRANTES.map(p => (
            <li key={p.nombre} className="equipo-item">
              <figure>
                <div className="equipo-foto">
                  <img src={recurso(p.foto)} alt={`Foto de ${p.nombre}`} width="540" height="720" loading="lazy" data-source="equipo" />
                </div>
                <figcaption>{p.nombre}</figcaption>
              </figure>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
