/* Nina Willay · lógica común de las cuatro vistas.
   Dos orígenes de datos, siempre rotulados en pantalla:
   - Archivo 2024: window.SEMAFORO (datos/semaforo.js, generado por experiments/p2_zonas_piloto.py). Funciona con doble clic.
   - Producto: si la página la sirve app/api.py, lee /api/aviso (salida de app/producto.py: GFS de Open-Meteo → núcleo rht + vesp → semáforo).
     Para una misma fecha manda la salida del producto. Si la API falla, se usa la última consulta guardada y se dice así (E14).
   Niveles: 0 verde, 1 ámbar, 2 rojo (FFWI, umbrales 20/40 sin calibrar: D2). Hora de Lima = UTC − 5. */
(function () {
  const D = window.SEMAFORO || { zonas: {}, metricas_junio: {}, mapa_13h: { lats: [0], lons: [0], dias: {} } };
  const DATOS_OK = !!window.SEMAFORO;
  const HORAS_DIA = [7, 10, 13, 16, 19];
  const HORAS_QUEMA = [10, 13, 16];            // lecturas de la ventana de quema: las mismas que usa app/producto.py
  const TEXTO_BAJO = "Sin señal elevada en estas lecturas";   // D1: predeterminado del backend; el plan decía «SIN PELIGRO» (decisión abierta)
  const PILOTOS = [
    { zona: "Marcará", prov: "provincia de Carhuaz" },
    { zona: "Carhuaz", prov: "provincia de Carhuaz" },
    { zona: "Yungay", prov: "provincia de Yungay" },
  ];
  const DIAS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"];
  const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];

  function aLima(tUtc) {
    const d = new Date(Date.UTC(+tUtc.slice(0, 4), +tUtc.slice(4, 6) - 1, +tUtc.slice(6, 8), +tUtc.slice(8, 10)) - 5 * 3600e3);
    const fecha = `${d.getUTCFullYear()}${String(d.getUTCMonth() + 1).padStart(2, "0")}${String(d.getUTCDate()).padStart(2, "0")}`;
    return { fecha, hora: d.getUTCHours() };
  }
  function fechaObj(f) { return new Date(Date.UTC(+f.slice(0, 4), +f.slice(4, 6) - 1, +f.slice(6, 8))); }
  function fechaLarga(f) { const d = fechaObj(f); return `${DIAS[d.getUTCDay()]} ${d.getUTCDate()} de ${MESES[d.getUTCMonth()]} de ${d.getUTCFullYear()}`; }
  function fechaSinAnio(f) { const d = fechaObj(f); return `${DIAS[d.getUTCDay()]} ${d.getUTCDate()} de ${MESES[d.getUTCMonth()]}`; }
  function fechaCorta(f) { const d = fechaObj(f); return `${d.getUTCDate()} ${MESES[d.getUTCMonth()].slice(0, 3)}`; }
  function diaSemana(f) { return DIAS[fechaObj(f).getUTCDay()]; }
  function mesAnio(f) { const d = fechaObj(f); return `${MESES[d.getUTCMonth()]} ${d.getUTCFullYear()}`; }

  /* ---------- Origen «producto»: avisos de app/api.py ---------- */
  const API = { servidor: false, dias: {}, meta: {}, cache: null, error: null };
  const NIV = { verde: 0, ambar: 1, rojo: 2 };
  const CLAVE_CACHE = "nina-willay-api-cache";
  function cargarAvisos(avisos) {
    avisos.forEach(a => {
      const f = a.fecha_lima.replace(/-/g, "");
      API.meta[f] = { fuente: a.fuente, modelo: a.modelo, fuera_de_temporada: !!a.fuera_de_temporada, latencia: a.latencia_s, pendientes: a.pendientes || [], textos: {}, senal: {} };
      Object.entries(a.distritos || {}).forEach(([z, v]) => {
        API.meta[f].textos[z] = v.texto; API.meta[f].senal[z] = v["horas_señal"] || [];
        const dz = (API.dias[z] = API.dias[z] || {}), dia = (dz[f] = {});
        (v.lecturas || []).forEach(l => { dia[+l.hora.slice(0, 2)] = { modelo: NIV[l.nivel], gfs: null, rh: l.rh, t: l.t_c, v: l.viento_kmh }; });
      });
    });
  }
  const preparado = (async () => {
    if (!location.protocol.startsWith("http")) return;
    let r;
    try { r = await fetch("/api/salud", { cache: "no-store" }); }
    catch (e) { r = null; }
    if (r && r.status === 404) return;                     // servidor estático sin API: solo archivo 2024
    try {
      if (!r || !r.ok) throw new Error("API sin respuesta");
      const s = await r.json(); API.servidor = true;
      const avisos = (await Promise.all((s.avisos_disponibles || []).map(f =>
        fetch("/api/aviso?fecha=" + f, { cache: "no-store" }).then(x => x.ok ? x.json() : null).catch(() => null)))).filter(Boolean);
      cargarAvisos(avisos);
      try { localStorage.setItem(CLAVE_CACHE, JSON.stringify({ cuando: new Date().toISOString(), avisos })); } catch (e) {}
    } catch (e) {
      API.error = "No hay conexión con el servidor de Nina Willay.";
      try {
        const c = JSON.parse(localStorage.getItem(CLAVE_CACHE));
        if (c && c.avisos) { cargarAvisos(c.avisos); API.cache = c.cuando; }
      } catch (e2) {}
    }
  })();
  function listo(fn) { preparado.then(fn, fn); }

  /* Por zona y día de Lima: { fecha: { hora: {gfs, modelo, rh, t, v} } }. origen "archivo" = solo datos/semaforo.js */
  const cache = {};
  function diasZona(zona, origen) {
    const k = zona + "|" + (origen || "");
    if (cache[k]) return cache[k];
    const out = {}, z = D.zonas[zona];
    if (z) z.temporada.t_utc.forEach((t, i) => {
      const { fecha, hora } = aLima(t), s = z.temporada;
      (out[fecha] = out[fecha] || {})[hora] = { gfs: s.gfs[i], modelo: s.modelo[i], rh: s.rh[i], t: s.t_c[i], v: s.viento_kmh[i] };
    });
    if (origen !== "archivo") Object.assign(out, API.dias[zona] || {});
    return (cache[k] = out);
  }
  /* Días con al menos una lectura de la ventana de quema (10, 13 o 16 h) en algún distrito piloto */
  function fechasDisponibles(origen) {
    const set = new Set();
    PILOTOS.forEach(p => Object.entries(diasZona(p.zona, origen)).forEach(([f, hs]) => { if (HORAS_QUEMA.some(h => hs[h])) set.add(f); }));
    return [...set].sort();
  }
  function fechaInicial(fechas, pedida) {
    pedida = (pedida || "").replace(/-/g, "");   // el enlace del canal trae AAAA-MM-DD; aquí se usa AAAAMMDD
    if (fechas.includes(pedida)) return pedida;
    const vivas = fechas.filter(f => API.meta[f]);
    if (vivas.length) return vivas[vivas.length - 1];
    return fechas.includes("20240729") ? "20240729" : fechas[0];
  }

  /* Resumen de un día. Las lecturas que faltan quedan como faltantes (E3): no se rellenan.
     senal = lecturas de quema (10, 13, 16 h) con ámbar o rojo: es la regla del aviso (app/producto.py, A2). */
  function resumenDia(zona, fecha, fuente = "modelo", origen) {
    const dia = diasZona(zona, origen)[fecha];
    if (!dia) return null;
    const horas = HORAS_DIA.map(h => dia[h] && dia[h][fuente] != null ? { h, ...dia[h], nivel: dia[h][fuente] } : { h, falta: true, nivel: null });
    const leidas = horas.filter(x => !x.falta);
    if (!leidas.length) return null;
    const peligro = leidas.filter(x => x.nivel >= 1);
    const senal = peligro.filter(x => HORAS_QUEMA.includes(x.h));
    const quema = horas.filter(x => HORAS_QUEMA.includes(x.h));
    const peor = arr => arr.length ? arr.reduce((a, b) => (b.nivel > a.nivel || (b.nivel === a.nivel && b.rh < a.rh) ? b : a)) : null;
    return {
      horas, leidas, peligro, senal,
      max: Math.max(...leidas.map(x => x.nivel)),
      faltan: horas.filter(x => x.falta).map(x => x.h),
      quemaSinSenal: quema.filter(x => !x.falta && x.nivel === 0).map(x => x.h),
      quemaFaltan: quema.filter(x => x.falta).map(x => x.h),
      desde: senal.length ? senal[0].h : null,
      hasta: senal.length ? senal[senal.length - 1].h : null,
      peor: peor(senal) || peor(peligro),
    };
  }
  /* «13 y 16 h», «10, 13 y 16 h»: lecturas, no un intervalo continuo (E12) */
  function lecturasTexto(hs) {
    const a = hs.map(x => typeof x === "number" ? x : x.h);
    return a.length <= 1 ? `${a[0]} h` : `${a.slice(0, -1).join(", ")} y ${a[a.length - 1]} h`;
  }
  /* «la lectura de 16 h» o «las lecturas de 13 y 16 h»: concuerda con el número de lecturas */
  const lecturasDe = hs => (hs.length > 1 ? "las lecturas de " : "la lectura de ") + lecturasTexto(hs);
  /* Horas como las dice la gente: [13, 16] -> «1 y 4 p. m.»; [10, 13] -> «10 a. m. y 1 p. m.» */
  const yLista = a => a.length <= 1 ? a.join("") : `${a.slice(0, -1).join(", ")} y ${a[a.length - 1]}`;
  const sufijo = h => h < 12 ? "a.\u00a0m." : "p.\u00a0m.";
  function relojLista(hs) {
    const a = hs.map(x => typeof x === "number" ? x : x.h);
    return a.every(h => sufijo(h) === sufijo(a[0]))
      ? `${yLista(a.map(h => h % 12 || 12))}\u00a0${sufijo(a[0])}`
      : yLista(a.map(h => `${h % 12 || 12}\u00a0${sufijo(h)}`));
  }
  const lecturasReloj = hs => (hs.length > 1 ? "las lecturas de " : "la lectura de ") + relojLista(hs);

  /* Acierto histórico por zona: aviso de 2 niveles en lecturas de quema, junio 2024 contra el WRF.
     Es evaluación histórica, no confianza de un aviso individual (E7). */
  function aciertoHistorico(zona) {
    const m = D.metricas_junio[zona];
    return m ? { pct: m.acierto2_quema_modelo, gfs: m.acierto2_quema_gfs } : null;
  }

  /* Origen y estado de los datos de una fecha, para mostrarlos siempre (plan §4, E2, E14, A6) */
  function origen(fecha) {
    const m = API.meta[fecha];
    if (m) return { tipo: "producto", corto: "Salida del modelo (app/producto.py)", texto: `${m.fuente}. ${m.modelo}.`, llano: `Pronóstico gratuito (${m.fuente}) llevado a cuadros de 3 km por el modelo NW-1.`, meta: m };
    return { tipo: "archivo", corto: "Archivo de validación 2024", texto: "Salida histórica del modelo (miembro t3c) para julio y agosto de 2024, generada por experiments/p2_zonas_piloto.py. No es un pronóstico en vivo.", llano: "Cálculo del modelo NW-1 para julio y agosto de 2024, guardado para esta demostración. No es un pronóstico en vivo." };
  }
  function fueraDeTemporada(fecha) {
    const m = API.meta[fecha];
    return m ? m.fuera_de_temporada : [12, 1, 2, 3, 4].includes(+fecha.slice(4, 6));
  }
  function avisosDeEstado(fecha) {
    let h = "";
    if (!DATOS_OK && !Object.keys(API.meta).length) h += `<p class="aviso-estado error" role="alert"><b>No se pudieron cargar los datos.</b> Falta <code>datos/semaforo.js</code> y no hay servidor de avisos. Abre la carpeta <code>prototipo/</code> completa o levanta <code>app/api.py</code>.</p>`;
    if (API.cache) h += `<p class="aviso-estado" role="status"><b>Sin conexión con el servidor.</b> Se muestra la última consulta guardada en este navegador (${new Date(API.cache).toLocaleString("es-PE", { dateStyle: "long", timeStyle: "short" })}). No es una actualización reciente.</p>`;
    else if (API.error && API.servidor === false && location.protocol.startsWith("http")) h += `<p class="aviso-estado" role="status"><b>${API.error}</b> Se muestran los datos de validación de 2024.</p>`;
    if (fecha && fueraDeTemporada(fecha)) h += `<p class="aviso-estado temporada" role="status"><b>Fuera de temporada.</b> El modelo se entrenó con datos de febrero a junio; de diciembre a abril llueve y el aviso es menos confiable.</p>`;
    return h;
  }

  /* Distancia en km entre dos puntos (haversine) y zona piloto más cercana a una ubicación */
  function km(lat1, lon1, lat2, lon2) {
    const r = Math.PI / 180, a = Math.sin((lat2 - lat1) * r / 2) ** 2 + Math.cos(lat1 * r) * Math.cos(lat2 * r) * Math.sin((lon2 - lon1) * r / 2) ** 2;
    return 12742 * Math.asin(Math.sqrt(a));
  }
  function dentroDelDominio(lat, lon) {
    const m = D.mapa_13h;
    return lat >= Math.min(...m.lats) && lat <= Math.max(...m.lats) && lon >= Math.min(...m.lons) && lon <= Math.max(...m.lons);
  }
  function pilotoCercano(lat, lon) {
    return PILOTOS.map(p => ({ ...p, km: km(lat, lon, D.zonas[p.zona].lat, D.zonas[p.zona].lon) })).sort((a, b) => a.km - b.km)[0];
  }

  function palabrasRH(rh) { return rh < 30 ? "muy seco" : rh < 45 ? "seco" : "húmedo"; }
  function palabrasViento(v) { return v >= 20 ? "fuerte" : v >= 10 ? "moderado" : "suave"; }
  function momento(h) { return h < 12 ? "manana" : h < 18 ? "tarde" : "noche"; }
  function momentoTexto(h) { return h < 12 ? "mañana" : h < 18 ? "tarde" : "noche"; }
  function sinTildes(s) { return s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim(); }

  /* Íconos dibujados: un solo trazo de 2.2 px */
  const P = 'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"';
  const ICON = {
    fuego: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 22c4 0 7-2.8 7-6.8 0-3.6-2.4-5.6-3.6-8.4-.6 2-1.6 3-2.8 3.4C13 7 12 4.4 9.4 2c.2 3.6-1.6 5.4-3 7.2C5.3 10.6 5 12.4 5 15.2 5 19.2 8 22 12 22z"/></svg>`,
    bien: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="9.5"/><path d="M7.5 12.3l3 3 6-6.2"/></svg>`,
    reloj: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="13" r="8.5"/><path d="M12 8.5V13l3 2M9.5 2.5h5"/></svg>`,
    parlante: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 010 6M18 6.5a7.5 7.5 0 010 11"/></svg>`,
    pregunta: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="9.5"/><path d="M9.4 9.4a2.7 2.7 0 115.2 1c-.6 1.1-2.6 1.6-2.6 3.3"/><path d="M12 17.2v.1"/></svg>`,
    compartir: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 15V3.5M7.5 8L12 3.5 16.5 8"/><path d="M5 12.5V20h14v-7.5"/></svg>`,
    idioma: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 6h10M9 4v2M6.5 6c0 4 2.5 7 6 8.5M11.5 6c-.5 4-3.5 7.5-7.5 9"/><path d="M13 20l3.5-8 3.5 8M14.3 17.2h4.4"/></svg>`,
    casa: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 11l8-6.5 8 6.5"/><path d="M6 9.5V20h12V9.5"/><path d="M10 20v-5h4v5"/></svg>`,
    sello: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M9 3.5h6v4.5l-1.5 3h-3L9 8z"/><path d="M5 14.5h14v3H5zM6.5 20.5h11"/></svg>`,
    mapa: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M3.5 6.5l5.5-2.5 6 2.5 5.5-2.5v13.5l-5.5 2.5-6-2.5-5.5 2.5z"/><path d="M9 4v13.5M15 6.5V20"/></svg>`,
    flecha: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M9 5l7 7-7 7"/></svg>`,
    pieza: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><rect x="6" y="6" width="12" height="12"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/></svg>`,
    prueba: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>`,
    ojo: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>`,
    acierto: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1" fill="currentColor"/></svg>`,
    cuadros: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M3 19l5.5-9 3.5 5 2.5-3.5L21 19z"/><path d="M3 4h18M3 4v4M9 4v4M15 4v4M21 4v4"/></svg>`,
    ubicacion: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M12 21.5s-7-6.3-7-12a7 7 0 0114 0c0 5.7-7 12-7 12z"/><circle cx="12" cy="9.5" r="2.6"/></svg>`,
    buscar: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>`,
    manana: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M6.5 17a5.5 5.5 0 0111 0"/><path d="M2.5 20.5h19M12 7.5v2.5M5.3 10.3l1.8 1.8M18.7 10.3l-1.8 1.8"/></svg>`,
    tarde: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg>`,
    noche: `<svg viewBox="0 0 24 24" aria-hidden="true" ${P}><path d="M19.5 14.5A8 8 0 019.5 4.5a8 8 0 1010 10z"/></svg>`,
    play: `<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M7 4.5v15l12.5-7.5z"/></svg>`,
    pausa: `<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M6.5 4.5h4v15h-4zM13.5 4.5h4v15h-4z"/></svg>`,
  };
  /* Símbolo de marca: medidor de peligro de 2 segmentos (hueco = sin señal elevada, lleno = tarde peligrosa). Un solo color: currentColor. */
  ICON.medidor = `<svg class="medidor" viewBox="0 0 48 30" aria-hidden="true"><path d="M2 26A22 22 0 0 1 20.18 4.33L21.92 14.18A12 12 0 0 0 12 26Z" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M27.82 4.33A22 22 0 0 1 46 26L36 26A12 12 0 0 0 26.08 14.18Z" fill="currentColor"/><path d="M24 26L32.2 19.1" stroke="currentColor" stroke-width="3.2" stroke-linecap="square"/><circle cx="24" cy="26" r="3.4" fill="currentColor"/></svg>`;

  function nivelTexto(n) { return n === 2 ? "Rojo" : n === 1 ? "Ámbar" : "Verde"; }
  function nivelFrase(n) { return n === 2 ? "se escapa muy fácil" : n === 1 ? "se escapa fácil" : "sin señal elevada"; }
  /* Marca de nivel dibujada (cuadro): hueco = verde, relleno ámbar o rojo. Siempre va con su palabra. */
  function marca(n) { return `<i class="mk n${n}" aria-hidden="true"></i>`; }

  /* Cabecera: barra blanca con la marca, las cuatro vistas y la acción en añil (bajo 980 px las vistas pasan a una segunda fila) */
  const VISTAS = [
    ["index.html", "Ficha"],
    ["agricultor.html", "Mi zona"],
    ["municipalidad.html", "Parte del día"],
    ["mapa.html", "Mapa vivo"],
  ];
  function cabecera(activa) {
    const nav = VISTAS.map(([h, t]) => `<a href="${h}"${h === activa ? ' aria-current="page"' : ""}>${t}</a>`).join("");
    const accion = activa === "agricultor.html" ? "" : `<a class="boton principal" href="agricultor.html">${ICON.ubicacion}Ver mi zona</a>`;
    return `<header class="nav"><div class="envoltura">
        <a class="logo" href="index.html" aria-label="Nina Willay, inicio"><img src="marca/simbolo.svg" alt="">Nina Willay <small>NW-1</small></a>
        <nav aria-label="Vistas">${nav}</nav>
        ${accion}
      </div></header>`;
  }
  /* Procedencia: de dónde vienen los datos, en cada vista */
  function procedencia(fecha, extra) {
    const o = fecha ? origen(fecha) : null;
    const base = o ? `<span class="${o.tipo === "producto" ? "en-vivo" : ""}">${o.corto}</span>` : `<span>Datos de validación de julio y agosto de 2024</span>`;
    return `<p class="procedencia"><span class="tag">Prototipo</span><span class="mono">NW-1</span>${base}<span>Umbrales por calibrar</span><span>No afiliado a ninguna institución</span>${extra ? `<span>${extra}</span>` : ""}</p>`;
  }

  window.NW = {
    cabecera, procedencia, D, DATOS_OK, API, HORAS_DIA, HORAS_QUEMA, TEXTO_BAJO, PILOTOS, aLima, fechaLarga, fechaSinAnio, fechaCorta, diaSemana, mesAnio,
    diasZona, fechasDisponibles, fechaInicial, resumenDia, lecturasTexto, lecturasDe, yLista, relojLista, lecturasReloj, aciertoHistorico, origen, fueraDeTemporada, avisosDeEstado, listo,
    km, dentroDelDominio, pilotoCercano, palabrasRH, palabrasViento, momento, momentoTexto, sinTildes,
    ICON, nivelTexto, nivelFrase, marca,
  };
})();
