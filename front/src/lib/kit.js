/* Puente con el kit de diseño (public/kit/, copiado de design-taste-frontend): el efecto de grano y los momentos
   se cargan como archivos sueltos, igual que en una página estática, y se montan sobre un nodo que React no toca
   por dentro. En modo estricto React monta, desmonta y vuelve a montar: el montaje se guarda en el nodo y solo se
   destruye cuando el nodo ya salió del documento. */
import { useEffect } from "react";

const KIT = import.meta.env.BASE_URL + "kit/";
const cargar = ruta => import(/* @vite-ignore */ KIT + ruta);

function alSalir(el, destruir) {
  return () => setTimeout(() => { if (!el.isConnected) destruir(); }, 0);
}

/* Un momento del kit: <div data-moment="counter-rolls" ref={ref} dangerouslySetInnerHTML=…> */
export function useMomento(ref) {
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    window.__momentsManual = true;
    if (!el.__momentP) el.__momentP = cargar("moments/moments.js").then(m => { delete el.__momentP; return m.mount(el); });
    return alSalir(el, () => Promise.resolve(el.__momentP).then(api => api?.destroy?.()));
  }, [ref]);
}

/* Un efecto del kit dentro de un nodo vacío (el lienzo queda debajo con z-index -1) */
export function useEfecto(ref, id, opciones) {
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (!el.__fxP) el.__fxP = cargar("effects/fx.js").then(m => m.mount(el, id, opciones));
    return alSalir(el, () => el.__fxP.then(c => c?.destroy?.()));
  }, [ref, id]);
}
