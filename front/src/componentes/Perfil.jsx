/* Portada · corte del paper: relieve real (3 km) frente al relieve que ve el GFS (27 km) a lo largo del perfil A→B
   de la fig. 1 del paper. Porta prototipo/perfil.js: el SVG se dibuja al ancho real del contenedor. Datos: paper.js. */
import { useEffect, useRef } from "react";

function dibujarPerfil(P, caja, cifras, tablaCaja) {
  const F = P.perfil, N = F.km.length, GFS = "#2F6DB5";
  const miles = x => String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g, "\u202f");
  const fmt = (x, d) => x.toFixed(d);

  /* Geometría */
  /* Se dibuja al ancho real del contenedor para que el texto no se encoja en el teléfono */
  const yMax = Math.ceil(Math.max(...F.dem, ...F.dem_gfs) / 1000) * 1000;
  let W = 1100, H = 400, m = { i: 62, d: 24, a: 46, b: 46 }, angosto = false;
  const X = km => m.i + km / F.largo_km * (W - m.i - m.d);
  const Y = z => H - m.b - z / yMax * (H - m.a - m.b);
  const linea = arr => arr.map((z, k) => `${k ? "L" : "M"}${X(F.km[k]).toFixed(1)},${Y(z).toFixed(1)}`).join("");

  /* Regiones del paper [SUPUESTO: límites leídos a ojo de la fig. 1] */
  const [r1, r2] = F.regiones_km;
  const REG = [
    { id: "R1", nombre: "costa", de: 0, a: r1 },
    { id: "R2", nombre: "cordillera · donde el paper falla más", de: r1, a: r2 },
    { id: "R3", nombre: "vertiente oriental", de: r2, a: F.largo_km }
  ];
  const region = km => REG.find(r => km >= r.de && km <= r.a) || REG[2];

  /* Diferencias (se calculan aquí para no escribirlas a mano) */
  const dif = F.dem.map((z, k) => z - F.dem_gfs[k]);
  const absMedia = dif.reduce((s, v) => s + Math.abs(v), 0) / N;
  const kMax = dif.reduce((a, v, k) => Math.abs(v) > Math.abs(dif[a]) ? k : a, 0);
  const marc = F.pueblos.find(p => p.nombre === "Marcará");
  const kMarc = F.km.reduce((a, v, k) => Math.abs(v - marc.km) < Math.abs(F.km[a] - marc.km) ? k : a, 0);

  function dibujar() {
  W = Math.max(300, Math.round(caja.clientWidth)); angosto = W < 640;
  H = angosto ? 300 : 400; m = angosto ? { i: 44, d: 10, a: 52, b: 40 } : { i: 62, d: 24, a: 46, b: 46 };
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="perfil-t perfil-d">
    <title id="perfil-t">Perfil del relieve a lo largo del corte del paper</title>
    <desc id="perfil-d">De la costa (A) a la vertiente oriental (B), ${fmt(F.largo_km, 0)} km. El relieve real sube hasta ${miles(Math.max(...F.dem))} m; el que ve el pronóstico global es una escalera suave que se aparta del real ${miles(absMedia)} m en promedio.</desc>`;

  /* Bandas de región */
  REG.forEach((r, k) => {
    const x0 = X(r.de), x1 = X(r.a);
    if (r.id === "R2") s += `<rect class="r2" x="${x0}" y="${m.a - 8}" width="${x1 - x0}" height="${H - m.a - m.b + 8}"/>`;
    if (k) s += `<line class="lim" x1="${x0}" x2="${x0}" y1="${m.a - 30}" y2="${H - m.b}"/>`;
    s += `<text class="reg" x="${(x0 + x1) / 2}" y="${m.a - 26}" text-anchor="middle"><tspan class="rid">${r.id}</tspan>${angosto ? "" : " " + r.nombre}</text>`;
  });

  /* Rejilla y ejes */
  for (let z = 0; z <= yMax; z += 1000) {
    s += `<line class="grid" x1="${m.i}" x2="${W - m.d}" y1="${Y(z)}" y2="${Y(z)}"/><text class="eje" x="${m.i - 10}" y="${Y(z) + 4}" text-anchor="end">${miles(z)}</text>`;
  }
  s += `<text class="eje" x="${m.i - 10}" y="${m.a - 8}" text-anchor="end">m</text>`;
  for (let km = 0; km <= F.largo_km; km += 50) if (!angosto || km % 100 === 0) s += `<text class="eje" x="${X(km)}" y="${H - m.b + 20}" text-anchor="middle">${km} km</text>`;
  s += `<text class="punta" x="${X(0)}" y="${H - 6}">A · costa</text><text class="punta" x="${X(F.largo_km)}" y="${H - 6}" text-anchor="end">${angosto ? "B · oriente" : "B · vertiente oriental"}</text>`;

  /* Relieve real (área) y relieve del GFS (línea) */
  s += `<path class="real" d="${linea(F.dem)}L${X(F.km[N - 1])},${Y(0)}L${X(0)},${Y(0)}Z"/>`;
  s += `<path class="real-borde" d="${linea(F.dem)}"/>`;
  s += `<path class="gfs" d="${linea(F.dem_gfs)}" stroke="${GFS}"/>`;

  /* Marcará: el corte del paper pasa a ${marc.fuera_km} km del pueblo */
  const xm = X(F.km[kMarc]), ym = Y(F.dem[kMarc]), yg = Y(F.dem_gfs[kMarc]);
  s += `<line class="marc" x1="${xm}" x2="${xm}" y1="${Math.min(ym, yg)}" y2="${Math.max(ym, yg)}"/>`;
  s += `<circle class="punto" cx="${xm}" cy="${ym}" r="5"/><circle class="punto-g" cx="${xm}" cy="${yg}" r="5" fill="${GFS}"/>`;
  /* Etiquetas bajo el punto real, sobre el relieve, para no cruzar la línea del GFS */
  s += `<text class="anota" x="${xm}" y="${ym + 24}" text-anchor="middle">Marcará · ${miles(marc.altura)} m</text>`;
  s += `<text class="anota suave" x="${xm}" y="${ym + 41}" text-anchor="middle">el global la ve a ${miles(F.dem_gfs[kMarc])} m</text>`;

  /* Capa de lectura */
  s += `<line class="cruz" id="perfil-cruz" x1="0" x2="0" y1="${m.a - 8}" y2="${H - m.b}" visibility="hidden"/>`;
  s += `<rect class="tapa" x="${m.i}" y="${m.a - 8}" width="${W - m.i - m.d}" height="${H - m.a - m.b + 8}"/></svg>`;
  caja.innerHTML = s + `<div class="tip" id="perfil-tip" hidden></div>`;

  const svg = caja.querySelector("svg"), cruz = caja.querySelector(".cruz"), tip = caja.querySelector(".tip");
  function leer(ev) {
    const r = svg.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width * W;
    const km = Math.max(0, Math.min(F.largo_km, (x - m.i) / (W - m.i - m.d) * F.largo_km));
    const k = F.km.reduce((a, v, j) => Math.abs(v - km) < Math.abs(F.km[a] - km) ? j : a, 0);
    cruz.setAttribute("x1", X(F.km[k])); cruz.setAttribute("x2", X(F.km[k])); cruz.setAttribute("visibility", "visible");
    const d = dif[k], rg = region(F.km[k]);
    tip.innerHTML = `<b>km ${fmt(F.km[k], 0)}</b> · ${rg.id} ${rg.nombre.split(" · ")[0]}<br>Real: ${miles(F.dem[k])} m · Global: ${miles(F.dem_gfs[k])} m<br>${d >= 0 ? "El global lo ve " + miles(d) + " m más bajo" : "El global lo ve " + miles(-d) + " m más alto"}`;
    tip.hidden = false;
    const px = X(F.km[k]) / W * r.width;
    tip.style.left = Math.min(r.width - tip.offsetWidth - 4, Math.max(4, px + 12)) + "px";
    tip.style.top = Math.max(0, (ev.clientY - r.top) - tip.offsetHeight - 14) + "px";
  }
  svg.addEventListener("pointermove", leer);
  svg.addEventListener("pointerleave", () => { cruz.setAttribute("visibility", "hidden"); tip.hidden = true; });
  }
  dibujar();
  let ancho = caja.clientWidth;
  const ro = new ResizeObserver(() => { if (Math.abs(caja.clientWidth - ancho) > 8) { ancho = caja.clientWidth; dibujar(); } }); ro.observe(caja);

  /* Cifras bajo el gráfico */
  /* Cifras en tabla, con unidad y de dónde salen (acceptance Q2) */
  cifras.innerHTML = `<table class="dato cifras-corte"><tbody>
    <tr><th scope="row" class="num">${miles(absMedia)} m</th><td>separa, en promedio, el relieve real del que ve el pronóstico global en este corte</td></tr>
    <tr><th scope="row" class="num">${miles(Math.abs(dif[kMax]))} m</th><td>la mayor diferencia, en el km ${fmt(F.km[kMax], 0)} (${region(F.km[kMax]).id})</td></tr>
    <tr><th scope="row" class="num">km ${fmt(marc.km, 0)}</th><td>ahí está Marcará, a ${fmt(marc.fuera_km, 1)} km de la línea del corte del paper</td></tr></tbody></table>`;

  /* Tabla: un punto cada ~10 km */
  const paso = Math.max(1, Math.round(N / (F.largo_km / 10)));
  let t = `<table class="dato"><thead><tr><th scope="col">km</th><th scope="col">Región</th><th scope="col">Real (m)</th><th scope="col">Global (m)</th><th scope="col">Diferencia (m)</th></tr></thead><tbody>`;
  for (let k = 0; k < N; k += paso) t += `<tr><td class="num">${fmt(F.km[k], 0)}</td><td>${region(F.km[k]).id}</td><td class="num">${miles(F.dem[k])}</td><td class="num">${miles(F.dem_gfs[k])}</td><td class="num">${miles(dif[k])}</td></tr>`;
  tablaCaja.innerHTML = t + "</tbody></table>";

  return () => ro.disconnect();
}

export default function Perfil({ P }) {
  const caja = useRef(null), cifras = useRef(null), tabla = useRef(null);
  useEffect(() => { if (P && !P.error && caja.current) return dibujarPerfil(P, caja.current, cifras.current, tabla.current); }, [P]);
  return (
    <figure className="perfil-fig">
      <div className="perfil-ley" aria-hidden="true">
        <span><i className="real" />Relieve real, cuadros de 3 km (lo que ve Nina Willay)</span>
        <span><i className="gfs" />Relieve que ve el pronóstico global, cuadros de 27 km</span>
        <span className="solo-angosto"><i className="r2" />R1 costa · R2 cordillera, donde el paper falla más · R3 vertiente oriental</span>
      </div>
      <div className="perfil-lienzo" ref={caja}>{!P && <p className="fuente">Cargando el corte del relieve…</p>}{P?.error && <p className="fuente">No se pudo cargar el corte del relieve (datos/paper.js).</p>}</div>
      <div className="perfil-cifras" ref={cifras} />
      <details className="ver-tabla"><summary>Ver el perfil en tabla</summary><div ref={tabla} /></details>
    </figure>
  );
}
