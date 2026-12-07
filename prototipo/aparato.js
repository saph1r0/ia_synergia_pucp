/* Nina Willay · el aparato (teléfono o laptop) para Mi zona y el Parte del día.
   Tres modos de una misma página:
   · ?marco=telefono|laptop → la app dentro del aparato (iframe), con su barra propia y sin la navegación del sitio.
   · sin marco, ventana principal y pantalla ancha → el escenario: el aparato con su selector.
   · en un teléfono de verdad, o con ?marco=0 → la app tal cual.
   La app de adentro avisa al escenario cada vez que cambia su dirección, para que el enlace se pueda copiar. */
(function () {
  const qs = new URLSearchParams(location.search), marco = qs.get("marco");
  const enMarco = marco === "telefono" || marco === "laptop";
  const arriba = window.self === window.top;
  const ancho = matchMedia("(min-width: 900px)");
  const escenario = !marco && arriba && ancho.matches;
  /* Al cruzar el ancho, la página cambia de modo */
  if (arriba && marco !== "0") ancho.addEventListener("change", () => location.reload());
  if (enMarco) document.documentElement.classList.add("en-marco", "marco-" + marco);

  const sinMarco = search => { const q = new URLSearchParams(search); q.delete("marco"); return q.toString().replace(/=(?=&|$)/g, ""); };
  /* Prefijo para las direcciones internas de la app: conserva el modo */
  const prefijo = enMarco ? `marco=${marco}&` : marco === "0" ? "marco=0&" : "";
  function avisar() { if (enMarco) parent.postMessage({ nw: "marco", q: sinMarco(location.search) }, "*"); }
  function cabeceraApp(vista) {
    return `<header class="app-cab"><img src="marca/simbolo.svg" alt=""><b>Nina Willay</b><span>${vista}</span></header>`;
  }

  const G = 'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"';
  const IA = {
    telefono: `<svg viewBox="0 0 24 24" aria-hidden="true" ${G}><rect x="6.5" y="2.5" width="11" height="19" rx="2.6"/><path d="M10.5 5.5h3"/></svg>`,
    laptop: `<svg viewBox="0 0 24 24" aria-hidden="true" ${G}><rect x="4.5" y="5" width="15" height="10.5" rx="1.4"/><path d="M2 18.5h20"/></svg>`,
  };
  const NOMBRE = { telefono: "Teléfono", laptop: "Laptop" };
  /* Medidas naturales del aparato (px); se escala entero para que quepa en la primera vista */
  const MEDIDA = { telefono: [416, 870], laptop: [1382, 806] };

  /* op: { pagina, defecto, clave, titulos: { telefono, laptop } } */
  function montar(op) {
    const $ = id => document.getElementById(id);
    $("escenario").hidden = false;
    let aparato = op.defecto, q = sinMarco(location.search);
    try { const g = localStorage.getItem(op.clave); if (g in MEDIDA) aparato = g; } catch (e) {}
    const fuente = tipo => `${op.pagina}?marco=${tipo}${q ? "&" + q : ""}`;
    const completa = () => { $("esc-completa").href = `?marco=0${q ? "&" + q : ""}`; };
    const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const botones = [...document.querySelectorAll(".aparato button")];
    botones.forEach(b => { b.innerHTML = IA[b.dataset.aparato] + NOMBRE[b.dataset.aparato]; b.addEventListener("click", () => poner(b.dataset.aparato, true)); });

    function escala() {
      const [w, h] = MEDIDA[aparato], esc = $("esc-escena");
      const arribaEsc = esc.getBoundingClientRect().top + scrollY;
      const k = Math.min(1, esc.clientWidth / w, Math.max(aparato === "telefono" ? .62 : .5, (innerHeight - arribaEsc - 64) / h));
      const caja = $("caja");
      caja.style.width = `${w * k}px`; caja.style.height = `${h * k}px`;
      caja.firstElementChild.style.transform = `scale(${k})`;
    }
    function poner(tipo, animar) {
      aparato = tipo;
      try { localStorage.setItem(op.clave, tipo); } catch (e) {}
      botones.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.aparato === tipo)));
      const titulo = op.titulos[tipo];
      $("caja").innerHTML = tipo === "telefono"
        ? `<div class="disp tel"><span class="tel-botones" aria-hidden="true"></span><div class="tel-pantalla"><div class="tel-estado" aria-hidden="true"><span class="isla"></span></div><iframe title="${titulo}" src="${fuente(tipo)}"></iframe><span class="tel-inicio" aria-hidden="true"></span></div></div>`
        : `<div class="disp lap"><div class="lap-tapa"><div class="lap-pantalla"><div class="lap-barra" aria-hidden="true"></div><iframe title="${titulo}" src="${fuente(tipo)}"></iframe></div><span class="muesca" aria-hidden="true"></span></div><div class="lap-base" aria-hidden="true"><span class="ranura"></span></div></div>`;
      escala();
      if (animar && !quieto) $("caja").animate([{ opacity: 0, transform: "translateY(18px) scale(.97)" }, { opacity: 1, transform: "none" }], { duration: 520, easing: "cubic-bezier(.16,1,.3,1)" });
    }
    addEventListener("message", e => {
      const m = e.data;
      if (!m || m.nw !== "marco" || typeof m.q !== "string") return;
      q = m.q;
      history.replaceState(null, "", q ? "?" + q : location.pathname);
      completa();
    });
    addEventListener("resize", escala);
    completa();
    poner(aparato, false);
  }

  window.NW_APARATO = { marco: enMarco ? marco : null, enMarco, escenario, prefijo, avisar, cabeceraApp, montar };
})();
