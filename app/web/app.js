const $ = id => document.getElementById(id);
const state = { init: null, current: null, rows: [], generation: 0, summaryDate: null };
const number = (n, digits = 1) => new Intl.NumberFormat('es-PE', {minimumFractionDigits: digits, maximumFractionDigits: digits}).format(n);
const text = (id, value) => { $(id).textContent = value; };
const option = (value, label) => { const o = document.createElement('option'); o.value = value; o.textContent = label; return o; };
async function api(url, options) { const response = await fetch(url, options); const data = await response.json(); if (!response.ok) throw new Error(data.error || 'No se pudo completar la consulta.'); return data; }
function error(message) { $('error').hidden = !message; text('error', message || ''); }
function schools() { const province = $('province').value; $('school').replaceChildren(...state.init.escuelas.filter(s => !province || s.provincia === province).map(s => option(s.id, `${s.nombre} · ${s.distrito} · ${s.codigo_modular}`))); }
function svgNode(tag, attrs = {}, content) { const element = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value); if (content !== undefined) element.textContent = content; return element; }
function chart(hours) {
  const svg = svgNode('svg', {viewBox: '0 0 640 190', role: 'img', 'aria-label': 'Temperatura horaria entre las 06 y las 08, hora de Perú'});
  const values = hours.map(h => h.temperatura_escuela_estimada_c), low = Math.min(...values) - 1, high = Math.max(...values) + 1;
  const x = i => 70 + i * 245, y = v => 145 - (v - low) / (high - low) * 100;
  for (let i=0; i<3; i++) { const value = low + (high-low)*i/2; svg.append(svgNode('line', {x1: 58, x2: 590, y1: y(value), y2: y(value), stroke: '#dce7e9'})); svg.append(svgNode('text', {x: 8, y: y(value)+5, fill: '#557078', 'font-size': 14}, `${number(value)}°`)); }
  svg.append(svgNode('polyline', {points: values.map((v,i)=>`${x(i)},${y(v)}`).join(' '), fill: 'none', stroke: '#087e82', 'stroke-width': 3}));
  values.forEach((value,i) => { svg.append(svgNode('circle', {cx:x(i),cy:y(value),r:5,fill:'#087e82'})); svg.append(svgNode('text',{x:x(i),y:y(value)-14,'text-anchor':'middle',fill:'#173a40','font-size':16,'font-weight':600},`${number(value)} °C`)); svg.append(svgNode('text',{x:x(i),y:178,'text-anchor':'middle',fill:'#557078','font-size':15},hours[i].hora_local.slice(11,16))); });
  $('chart').replaceChildren(svg);
}
function map() {
  const d = state.init.dominio;
  const svg = svgNode('svg',{viewBox:'0 0 380 400',role:'img','aria-label':'Ubicaciones de las escuelas en la grilla del modelo, sin mapa base ni rutas'});
  const x = lon => 48 + (lon-d.oeste)/(d.este-d.oeste)*280, y = lat => 345-(lat-d.sur)/(d.norte-d.sur)*290;
  for(let i=0;i<5;i++){let a=48+i*70,b=55+i*72.5;svg.append(svgNode('line',{x1:a,x2:a,y1:55,y2:345,stroke:'#d6e5e8'}));svg.append(svgNode('line',{x1:48,x2:328,y1:b,y2:b,stroke:'#d6e5e8'}));}
  svg.append(svgNode('text',{x:24,y:28,fill:'#557078','font-size':14},'Ubicaciones en el dominio · norte arriba'));
  for(const s of state.init.escuelas){const active=s.id===state.current.escuela.id;const dot=svgNode('circle',{cx:x(s.lon),cy:y(s.lat),r:active?7:4.5,fill:active?'#ce792e':'#087e82',stroke:'white','stroke-width':1.5});dot.append(svgNode('title',{},`${s.nombre} · ${s.distrito}`));svg.append(dot);}
  svg.append(svgNode('text',{x:48,y:371,fill:'#557078','font-size':14},`${number(d.oeste,2)}° O`));svg.append(svgNode('text',{x:250,y:371,fill:'#557078','font-size':14},`${number(d.este,2)}° O`));
  $('map').replaceChildren(svg);
}
function render(result) {
  state.current=result;
  text('printSource',result.fuente==='wrf-referencia'?'Referencia histórica WRF · no es pronóstico actual':`Mapas del modelo ${result.modelo_id} · revisar fecha de validez`);
  const s=result.escuela, hours=result.horas, cold=hours.reduce((a,b)=>a.temperatura_escuela_estimada_c<=b.temperatura_escuela_estimada_c?a:b);
  text('schoolTitle', s.nombre); text('schoolPlace',`${s.provincia} · ${s.distrito}`); text('schoolMeta',`${s.nivel} · Código modular ${s.codigo_modular} · ${s.ugel}`); text('dateTag',new Date(result.fecha_local+'T12:00:00-05:00').toLocaleDateString('es-PE',{day:'numeric',month:'long',year:'numeric',timeZone:'America/Lima'}));
  text('temp',`${number(cold.temperatura_escuela_estimada_c)} °C`); text('tempAt',`A las ${cold.hora_local.slice(11,16)} · celda de 3 km`);text('nearTemp',`${number(Math.min(...hours.map(h=>h.temperatura_min_entorno_c)))} °C`); text('wind',`${number(Math.max(...hours.map(h=>h.viento_m_s)))} m/s`);
  $('hourRows').replaceChildren(...hours.map(h=>{const tr=document.createElement('tr'); for(const v of [h.hora_local.slice(11,16),`${number(h.temperatura_escuela_estimada_c)} °C`,`${number(h.humedad_pct)} %`,`${number(h.viento_m_s)} m/s`]){const td=document.createElement('td');td.textContent=v;tr.append(td);}return tr;}));
  chart(hours);map();
  const historical = result.fuente === 'wrf-referencia';
  text('resultSource', historical ? 'Datos históricos WRF'
    : result.aviso_simulado ? 'Mañana pasada o en curso' : `Modelo ${result.modelo_id}`);
  text('decisionHelp', historical
    ? 'Puedes practicar con una fecha histórica. El aviso se identificará como simulación.'
    : result.aviso_simulado ? 'La mañana consultada ya comenzó. El aviso se identificará como simulación.'
    : 'Indica el horario que decidió la escuela según su protocolo. Qasa muestra las condiciones meteorológicas.');
  text('feedbackContext', `${s.nombre} · ${$('dateTag').textContent}`);
  $('decision').value = '';
  $('arrival').value = '';
  updateMessage();
  text('gridNote',`Ubicación oficial: ${s.lat}, ${s.lon}. Centro de celda a ${number(result.celda.distancia_al_punto_km)} km. Altura de la celda: ${number(result.celda.altura_m,0)} m. Altura real del local pendiente; no se aplicó corrección de altura.`);
  $('limitations').replaceChildren(...result.limitaciones.map(v=>{const li=document.createElement('li');li.textContent=v;return li;}));
  ['download','print','saveFeedback','decision','arrival'].forEach(id=>$(id).disabled=false);$('frost').value='sin_registro';$('schedule').value='sin_registro';text('feedbackStatus','');text('copyStatus','');
}
function overview(rows) {
  state.rows=rows; text('schoolCount',`${rows.length} escuelas`);
  $('overviewRows').replaceChildren(...rows.map(s=>{const tr=document.createElement('tr'),name=document.createElement('td'),title=document.createElement('strong'),district=document.createElement('small'),temp=document.createElement('td'),action=document.createElement('td'),button=document.createElement('button');title.textContent=s.nombre;district.textContent=s.distrito;name.append(title,district);temp.textContent=`${number(s.minima_c)} °C`;button.textContent='Consultar';button.className='text-button';button.setAttribute('aria-label',`Consultar ${s.nombre}, ${s.distrito}`);button.onclick=()=>{$('province').value=s.provincia;schools();$('school').value=s.id;load().then(()=>{ if(state.current) $('schoolTitle').focus(); });};action.append(button);tr.append(name,temp,action);return tr;}));
}
function updateMessage() {
  const result = state.current;
  if (!result) return;
  const decision = $('decision').value;
  const adjusted = decision === 'ajustado';
  const arrival = $('arrival').value;
  $('arrivalField').hidden = !adjusted;
  const action = decision === 'habitual' ? 'La escuela mantiene el horario habitual.'
    : adjusted && arrival ? `La escuela comunica un nuevo horario de ingreso a las ${arrival} (hora de Perú).` : '';
  const header = result.aviso_simulado && decision ? 'SIMULACIÓN DE AVISO · SIN VIGENCIA' : '';
  const [source, schoolDate, ...conditions] = result.mensaje.split('\n');
  state.message = [header, schoolDate, action, [source, ...conditions].join('\n')].filter(Boolean).join('\n\n');
  text('message', state.message);
  const incomplete = adjusted && !arrival;
  $('copy').disabled = incomplete;
  $('share').disabled = incomplete;
  $('print').disabled = incomplete;
  text('copyStatus', incomplete ? 'Ingresa la nueva hora para completar el aviso.' : '');
}

