/* Mi zona · agricultor. Lee el aviso del servidor (app/api.py). Sin conexión o sin aviso: no inventa nada. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const tarjeta = $('tarjeta'), selector = $('distrito'), origen = $('origen');
  const HORAS = ['07:00', '10:00', '13:00', '16:00', '19:00'];
  let aviso = null;

  // Dos niveles para el agricultor: palabra + icono + color. Nunca solo color.
  const ICONO_SENAL = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 4 30 28H2Z" fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/><path d="M16 13v7M16 23v2" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>';
  const ICONO_SIN = '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="13" fill="none" stroke="currentColor" stroke-width="3"/><path d="M10 16.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>';

  const elem = (tag, props = {}, hijos = []) => {
    const e = document.createElement(tag);
    Object.entries(props).forEach(([k, v]) => k === 'text' ? (e.textContent = v) : e.setAttribute(k, v));
    hijos.forEach(h => e.append(h));
    return e;
  };
  const nivelSenal = n => n === 'verde' ? 'sin' : 'senal';
  const etiquetaNivel = n => n === 'verde' ? 'Sin señal elevada' : (n === 'rojo' ? 'Señal muy elevada' : 'Señal elevada');

  function dibujar(zona) {
    const d = aviso.distritos[zona];
    const lecturas = d.lecturas || [];
    const hayDatos = lecturas.length > 0;
    const senal = d.horas_señal.length > 0;
    const horasSenal = d.horas_señal.map(h => h.slice(11, 13) + ' h');
    const nodos = [];

    // 1) Veredicto: una sola decisión por pantalla.
    const titulo = senal
      ? `Tarde con señal elevada en ${zona}`
      : `Sin señal elevada en ${zona}`;
    const veredicto = elem('div', {class: `nivel ${senal ? 'senal' : 'sin'}`, role: 'status'});
    nodos.push(veredicto);
    veredicto.innerHTML = (senal ? ICONO_SENAL : ICONO_SIN) + `<strong>${titulo.replace(/[<>&]/g, '')}</strong>`;

    nodos.push(elem('p', {class: 'accion', text: senal
      ? `Lecturas con señal: ${horasSenal.join(' y ')}. En ese día, el fuego podría escaparse con facilidad en esta zona. Evita quemar.`
      : 'Estas lecturas no muestran señal elevada. Esto no garantiza ausencia de peligro ni autoriza quemar.'}));
    nodos.push(elem('p', {class: 'alternativa', text: senal
      ? 'Alternativa: incorpora el rastrojo al suelo, o haz un cortafuego antes de cualquier trabajo con fuego.'
      : 'Aunque no haya señal, sigue las medidas de prevención de tu comunidad.'}));

    // 2) Lecturas del día (cada una con palabra, icono y hora).
    const barra = elem('div', {class: 'lecturas', role: 'group', 'aria-label': 'Lecturas del día'});
    HORAS.forEach(h => {
      const f = lecturas.find(x => x.hora === h);
      const niv = f ? f.nivel : null;
      const b = elem('button', {type: 'button', 'aria-pressed': 'false', 'data-hora': h,
        'aria-label': f ? `${h}: ${etiquetaNivel(niv)}` : `${h}: sin lectura`});
      b.disabled = !f;
      b.innerHTML = (f ? (niv === 'verde' ? ICONO_SIN : ICONO_SENAL) : '—') +
        `<small>${h.slice(0, 2)} h</small>`;
      b.classList.add(f ? (niv === 'verde' ? 's-sin' : 's-senal') : '');
      barra.append(b);
    });
    nodos.push(elem('div', {}, [elem('p', {class: 'origen', text: 'Lecturas de ese día (hora de Perú)'}), barra]));

    // 3) ¿Por qué? (en palabras, con las medianas de la zona).
    if (hayDatos) {
      const ult = lecturas.find(x => x.hora === '16:00') || lecturas[lecturas.length - 1];
      nodos.push(elem('details', {}, [
        elem('summary', {text: '¿Por qué?'}),
        elem('p', {class: 'origen', text: 'Mira el aire de tu zona a las ' + ult.hora + ' h (mediana de la zona):'}),
        elem('dl', {}, [
          elem('dt', {text: 'Humedad del aire'}), elem('dd', {text: `${ult.rh} %`}),
          elem('dt', {text: 'Temperatura'}), elem('dd', {text: `${ult.t_c} °C`}),
          elem('dt', {text: 'Viento'}), elem('dd', {text: `${ult.viento_kmh} km/h`}),
        ]),
        elem('p', {class: 'origen', text: 'Poco aire húmedo y viento fuerte hacen que el fuego se propague más rápido. El indicador no incluye lluvia ni ráfagas.'}),
      ]));
    }

    // 4) Acciones: compartir y escuchar (pendiente de validación).
    const compartir = elem('button', {type: 'button', class: 'primary', text: 'Compartir este aviso'});
    compartir.addEventListener('click', () => compartirTexto(textoCompartir(zona, senal, horasSenal)));
    const escuchar = elem('button', {type: 'button', disabled: '', text: 'Escuchar en quechua (pendiente de validación)'});
    escuchar.disabled = true;
    nodos.push(elem('div', {class: 'acciones'}, [compartir, escuchar]));

    // 5) Origen del dato, siempre visible.
    nodos.push(elem('p', {class: 'origen', text: `Pronóstico del ${fechaLarga(aviso.fecha_lima)}. Fuente: ${aviso.fuente}. Modelo: ${aviso.modelo}. Preparado, no enviado. Umbrales por calibrar.`}));

    tarjeta.replaceChildren(...nodos);
    origen.textContent = '';
    $('fuera').hidden = !aviso.fuera_de_temporada;
  }

  function textoCompartir(zona, senal, horasSenal) {
    return senal
      ? `Nina Willay · ${zona}: señal elevada en la lectura de ${horasSenal.join(' y ')}. Evita quemar ese día; incorpora el rastrojo o haz un cortafuego. Pronóstico del modelo, no un permiso.`
      : `Nina Willay · ${zona}: sin señal elevada en las lecturas de ese día. No garantiza ausencia de peligro ni autoriza quemar.`;
  }

  async function compartirTexto(texto) {
    try {
      if (navigator.share) { await navigator.share({title: 'Nina Willay', text: texto}); return; }
      await navigator.clipboard.writeText(texto);
      toast('Texto copiado. Pégalo en tu mensaje.');
    } catch (_) {
      toast('No se pudo compartir. Copia el aviso desde la pantalla.');
    }
  }

  function toast(msg) {
    const t = $('toast'); t.textContent = msg; t.hidden = false;
    clearTimeout(toast._t); toast._t = setTimeout(() => { t.hidden = true; }, 3500);
  }

  const MESES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
  function fechaLarga(f) { const [y, m, d] = f.split('-').map(Number); return `${d} de ${MESES[m - 1]} de ${y}`; }

  function errorCarga(mensaje) {
    tarjeta.replaceChildren(
      elem('p', {text: mensaje}),
      (() => { const b = elem('button', {type: 'button', class: 'primary', text: 'Intentar de nuevo'}); b.addEventListener('click', cargar); return b; })()
    );
  }

  async function cargar() {
    tarjeta.replaceChildren(elem('p', {text: 'Cargando el aviso…'}));
    try {
      const s = await fetch('/api/salud').then(r => r.json());
      const fechas = (s.avisos_disponibles || []).sort();
      if (!fechas.length) return errorCarga('Todavía no hay un aviso preparado para tu zona.');
      const r = await fetch('/api/aviso?fecha=' + fechas[fechas.length - 1]);
      if (!r.ok) return errorCarga('No se pudo cargar el aviso.');
      aviso = await r.json();
      selector.replaceChildren(...Object.keys(aviso.distritos).map(z => elem('option', {value: z, text: z})));
      dibujar(selector.value);
    } catch (_) {
      errorCarga('Sin conexión. No se muestra un aviso anterior como si fuera actual.');
    }
  }

  selector.addEventListener('change', () => aviso && dibujar(selector.value));
  cargar();
})();
