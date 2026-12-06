/* Nina Willay · prototipo · lógica común.
   Lee window.SEMAFORO (datos/semaforo.js, generado por experiments/p2_zonas_piloto.py).
   Niveles: 0 verde, 1 ámbar, 2 rojo (FFWI, umbrales ilustrativos). Hora de Lima = UTC − 5. */
(function () {
  const D = window.SEMAFORO;
  const HORAS_DIA = [7, 10, 13, 16, 19];
  const DIAS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"];
  const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];

  function aLima(tUtc) {
    const d = new Date(Date.UTC(+tUtc.slice(0, 4), +tUtc.slice(4, 6) - 1, +tUtc.slice(6, 8), +tUtc.slice(8, 10)) - 5 * 3600e3);
    const fecha = `${d.getUTCFullYear()}${String(d.getUTCMonth() + 1).padStart(2, "0")}${String(d.getUTCDate()).padStart(2, "0")}`;
    return { fecha, hora: d.getUTCHours() };
  }
  function fechaObj(f) { return new Date(Date.UTC(+f.slice(0, 4), +f.slice(4, 6) - 1, +f.slice(6, 8))); }
  function fechaLarga(f) { const d = fechaObj(f); return `${DIAS[d.getUTCDay()]} ${d.getUTCDate()} de ${MESES[d.getUTCMonth()]} de ${d.getUTCFullYear()}`; }
  function fechaCorta(f) { const d = fechaObj(f); return `${d.getUTCDate()} ${MESES[d.getUTCMonth()].slice(0, 3)}`; }
  function diaSemana(f) { return DIAS[fechaObj(f).getUTCDay()]; }
  function mesAnio(f) { const d = fechaObj(f); return `${MESES[d.getUTCMonth()]} ${d.getUTCFullYear()}`; }

  /* Agrupa la temporada de una zona por día de Lima: { fecha: { hora: {gfs, modelo, rh, t, v} } } */
  const cache = {};
  function diasZona(zona) {
    if (cache[zona]) return cache[zona];
    const s = D.zonas[zona].temporada, out = {};
    s.t_utc.forEach((t, i) => {
      const { fecha, hora } = aLima(t);
      (out[fecha] = out[fecha] || {})[hora] = { gfs: s.gfs[i], modelo: s.modelo[i], rh: s.rh[i], t: s.t_c[i], v: s.viento_kmh[i] };
    });
    return (cache[zona] = out);
  }
  function fechasDisponibles() {
    return Object.keys(diasZona(Object.keys(D.zonas)[0])).filter(f => HORAS_DIA.every(h => diasZona(Object.keys(D.zonas)[0])[f][h])).sort();
  }

  /* Resumen de un día: horas leídas, horas de peligro (nivel >= 1 del modelo), nivel máximo */
  function resumenDia(zona, fecha, fuente = "modelo") {
    const dia = diasZona(zona)[fecha];
    if (!dia) return null;
    const horas = HORAS_DIA.filter(h => dia[h]).map(h => ({ h, nivel: dia[h][fuente], ...dia[h] }));
    if (horas.length < HORAS_DIA.length) return null;
    const peligro = horas.filter(x => x.nivel >= 1);
    const max = Math.max(...horas.map(x => x.nivel));
    const seguras = horas.filter(x => x.nivel === 0 && peligro.length && x.h < peligro[0].h);
    return {
      horas, peligro, max,
      desde: peligro.length ? peligro[0].h : null,
      hasta: peligro.length ? peligro[peligro.length - 1].h : null,
      ultimaSegura: seguras.length ? seguras[seguras.length - 1].h : null,
      peor: peligro.length ? peligro.reduce((a, b) => (b.nivel > a.nivel || (b.nivel === a.nivel && b.rh < a.rh) ? b : a)) : null,
    };
  }

  /* Confianza por zona = acierto del aviso de 2 niveles en horas de quema, junio 2024 contra el WRF */
  function confianza(zona) {
    const m = D.metricas_junio[zona];
    if (!m) return null;
    const p = m.acierto2_quema_modelo;
    return { pct: p, nivel: p >= 85 ? 3 : p >= 75 ? 2 : 1, texto: p >= 85 ? "alta" : p >= 75 ? "media" : "baja" };
  }

  function palabrasRH(rh) { return rh < 30 ? "muy seco" : rh < 45 ? "seco" : "húmedo"; }
  function palabrasViento(v) { return v >= 20 ? "fuerte" : v >= 10 ? "moderado" : "suave"; }

  /* Íconos dibujados: un solo trazo de 2.2 px */
  const P = 'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"';
  const ICON = {
    fuego: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 22c4 0 7-2.8 7-6.8 0-3.6-2.4-5.6-3.6-8.4-.6 2-1.6 3-2.8 3.4C13 7 12 4.4 9.4 2c.2 3.6-1.6 5.4-3 7.2C5.3 10.6 5 12.4 5 15.2 5 19.2 8 22 12 22z"/></svg>`,
    bien: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="9.5"/><path d="M7.5 12.3l3 3 6-6.2"/></svg>`,
    mano: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 20l5-5M9 15l2.5-7.5L19 5l-2.5 7.5z"/><path d="M14 10l-4 4"/></svg>`,
    parlante: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 010 6M18 6.5a7.5 7.5 0 010 11"/></svg>`,
    pregunta: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="9.5"/><path d="M9.4 9.4a2.7 2.7 0 115.2 1c-.6 1.1-2.6 1.6-2.6 3.3"/><path d="M12 17.2v.1"/></svg>`,
    compartir: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 15V3.5M7.5 8L12 3.5 16.5 8"/><path d="M5 12.5V20h14v-7.5"/></svg>`,
    idioma: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 6h10M9 4v2M6.5 6c0 4 2.5 7 6 8.5M11.5 6c-.5 4-3.5 7.5-7.5 9"/><path d="M13 20l3.5-8 3.5 8M14.3 17.2h4.4"/></svg>`,
    casa: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 11l8-6.5 8 6.5"/><path d="M6 9.5V20h12V9.5"/><path d="M10 20v-5h4v5"/></svg>`,
    sello: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M9 3.5h6v4.5l-1.5 3h-3L9 8z"/><path d="M5 14.5h14v3H5zM6.5 20.5h11"/></svg>`,
    mapa: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M3.5 6.5l5.5-2.5 6 2.5 5.5-2.5v13.5l-5.5 2.5-6-2.5-5.5 2.5z"/><path d="M9 4v13.5M15 6.5V20"/></svg>`,
    flecha: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M15 5l-7 7 7 7"/></svg>`,
  };

  function nivelTexto(n) { return n === 2 ? "Rojo" : n === 1 ? "Ámbar" : "Verde"; }
  function marcasConfianza(n) { return "●".repeat(n) + "○".repeat(3 - n); }

  ICON.pieza = `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><rect x="6" y="6" width="12" height="12"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/></svg>`;
  /* Símbolo de marca: medidor de peligro de 2 segmentos (hueco = sin peligro, lleno = tarde peligrosa). Un solo color: currentColor. */
  ICON.medidor = `<svg class="medidor" viewBox="0 0 48 30" aria-hidden="true"><path d="M2 26A22 22 0 0 1 20.18 4.33L21.92 14.18A12 12 0 0 0 12 26Z" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M27.82 4.33A22 22 0 0 1 46 26L36 26A12 12 0 0 0 26.08 14.18Z" fill="currentColor"/><path d="M24 26L32.2 19.1" stroke="currentColor" stroke-width="3.2" stroke-linecap="square"/><circle cx="24" cy="26" r="3.4" fill="currentColor"/></svg>`;
  ICON.prueba = `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>`;

  /* Cabecera de hoja técnica: franja roja + ficha del documento + tira de vistas */
  const VISTAS = [
    ["index.html", "Ficha NW-1", "pieza"],
    ["agricultor.html", "Mi zona", "casa"],
    ["municipalidad.html", "Parte del día", "sello"],
    ["mapa.html", "Mapa vivo", "mapa"],
  ];
  function cabecera(activa, pieza) {
    const nav = VISTAS.map(([h, t]) => `<a href="${h}"${h === activa ? ' aria-current="page"' : ""}>${t}</a>`).join("");
    const tira = VISTAS.map(([h, t, i]) => `<a href="${h}"${h === activa ? ' aria-current="page"' : ""}>${ICON[i]}${t}</a>`).join("");
    return `<header class="banda"><div class="envoltura">
        <a class="marca" href="index.html" aria-label="Nina Willay, inicio">${ICON.medidor}<span class="logo"><b>Nina Willay</b><small>aviso de quema · Carhuaz · Yungay</small></span></a>
        <nav aria-label="Vistas">${nav}</nav>
        <a class="accion-banda" href="agricultor.html">Ver mi zona</a>
      </div></header>
      <div class="ficha"><div class="envoltura">
        <div class="meta"><span class="tag">Prototipo</span><span class="mono">NW-1</span><span>Datos de validación jul–ago 2024</span><span>No afiliado a ninguna institución</span></div>
        <div class="pieza"><b>NW-1</b><span>${pieza}</span></div>
      </div></div>
      <nav class="tira" aria-label="Vistas del documento"><div class="envoltura">${tira}</div></nav>`;
  }

  window.NW = { cabecera, D, HORAS_DIA, aLima, fechaLarga, fechaCorta, diaSemana, mesAnio, diasZona, fechasDisponibles, resumenDia, confianza, palabrasRH, palabrasViento, ICON, nivelTexto, marcasConfianza };
})();
