(() => {
 'use strict';
 const D=window.NINA_DATA,T=window.NINA_TERRAIN,G=window.NINA_GEOGRAPHY;
 const $=id=>document.getElementById(id),zones=['Marcará','Carhuaz','Yungay'];
 const W=1000,H=820,hours=[7,10,13,16,19];
 const fmt=n=>new Intl.NumberFormat('es-PE',{maximumFractionDigits:1}).format(n);
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const dateLabel=d=>new Date(Date.UTC(+d.slice(0,4),+d.slice(4,6)-1,+d.slice(6,8))).toLocaleDateString('es-PE',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});
 const hourLabel=h=>String(h).padStart(2,'0')+':00';
 const level=['Sin señal elevada','Señal elevada','Señal muy elevada'];
 const symbol=['○','■','◆'];
 function readStore(key,fallback){try{return JSON.parse(localStorage.getItem(key))||fallback;}catch{return fallback;}}
 function writeStore(key,value){try{localStorage.setItem(key,JSON.stringify(value));return true;}catch{return false;}}
 const savedKey='nina-propuestas-v2-consultas',historyKey='nina-propuestas-v2-aprobaciones';
 const state={zone:'Marcará',date:D.mapa_13h.dias['20240729']?'20240729':Object.keys(D.mapa_13h.dias)[0],hour:13,mode:'model',view:'municipal',risk:true,relief:true,boundary:true,cut:50,draft:'',approved:false,saved:readStore(savedKey,[]),history:readStore(historyKey,[])};
 if(!Array.isArray(state.saved))state.saved=[];
 if(!Array.isArray(state.history))state.history=[];
 let toastTimer;
 function toast(message){$('toast').textContent=message;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,5000);}

 const local={};
 zones.forEach(zone=>{local[zone]={};const s=D.zonas[zone].temporada;s.t_utc.forEach((v,i)=>{const dt=new Date(Date.UTC(+v.slice(0,4),+v.slice(4,6)-1,+v.slice(6,8),+v.slice(8,10))-5*3600000);const f=dt.toISOString().slice(0,10).replaceAll('-','');(local[zone][f]||={})[dt.getUTCHours()]={h:dt.getUTCHours(),n:s.modelo[i],g:s.gfs[i],rh:s.rh[i],t:s.t_c[i],v:s.viento_kmh[i]};});});
 function rows(zone=state.zone){const d=local[zone]?.[state.date]||{};return hours.filter(h=>d[h]).map(h=>d[h]);}
 function reading(){return rows().find(r=>r.h===state.hour)||rows()[0];}
 function draftText(){const r=rows().filter(r=>r.n>=1);return `SIMULACIÓN · ${state.zone}, ${dateLabel(state.date)}. `+(r.length?`Señal meteorológica elevada en las lecturas de ${r.map(r=>hourLabel(r.h)+' h').join(', ')}. Evita el uso de fuego y consulta las indicaciones oficiales.`:'No aparece señal elevada en las lecturas disponibles. Esto no garantiza ausencia de peligro; consulta las indicaciones oficiales.')+' Datos históricos de t3c, umbrales experimentales. No es una probabilidad de incendio ni un permiso de quema. [Firma pendiente de revisión]';}

 const svg=d3.select('#map');
 const projection=d3.geoMercator().center([-77.61,-9.25]).translate([W*.5,H*.49]).scale(47000);
 const geoPath=d3.geoPath(projection);
 const dx=T.lons[1]-T.lons[0],dy=T.lats[1]-T.lats[0];
 const west=T.lons[0]-dx/2,east=T.lons.at(-1)+dx/2,south=T.lats[0]-dy/2,north=T.lats.at(-1)+dy/2;
 const topLeft=projection([west,north]),bottomRight=projection([east,south]);
 const provinceNames=new Set(['Carhuaz','Yungay','Huaylas','Huaraz','Aija','Recuay','Asunción','Carhuaz Province']);
 const defs=svg.append('defs');
 defs.append('clipPath').attr('id','model-clip').append('rect').attr('id','model-clip-rect').attr('x',0).attr('y',0).attr('width',W).attr('height',H);

 function reliefImage(){
  const c=document.createElement('canvas');c.width=35;c.height=70;const cx=c.getContext('2d'),im=cx.createImageData(35,70);
  const color=d3.scaleLinear().domain([100,1500,3000,4200,5800]).range(['#becbb0','#becdb0','#adbda2','#c6c4ac','#f0efe3']).interpolate(d3.interpolateRgb);
  for(let i=0;i<70;i++)for(let j=0;j<35;j++){
   const h=T.dem[i][j],gx=(T.dem[i][Math.min(34,j+1)]-T.dem[i][Math.max(0,j-1)])/6000,gy=(T.dem[Math.min(69,i+1)][j]-T.dem[Math.max(0,i-1)][j])/6000;
   const shade=Math.max(.55,Math.min(1.16,.88+(-gx*.7+gy*.45)*1.5));
   const rgb=d3.rgb(color(h)),k=((69-i)*35+j)*4;
   im.data[k]=Math.min(255,rgb.r*shade);im.data[k+1]=Math.min(255,rgb.g*shade);im.data[k+2]=Math.min(255,rgb.b*shade);im.data[k+3]=255;
  }
  cx.putImageData(im,0,0);const big=document.createElement('canvas');big.width=700;big.height=1400;const b=big.getContext('2d');b.imageSmoothingEnabled=true;b.imageSmoothingQuality='high';b.drawImage(c,0,0,700,1400);return big.toDataURL('image/png');
 }
 const relief=T.reliefImage||reliefImage();
 const contours=T.contours||d3.contours().size([35,70]).thresholds([1500,2500,3500,4500,5200])(T.dem.slice().reverse().flat());
 const contourTransform=d3.geoTransform({point(x,y){const p=projection([west+x*dx,north-y*dy]);this.stream.point(p[0],p[1]);}});
 const contourPath=d3.geoPath(contourTransform);
 const graticule=d3.geoGraticule().extent([[-78.6,-10.6],[-76.7,-8]]).step([.2,.2]);

 function base(parent){
  const viewport=parent.append('g').attr('class','geo-viewport');
  viewport.append('rect').attr('x',-3000).attr('y',-3000).attr('width',7000).attr('height',7000).attr('fill','#e7ede3');
  viewport.append('g').selectAll('path').data(G.features).join('path').attr('class','province').attr('d',geoPath);
  viewport.append('image').attr('class','terrain').attr('href',relief).attr('x',topLeft[0]).attr('y',topLeft[1]).attr('width',bottomRight[0]-topLeft[0]).attr('height',bottomRight[1]-topLeft[1]).attr('preserveAspectRatio','none');
  viewport.append('path').datum(graticule()).attr('d',geoPath).attr('fill','none').attr('stroke','#759478').attr('stroke-width',.6).attr('opacity',.2);
  viewport.append('g').attr('class','contours').selectAll('path').data(contours).join('path').attr('class','contour').attr('d',contourPath);
  const risk=viewport.append('g').attr('class','risk');
  viewport.append('g').attr('class','province-borders').selectAll('path').data(G.features).join('path').attr('class','province-line').attr('d',geoPath);
  viewport.append('path').attr('class','domain-edge').attr('d',`M${topLeft[0]},${topLeft[1]}H${bottomRight[0]}V${bottomRight[1]}H${topLeft[0]}Z`);
  const names=G.features.filter(f=>provinceNames.has(f.properties.shapeName)&&!['Carhuaz','Yungay','Huaraz'].includes(f.properties.shapeName));
  viewport.append('g').attr('class','province-names').selectAll('text').data(names).join('text').attr('class','region-label').attr('text-anchor','middle').attr('transform',f=>`translate(${projection(d3.geoCentroid(f))})`).text(f=>f.properties.shapeName);
  return {viewport,risk};
 }
 const gfs=base(svg.append('g'));
 const model=base(svg.append('g').attr('clip-path','url(#model-clip)'));
 const annotation=svg.append('g').attr('class','geo-viewport');
 const selection=annotation.append('path').attr('class','selection-box');
 const offsets={'Marcará':[15,24,'start'],'Carhuaz':[-15,-15,'end'],'Yungay':[16,-12,'start'],'Huaraz':[15,0,'start']};
 const pins=annotation.selectAll('g.pin').data([...zones,'Huaraz']).join('g').attr('class','pin').attr('role','button').attr('tabindex',0).attr('aria-label',z=>z==='Huaraz'?'Huaraz, referencia fuera del piloto':'Seleccionar zona '+z).attr('transform',z=>`translate(${projection([D.zonas[z].lon,D.zonas[z].lat])})`);
 pins.append('circle').attr('r',7).attr('fill','#fff').attr('stroke','#4c5265').attr('stroke-width',2);
 pins.append('text').attr('x',z=>offsets[z][0]).attr('y',z=>offsets[z][1]).attr('text-anchor',z=>offsets[z][2]).text(z=>z==='Huaraz'?'Huaraz · referencia':z);
 pins.on('click',(e,z)=>z==='Huaraz'?toast('Huaraz se muestra como referencia; el piloto de esta propuesta es Carhuaz y Yungay.'):selectZone(z));
 pins.on('keydown',(e,z)=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();if(z!=='Huaraz')selectZone(z);}});
 const dividerShadow=svg.append('line').attr('class','comparison-line-shadow').attr('y1',0).attr('y2',H);
 const divider=svg.append('line').attr('class','comparison-line').attr('y1',0).attr('y2',H);
 const gfsLabel=svg.append('text').attr('class','compare-label').attr('x',24).attr('y',75).text('GFS · 27 km');
 const modelLabel=svg.append('text').attr('class','compare-label').attr('x',W-24).attr('text-anchor','end').attr('y',75).text('t3c · 3 km');
 const scale=svg.append('g').attr('transform',`translate(28,${H-130})`).attr('aria-hidden',true);
 const scalePath=scale.append('path').attr('fill','none').attr('stroke','#344d3e').attr('stroke-width',2);
 scale.append('text').attr('class','map-pointer').attr('y',-8).text('20 km');
 const km20=20/(111.32*Math.cos(-9.25*Math.PI/180));
 const baseScaleLength=projection([-77.61+km20,-9.25])[0]-projection([-77.61,-9.25])[0];
 function scaleDraw(k){scalePath.attr('d',`M0,-4V0H${baseScaleLength*k}V-4`);}
 scaleDraw(1);
 const zoom=d3.zoom().scaleExtent([.65,4]).filter(e=>e.type!=='wheel'||e.ctrlKey).on('zoom',e=>{svg.selectAll('.geo-viewport').attr('transform',e.transform);$('zoom-value').textContent=Math.round(e.transform.k*100)+' %';scaleDraw(e.transform.k);});
 svg.call(zoom).on('dblclick.zoom',null);
 function cellPath(i,j){const a=projection([T.lons[j]-dx/2,T.lats[i]+dy/2]),b=projection([T.lons[j]+dx/2,T.lats[i]-dy/2]);return `M${a[0]},${a[1]}H${b[0]}V${b[1]}H${a[0]}Z`;}
 function fillRisk(risk,grid){const cells=grid.flatMap((row,i)=>row.map((n,j)=>({n,i,j})));risk.selectAll('path').data(cells,d=>d.i*35+d.j).join('path').attr('class','cell').attr('d',d=>cellPath(d.i,d.j)).attr('fill',d=>d.n===2?'#d95942':d.n===1?'#efb047':'none').attr('fill-opacity',d=>d.n===2?.75:d.n===1?.62:0).attr('stroke',d=>d.n===2?'#bb4935':d.n===1?'#c08c34':'none').attr('stroke-width',.35).attr('pointer-events','none');}
 function drawMap(){const maps=D.mapa_13h.dias[state.date];fillRisk(gfs.risk,maps.gfs);fillRisk(model.risk,maps.modelo);updateMapMode();$('map-svg-title').textContent=`${state.zone}, ${dateLabel(state.date)} a las 13:00 h de Perú. ${state.mode==='gfs'?'GFS':state.mode==='compare'?'Comparación GFS y t3c':'Modelo t3c'}.`;}
 function updateMapMode(){const comparing=state.mode==='compare',x=comparing?W*state.cut/100:state.mode==='gfs'?W:0;d3.select('#model-clip-rect').attr('x',x).attr('width',W-x);divider.attr('x1',x).attr('x2',x).attr('display',comparing?null:'none');dividerShadow.attr('x1',x).attr('x2',x).attr('display',comparing?null:'none');gfsLabel.attr('display',comparing?null:'none');modelLabel.attr('display',comparing?null:'none');$('comparison-controls').hidden=!comparing;document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===state.mode)));$('map-caption').textContent=(comparing?'Comparación GFS / t3c':state.mode==='gfs'?'Fuente GFS':'Miembro t3c')+' · '+dateLabel(state.date)+' · mapa a las 13:00 h de Perú';}
 function drawSelection(){const z=D.zonas[state.zone],a=projection([z.lon-.06,z.lat+.06]),b=projection([z.lon+.06,z.lat-.06]);selection.attr('d',`M${a[0]},${a[1]}H${b[0]}V${b[1]}H${a[0]}Z`);pins.classed('selected',z=>z===state.zone).select('circle').attr('r',z=>z===state.zone?9:6).attr('stroke',z=>z===state.zone?'var(--brand)':'#4c5265').attr('fill',z=>z===state.zone?'var(--brand)':'#fff');$('crumb-zone').textContent=state.zone;$('zone-select').value=state.zone;}
 function renderZones(){const n=rows().reduce((a,r)=>Math.max(a,r.n),0);$('zones').innerHTML=zones.map(z=>{const q=rows(z).reduce((a,r)=>Math.max(a,r.n),0);return `<button class="zone-button" data-zone="${esc(z)}" aria-pressed="${z===state.zone}"><span class="zone-title"><strong>${esc(z)}</strong><small>${z==='Yungay'?'Prov. Yungay':'Prov. Carhuaz'} · máximo del día</small></span><span class="level-symbol" aria-label="${level[q]}">${symbol[q]}</span></button>`;}).join('');}
 function facts(r){return `<div class="facts"><div class="fact"><span>Humedad</span><strong>${fmt(r.rh)} %</strong><small>del aire</small></div><div class="fact"><span>Viento</span><strong>${fmt(r.v)}</strong><small>km/h</small></div><div class="fact"><span>Temperatura</span><strong>${fmt(r.t)}°</strong><small>Celsius</small></div></div>`;}
 function timeline(){return `<div class="stack small"><div class="section-heading"><strong>Lecturas de tu zona</strong><small>Hora de Perú</small></div><div class="timeline">${rows().map(r=>`<button data-hour="${r.h}" aria-pressed="${r.h===state.hour}" aria-label="${hourLabel(r.h)} h, ${level[r.n]}"><span aria-hidden="true">${symbol[r.n]}</span>${hourLabel(r.h)}</button>`).join('')}</div><p class="source-note">Lectura local: ${hourLabel(state.hour)} h. El mapa exportado corresponde siempre a las 13:00 h.</p></div>`;}
 function evidence(){const m=D.metricas_junio[state.zone];return `<div class="stack"><h3>Qué aporta el modelo aquí</h3><p class="subtle">${esc(state.zone)} · evaluación de junio de 2024 frente a WRF.</p><div class="evidence-row"><span>Lecturas elevadas del WRF detectadas por t3c</span><strong>${fmt(m.peligro_detectado_modelo)} %</strong></div><div class="evidence-row"><span>Detectadas por GFS</span><strong>${fmt(m.peligro_detectado_gfs)} %</strong></div><div class="evidence-row"><span>Acuerdo del aviso de dos niveles con WRF</span><strong>${fmt(m.acierto2_quema_modelo)} %</strong></div><p class="source-note">WRF es una simulación, no incendios observados. Estas cifras no son confianza de un aviso individual ni probabilidad de incendio. Miembro t3c; no certifican el ensamble final.</p><button class="primary full" data-action="compare">Comparar sobre el mapa</button></div>`;}
 function approval(){return `<section class="stack small"><div class="section-heading"><h3>Preparar el aviso</h3><span class="count">Simulación</span></div><div class="steps"><span class="${state.approved?'':'current'}">Revisar</span><span class="${state.approved?'current':''}">Aprobar</span><span>Canal</span></div><label>Mensaje para ${esc(state.zone)}<textarea id="draft" aria-describedby="draft-scope">${esc(state.draft||draftText())}</textarea></label><span id="draft-scope" class="source-note">Canal previsto: Telegram demo, 18:00 h. No hay mensajes programados ni envíos reales.</span><button class="primary full" data-action="review">Revisar y aprobar simulación</button><p class="status" id="approval-status" role="status">${state.approved?'Aprobación registrada localmente. No enviado.':'Borrador pendiente de revisión.'}</p></section><details><summary>Historial local (${state.history.length})</summary>${state.history.length?state.history.slice(-4).reverse().map(x=>`<div class="history-row"><strong>${esc(x.zone)} · ${esc(dateLabel(x.date))}</strong><small>Aprobación simulada, no enviada · ${esc(x.when)}</small></div>`).join(''):'<p class="source-note">Todavía no hay aprobaciones simuladas.</p>'}</details>`;}
 function renderInspector(){const r=reading();if(!r){$('inspector-content').innerHTML='<h2>Sin lecturas disponibles</h2><p>Elige otra fecha. No se completan valores faltantes.</p>';return;}const n=r.n;let content=`<div class="stack large"><div class="inspector-title"><div><p class="subtle">${state.view==='municipal'?'Revisión municipal':state.view==='evidence'?'Evidencia de la zona':'Mi zona'}</p><h2>${esc(state.zone)}</h2><p class="subtle">${dateLabel(state.date)}</p></div><span class="state-chip ${n===2?'high':n===0?'low':''}">${symbol[n]}</span></div>`;
 if(state.view==='evidence'){content+=evidence();}else{
  content+=`<div class="notice ${n===2?'high':n===0?'low':''}"><strong>${level[n]}</strong><p style="margin-top:5px">${n?'Evita el uso de fuego y consulta los avisos oficiales.':'No garantiza ausencia de peligro ni autoriza quemas.'}</p></div><div class="section-heading"><h3>Condiciones de la lectura</h3><small>${hourLabel(state.hour)} h</small></div>${facts(r)}${timeline()}`;
  if(state.view==='municipal')content+=approval();
  else content+=`<button class="primary full" data-action="preview">Vista previa para compartir</button><details><summary>¿Por qué aparece esta señal?</summary><p class="source-note">El indicador combina humedad, temperatura y viento. No incluye lluvia, ráfagas ni humedad del combustible. Los umbrales requieren calibración local.</p></details><details><summary>Escuchar y leer en quechua</summary><p class="source-note">El audio y la traducción requieren validación por hablantes de Áncash. Esta maqueta no genera una traducción sin revisar.</p></details>`;
 }
 content+='<p class="source-note">Modelo t3c · grilla de aproximadamente 3 km · zona aproximada, no parcela. Archivo 2024, no pronóstico actual.</p></div>';$('inspector-content').innerHTML=content;
 }
 function syncViews(){document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===state.view)));renderInspector();}
 function selectZone(z){if(!zones.includes(z))return;state.zone=z;state.draft='';state.approved=false;drawSelection();renderZones();renderInspector();}
 function selectDate(d){if(!D.mapa_13h.dias[d])return;state.date=d;state.draft='';state.approved=false;$('date').value=d;renderZones();drawMap();renderInspector();}
 const dates=Object.keys(D.mapa_13h.dias).sort();$('date').innerHTML=dates.map(d=>`<option value="${d}">${dateLabel(d)}</option>`).join('');$('date').value=state.date;
 $('date').addEventListener('change',e=>selectDate(e.target.value));$('zone-select').addEventListener('change',e=>selectZone(e.target.value));
 $('zones').addEventListener('click',e=>{const b=e.target.closest('[data-zone]');if(b)selectZone(b.dataset.zone);});
 document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>{state.view=b.dataset.view;syncViews();}));
 document.querySelectorAll('[data-mode]').forEach(b=>b.addEventListener('click',()=>{state.mode=b.dataset.mode;updateMapMode();}));
 $('comparison').addEventListener('input',e=>{state.cut=+e.target.value;updateMapMode();});
 $('layer-risk').addEventListener('change',e=>{state.risk=e.target.checked;svg.selectAll('.risk').attr('display',state.risk?null:'none');});
 $('layer-relief').addEventListener('change',e=>{state.relief=e.target.checked;svg.selectAll('.terrain,.contours').attr('display',state.relief?null:'none');});
 $('layer-boundary').addEventListener('change',e=>{state.boundary=e.target.checked;svg.selectAll('.province-borders,.province-names').attr('display',state.boundary?null:'none');});
 $('zoom-in').addEventListener('click',()=>svg.call(zoom.scaleBy,1.25));$('zoom-out').addEventListener('click',()=>svg.call(zoom.scaleBy,.8));$('zoom-fit').addEventListener('click',()=>svg.call(zoom.transform,d3.zoomIdentity));
 $('inspector-content').addEventListener('input',e=>{if(e.target.id==='draft'){state.draft=e.target.value;state.approved=false;$('approval-status').textContent='Borrador modificado: requiere revisión. No enviado.';$('inspector-content').querySelectorAll('.steps span').forEach((n,i)=>n.classList.toggle('current',i===0));}});
 $('inspector-content').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.hour){state.hour=+b.dataset.hour;renderInspector();$('inspector-content').querySelector(`[data-hour="${state.hour}"]`)?.focus({preventScroll:true});}if(b.dataset.action==='compare'){state.mode='compare';updateMapMode();}if(b.dataset.action==='review'||b.dataset.action==='preview'){const draft=state.draft||draftText();if(!draft.trim()){toast('Escribe un mensaje antes de revisarlo.');$('draft')?.focus();return;}$('review-title').textContent=b.dataset.action==='preview'?'Vista previa para compartir':'Revisa el aviso antes de aprobar';$('review-text').textContent=draft;$('review-confirm').hidden=b.dataset.action==='preview';$('review-dialog').showModal();}});
 $('review-back').addEventListener('click',()=>$('review-dialog').close());
 $('review-confirm').addEventListener('click',()=>{state.approved=true;state.history.push({zone:state.zone,date:state.date,text:state.draft||draftText(),when:new Date().toLocaleString('es-PE',{timeZone:'America/Lima'})});const stored=writeStore(historyKey,state.history);$('review-dialog').close();renderInspector();toast(stored?'Aprobación guardada en este navegador. No se envió ningún aviso.':'Aprobación solo en memoria: este navegador no permite guardarla. No enviada.');});
 $('save-query').addEventListener('click',()=>{const found=state.saved.some(x=>x.zone===state.zone&&x.date===state.date&&x.mode===state.mode);if(!found)state.saved.push({zone:state.zone,date:state.date,mode:state.mode});const stored=writeStore(savedKey,state.saved);$('saved-count').textContent=state.saved.length;toast(stored?'Consulta guardada. Puedes recuperarla desde Guardadas.':'Consulta conservada solo durante esta sesión.');});
 $('saved-open').addEventListener('click',()=>{$('saved-list').innerHTML=state.saved.length?state.saved.map((x,i)=>`<button data-saved="${i}">${esc(x.zone)} · ${esc(dateLabel(x.date))}<span class="subtle" style="display:block">${x.mode==='compare'?'Comparación GFS / t3c':x.mode==='gfs'?'GFS':'Modelo t3c'}</span></button>`).join(''):'<p class="subtle">Guarda una consulta desde el mapa para retomarla aquí.</p>';$('saved-dialog').showModal();});
 $('saved-close').addEventListener('click',()=>$('saved-dialog').close());$('saved-list').addEventListener('click',e=>{const b=e.target.closest('[data-saved]');if(!b)return;const x=state.saved[+b.dataset.saved];if(!x||!zones.includes(x.zone)||!D.mapa_13h.dias[x.date])return;state.zone=x.zone;state.mode=x.mode;selectDate(x.date);drawSelection();$('saved-dialog').close();});
 $('saved-count').textContent=state.saved.length;
 function adaptMapLabels(){const width=$('map').getBoundingClientRect().width;if(!width)return;const s=Math.max(1,W/width*.85);pins.select('text').style('font-size',16*s+'px').attr('x',z=>offsets[z][0]*s).attr('y',z=>offsets[z][1]*s);pins.select('circle').attr('r',z=>(z===state.zone?9:6)*s);svg.selectAll('.region-label').style('font-size',14*s+'px');svg.selectAll('.compare-label').style('font-size',15*s+'px').attr('y',width<650?190:75);svg.selectAll('.map-pointer').style('font-size',13*s+'px');}
 new ResizeObserver(adaptMapLabels).observe($('map'));
 renderZones();drawMap();drawSelection();renderInspector();adaptMapLabels();
})();
