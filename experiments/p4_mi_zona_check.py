"""Verifica Mi zona en el navegador: sin scroll horizontal, botones ≥ 48 px, texto ≥ 16 px, sin errores.
Requiere el servidor: python -m uvicorn app.api:app --port 8000 . Uso: python experiments/p4_mi_zona_check.py"""
import json
from playwright.sync_api import sync_playwright
RES = {}
ERRS = []
JS = """() => {
  const botones = [...document.querySelectorAll('button')].filter(b => !b.disabled);
  const pequenos = botones.filter(b => b.getBoundingClientRect().height < 48).map(b => b.textContent.trim().slice(0,30));
  const textos = [...document.querySelectorAll('p,dd,dt,label,summary,strong,small,button')]
    .filter(e => e.offsetParent && e.textContent.trim())
    .map(e => ({t: e.textContent.trim().slice(0,40), fs: parseFloat(getComputedStyle(e).fontSize)}));
  const chicos = textos.filter(x => x.fs < 16 && !/^(\\d|—)/.test(x.t) && !x.t.includes('h') || (x.fs < 12));
  return {ancho_doc: document.documentElement.scrollWidth, ancho_vis: document.documentElement.clientWidth,
          botones_bajos: pequenos, textos_chicos: chicos.slice(0,8), n_botones: botones.length};
}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, nombre in [(375, 812, "telefono_375"), (1440, 900, "escritorio_1440")]:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.on("pageerror", lambda e: ERRS.append(f"{nombre}: {e}"))
        pg.on("console", lambda m: ERRS.append(f"{nombre}: {m.text}") if m.type == "error" else None)
        pg.goto("http://127.0.0.1:8000/mi-zona.html", wait_until="networkidle")
        pg.wait_for_selector("#tarjeta .nivel")
        RES[nombre] = pg.evaluate(JS)
        pg.screenshot(path=f"experiments/figs/aceptacion/mi-zona_{nombre}.png", full_page=True)
        pg.select_option("#distrito", "Yungay")
        pg.wait_for_timeout(300)
        RES[nombre]["cambio_distrito"] = pg.inner_text("#tarjeta .nivel strong")
        pg.close()
    b.close()
print(json.dumps(RES, ensure_ascii=False, indent=2))
print("errores de consola/página:", ERRS or "ninguno")