function remember(result) {
  const url = new URL(location.href);
  url.searchParams.set('escuela', result.escuela.id);
  url.searchParams.set('fecha', result.fecha_local);
  history.replaceState(null, '', url);
}

async function load() {
  const generation = ++state.generation;
  const school = $('school').value;
  const date = $('date').value;
  error('');
  $('results').hidden = true;
  $('results').setAttribute('aria-busy', 'true');
  $('consult').disabled = true;
  state.current = null;
  $('saveFeedback').disabled = true;
  text('feedbackContext', 'Selecciona una escuela y fecha en la consulta.');
  text('queryStatus', 'Cargando consulta.');
  if (state.summaryDate !== date) {
    $('overviewRows').replaceChildren();
    text('schoolCount', 'Actualizando');
  }
  try {
    const params = new URLSearchParams({escuela: school, fecha: date});
    const result = await api(`/api/consulta?${params}`);
    if (generation !== state.generation) return;
    render(result);
    remember(result);
    $('results').hidden = false;
    text('queryStatus', `Consulta disponible para ${result.escuela.nombre}, ${$('dateTag').textContent}.`);
  } catch (e) {
    if (generation === state.generation) {
      error(e.message);
      text('queryStatus', 'Consulta no disponible.');
    }
    return;
  } finally {
    if (generation === state.generation) {
      $('results').setAttribute('aria-busy', 'false');
      $('consult').disabled = false;
    }
  }
  if (state.summaryDate !== date) {
    try {
      const summary = await api(`/api/resumen?${new URLSearchParams({fecha: date})}`);
      if (generation !== state.generation) return;
      overview(summary.escuelas);
      state.summaryDate = date;
    } catch {
      if (generation === state.generation) text('schoolCount', 'Comparación no disponible');
    }
  }
}

