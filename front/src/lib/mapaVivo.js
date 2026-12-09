/* Nina Willay · Mapa vivo: la lógica de prototipo/mapa.js, portada tal cual (una sola ventana fija, cortina, capas y
   la historia en pasos). Se ejecuta sobre el DOM del componente MapaVivo.jsx; devuelve la limpieza.
   Los oyentes que se registran durante el arranque llevan la señal de cancelación del componente. */
import * as NWm from "./nw.js";
import { ICON } from "./iconos.jsx";
import { cargarPaper as cargarPaperLib, paperListo } from "./paper.js";

const NW = { ...NWm, ICON, marca: n => `<i class="mk n${n}" aria-hidden="true"></i>` };

export function iniciarMapa(R, signal) {
  const orig = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (t, f, o) {
    return orig.call(this, t, f, typeof o === "object" && o ? { ...o, signal: o.signal || signal } : { capture: !!o, signal });
  };
  try { return arrancar(R); } finally { EventTarget.prototype.addEventListener = orig; }
}

function arrancar(R) {
  const { D, ICON } = NW;
  const $ = id => R.querySelector("#" + id);

  const M = D.mapa_13h, FILAS = M.lats.length, COLS = M.lons.length, TOTAL = FILAS * COLS;
  const lat0 = M.lats[0], dLat = (M.lats[FILAS - 1] - lat0) / (FILAS - 1);
  const lon0 = M.lons[0], dLon = (M.lons[COLS - 1] - lon0) / (COLS - 1);
  const PILOTOS = ["Marcará", "Carhuaz", "Yungay"];
  const FECHAS = Object.keys(M.dias).sort();
  const HORAS = NW.HORAS_DIA;
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fmt = (x, d = 1) => (Math.abs(x) < 0.5 * 10 ** -d ? 0 : x).toFixed(d);
  const miles = n => n.toLocaleString("en-US");
  let P = paperListo(), cargando = null, falloPaper = false, vivo = true;

  /* ---------- Capas ---------- */
  const RAMPA_ERROR = ["#F4F1EB", "#B9B0A3", "#2A2520"];
  const CAPAS = {
    peligro: { nombre: "Peligro", nota: "jul–ago 2024", jun: false },
    humedad: { nombre: "Humedad", nota: "jun 2024", jun: true, v: "RH", u: "%", dec: 0, decE: 1, rampa: ["#F3EEE4", "#8FB3C4", "#1F4C73"] },
    temperatura: { nombre: "Temperatura", nota: "jun 2024", jun: true, v: "T", u: "°C", dec: 1, decE: 2, rampa: ["#FBEEDD", "#E49A5B", "#8A2E1C"] },
    viento: { nombre: "Viento", nota: "jun 2024", jun: true, v: "VEL", u: "m/s", dec: 1, decE: 2, rampa: ["#F1EEE7", "#8DB3A6", "#1D4A45"] },
    error: { nombre: "Error", nota: "jun 2024 · frente al WRF", jun: true, rampa: RAMPA_ERROR },
  };
  const VAR_ERROR = ["humedad", "temperatura", "viento"];
  const SEMAFORO = ["#1F3A31", "#D6A243", "#C04F47"];
  const SERIE = { gfs: { nombre: "Pronóstico global", color: "#2F6DB5" }, modelo: { nombre: "NW-1", color: "#B8432F" } };

  /* ---------- Estado: la única fuente de verdad ---------- */
  const S = { capa: "peligro", fecha: FECHAS.includes("20240729") ? "20240729" : FECHAS[0], dj: 0, hora: 13, izq: "global", ev: "humedad", corte: 50 };
  const qs = new URLSearchParams(location.search);
  let fijadoPorURL = false;
  if (qs.get("capa") in CAPAS) {
    S.capa = qs.get("capa"); fijadoPorURL = true;
    if (FECHAS.includes(qs.get("fecha"))) S.fecha = qs.get("fecha");
    if (["0", "1", "2"].includes(qs.get("dj"))) S.dj = +qs.get("dj");
    if (HORAS.includes(+qs.get("hora"))) S.hora = +qs.get("hora");
    if (["global", "wrf"].includes(qs.get("izq"))) S.izq = qs.get("izq");
    if (VAR_ERROR.includes(qs.get("ev"))) S.ev = qs.get("ev");
  }
  const presentar = qs.has("presentar");

  /* ---------- Color: rampas interpoladas en OKLab (como en las figuras del paper) ---------- */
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
  const RAMPAS = {};
  function rampa(stops, n = 96) {
    const k = stops.join();
    if (RAMPAS[k]) return RAMPAS[k];
    const L = stops.map(aLab), out = [];
    for (let q = 0; q < n; q++) {
      const t = q / (n - 1) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(t)), f = t - i;
      out.push(deLab(L[i].map((x, j) => x + (L[i + 1][j] - x) * f)));
    }
    return (RAMPAS[k] = out);
  }
  const hexRgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const css = c => `rgb(${c[0]},${c[1]},${c[2]})`;

  /* ---------- Datos de cada capa ---------- */
  const CACHE = {};
  function campo(capa, fuente) {
    const k = `${S.dj}|${S.hora}|${capa}|${fuente}`;
    if (CACHE[k]) return CACHE[k];
    const C = P.dias[S.dj].horas[String(S.hora)].campos;
    if (capa === "viento") { const u = C.U[fuente], v = C.V[fuente]; return (CACHE[k] = u.map((f, i) => f.map((x, j) => Math.hypot(x, v[i][j])))); }
    return (CACHE[k] = C[CAPAS[capa].v][fuente]);
  }
  const errorDe = (capa, fuente) => { const a = campo(capa, fuente), w = campo(capa, "wrf"); return a.map((f, i) => f.map((x, j) => Math.abs(x - w[i][j]))); };
  const extremos = grids => { let lo = Infinity, hi = -Infinity; grids.forEach(g => g.forEach(f => f.forEach(x => { if (x < lo) lo = x; if (x > hi) hi = x; }))); return [lo, hi]; };
  const cuenta = g => g.reduce((n, f) => n + f.filter(v => v >= 1).length, 0);

  /* Lo que se ve: dos rejillas (izquierda y NW-1), su color y la escala compartida */
  function vista() {
    if (S.capa === "peligro") {
      const d = M.dias[S.fecha];
      return { izq: d.gfs, der: d.modelo, color: v => hexRgb(SEMAFORO[v]), tipo: "semaforo" };
    }
    if (S.capa === "error") {
      const X = CAPAS[S.ev], izq = errorDe(S.ev, "gfs"), der = errorDe(S.ev, "modelo"), [, hi] = extremos([izq]);
      const col = rampa(RAMPA_ERROR);
      return { izq, der, lo: 0, hi, u: X.u, dec: X.decE, stops: RAMPA_ERROR, color: v => col[Math.round(Math.min(1, v / (hi || 1)) * (col.length - 1))], tipo: "error" };
    }
    const X = CAPAS[S.capa];
    let [lo, hi] = extremos(["gfs", "modelo", "wrf"].map(f => campo(S.capa, f)));
    if (S.capa === "humedad") { lo = Math.max(0, lo); hi = Math.min(100, hi); }
    const col = rampa(X.rampa);
    return { izq: campo(S.capa, S.izq === "wrf" ? "wrf" : "gfs"), der: campo(S.capa, "modelo"), lo, hi, u: X.u, dec: X.dec, stops: X.rampa,
      color: v => col[Math.round(Math.min(1, Math.max(0, (v - lo) / (hi - lo || 1))) * (col.length - 1))], tipo: "continua" };
  }

  /* ---------- Dibujo: cada mapa en su tamaño real (35 × 70); el navegador lo agranda sin suavizar ---------- */
  function dibujar(cv, grid, color) {
    const cx = cv.getContext("2d"), img = cx.createImageData(COLS, FILAS);
    for (let i = 0; i < FILAS; i++) for (let j = 0; j < COLS; j++) {
      const c = color(grid[i][j]), o = ((FILAS - 1 - i) * COLS + j) * 4;
      img.data[o] = c[0]; img.data[o + 1] = c[1]; img.data[o + 2] = c[2]; img.data[o + 3] = 255;
    }
    cx.putImageData(img, 0, 0);
  }
  function vaciar(cv) { const cx = cv.getContext("2d"); cx.fillStyle = "#ECE7DF"; cx.fillRect(0, 0, COLS, FILAS); }

  /* ---------- Pines de distrito, en HTML: nítidos, legibles por lector de pantalla y en % ---------- */
  function pos(z) { const { lat, lon } = D.zonas[z]; return { x: ((lon - lon0) / dLon + 0.5) / COLS * 100, y: (FILAS - 1 - (lat - lat0) / dLat + 0.5) / FILAS * 100 }; }
  $("pines").innerHTML = PILOTOS.map(z => { const p = pos(z); return `<span class="pin" style="left:${p.x}%;top:${p.y}%"></span><span class="pin-etq" data-zona="${z}"></span>`; }).join("");
  function nivelZona(z, fuente) {
    const r = NW.resumenDia(z, S.fecha, fuente, "archivo");
    const x = r ? r.horas.find(y => y.h === S.hora) : null;
    return x && !x.falta ? x.nivel : null;
  }
  function pintarPines() {
    $("pines").querySelectorAll(".pin-etq").forEach(e => {
      const z = e.dataset.zona;
      if (S.capa === "peligro") {
        const n = nivelZona(z, "modelo");
        e.innerHTML = n == null ? `<span>${z}<span class="pe-niv"> · sin dato</span></span>` : `${NW.marca(n)}<span>${z}<span class="pe-niv"> · ${NW.nivelTexto(n)}</span></span>`;
      } else e.textContent = z;
    });
    colocar();
  }
  /* Etiquetas a la derecha de su punto, escalonadas para que no se tapen, con una guía al punto */
  function colocar() {
    const L = $("lienzo"), W = L.clientWidth, H = L.clientHeight;
    if (!W) return;
    const orden = PILOTOS.map(z => ({ z, p: pos(z) })).sort((a, b) => a.p.y - b.p.y);
    let abajo = -Infinity, lineas = "";
    orden.forEach(({ z, p }) => {
      const e = $("pines").querySelector(`.pin-etq[data-zona="${z}"]`), w = e.offsetWidth, h = e.offsetHeight;
      const px = p.x / 100 * W, py = p.y / 100 * H;
      const lx = Math.min(px + 22, W - w - 6), ly = Math.max(py, abajo + h + 6);
      abajo = ly;
      e.style.left = lx + "px"; e.style.top = ly + "px";
      lineas += `<line x1="${px}" y1="${py}" x2="${lx}" y2="${ly}"/>`;
    });
    $("guias").setAttribute("viewBox", `0 0 ${W} ${H}`);
    $("guias").innerHTML = lineas;
  }

  /* ---------- Cortina ---------- */
  function cortar(v) {
    S.corte = Math.max(0, Math.min(100, v));
    $("lienzo").style.setProperty("--corte", S.corte + "%");
    $("manija").setAttribute("aria-valuenow", String(Math.round(S.corte)));
    $("manija").setAttribute("aria-valuetext", S.corte < 5 ? "todo NW-1" : S.corte > 95 ? `todo ${rotulos().izq}` : `${Math.round(S.corte)} % a la izquierda`);
  }
  $("manija").querySelector("span").innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/></svg>`;
  $("manija").addEventListener("keydown", e => {
    const d = { ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5, Home: -100, End: 100 }[e.key];
    if (d == null) return;
    e.preventDefault(); parar(); cortar(e.key === "Home" ? 0 : e.key === "End" ? 100 : S.corte + d);
  });
  let barrido = null;
  function barrer() {
    if (quieto) return cortar(50);
    cancelAnimationFrame(barrido);
    const t0 = performance.now(), de = 96, a = 50, dur = 1300;
    const paso = t => { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(2, -10 * k); cortar(de + (a - de) * e); if (k < 1) barrido = requestAnimationFrame(paso); };
    barrido = requestAnimationFrame(paso);
  }

  /* Arrastrar cerca de la línea mueve la cortina; en otro punto, se lee el cuadro */
  const L = $("lienzo");
  function leerCuadro(e) {
    const r = L.getBoundingClientRect(), j = Math.floor((e.clientX - r.left) / r.width * COLS), fi = Math.floor((e.clientY - r.top) / r.height * FILAS);
    if (j < 0 || j >= COLS || fi < 0 || fi >= FILAS || (CAPAS[S.capa].jun && !P)) return;
    const i = FILAS - 1 - fi;
    $("lectura").innerHTML = lecturaDe(i, j);
  }
  L.addEventListener("pointerdown", e => {
    const r = L.getBoundingClientRect(), xl = S.corte / 100 * r.width;
    if (e.target.closest(".v-manija") || Math.abs(e.clientX - r.left - xl) <= 22) {
      e.preventDefault(); parar(); cancelAnimationFrame(barrido);
      L.setPointerCapture(e.pointerId); L.classList.add("arrastra");
      const mover = ev => cortar((ev.clientX - r.left) / r.width * 100);
      mover(e);
      L.onpointermove = mover;
      L.onpointerup = L.onpointercancel = () => { L.onpointermove = null; L.classList.remove("arrastra"); };
      return;
    }
    leerCuadro(e);
  });
  L.addEventListener("pointermove", e => { if (e.pointerType === "mouse" && !e.buttons) leerCuadro(e); });
  L.addEventListener("pointerleave", () => { if (!L.classList.contains("arrastra")) $("lectura").innerHTML = lecturaInicial(); });

  /* ---------- Textos de la ventana ---------- */
  function rotulos() {
    const corto = $("lienzo").clientWidth < 260;
    if (S.capa === "error") return corto ? { izq: "Global", der: "NW-1" } : { izq: "Error del global", der: "Error de NW-1" };
    if (S.capa !== "peligro" && S.izq === "wrf") return corto ? { izq: "WRF", der: "NW-1" } : { izq: "WRF · 3 km", der: "NW-1 · 3 km" };
    return corto ? { izq: "Global", der: "NW-1" } : { izq: "Global · 27 km, interpolado", der: "NW-1 · 3 km" };
  }
  const nombreDiaJun = k => { const d = P.dias[k]; return `${+d.fecha.slice(6, 8)} jun`; };
  const tipoDia = t => t === "típico" ? "típico" : t === "ventoso" ? "ventoso" : "difícil";
  function lecturaInicial() {
    return matchMedia("(hover: hover)").matches ? "Pasa el cursor sobre un cuadro para leer sus valores." : "Toca un cuadro para leer sus valores.";
  }
  function lecturaDe(i, j) {
    if (S.capa === "peligro") {
      const d = M.dias[S.fecha], g = d.gfs[i][j], n = d.modelo[i][j];
      return `<b>Cuadro de 3 km · 1 p. m.</b>Global: ${NW.nivelTexto(g)} · NW-1: <b>${NW.nivelTexto(n)}</b>`;
    }
    if (S.capa === "error") {
      const X = CAPAS[S.ev], a = errorDe(S.ev, "gfs")[i][j], b = errorDe(S.ev, "modelo")[i][j];
      return `<b>Error en ${X.nombre.toLowerCase()} frente al WRF</b>Global: ${fmt(a, X.decE)} ${X.u} · NW-1: <b>${fmt(b, X.decE)} ${X.u}</b>`;
    }
    const X = CAPAS[S.capa], v = f => fmt(campo(S.capa, f)[i][j], X.dec);
    return `<b>${X.nombre} en este cuadro</b>Global: ${v("gfs")} ${X.u} · NW-1: <b>${v("modelo")} ${X.u}</b> · WRF: ${v("wrf")} ${X.u}`;
  }
  function leyenda(V) {
    if (V.tipo === "semaforo") {
      return `<ul class="ley-sem"><li><i class="mk n2"></i><b>Rojo</b> se escapa muy fácil</li><li><i class="mk n1"></i><b>Ámbar</b> se escapa fácil</li><li><i class="mk n0 osc"></i><b>Verde</b> sin señal elevada</li></ul>`;
    }
    const col = rampa(V.stops), paso = Math.floor((col.length - 1) / 8);
    const grad = col.filter((_, k) => k % paso === 0).map(css).join(",");
    const titulo = V.tipo === "error" ? `Error en ${CAPAS[S.ev].nombre.toLowerCase()}` : CAPAS[S.capa].nombre + (S.capa === "viento" ? " (velocidad)" : "");
    return `<p class="ley-t">${titulo} · misma escala a los dos lados</p><div class="barra" style="background:linear-gradient(90deg,${grad})" aria-hidden="true"></div>
      <div class="barra-et num"><span>${fmt(V.lo, V.dec)} ${V.u}</span><span>${fmt((V.lo + V.hi) / 2, V.dec)}</span><span>${fmt(V.hi, V.dec)} ${V.u}</span></div>`;
  }

  /* ---------- Controles del panel ---------- */
  const muestra = c => c === "peligro"
    ? `<span class="sw" style="background:linear-gradient(135deg,${SEMAFORO[2]} 0 33%,${SEMAFORO[1]} 33% 66%,${SEMAFORO[0]} 66%)"></span>`
    : `<span class="sw" style="background:linear-gradient(135deg,${CAPAS[c].rampa.join(",")})"></span>`;
  $("capas").innerHTML = Object.entries(CAPAS).map(([k, c]) =>
    `<button type="button" class="capa" role="radio" data-capa="${k}" aria-checked="false">${muestra(k)}<b>${c.nombre}</b><small>${c.nota}</small></button>`).join("");
  $("capas").querySelectorAll("button").forEach(b => b.addEventListener("click", () => { parar(); poner({ capa: b.dataset.capa }); }));

  function controles() {
    $("capas").querySelectorAll("button").forEach(b => b.setAttribute("aria-checked", String(b.dataset.capa === S.capa)));
    /* Lado izquierdo (capas de junio) o variable del error */
    const g = $("g-izq");
    if (S.capa === "peligro") g.hidden = true;
    else {
      g.hidden = false;
      const opciones = S.capa === "error" ? VAR_ERROR.map(v => [v, CAPAS[v].nombre]) : [["global", "Global"], ["wrf", "WRF"]];
      const actual = S.capa === "error" ? S.ev : S.izq;
      $("t-izq").textContent = S.capa === "error" ? "Error de" : "A la izquierda";
      $("izq").innerHTML = opciones.map(([k, t]) => `<button type="button" role="radio" data-k="${k}" aria-checked="${k === actual}">${t}</button>`).join("");
      $("izq").querySelectorAll("button").forEach(b => b.addEventListener("click", () => { parar(); poner(S.capa === "error" ? { ev: b.dataset.k } : { izq: b.dataset.k }); }));
    }
    /* Día: julio y agosto con flechas; junio, los 3 días con WRF */
    if (!CAPAS[S.capa].jun) {
      const i = FECHAS.indexOf(S.fecha);
      $("dias").innerHTML = `<div class="paso-dia"><button type="button" id="d-ant" aria-label="Día anterior"${i <= 0 ? " disabled" : ""}>${ICON.flecha}</button><span class="num">${NW.diaSemana(S.fecha).slice(0, 3)} ${NW.fechaCorta(S.fecha)}</span><button type="button" id="d-sig" aria-label="Día siguiente"${i >= FECHAS.length - 1 ? " disabled" : ""}>${ICON.flecha}</button></div>`;
      $("d-ant").onclick = () => { parar(); poner({ fecha: FECHAS[Math.max(0, i - 1)] }); };
      $("d-sig").onclick = () => { parar(); poner({ fecha: FECHAS[Math.min(FECHAS.length - 1, i + 1)] }); };
    } else if (P) {
      $("dias").innerHTML = `<div class="dias-jun" role="radiogroup" aria-labelledby="t-dia">${P.dias.map((d, k) => `<button type="button" role="radio" data-k="${k}" aria-checked="${k === S.dj}" aria-label="${nombreDiaJun(k)}, día ${tipoDia(d.tipo)}"><b class="num">${nombreDiaJun(k)}</b><small>${tipoDia(d.tipo)}</small></button>`).join("")}</div>`;
      $("dias").querySelectorAll("button").forEach(b => b.addEventListener("click", () => { parar(); poner({ dj: +b.dataset.k }); }));
    } else $("dias").innerHTML = `<p class="v-nota">${falloPaper ? "No se pudieron cargar los datos de junio." : "Cargando junio…"}</p>`;
    /* Hora: 5 lecturas en peligro (con «Ver el día»); 1 y 4 p. m. en junio */
    const hs = CAPAS[S.capa].jun ? [13, 16] : HORAS;
    $("horas").innerHTML = hs.map(h => `<button type="button" role="radio" data-h="${h}" aria-checked="${h === S.hora}">${NW.relojLista([h])}</button>`).join("")
      + (CAPAS[S.capa].jun ? "" : `<button type="button" class="play" id="play">${reloj ? ICON.pausa + "Pausa" : ICON.play + "Ver el día"}</button>`);
    $("horas").querySelectorAll("[data-h]").forEach(b => b.addEventListener("click", () => { parar(); poner({ hora: +b.dataset.h }); }));
    if ($("play")) $("play").onclick = () => reloj ? parar() : reproducir();
  }

  /* Reproducir el día de peligro, lectura por lectura */
  let reloj = null;
  function reproducir() {
    if (S.hora === HORAS[HORAS.length - 1]) poner({ hora: HORAS[0] });
    reloj = setInterval(() => { const k = HORAS.indexOf(S.hora); if (k >= HORAS.length - 1) return parar(); poner({ hora: HORAS[k + 1] }); }, 1400);
    controles();
  }
  function parar() { if (reloj) { clearInterval(reloj); reloj = null; controles(); } }

  /* ---------- Pintar ---------- */
  function poner(cambios) {
    Object.assign(S, cambios);
    if (CAPAS[S.capa].jun && !(S.hora === 13 || S.hora === 16)) S.hora = S.hora > 13 ? 16 : 13;
    if (CAPAS[S.capa].jun && !P) cargarPaper();
    pintar();
    sincronizarURL();
  }
  function pintar() {
    controles();
    const R = rotulos();
    $("rot-izq").textContent = R.izq; $("rot-der").textContent = R.der;
    $("v-mes").textContent = CAPAS[S.capa].jun ? "Junio de 2024 · el único mes con WRF: aquí se mide" : "Julio y agosto de 2024 · sin WRF: aquí se compara, no se mide";
    const cI = $("c-izq"), cD = $("c-der"), nota = $("v-otrahora");
    if (CAPAS[S.capa].jun && !P) {
      vaciar(cI); vaciar(cD); nota.hidden = false;
      nota.textContent = falloPaper ? "No se pudieron cargar los datos de junio (datos/paper.js)." : "Cargando los datos de junio…";
      $("leyenda").innerHTML = ""; pintarPines(); return;
    }
    const V = vista();
    dibujar(cI, V.izq, V.color); dibujar(cD, V.der, V.color);
    const otra = S.capa === "peligro" && S.hora !== 13;
    $("lienzo").classList.toggle("apagado", otra);
    nota.hidden = !otra;
    if (otra) nota.textContent = `A ${NW.relojLista([S.hora]) === "1 p. m." ? "la" : "las"} ${NW.relojLista([S.hora])} solo hay nivel por distrito (las etiquetas). El mapa completo es de la 1 p. m.`;
    $("leyenda").innerHTML = leyenda(V);
    $("lectura").innerHTML = lecturaInicial();
    pintarPines();
    describir(V);
  }
  /* Descripción en texto del estado del mapa, para lectores de pantalla */
  function describir(V) {
    let t;
    if (S.capa === "peligro") t = `Capa peligro, ${NW.fechaLarga(S.fecha)}, a la 1 p. m. Izquierda, pronóstico global: peligro en ${miles(cuenta(V.izq))} de ${miles(TOTAL)} cuadros. Derecha, NW-1: ${miles(cuenta(V.der))}.`;
    else t = `Capa ${CAPAS[S.capa].nombre.toLowerCase()}, ${nombreDiaJun(S.dj)} de 2024, ${NW.relojLista([S.hora]).replace(/\.$/, "")}. Izquierda: ${rotulos().izq}. Derecha: ${rotulos().der}. Escala de ${fmt(V.lo, V.dec)} a ${fmt(V.hi, V.dec)} ${V.u}.`;
    $("v-desc").textContent = t;
  }
  function sincronizarURL() {
    const q = new URLSearchParams();
    q.set("capa", S.capa);
    if (CAPAS[S.capa].jun) { q.set("dj", S.dj); if (S.capa !== "error") q.set("izq", S.izq); else q.set("ev", S.ev); }
    else q.set("fecha", S.fecha);
    q.set("hora", S.hora);
    if (presentar) q.set("presentar", "");
    history.replaceState(history.state, "", "?" + q.toString().replace(/presentar=$/, "presentar") + location.hash);
  }

  /* ---------- Cabecera y paso 1-2: cifras de semaforo.js ---------- */
  const MJ = D.metricas_junio;
  const det = PILOTOS.map(z => MJ[z].peligro_detectado_modelo), detG = Math.max(...PILOTOS.map(z => MJ[z].peligro_detectado_gfs));
  $("cifra").innerHTML = `${fmt(detG, 0)} % <span aria-hidden="true">→</span><span class="oculto">frente a</span> <em>${fmt(Math.min(...det), 0)}–${fmt(Math.max(...det), 0)} %</em>`;
  $("cifra-txt").innerHTML = `de las horas de peligro en Marcará, Carhuaz y Yungay: las que ve el pronóstico global y las que ve NW-1. Junio de 2024, frente al WRF.`;
  const d0 = M.dias["20240729"] || M.dias[S.fecha];
  $("p1-txt").innerHTML = `El ${NW.fechaLarga("20240729")}, a la 1 p. m., el pronóstico global marca peligro en <b class="num">${miles(cuenta(d0.gfs))}</b> de ${miles(TOTAL)} cuadros de 3 km. NW-1, en <b class="num r">${miles(cuenta(d0.modelo))}</b>.`;
  $("tabla-zonas").innerHTML = [...PILOTOS, "Huaraz"].map(z => `<tr><th scope="row">${z}${z === "Huaraz" ? "<small>referencia</small>" : ""}</th>
    <td class="num">${fmt(MJ[z].peligro_detectado_gfs, 1)} → <b class="r">${fmt(MJ[z].peligro_detectado_modelo, 1)} %</b></td>
    <td class="num">${fmt(MJ[z].acierto2_quema_gfs, 0)} → <b>${fmt(MJ[z].acierto2_quema_modelo, 0)} %</b></td></tr>`).join("");

  /* ---------- Datos de junio (paper.js, 2.2 MB): se cargan solo cuando hacen falta ---------- */
  function cargarPaper() {
    if (P) return Promise.resolve(P);
    if (cargando) return cargando;
    cargando = cargarPaperLib().then(x => (P = x));
    cargando.then(() => { if (!vivo) return; falloPaper = false; llenarPaper(); pintar(); }, () => { if (!vivo) return; falloPaper = true; cargando = null; pintar(); $("aportes").innerHTML = "<li>No se pudieron cargar las cifras del contraste (datos/paper.js).</li>"; });
    return cargando;
  }

  /* ---------- Gráficos (SVG) ---------- */
  const NS = 'xmlns="http://www.w3.org/2000/svg"';
  function ticks(max, n = 4) {
    const crudo = max / n, mag = 10 ** Math.floor(Math.log10(crudo)), paso = [1, 2, 2.5, 5, 10].map(k => k * mag).find(k => k >= crudo);
    return Array.from({ length: Math.ceil(max / paso) + 1 }, (_, k) => +(k * paso).toFixed(6));
  }
  function tip(cont) {
    const t = document.createElement("div"); t.className = "tip"; t.hidden = true; cont.appendChild(t);
    cont.querySelectorAll("[data-tip]").forEach(el => {
      el.addEventListener("pointerenter", () => { t.innerHTML = el.dataset.tip; t.hidden = false; });
      el.addEventListener("pointermove", e => { const r = cont.getBoundingClientRect(); t.style.left = (e.clientX - r.left + 14) + "px"; t.style.top = (e.clientY - r.top + 14) + "px"; });
      el.addEventListener("pointerleave", () => { t.hidden = true; });
    });
  }
  const leyendaSeries = () => `<div class="ley-serie">${Object.values(SERIE).map(s => `<span><i style="background:${s.color}"></i>${s.nombre}</span>`).join("")}</div>`;
  const tablaDatos = (cab, filas) => `<details class="ver-tabla"><summary>Ver los datos en tabla</summary><table class="dato"><thead><tr>${cab.map(c => `<th scope="col">${c}</th>`).join("")}</tr></thead><tbody>${filas.map(f => `<tr>${f.map(c => `<td class="num">${c}</td>`).join("")}</tr>`).join("")}</tbody></table></details>`;

  /* Error de humedad por banda de altura: de cuánto a cuánto baja, por franja */
  function graficoAltura(v, X) {
    const A = P.por_altura, W = 560, fila = 46, m = { l: 150, r: 60, t: 20, b: 34 }, Hh = m.t + fila * A.bandas.length + m.b;
    const max = Math.max(...A.gfs[v]), xs = ticks(max), top = xs[xs.length - 1], x = val => m.l + val / top * (W - m.l - m.r);
    const marc = P.perfil.pueblos.find(p => p.nombre === "Marcará");
    let s = `<svg viewBox="0 0 ${W} ${Hh}" ${NS} role="img" aria-label="Error típico de ${X.nombre.toLowerCase()} por altura del terreno: pronóstico global frente a NW-1">`;
    xs.forEach(t => { s += `<line x1="${x(t)}" x2="${x(t)}" y1="${m.t - 6}" y2="${Hh - m.b}" class="grid"/><text x="${x(t)}" y="${Hh - m.b + 18}" class="eje" text-anchor="middle">${fmt(t, t % 1 ? 1 : 0)}</text>`; });
    s += `<text x="${W - m.r + 8}" y="${Hh - m.b + 18}" class="eje">${X.u}</text>`;
    A.bandas.forEach(([a, b], k) => {
      const yc = m.t + fila * k + fila / 2, g = A.gfs[v][k], md = A.modelo[v][k], aqui = marc && marc.altura >= a && marc.altura < b;
      if (aqui) s += `<rect x="4" y="${yc - fila / 2 + 3}" width="${W - 8}" height="${fila - 6}" rx="8" fill="var(--fondo-2)"/>`;
      s += `<text x="${m.l - 14}" y="${yc - 2}" class="etq" text-anchor="end">${b > 6000 ? `más de ${miles(a)}` : `${miles(a)}–${miles(b)}`} m</text>`;
      s += `<text x="${m.l - 14}" y="${yc + 13}" class="eje" text-anchor="end">${aqui ? "aquí está Marcará" : `${A.celdas[k]} cuadros`}</text>`;
      s += `<line x1="${x(md)}" x2="${x(g)}" y1="${yc}" y2="${yc}" stroke="var(--linea-2)" stroke-width="2"/>`;
      [["gfs", g], ["modelo", md]].forEach(([f, val]) => { s += `<circle cx="${x(val)}" cy="${yc}" r="6" fill="${SERIE[f].color}" stroke="var(--superficie)" stroke-width="2"/><circle cx="${x(val)}" cy="${yc}" r="16" fill="transparent" data-tip="<b>${b > 6000 ? `más de ${miles(a)}` : `${miles(a)}–${miles(b)}`} m</b><br>${SERIE[f].nombre}: ${fmt(val, X.decE)} ${X.u}"/>`; });
      s += `<text x="${x(md) - 10}" y="${yc + 4}" class="val" text-anchor="end">${fmt(md, X.decE)}</text>`;
    });
    return s + "</svg>";
  }
  /* Error por hora de Lima: marca la hora del aviso (4 p. m.) y el reinicio del WRF (7 p. m.) */
  function graficoHora(v, X) {
    const h = P.por_hora.hora_lima, W = 560, Hh = 260, m = { l: 44, r: 92, t: 26, b: 38 };
    const max = Math.max(...P.por_hora.gfs[v], ...P.por_hora.modelo[v]), ys = ticks(max), top = ys[ys.length - 1];
    const x = k => m.l + k * (W - m.l - m.r) / (h.length - 1), y = val => Hh - m.b - val / top * (Hh - m.t - m.b);
    const k16 = h.indexOf(16), k19 = h.indexOf(19), ancho = (W - m.l - m.r) / (h.length - 1);
    let s = `<svg viewBox="0 0 ${W} ${Hh}" ${NS} role="img" aria-label="Error típico de ${X.nombre.toLowerCase()} por hora de Lima: pronóstico global frente a NW-1">`;
    s += `<rect x="${x(k16) - ancho / 2}" y="${m.t - 14}" width="${ancho}" height="${Hh - m.b - m.t + 14}" fill="var(--rojo-tinte)" rx="6"/><text x="${x(k16)}" y="${m.t - 2}" class="anota" text-anchor="middle">hora del aviso</text>`;
    s += `<rect x="${x(k19) - ancho / 2}" y="${m.t}" width="${ancho}" height="${Hh - m.b - m.t}" fill="var(--fondo-2)" rx="6"/><text x="${x(k19)}" y="${m.t + 16}" class="anota gris" text-anchor="middle">reinicio</text><text x="${x(k19)}" y="${m.t + 30}" class="anota gris" text-anchor="middle">del WRF</text>`;
    ys.forEach(t => { s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y(t)}" y2="${y(t)}" class="grid"/><text x="${m.l - 8}" y="${y(t) + 4}" class="eje" text-anchor="end">${fmt(t, t % 1 ? 1 : 0)}</text>`; });
    h.forEach((hh, k) => { s += `<text x="${x(k)}" y="${Hh - m.b + 20}" class="eje" text-anchor="middle">${NW.relojLista([hh])}</text>`; });
    s += `<text x="${m.l - 8}" y="${m.t - 12}" class="eje" text-anchor="end">${X.u}</text>`;
    ["gfs", "modelo"].forEach(f => {
      const d = P.por_hora[f][v], Sr = SERIE[f];
      s += `<polyline points="${d.map((val, k) => `${x(k)},${y(val)}`).join(" ")}" fill="none" stroke="${Sr.color}" stroke-width="2" stroke-linejoin="round"/>`;
      d.forEach((val, k) => { s += `<circle cx="${x(k)}" cy="${y(val)}" r="5" fill="${Sr.color}" stroke="var(--superficie)" stroke-width="2"/><circle cx="${x(k)}" cy="${y(val)}" r="14" fill="transparent" data-tip="<b>${NW.relojLista([h[k]])}</b><br>${Sr.nombre}: ${fmt(val, X.decE)} ${X.u}"/>`; });
      s += `<text x="${x(h.length - 1) + 10}" y="${y(d[d.length - 1]) + 4}" class="etq">${f === "gfs" ? "Global" : "NW-1"}</text>`;
    });
    return s + "</svg>";
  }
  /* Viento fuerte: cuánto le falta a cada uno frente al WRF, según qué tan fuerte sopló */
  function graficoViento() {
    const Sg = P.viento.sesgo, W = 560, fila = 44, m = { l: 160, r: 74, t: 30, b: 44 }, Hh = m.t + fila * Sg.tramos_wrf.length + m.b;
    const lo = Math.floor((Math.min(...Sg.gfs) - 0.5) / 2) * 2, x = val => m.l + (val - lo) / (0.5 - lo) * (W - m.l - m.r);
    let s = `<svg viewBox="0 0 ${W} ${Hh}" ${NS} role="img" aria-label="Cuánto se queda corto el viento predicho según la fuerza del viento del WRF">`;
    for (let t = lo; t <= 0; t += 2) s += `<line x1="${x(t)}" x2="${x(t)}" y1="${m.t - 6}" y2="${Hh - m.b}" class="grid"/><text x="${x(t)}" y="${Hh - m.b + 18}" class="eje" text-anchor="middle">${fmt(t, 0)}</text>`;
    s += `<line x1="${x(0)}" x2="${x(0)}" y1="${m.t - 16}" y2="${Hh - m.b}" stroke="var(--tinta)" stroke-width="2" stroke-dasharray="4 3"/><text x="${x(0)}" y="${m.t - 20}" class="anota" text-anchor="middle">WRF</text>`;
    s += `<text x="${(m.l + W - m.r) / 2}" y="${Hh - m.b + 36}" class="eje" text-anchor="middle">m/s que le faltan frente al WRF</text><text x="${W - 4}" y="${m.t - 8}" class="eje" text-anchor="end">NW-1</text>`;
    Sg.tramos_wrf.forEach(([a, b], k) => {
      const yc = m.t + fila * k + fila / 2, g = Sg.gfs[k], md = Sg.modelo[k];
      s += `<text x="${m.l - 14}" y="${yc - 2}" class="etq" text-anchor="end">${b > 50 ? `más de ${a}` : `${a}–${b}`} m/s</text><text x="${m.l - 14}" y="${yc + 13}" class="eje" text-anchor="end">${fmt(Sg.pct_horas[k], Sg.pct_horas[k] < 10 ? 1 : 0)} % de los datos</text>`;
      s += `<line x1="${x(g)}" x2="${x(md)}" y1="${yc}" y2="${yc}" stroke="var(--linea-2)" stroke-width="2"/>`;
      [["gfs", g], ["modelo", md]].forEach(([f, val]) => { s += `<circle cx="${x(val)}" cy="${yc}" r="6" fill="${SERIE[f].color}" stroke="var(--superficie)" stroke-width="2"/><circle cx="${x(val)}" cy="${yc}" r="16" fill="transparent" data-tip="<b>Viento del WRF: ${b > 50 ? `más de ${a}` : `${a}–${b}`} m/s</b><br>${SERIE[f].nombre}: ${fmt(val, 1)} m/s"/>`; });
      s += `<text x="${W - 4}" y="${yc + 4}" class="val" text-anchor="end">${fmt(md, 1)}</text>`;
    });
    return s + "</svg>";
  }

  /* ---------- Textos que salen de paper.js ---------- */
  function llenarPaper() {
    const G = P.global, NOMBRE = { RH: ["Humedad", "%", 1], T: ["Temperatura", "°C", 2], U: ["Viento este–oeste", "m/s", 2], V: ["Viento norte–sur", "m/s", 2] };
    $("tabla-errores").innerHTML = `<thead><tr><th scope="col">Error típico en junio</th><th scope="col">Global</th><th scope="col">NW-1</th></tr></thead><tbody>${Object.entries(NOMBRE).map(([k, [n, u, d]]) =>
      `<tr><th scope="row">${n}</th><td class="num">${fmt(G.gfs[k], d)} ${u}</td><td class="num"><b class="r">${fmt(G.modelo[k], d)} ${u}</b></td></tr>`).join("")}</tbody>`;
    $("p3-fuente").innerHTML = `El error típico (RMSE) es cuánto se aleja, en promedio, cada pronóstico del WRF. ${miles(G.horas)} horas de junio de 2024 × ${miles(TOTAL)} cuadros. Fuente: <code>experiments/logs/p7_contraste_paper.txt</code>.`;
    const T8 = P.cifras.paper.tabla8, N = P.cifras.nuestro;
    $("p4-txt").innerHTML = `El WRF resuelve la física del aire cuadro por cuadro. Según el paper (Tabla 8), tarda <b class="num">${fmt(T8.wrf_s_dia, 0)} s</b> por día simulado y pesa <b class="num">${fmt(T8.wrf_gb, 1)} GB</b>. NW-1 aprende a imitarlo usando el pronóstico global como entrada, y calcula 72 horas en <b class="num">${fmt(N.latencia_cpu_s_72h, 1)} s</b> en la CPU de una laptop.`;
    const p99 = P.viento.p99;
    $("p6-txt").innerHTML = `El 1 % de los vientos más fuertes del WRF pasa de <b class="num">${fmt(p99.wrf, 1)} m/s</b>. NW-1 llega a <b class="num">${fmt(p99.modelo, 1)}</b>; el pronóstico global, a <b class="num">${fmt(p99.gfs, 1)}</b>. Recuperamos buena parte del viento que el pronóstico global no ve, pero no todo.`;
    const XH = { nombre: "Humedad", u: "%", decE: 1 };
    $("g-altura").innerHTML = leyendaSeries() + graficoAltura("RH", XH) + tablaDatos(["Altura", "Cuadros", "Global (%)", "NW-1 (%)"], P.por_altura.bandas.map(([a, b], k) => [`${miles(a)}–${b > 6000 ? "…" : miles(b)} m`, P.por_altura.celdas[k], fmt(P.por_altura.gfs.RH[k], 1), fmt(P.por_altura.modelo.RH[k], 1)]))
      + `<p class="p-fuente">Error típico de humedad por altura del terreno. Como en el paper, la montaña es lo más difícil; NW-1 baja el error en todas las alturas.</p>`;
    $("g-hora").innerHTML = leyendaSeries() + graficoHora("RH", XH) + tablaDatos(["Hora de Lima", "Global (%)", "NW-1 (%)"], P.por_hora.hora_lima.map((h, k) => [NW.relojLista([h]), fmt(P.por_hora.gfs.RH[k], 1), fmt(P.por_hora.modelo.RH[k], 1)]))
      + `<p class="p-fuente">A las 7 p. m. de Lima (00 UTC) el WRF de los datos se reinicia desde el pronóstico global, y el error cae en los dos.</p>`;
    $("g-viento").innerHTML = leyendaSeries() + graficoViento() + tablaDatos(["Viento del WRF", "% de los datos", "Global (m/s)", "NW-1 (m/s)"], P.viento.sesgo.tramos_wrf.map(([a, b], k) => [`${a}${b > 50 ? " o más" : "–" + b} m/s`, fmt(P.viento.sesgo.pct_horas[k], 1), fmt(P.viento.sesgo.gfs[k], 2), fmt(P.viento.sesgo.modelo[k], 2)]));
    ["g-altura", "g-hora", "g-viento"].forEach(id => tip($(id)));

    const [reinicio, interp] = P.cifras.hallazgos;
    $("aportes").innerHTML = `
      <li><b>La interpolación del WRF se aprende, cuadro por cuadro.</b> Una regresión propia de cada cuadro sobre las celdas vecinas del pronóstico global. <span class="num">Leaderboard ${fmt(interp.lb[0], 5)} → ${fmt(interp.lb[1], 5)}</span> <small>(envíos ${interp.envios})</small></li>
      <li><b>El WRF de los datos se reinicia cada día</b> a las 7 p.&nbsp;m. de Lima (00 UTC); tratar esa hora aparte subió la nota. <span class="num">${fmt(reinicio.lb[0], 5)} → ${fmt(reinicio.lb[1], 5)}</span> <small>(envíos ${reinicio.envios})</small></li>
      <li><b>Del artículo al aviso.</b> El paper deja como trabajo futuro usar la IA en computadoras modestas: NW-1 calcula 72 horas en ${fmt(N.latencia_cpu_s_72h, 1)} s en una CPU y lo convierte en un aviso por distrito.</li>`;
    $("ligero").innerHTML = `<thead><tr><th scope="col"></th><th scope="col">IA del paper</th><th scope="col">NW-1</th><th scope="col">WRF (según el paper)</th></tr></thead><tbody>
      <tr><th scope="row">Pesos</th><td class="num">${fmt(T8.ia_mb, 0)} MB</td><td class="num">${fmt(N.pesos_mb, 0)} MB <small>5 semillas</small></td><td class="num">${fmt(T8.wrf_gb, 1)} GB</td></tr>
      <tr><th scope="row">Tiempo</th><td class="num">${fmt(T8.ia_s_dia, 2)} s <small>por día</small></td><td class="num">${fmt(N.latencia_cpu_s_72h, 1)} s <small>72 h, CPU</small></td><td class="num">${fmt(T8.wrf_s_dia, 0)} s <small>por día</small></td></tr></tbody>`;
    $("cita").innerHTML = `Paper base: ${P.cifras.paper.cita}. Las notas del leaderboard son de la mezcla enviada a Kaggle (<code>docs/modelo/HISTORIAL_LB.md</code>); el producto usa dos de sus miembros: rht (RH, T) y vesp (U, V), de las finales #44 y #45.`;
  }

  /* ---------- La historia: cada paso que entra en pantalla pone su estado ---------- */
  const pasos = [...document.querySelectorAll(".paso")];
  let barridoHecho = false, activo = null;
  function aplicarPaso(sec) {
    if (activo === sec) return;
    activo = sec;
    pasos.forEach(p => p.classList.toggle("activa", p === sec));
    const d = sec.dataset, c = { capa: d.capa };
    if (d.fecha) c.fecha = d.fecha;
    if (d.dj) c.dj = +d.dj;
    if (d.hora) c.hora = +d.hora;
    if (d.izq) c.izq = d.izq;
    parar();
    poner(c);
    $("ventana").classList.toggle("resalta", "pines" in d);
    if (!barridoHecho) { barridoHecho = true; "barrido" in d ? barrer() : cortar(50); }
  }
  let obs = null;
  const angosta = matchMedia("(max-width: 1099px)");
  function observar() {
    if (obs) obs.disconnect();
    /* En pantalla ancha manda el centro; en la angosta, la franja bajo el mapa fijo */
    obs = new IntersectionObserver(ents => {
      if (fijadoPorURL) return;
      ents.forEach(e => { if (e.isIntersecting) aplicarPaso(e.target); });
    }, { rootMargin: angosta.matches ? "-72% 0px -16% 0px" : "-46% 0px -46% 0px" });
    pasos.forEach(p => obs.observe(p));
  }
  /* Si la URL trae un estado, se respeta hasta que la persona se mueva */
  if (fijadoPorURL) {
    const soltar = () => { fijadoPorURL = false; ["wheel", "touchmove", "keydown"].forEach(t => removeEventListener(t, soltar)); };
    ["wheel", "touchmove", "keydown"].forEach(t => addEventListener(t, soltar, { passive: true }));
  }
  /* Los datos de junio empiezan a llegar mientras se lee la prueba */
  const obsPaper = new IntersectionObserver((ents, o) => { if (ents.some(e => e.isIntersecting)) { cargarPaper(); o.disconnect(); } }, { rootMargin: "0px 0px 120% 0px" });
  obsPaper.observe($("paper"));

  /* Modo presentación (?presentar): ← y → saltan de paso en paso */
  if (presentar) addEventListener("keydown", e => {
    if (e.target.closest("input, textarea, select, [role=slider]")) return;
    const k = { ArrowRight: 1, PageDown: 1, ArrowLeft: -1, PageUp: -1 }[e.key];
    if (!k) return;
    e.preventDefault();
    const i = Math.max(0, Math.min(pasos.length - 1, pasos.indexOf(activo) + k));
    pasos[i].scrollIntoView({ block: "center", behavior: quieto ? "auto" : "smooth" });
  });

  /* Alto de la barra de navegación, para que la ventana fija quede justo debajo */
  function medir() { const n = document.querySelector(".nav"); if (n) document.documentElement.style.setProperty("--nav-h", n.offsetHeight + "px"); const R = rotulos(); $("rot-izq").textContent = R.izq; $("rot-der").textContent = R.der; colocar(); }
  addEventListener("resize", medir);
  angosta.addEventListener("change", () => { medir(); observar(); });

  medir();
  cortar(fijadoPorURL ? 50 : 96);
  if (CAPAS[S.capa].jun) cargarPaper();
  pintar();
  if (fijadoPorURL) { activo = null; cortar(50); }
  observar();
  if (location.hash === "#paper") cargarPaper().then(() => vivo && $("paper").scrollIntoView());
  document.fonts && document.fonts.ready.then(() => vivo && colocar());

  return () => { vivo = false; if (obs) obs.disconnect(); obsPaper.disconnect(); clearInterval(reloj); cancelAnimationFrame(barrido); };
}
