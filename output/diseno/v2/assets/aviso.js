/* Aviso del modelo (aditivo). Solo actúa si la página se sirve desde app/api.py.
   Muestra el aviso generado por app/producto.py para la fecha más reciente disponible.
   No cambia el mapa ni el flujo de aprobación. Sin conexión: no muestra nada inventado. */
(() => {
  'use strict';
  if (!location.protocol.startsWith('http')) return;
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const box = document.createElement('section');
  box.id = 'aviso-modelo';
  box.className = 'notice';
  box.setAttribute('aria-live', 'polite');
  box.innerHTML = '<strong>Aviso del modelo</strong><p class="subtle">Cargando…</p>';
  const cabecera = document.querySelector('.canvas-head');
  if (cabecera) cabecera.after(box);
  fetch('/api/salud').then(r => r.json()).then(s => {
    const fechas = (s.avisos_disponibles || []).sort();
    if (!fechas.length) throw new Error('sin avisos');
    return fetch('/api/aviso?fecha=' + fechas[fechas.length - 1]).then(r => r.json());
  }).then(a => {
    const filas = Object.entries(a.distritos).map(([z, v]) =>
      `<li><strong>${esc(z)}</strong>: ${esc(v.texto)}</li>`).join('');
    box.innerHTML = `<strong>Aviso del modelo · ${esc(a.fecha_lima)}</strong>` +
      (a.fuera_de_temporada ? '<p><strong>Fuera de temporada</strong>: el modelo se entrenó con feb–jun.</p>' : '') +
      `<ul>${filas}</ul><p class="source-note">${esc(a.fuente)}. Modelo: ${esc(a.modelo)}. ` +
      `Aviso preparado, no enviado. Umbrales por calibrar.</p>`;
  }).catch(() => {
    box.innerHTML = '<strong>Aviso del modelo</strong><p class="subtle">No hay aviso generado. Ejecutar app/producto.py.</p>';
  });
})();

/* Aprobación: si la página viene de la API, la aprobación también se registra en el servidor
   (estado aprobado_simulado). El servidor vuelve a validar distritos con señal y el texto (A2, A3). */
(() => {
  'use strict';
  if (!location.protocol.startsWith('http')) return;
  const boton = document.getElementById('review-confirm');
  if (!boton) return;
  const avisar = (msg) => { const t = document.getElementById('toast'); if (t) { t.textContent = msg; t.hidden = false; } };
  boton.addEventListener('click', () => {
    const zona = ((document.querySelector('.inspector-title h2') || {}).textContent || '').trim();
    const texto = ((document.getElementById('review-text') || {}).textContent || '').trim();
    fetch('/api/salud').then(r => r.json()).then(s => {
      const fecha = (s.avisos_disponibles || []).sort().pop();
      if (!fecha) throw new Error('sin aviso');
      return fetch('/api/avisos', {method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({fecha, distritos: [zona], texto})}).then(async r => ({ok: r.ok, body: await r.json()}));
    }).then(({ok, body}) => {
      avisar(ok ? 'Registrado en el servidor como simulado. No se envió ningún mensaje.'
        : 'No se registró en el servidor: ' + (typeof body.detail === 'string' ? body.detail : 'error de validación') + '.');
    }).catch(() => avisar('No se registró en el servidor: sin conexión o sin aviso para esa fecha.'));
  });
})();
