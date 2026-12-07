/* Nina Willay · contraste con el paper base (Carhuancho et al. 2025) dentro de Mapa vivo.
   Lee window.PAPER (datos/paper.js, generado por experiments/p7_contraste_paper.py): junio de 2024, predicciones
   fuera de fold del miembro t3c frente al WRF. Nada de cifras escritas a mano salvo las citadas del paper. */
(function () {
  const P = window.PAPER;
  const raiz = document.getElementById("paper");
  if (!P || !raiz) return;
  const $ = id => document.getElementById(id);
  const FILAS = P.malla.lats.length, COLS = P.malla.lons.length;
  const lat0 = P.malla.lats[0], dLat = (P.malla.lats[FILAS - 1] - lat0) / (FILAS - 1);
  const lon0 = P.malla.lons[0], dLon = (P.malla.lons[COLS - 1] - lon0) / (COLS - 1);
  const fmt = (x, d = 1) => (Math.abs(x) < 0.5 * 10 ** -d ? 0 : x).toFixed(d);   /* punto decimal, como el resto del prototipo */

  /* Variables como en las figs. 8–11 del paper */
  const VAR = {
    RH: { nombre: "Humedad", corto: "humedad", u: "%", dec: 0, decE: 1, tipo: "seq", rampa: ["#F3EEE4", "#8FB3C4", "#1F4C73"] },
    T: { nombre: "Temperatura", corto: "temperatura", u: "°C", dec: 1, decE: 2, tipo: "seq", rampa: ["#FBEEDD", "#E49A5B", "#8A2E1C"] },
    U: { nombre: "Viento este–oeste (U)", corto: "viento U", u: "m/s", dec: 1, decE: 2, tipo: "div", rampa: ["#8A5A2B", "#E7E3DC", "#3E4E9A"], polos: ["hacia el oeste", "hacia el este"] },
    V: { nombre: "Viento norte–sur (V)", corto: "viento V", u: "m/s", dec: 1, decE: 2, tipo: "div", rampa: ["#8A5A2B", "#E7E3DC", "#3E4E9A"], polos: ["hacia el sur", "hacia el norte"] },
  };
  const RAMPA_ERROR = ["#F4F1EB", "#B9B0A3", "#2A2520"];
  const SERIE = { gfs: { nombre: "Gratis (GFS)", color: "#2F6DB5" }, modelo: { nombre: "NW-1", color: "#B8432F" } };
  let v = "RH", di = 0, hora = "13", errorDe = "modelo", celda = null;

  /* ---------- Color: interpolación en OKLab ---------- */
  const lin = c => (c /= 255) <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  const gam = c => 255 * (c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055);
  function aLab(hex) {
    const [r, g, b] = [1, 3, 5].map(i => lin(parseInt(hex.slice(i, i + 2), 16)));
    const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
    const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
    const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s];
  }
  function deLab([L, a, b]) {
    const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
    const rgb = [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s];
    return rgb.map(c => Math.round(Math.min(255, Math.max(0, gam(c)))));
  }
  function rampa(stops, n = 64) {
    const L = stops.map(aLab), out = [];
    for (let k = 0; k < n; k++) {
      const t = k / (n - 1) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(t)), f = t - i;
      out.push(deLab(L[i].map((x, j) => x + (L[i + 1][j] - x) * f)));
    }
    return out;
  }
  const CACHE = {};
  const colores = stops => CACHE[stops.join()] || (CACHE[stops.join()] = rampa(stops));
  const css = c => `rgb(${c[0]},${c[1]},${c[2]})`;

  /* ---------- Datos del día y escala compartida ---------- */
  const dia = () => P.dias[di];
  const H = () => dia().horas[hora];
  const campo = f => H().campos[v][f];
  function rango() {
    const todos = ["gfs", "modelo", "wrf"].flatMap(f => campo(f).flat());
    let lo = Math.min(...todos), hi = Math.max(...todos);
    if (VAR[v].tipo === "div") { const m = Math.max(Math.abs(lo), Math.abs(hi)); lo = -m; hi = m; }
    if (v === "RH") { lo = Math.max(0, lo); hi = Math.min(100, hi); }
    /* El error de los dos paneles comparte escala: hasta el máximo error del pronóstico gratis */
    const w = campo("wrf"), g = campo("gfs"); let e = 0;
    for (let i = 0; i < FILAS; i++) for (let j = 0; j < COLS; j++) e = Math.max(e, Math.abs(g[i][j] - w[i][j]));
    return { lo, hi, emax: e };
  }
  function errorCampo(f) {
    const a = campo(f), w = campo("wrf");
    return a.map((fila, i) => fila.map((x, j) => Math.abs(x - w[i][j])));
  }

  /* ---------- Paneles ---------- */
  const PANELES = [
    { id: "pp-gfs", fuente: "gfs" }, { id: "pp-mod", fuente: "modelo" }, { id: "pp-wrf", fuente: "wrf" }, { id: "pp-err", fuente: "error" },
  ];
  function pintarCanvas(cv, grid, lo, hi, stops) {
    const cx = cv.getContext("2d"), t = cv.width / COLS, col = colores(stops), n = col.length - 1;
    for (let i = 0; i < FILAS; i++) for (let j = 0; j < COLS; j++) {
      const k = Math.round(Math.min(1, Math.max(0, (grid[i][j] - lo) / (hi - lo || 1))) * n);
      cx.fillStyle = css(col[k]); cx.fillRect(j * t, (FILAS - 1 - i) * t, t, t);
    }
    /* Marcará: anillo con borde claro y oscuro para verse en cualquier color */
    const pu = P.perfil.pueblos.find(p => p.nombre === "Marcará");
    if (pu) {
      const x = ((-77.60 - lon0) / dLon + 0.5) * t, y = (FILAS - 1 - (-9.32 - lat0) / dLat + 0.5) * t;
      cx.lineWidth = 4; cx.strokeStyle = "rgba(255,255,255,.95)"; cx.beginPath(); cx.arc(x, y, 9, 0, 7); cx.stroke();
      cx.lineWidth = 2; cx.strokeStyle = "#1C1A17"; cx.beginPath(); cx.arc(x, y, 9, 0, 7); cx.stroke();
    }
  }
  function leyendaBarra(stops, lo, hi, u, dec, etiquetas) {
    const col = colores(stops), paso = Math.floor((col.length - 1) / 8);
    const grad = col.filter((_, k) => k % paso === 0).map(css).join(",");
    const mid = etiquetas ? `<span>${etiquetas[0]} ← 0 → ${etiquetas[1]}</span>` : `<span>${fmt((lo + hi) / 2, dec)}</span>`;
    return `<div class="barra" style="background:linear-gradient(90deg,${grad})" aria-hidden="true"></div>
      <div class="barra-et num"><span>${fmt(lo, dec)} ${u}</span>${mid}<span>${fmt(hi, dec)} ${u}</span></div>`;
  }
  function pintarPaneles() {
    const { lo, hi, emax } = rango(), X = VAR[v];
    PANELES.forEach(p => {
      const cv = $(p.id);
      if (p.fuente === "error") pintarCanvas(cv, errorCampo(errorDe), 0, emax, RAMPA_ERROR);
      else pintarCanvas(cv, campo(p.fuente), lo, hi, X.rampa);
    });
    $("pp-err-t").textContent = errorDe === "modelo" ? "Error de NW-1" : "Error del gratis";
    $("pp-err-s").textContent = errorDe === "modelo" ? "|NW-1 − WRF|" : "|gratis − WRF|";
    $("pp-ley").innerHTML = `<div><b>${X.nombre}</b>${leyendaBarra(X.rampa, lo, hi, X.u, X.dec, X.polos)}</div>
      <div><b>Error frente al WRF</b> <small>(misma escala para NW-1 y el gratis)</small>${leyendaBarra(RAMPA_ERROR, 0, emax, X.u, X.decE)}</div>`;
    const r = H().rmse;
    $("pp-dia").innerHTML = `${dia().tipo === "típico" ? "Un día típico" : dia().tipo === "ventoso" ? "El día más ventoso de la muestra" : "El día en que NW-1 más se equivocó"}: el ${fechaTexto(dia().fecha)} a las ${hora} h, el error típico en ${X.corto} fue de <b class="num">${fmt(r.gfs[v], X.decE)} ${X.u}</b> en el pronóstico gratis y de <b class="num" style="color:var(--rojo-texto)">${fmt(r.modelo[v], X.decE)} ${X.u}</b> en NW-1.`;
    PANELES.forEach(p => $(p.id).setAttribute("aria-label", `${p.fuente === "error" ? $("pp-err-t").textContent : { gfs: "Pronóstico gratis interpolado", modelo: "NW-1", wrf: "WRF" }[p.fuente]}: ${X.nombre.toLowerCase()} a las ${hora} h del ${fechaTexto(dia().fecha)}`));
    leer();
  }
  function fechaTexto(f) { return `${+f.slice(6, 8)} de junio de 2024`; }
  function leer() {
    const X = VAR[v];
    if (!celda) { $("pp-lectura").innerHTML = `<b>Pasa el cursor o toca un cuadro</b> para leer los cuatro valores. El anillo marca Marcará.`; return; }
    const [i, j] = celda, val = f => campo(f)[i][j], w = val("wrf");
    const lat = lat0 + i * dLat, lon = lon0 + j * dLon;
    $("pp-lectura").innerHTML = `<b>Cuadro de 3 km · ${fmt(-lat, 2)}° S, ${fmt(-lon, 2)}° O</b>
      <div class="fila num"><span>Gratis <b>${fmt(val("gfs"), X.dec)} ${X.u}</b></span><span>NW-1 <b>${fmt(val("modelo"), X.dec)} ${X.u}</b></span><span>WRF <b>${fmt(w, X.dec)} ${X.u}</b></span>
      <span>Error: NW-1 ${fmt(Math.abs(val("modelo") - w), X.decE)} · gratis ${fmt(Math.abs(val("gfs") - w), X.decE)}</span></div>`;
  }
  PANELES.forEach(p => {
    const cv = $(p.id);
    const mover = e => {
      const r = cv.getBoundingClientRect(), j = Math.floor((e.clientX - r.left) / r.width * COLS), fi = Math.floor((e.clientY - r.top) / r.height * FILAS);
      if (j < 0 || j >= COLS || fi < 0 || fi >= FILAS) return;
      celda = [FILAS - 1 - fi, j]; leer();
    };
    cv.addEventListener("pointermove", mover); cv.addEventListener("pointerdown", mover);
  });

  /* ---------- Controles ---------- */
  $("pp-var").innerHTML = Object.entries(VAR).map(([k, X]) => `<button type="button" class="boton" data-v="${k}" aria-pressed="${k === v}">${X.nombre}</button>`).join("");
  $("pp-dia-sel").innerHTML = P.dias.map((d, k) => `<option value="${k}">${+d.fecha.slice(6, 8)} jun · día ${d.tipo}</option>`).join("");
  $("pp-hora").innerHTML = ["13", "16"].map(h => `<button type="button" class="boton" data-h="${h}" aria-pressed="${h === hora}">${h} h</button>`).join("");
  $("pp-errde").innerHTML = [["modelo", "NW-1"], ["gfs", "Gratis"]].map(([k, t]) => `<button type="button" data-e="${k}" aria-pressed="${k === errorDe}">${t}</button>`).join("");
  const pulsar = (cont, attr, fn) => cont.querySelectorAll("button").forEach(b => b.addEventListener("click", () => {
    cont.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); fn(b.dataset[attr]);
  }));
  pulsar($("pp-var"), "v", x => { v = x; pintarPaneles(); graficos(); });
  pulsar($("pp-hora"), "h", x => { hora = x; pintarPaneles(); });
  pulsar($("pp-errde"), "e", x => { errorDe = x; pintarPaneles(); });
  $("pp-dia-sel").addEventListener("change", e => { di = +e.target.value; pintarPaneles(); });

  /* ---------- Gráficos (SVG) ---------- */
  const NS = 'xmlns="http://www.w3.org/2000/svg"';
  function ticks(max, n = 4) {
    const crudo = max / n, mag = 10 ** Math.floor(Math.log10(crudo)), paso = [1, 2, 2.5, 5, 10].map(k => k * mag).find(k => k >= crudo);
    return Array.from({ length: Math.ceil(max / paso) + 1 }, (_, k) => +(k * paso).toFixed(6));
  }
  function tip(svgCont) {
    const t = document.createElement("div"); t.className = "tip"; t.hidden = true; svgCont.appendChild(t);
    svgCont.querySelectorAll("[data-tip]").forEach(el => {
      el.addEventListener("pointerenter", () => { t.innerHTML = el.dataset.tip; t.hidden = false; });
      el.addEventListener("pointermove", e => { const r = svgCont.getBoundingClientRect(); t.style.left = (e.clientX - r.left + 14) + "px"; t.style.top = (e.clientY - r.top + 14) + "px"; });
      el.addEventListener("pointerleave", () => { t.hidden = true; });
    });
  }
  const leyendaSeries = () => `<div class="ley-serie">${Object.values(SERIE).map(s => `<span><i style="background:${s.color}"></i>${s.nombre}</span>`).join("")}</div>`;

  /* 1) Error por hora de Lima: dos líneas, marca la hora del aviso y el reinicio del WRF */
  function graficoHora() {
    const X = VAR[v], h = P.por_hora.hora_lima, W = 560, Hh = 280, m = { l: 44, r: 70, t: 26, b: 40 };
    const max = Math.max(...P.por_hora.gfs[v], ...P.por_hora.modelo[v]), ys = ticks(max), top = ys[ys.length - 1];
    const x = k => m.l + k * (W - m.l - m.r) / (h.length - 1), y = val => Hh - m.b - val / top * (Hh - m.t - m.b);
    const k16 = h.indexOf(16), k19 = h.indexOf(19), ancho = (W - m.l - m.r) / (h.length - 1);
    let s = `<svg viewBox="0 0 ${W} ${Hh}" ${NS} role="img" aria-label="Error típico de ${X.corto} por hora de Lima, pronóstico gratis frente a NW-1">`;
    s += `<rect x="${x(k16) - ancho / 2}" y="${m.t - 14}" width="${ancho}" height="${Hh - m.b - m.t + 14}" fill="var(--rojo-tinte)" rx="6"/>`;
    s += `<text x="${x(k16)}" y="${m.t - 2}" class="anota" text-anchor="middle">hora del aviso</text>`;
    s += `<rect x="${x(k19) - ancho / 2}" y="${m.t}" width="${ancho}" height="${Hh - m.b - m.t}" fill="var(--fondo-2)" rx="6"/>`;
    s += `<text x="${x(k19)}" y="${m.t + 16}" class="anota gris" text-anchor="middle">reinicio</text><text x="${x(k19)}" y="${m.t + 30}" class="anota gris" text-anchor="middle">del WRF</text>`;
    ys.forEach(t => { s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y(t)}" y2="${y(t)}" class="grid"/><text x="${m.l - 8}" y="${y(t) + 4}" class="eje" text-anchor="end">${fmt(t, t % 1 ? 1 : 0)}</text>`; });
    h.forEach((hh, k) => { s += `<text x="${x(k)}" y="${Hh - m.b + 20}" class="eje" text-anchor="middle">${hh} h</text>`; });
    s += `<text x="${m.l - 8}" y="${m.t - 12}" class="eje" text-anchor="end">${X.u}</text>`;
    ["gfs", "modelo"].forEach(f => {
      const d = P.por_hora[f][v], S = SERIE[f];
      s += `<polyline points="${d.map((val, k) => `${x(k)},${y(val)}`).join(" ")}" fill="none" stroke="${S.color}" stroke-width="2" stroke-linejoin="round"/>`;
      d.forEach((val, k) => { s += `<circle cx="${x(k)}" cy="${y(val)}" r="5" fill="${S.color}" stroke="var(--superficie)" stroke-width="2"/><circle cx="${x(k)}" cy="${y(val)}" r="14" fill="transparent" data-tip="<b>${h[k]} h de Lima</b><br>${S.nombre}: ${fmt(val, X.decE)} ${X.u}"/>`; });
      s += `<text x="${x(h.length - 1) + 10}" y="${y(d[d.length - 1]) + 4}" class="etq">${S.nombre}</text>`;
    });
    return s + "</svg>";
  }
  /* 2) Error por banda de altura: pesa (dumbbell) del gratis a NW-1 */
  function graficoAltura() {
    const X = VAR[v], A = P.por_altura, W = 560, fila = 46, m = { l: 150, r: 60, t: 24, b: 34 }, Hh = m.t + fila * A.bandas.length + m.b;
    const max = Math.max(...A.gfs[v]), xs = ticks(max), top = xs[xs.length - 1], x = val => m.l + val / top * (W - m.l - m.r);
    const marc = P.perfil.pueblos.find(p => p.nombre === "Marcará");
    let s = `<svg viewBox="0 0 ${W} ${Hh}" ${NS} role="img" aria-label="Error típico de ${X.corto} por banda de altura del terreno">`;
    xs.forEach(t => { s += `<line x1="${x(t)}" x2="${x(t)}" y1="${m.t - 6}" y2="${Hh - m.b}" class="grid"/><text x="${x(t)}" y="${Hh - m.b + 18}" class="eje" text-anchor="middle">${fmt(t, t % 1 ? 1 : 0)}</text>`; });
    s += `<text x="${W - m.r + 8}" y="${Hh - m.b + 18}" class="eje">${X.u}</text>`;
    A.bandas.forEach(([a, b], k) => {
      const yc = m.t + fila * k + fila / 2, g = A.gfs[v][k], md = A.modelo[v][k], aqui = marc && marc.altura >= a && marc.altura < b;
      if (aqui) s += `<rect x="4" y="${yc - fila / 2 + 3}" width="${W - 8}" height="${fila - 6}" rx="8" fill="var(--fondo-2)"/>`;
      s += `<text x="${m.l - 14}" y="${yc - 2}" class="etq" text-anchor="end">${b > 6000 ? `más de ${fmt(a, 0)}` : `${fmt(a, 0)}–${fmt(b, 0)}`} m</text>`;
      s += `<text x="${m.l - 14}" y="${yc + 13}" class="eje" text-anchor="end">${aqui ? "aquí está Marcará" : `${A.celdas[k]} cuadros`}</text>`;
      s += `<line x1="${x(md)}" x2="${x(g)}" y1="${yc}" y2="${yc}" stroke="var(--linea-2)" stroke-width="2"/>`;
      [["gfs", g], ["modelo", md]].forEach(([f, val]) => { s += `<circle cx="${x(val)}" cy="${yc}" r="6" fill="${SERIE[f].color}" stroke="var(--superficie)" stroke-width="2"/><circle cx="${x(val)}" cy="${yc}" r="16" fill="transparent" data-tip="<b>${a}–${b > 6000 ? "…" : b} m</b><br>${SERIE[f].nombre}: ${fmt(val, X.decE)} ${X.u}"/>`; });
      s += `<text x="${x(md) - 10}" y="${yc + 4}" class="val" text-anchor="end">${fmt(md, X.decE)}</text>`;
    });
    return s + "</svg>";
  }
  /* 3) Viento fuerte: cuánto se queda corto cada uno según el viento real del WRF */
  function graficoViento() {
    const S = P.viento.sesgo, W = 560, fila = 44, m = { l: 160, r: 74, t: 30, b: 44 }, Hh = m.t + fila * S.tramos_wrf.length + m.b;
    const lo = Math.floor(Math.min(...S.gfs) - 0.5), x = val => m.l + (val - lo) / (0.5 - lo) * (W - m.l - m.r);
    let s = `<svg viewBox="0 0 ${W} ${Hh}" ${NS} role="img" aria-label="Cuánto se queda corto el viento predicho según la fuerza del viento del WRF">`;
    for (let t = lo; t <= 0; t += 2) s += `<line x1="${x(t)}" x2="${x(t)}" y1="${m.t - 6}" y2="${Hh - m.b}" class="grid"/><text x="${x(t)}" y="${Hh - m.b + 18}" class="eje" text-anchor="middle">${fmt(t, 0)}</text>`;
    s += `<line x1="${x(0)}" x2="${x(0)}" y1="${m.t - 16}" y2="${Hh - m.b}" stroke="var(--tinta)" stroke-width="2" stroke-dasharray="4 3"/><text x="${x(0)}" y="${m.t - 20}" class="anota" text-anchor="middle">WRF</text>`;
    s += `<text x="${(m.l + W - m.r) / 2}" y="${Hh - m.b + 36}" class="eje" text-anchor="middle">m/s que le faltan frente al WRF</text>`;
    s += `<text x="${W - 4}" y="${m.t - 8}" class="eje" text-anchor="end">NW-1</text>`;
    S.tramos_wrf.forEach(([a, b], k) => {
      const yc = m.t + fila * k + fila / 2, g = S.gfs[k], md = S.modelo[k];
      s += `<text x="${m.l - 14}" y="${yc - 2}" class="etq" text-anchor="end">${b > 50 ? `más de ${a}` : `${a}–${b}`} m/s</text><text x="${m.l - 14}" y="${yc + 13}" class="eje" text-anchor="end">${fmt(S.pct_horas[k], S.pct_horas[k] < 10 ? 1 : 0)} % de los datos</text>`;
      s += `<line x1="${x(g)}" x2="${x(md)}" y1="${yc}" y2="${yc}" stroke="var(--linea-2)" stroke-width="2"/>`;
      [["gfs", g], ["modelo", md]].forEach(([f, val]) => { s += `<circle cx="${x(val)}" cy="${yc}" r="6" fill="${SERIE[f].color}" stroke="var(--superficie)" stroke-width="2"/><circle cx="${x(val)}" cy="${yc}" r="16" fill="transparent" data-tip="<b>Viento real ${a}${b > 50 ? " o más" : "–" + b} m/s</b><br>${SERIE[f].nombre}: ${fmt(val, 1)} m/s"/>`; });
      s += `<text x="${W - 4}" y="${yc + 4}" class="val" text-anchor="end">${fmt(md, 1)}</text>`;
    });
    return s + "</svg>";
  }
  function tablaDatos(cab, filas) {
    return `<details class="ver-tabla"><summary>Ver los datos en tabla</summary><table class="dato"><thead><tr>${cab.map(c => `<th scope="col">${c}</th>`).join("")}</tr></thead><tbody>${filas.map(f => `<tr>${f.map(c => `<td class="num">${c}</td>`).join("")}</tr>`).join("")}</tbody></table></details>`;
  }
  function graficos() {
    const X = VAR[v];
    $("pp-g-hora-t").textContent = `¿A qué hora se equivoca cada uno? · ${X.corto}`;
    $("pp-g-alt-t").textContent = `¿Dónde se equivoca? · ${X.corto} por altura del terreno`;
    $("pp-g-hora").innerHTML = leyendaSeries() + graficoHora() + tablaDatos(["Hora de Lima", `Gratis (${X.u})`, `NW-1 (${X.u})`], P.por_hora.hora_lima.map((h, k) => [`${h} h`, fmt(P.por_hora.gfs[v][k], X.decE), fmt(P.por_hora.modelo[v][k], X.decE)]));
    $("pp-g-alt").innerHTML = leyendaSeries() + graficoAltura() + tablaDatos(["Altura", "Cuadros", `Gratis (${X.u})`, `NW-1 (${X.u})`], P.por_altura.bandas.map(([a, b], k) => [`${a}–${b > 6000 ? "…" : b} m`, P.por_altura.celdas[k], fmt(P.por_altura.gfs[v][k], X.decE), fmt(P.por_altura.modelo[v][k], X.decE)]));
    tip($("pp-g-hora")); tip($("pp-g-alt"));
  }
  $("pp-g-viento").innerHTML = leyendaSeries() + graficoViento() + tablaDatos(["Viento del WRF", "% de los datos", "Gratis (m/s)", "NW-1 (m/s)"], P.viento.sesgo.tramos_wrf.map(([a, b], k) => [`${a}${b > 50 ? " o más" : "–" + b} m/s`, fmt(P.viento.sesgo.pct_horas[k], 1), fmt(P.viento.sesgo.gfs[k], 2), fmt(P.viento.sesgo.modelo[k], 2)]));
  tip($("pp-g-viento"));
  const p99 = P.viento.p99;
  $("pp-viento-txt").innerHTML = `El 1 % de los vientos más fuertes del WRF pasa de <b class="num">${fmt(p99.wrf, 1)} m/s</b>; NW-1 llega a <b class="num">${fmt(p99.modelo, 1)}</b> y el pronóstico gratis a <b class="num">${fmt(p99.gfs, 1)}</b>. NW-1 recupera buena parte del viento que el gratis no ve, pero <b>con viento fuerte todavía se queda corto</b>: es la misma limitación que muestra la fig. 7 del paper, y la que más importa para una quema.`;

  /* ---------- Error global de junio ---------- */
  const G = P.global;
  $("pp-global").innerHTML = `<thead><tr><th scope="col">Variable</th><th scope="col">Gratis (GFS)</th><th scope="col">NW-1</th></tr></thead><tbody>${Object.entries(VAR).map(([k, X]) =>
    `<tr><td>${X.nombre}</td><td class="num">${fmt(G.gfs[k], X.decE)} ${X.u}</td><td class="num"><span class="r">${fmt(G.modelo[k], X.decE)} ${X.u}</span></td></tr>`).join("")}</tbody>`;
  $("pp-global-pie").textContent = `${G.horas} horas de junio de 2024 × ${FILAS * COLS} cuadros. El error típico (RMSE) es cuánto se aleja, en promedio, cada pronóstico del WRF.`;

  /* ---------- Aportes y cifras ---------- */
  const C = P.cifras, [reinicio, interp] = C.hallazgos;
  $("pp-aportes").innerHTML = `
    <article><h3>La interpolación del WRF se aprende, cuadro por cuadro</h3>
      <p>A las 00 UTC el WRF parte del GFS interpolado por su propio preprocesador (WPS), no por una interpolación bilineal. La U-Net sola no logra imitarlo; una regresión propia de cada cuadro sobre las celdas vecinas del GFS sí. Fue la línea que más subió nuestra nota en Kaggle.</p>
      <p class="dato-a num">${fmt(interp.lb[0], 5)} → <b>${fmt(interp.lb[1], 5)}</b> <small>envíos ${interp.envios}</small></p></article>
    <article><h3>El WRF de los datos se reinicia cada día</h3>
      <p>A las 19 h de Lima (00 UTC) el error del viento cae casi a cero, también en el pronóstico gratis: ahí el WRF vuelve a partir del GFS. El paper describe una simulación continua; lo estamos confirmando con la organización. Tratar esa hora aparte subió la nota.</p>
      <p class="dato-a num">${fmt(reinicio.lb[0], 5)} → <b>${fmt(reinicio.lb[1], 5)}</b> <small>envíos ${reinicio.envios}</small></p></article>
    <article><h3>Del artículo al aviso</h3>
      <p>El paper deja como trabajo futuro probar la IA en computadoras modestas. NW-1 corre 72 horas de pronóstico con 5 semillas en la CPU de una laptop y lo convierte en un aviso por distrito.</p>
      <p class="dato-a num"><b>${fmt(C.nuestro.latencia_cpu_s_72h, 1)} s</b> <small>72 h · 5 semillas · CPU</small></p></article>`;
  const T8 = C.paper.tabla8, N = C.nuestro;
  $("pp-cifras").innerHTML = `<thead><tr><th scope="col"></th><th scope="col">IA del paper</th><th scope="col">NW-1 (miembro t3c)</th><th scope="col">WRF (según el paper)</th></tr></thead><tbody>
    <tr><td>Tamaño de los pesos</td><td class="num">${fmt(T8.ia_mb, 0)} MB</td><td class="num">${fmt(N.pesos_mb, 0)} MB <small>5 semillas</small></td><td class="num">${fmt(T8.wrf_gb, 1)} GB</td></tr>
    <tr><td>Parámetros</td><td class="num">${fmt(T8.ia_parametros / 1e6, 2)} millones</td><td class="num">${N.parametros_por_semilla ? fmt(N.parametros_por_semilla / 1e6, 2) + " millones" : "—"} <small>por semilla</small></td><td>—</td></tr>
    <tr><td>Tiempo de cálculo</td><td class="num">${fmt(T8.ia_s_dia, 2)} s <small>por día simulado</small></td><td class="num">${fmt(N.latencia_cpu_s_72h, 1)} s <small>72 h, 5 semillas, CPU</small></td><td class="num">${fmt(T8.wrf_s_dia, 0)} s <small>por día simulado</small></td></tr></tbody>`;

  pintarPaneles(); graficos();
})();