$('consult').onclick = load;
$('province').onchange = () => { schools(); load(); };
$('school').onchange = load;
$('date').onchange = load;
$('decision').onchange = updateMessage;
$('arrival').oninput = updateMessage;
$('share').hidden = typeof navigator.share !== 'function';
$('share').onclick = async () => {
  if (!state.current || $('share').disabled) return;
  try {
    await navigator.share({text: state.message});
  } catch (e) {
    if (e.name !== 'AbortError') text('copyStatus', 'El menú no está disponible. Puedes copiar el aviso.');
  }
};
$('copy').onclick = async () => {
  if (!state.current || $('copy').disabled) return;
  try {
    await navigator.clipboard.writeText(state.message);
    text('copyStatus', 'Aviso copiado. Pégalo en el chat de las familias.');
  } catch {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents($('message'));
    selection.removeAllRanges();
    selection.addRange(range);
    text('copyStatus', 'Aviso seleccionado. Usa la opción de copiar de tu dispositivo.');
  }
};
$('download').onclick = () => {
  if (!state.current) return;
  const content = JSON.stringify(state.current, null, 2);
  const url = URL.createObjectURL(new Blob([content], {type: 'application/json'}));
  const a = document.createElement('a');
  a.href = url;
  a.download = `qasa_${state.current.escuela.id}_${state.current.fecha_local}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
};
$('print').onclick = () => { if (state.current && !$('print').disabled) window.print(); };
$('feedbackForm').onsubmit = async event => {
  event.preventDefault();
  if (!state.current) return;
  const current = state.current;
  $('saveFeedback').disabled = true;
  try {
    const body = {escuela_id: current.escuela.id, fecha: current.fecha_local,
      escarcha: $('frost').value, horario: $('schedule').value};
    await api('/api/observacion', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
    if (state.current === current) text('feedbackStatus', `Observación guardada para ${current.escuela.nombre}, ${current.fecha_local}.`);
  } catch (e) {
    if (state.current === current) text('feedbackStatus', e.message);
  } finally {
    if (state.current === current) $('saveFeedback').disabled = false;
  }
};

async function start() {
  try {
    state.init = await api('/api/inicio');
    const historical = state.init.fuente === 'wrf-referencia';
    text('mode', historical ? 'MODO HISTÓRICO' : `MODELO ${state.init.modelo_id}`);
    text('modeDescription', historical
      ? 'Datos WRF de 2024 para explorar mañanas pasadas y practicar el envío de avisos.'
      : 'Revisa la fecha de validez de cada mañana antes de comunicar el horario.');
    $('sourceLink').href = state.init.fuente_escuelas;
    text('catalogNote', `Padrón MINEDU del ${state.init.fecha_padron}. Coordenadas oficiales pendientes de verificación local.`);
    const params = new URLSearchParams(location.search);
    const school = state.init.escuelas.find(s => s.id === params.get('escuela'));
    const provinces = [...new Set(state.init.escuelas.map(s => s.provincia))];
    $('province').append(...provinces.map(p => option(p,p)));
    if (school) $('province').value = school.provincia;
    schools();
    if (school) $('school').value = school.id;
    $('date').replaceChildren(...state.init.fechas.map(d => option(d, d)));
    $('date').value = state.init.fechas.includes(params.get('fecha')) ? params.get('fecha') : state.init.fecha_inicial;
    $('school').disabled = false;
    $('date').disabled = false;
    await load();
  } catch (e) {
    error(e.message);
    text('mode', 'DATOS NO DISPONIBLES');
    text('modeDescription', 'Recarga la página para reintentar.');
  }
}
start();
