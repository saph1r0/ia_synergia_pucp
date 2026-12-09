/* Nina Willay · Mapa vivo. Mismo marcado que prototipo/mapa.html; la lógica (lib/mapaVivo.js) corre sobre él.
   Su ventana es la misma del mapa de la Ficha: al llegar desde allá, viaja a su lugar.
   [Pendiente, nota del 7-dic] Esta sección se va a replantear: aquí se porta tal cual. */
import { TituloEntra } from "../componentes/Entra.jsx";
import { ViewTransition, useLayoutEffect, useRef } from "react";
import { iniciarMapa } from "../lib/mapaVivo.js";

export default function MapaVivo() {
  const raiz = useRef(null);
  /* Antes de pintar: así la foto de la transición ya lleva el mapa dibujado */
  useLayoutEffect(() => {
    const ac = new AbortController();
    const limpiar = iniciarMapa(raiz.current, ac.signal);
    return () => { ac.abort(); limpiar && limpiar(); };
  }, []);
  return (
    <main className="mv" ref={raiz}>
      <header className="mv-cab">
        <TituloEntra as="h1">Lo que el pronóstico global <em>no ve.</em></TituloEntra>
        <div className="mv-cifra">
          <p className="c-num num" id="cifra"></p>
          <p className="c-txt" id="cifra-txt"></p>
          <p className="c-fuente">Fuente: <code>experiments/logs/p2_zonas_piloto.txt</code></p>
        </div>
      </header>
    
      <div className="mv-stage">
        {/* La única ventana de mapa de la página: se queda fija mientras la historia avanza */}
        <div className="mv-col-ventana">
          <figure className="ventana" id="ventana" aria-labelledby="v-desc">
            <div className="v-mapa">
              <ViewTransition name="nw-mapa" share="vt-mapa"><div className="v-lienzo" id="lienzo">
                <canvas id="c-izq" width="35" height="70" aria-hidden="true"></canvas>
                <canvas id="c-der" width="35" height="70" aria-hidden="true"></canvas>
                <svg className="v-guias" id="guias" aria-hidden="true"></svg>
                <div className="v-pines" id="pines"></div>
                <div className="v-linea" id="linea" aria-hidden="true"></div>
                <div className="v-manija" id="manija" role="slider" tabIndex={0} aria-label="Cortina: mueve la línea para comparar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={50}><span></span></div>
                <span className="v-rot izq" id="rot-izq"></span><span className="v-rot der" id="rot-der"></span>
                <p className="v-otrahora" id="v-otrahora" hidden />
              </div></ViewTransition>
              <p className="v-mes" id="v-mes"></p>
            </div>
            <div className="v-panel">
              <div className="v-grupo">
                <p className="v-tit" id="t-capa">Capa</p>
                <div className="v-capas" id="capas" role="radiogroup" aria-labelledby="t-capa"></div>
              </div>
              <div className="v-grupo" id="g-izq">
                <p className="v-tit" id="t-izq">A la izquierda</p>
                <div className="v-seg" id="izq" role="radiogroup" aria-labelledby="t-izq"></div>
              </div>
              <div className="v-grupo">
                <p className="v-tit" id="t-dia">Día</p>
                <div className="v-dias" id="dias"></div>
              </div>
              <div className="v-grupo">
                <p className="v-tit" id="t-hora">Hora de Lima</p>
                <div className="v-horas" id="horas" role="radiogroup" aria-labelledby="t-hora"></div>
              </div>
              <div className="v-ley" id="leyenda"></div>
              <p className="v-lectura" id="lectura" aria-live="polite"></p>
            </div>
            <figcaption className="oculto" id="v-desc"></figcaption>
          </figure>
        </div>
    
        {/* La historia: cada paso que entra en pantalla cambia el mapa */}
        <div className="mv-historia" id="historia">
          <section className="paso" data-capa="peligro" data-fecha="20240729" data-hora="13" data-izq="global" data-barrido="" aria-labelledby="p1">
            <h2 id="p1">Mismo día, misma hora, misma escala.</h2>
            <p id="p1-txt"></p>
            <p className="p-guia">Arrastra la línea del mapa. A la izquierda, el pronóstico global (27 km); a la derecha, NW-1, nuestro modelo (3 km).</p>
          </section>
    
          <section className="paso" data-capa="peligro" data-fecha="20240729" data-hora="13" data-izq="global" data-pines="" aria-labelledby="p2">
            <h2 id="p2">En los distritos piloto, el pronóstico global no vio ni una hora de peligro.</h2>
            <p>Junio de 2024 es el único mes con WRF, la simulación física del clima a 3 km que sirve de referencia. Contra él se mide cuántas horas de peligro ve cada uno:</p>
            <table className="dato prueba-mv">
              <thead><tr><th scope="col">Zona</th><th scope="col">Peligro detectado</th><th scope="col">Aviso correcto, 10 a. m.–4 p. m.</th></tr></thead>
              <tbody id="tabla-zonas"></tbody>
            </table>
            <p className="p-fuente">Pronóstico global → NW-1. Fuente: <code>experiments/logs/p2_zonas_piloto.txt</code>. Validación con t3c (misma receta que el núcleo en vivo, rht + vesp), umbrales de EE. UU. por calibrar, comparado con una simulación y no con incendios reales.</p>
          </section>
    
          <section className="paso" id="paper" data-capa="humedad" data-dj="0" data-hora="13" data-izq="global" aria-labelledby="p3">
            <h2 id="p3">¿Por qué no lo ve? En la cordillera, el pronóstico global ve borroso.</h2>
            <p id="p3-txt">El estudio de la PUCP que dio origen al reto (Carhuancho et al., 2025) encontró que la cordillera es la región donde la IA se equivoca más, sobre todo en el viento. Ahí están Marcará, Carhuaz y Yungay.</p>
            <table className="dato errores" id="tabla-errores"></table>
            <p className="p-fuente" id="p3-fuente"></p>
          </section>
    
          <section className="paso" data-capa="humedad" data-dj="0" data-hora="13" data-izq="wrf" aria-labelledby="p4">
            <h2 id="p4">A la izquierda, la referencia física. NW-1 se le parece.</h2>
            <p id="p4-txt"></p>
          </section>
    
          <section className="paso" data-capa="error" data-dj="0" data-hora="13" data-izq="global" aria-labelledby="p5">
            <h2 id="p5">Dónde todavía fallamos: en la montaña.</h2>
            <p>El mapa muestra cuánto se aleja cada pronóstico del WRF, cuadro por cuadro y con la misma escala: a la izquierda el error del pronóstico global, a la derecha el de NW-1. Más oscuro, más error.</p>
            <div className="grafico" id="g-altura"></div>
            <details className="desplegable"><summary>Ver el error por hora del día</summary><div className="grafico" id="g-hora"></div></details>
          </section>
    
          <section className="paso" data-capa="viento" data-dj="1" data-hora="16" data-izq="wrf" aria-labelledby="p6">
            <h2 id="p6">Con viento fuerte, todavía nos quedamos cortos.</h2>
            <p id="p6-txt"></p>
            <p>Por eso el Parte del día le dice a la brigada: si sopla fuerte, trate la tarde como peligrosa aunque el parte no la marque.</p>
            <details className="desplegable"><summary>Ver cuánto se queda corto cada uno</summary><div className="grafico" id="g-viento"></div></details>
          </section>
    
          <section className="paso final" data-capa="peligro" data-fecha="20240729" data-hora="13" data-izq="global" data-libre="" aria-labelledby="p7">
            <h2 id="p7">Ahora mira tú.</h2>
            <p>Elige otra capa, otro día u otra hora en la ventana del mapa. Pasa el cursor sobre un cuadro, o tócalo, para leer sus valores.</p>
            <p className="p-guia">El peligro existe para 33 días de julio y agosto de 2024, sin WRF: ahí se compara, no se mide. Humedad, temperatura, viento y error son de 3 días de junio con WRF: típico, ventoso y difícil.</p>
          </section>
        </div>
      </div>
    
      <section className="mv-cierre" aria-labelledby="t-cierre">
        <h2 id="t-cierre">Lo que aportamos y lo que todavía no resolvemos</h2>
        <div className="cierre-grid">
          <div>
            <h3>Lo que aportamos</h3>
            <ul className="aportes-mv" id="aportes"><li>Cargando las cifras del contraste…</li></ul>
            <table className="dato ligero" id="ligero"></table>
            <p className="p-fuente">Las cifras del paper son de su Tabla 8, medidas en otra máquina y con otra tarea: sirven para ver el orden de magnitud. Nuestra latencia: <code>experiments/logs/p3_latencia.txt</code>.</p>
          </div>
          <div>
            <h3>Lo que todavía no resolvemos</h3>
            <ul className="limites-mv">
              <li><b>El viento fuerte se queda corto.</b> En una tarde muy ventosa, el aviso puede quedarse bajo.</li>
              <li><b>La evidencia es de junio.</b> Julio y agosto, el inicio de la temporada de quema, no tienen WRF para medir.</li>
              <li><b>Se compara con una simulación,</b> no con incendios reales.</li>
              <li><b>Los umbrales del semáforo están sin calibrar:</b> son cortes de EE. UU. (FFWI 20/40).</li>
            </ul>
          </div>
        </div>
        <p className="p-fuente" id="cita"></p>
      </section>
    
      <p className="nota-pie">Prototipo, no afiliado a ninguna institución. NW-1 en vivo usa rht (RH, T) y vesp (U, V), U-Net con 5 semillas que son miembros de las submissions finales #44 y #45 de Kaggle; el archivo de 2024 se calculó con t3c, de la misma receta. Peligro: <code>experiments/p2_zonas_piloto.py</code> → <code>datos/semaforo.js</code>. Contraste con el paper: <code>experiments/p7_contraste_paper.py</code> → <code>datos/paper.js</code>, predicciones fuera de fold (el modelo no vio esos días al entrenar). Coordenadas de las zonas aproximadas.</p>
    </main>
  );
}
