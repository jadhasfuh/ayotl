"use client";

import { usePathname } from "next/navigation";
import { useEffect } from "react";

/**
 * Cuenta cada página vista en el contador de la casa (ayotl.dev/api/visita;
 * las consultas están en ayotl, supabase/migrations/20261021230000_ayotl_visitas.sql).
 * Hay una copia igual en ayotl, Daily Challenge, jlptest y Mercadito, y una en
 * JS suelto en public/visita.js de Daily para sus juegos extra: lo que se
 * cambie en una va a las demás.
 *
 * Sin cookies y sin nada que identifique a nadie: el navegador sólo recuerda
 * en localStorage el día de su última visita, para que el servidor cuente
 * visitantes además de páginas. Sólo cuenta en el dominio de producción (ni
 * local ni pruebas). `?nocontar` en cualquier dirección deja de contar ese
 * navegador en ese sitio, para no contarnos a nosotros; `?contar` lo deshace.
 *
 * `?o=` es la etiqueta de origen de los enlaces que ponemos nosotros (los de
 * los perfiles: `?o=tiktok`, `?o=ig`, `?o=yt`, `?o=fb`…; la lista que vale es
 * ETIQUETAS en la ruta de ayotl). TikTok e Instagram abren los enlaces sin
 * decir de dónde vienen y todo caía en «directo»; con la etiqueta, el contador
 * anota la red. Se lee una vez y se quita de la barra de direcciones, para que
 * nadie la copie ni la comparta con ella (las páginas ya declaran su dirección
 * canónica sin parámetros). Y la PRIMERA entrada de este navegador al sitio se
 * queda en localStorage (`visita.<sitio>.origen`: el dominio de origen o la
 * etiqueta, nada más), para que los eventos (jugar el reto en Daily, crear una
 * cuenta…) puedan decir de qué red llegó quien los hace, sin cuenta de por medio.
 */
const DESTINO = "https://ayotl.dev/api/visita";
let primera = true;

export function Visitas({ sitio, host, cookieApp }: {
  sitio: string;
  /** El dominio de producción: en cualquier otro no se cuenta. */
  host: string;
  /** Cookie que deja el sitio cuando se abre desde la app de Play (jlptest: «jlpt.app»). */
  cookieApp?: string;
}) {
  const ruta = usePathname();
  useEffect(() => { contar(sitio, host, cookieApp); }, [sitio, host, cookieApp, ruta]);
  return null;
}

/** La etiqueta `?o=` del enlace por el que se entró; la lee y la quita de la barra de direcciones. */
function etiquetaDeOrigen(): string {
  try {
    const u = new URL(location.href);
    const o = u.searchParams.get("o");
    if (o === null) return "";
    u.searchParams.delete("o");
    window.history.replaceState(null, "", u.pathname + u.search + u.hash);
    return /^[a-z0-9]{1,12}$/i.test(o) ? o.toLowerCase() : "";
  } catch { return ""; }
}

function contar(sitio: string, host: string, cookieApp?: string) {
  // La etiqueta se quita de la dirección siempre (también en local y con `?nocontar`): no es de la página.
  const etiqueta = primera ? etiquetaDeOrigen() : "";
  if (location.hostname !== host || navigator.webdriver) return;
  const hoy = new Date().toLocaleDateString("en-CA", { timeZone: "America/Mexico_City" });
  // De dónde llegó, sólo el sitio (nunca la dirección completa) y sólo en la primera página.
  let origen = "";
  if (primera && document.referrer) {
    try {
      const u = new URL(document.referrer);
      origen = u.protocol === "android-app:" ? `android-app:${u.host}` : u.hostname;
    } catch { /* referencia rara: directo */ }
  }
  let nuevo = primera;
  try {
    const q = new URLSearchParams(location.search);
    if (q.has("nocontar")) localStorage.setItem("visita.no", "1");
    if (q.has("contar")) localStorage.removeItem("visita.no");
    if (localStorage.getItem("visita.no")) return;
    const ultima = localStorage.getItem(`visita.${sitio}`);
    nuevo = ultima !== hoy;
    if (nuevo) localStorage.setItem(`visita.${sitio}`, hoy);
    // La primera entrada de este navegador, una sola vez. Quien ya venía de antes de que esto
    // existiera queda como «antes»: de dónde llegó la primera vez ya no se puede saber.
    if (primera && !localStorage.getItem(`visita.${sitio}.origen`)) {
      localStorage.setItem(`visita.${sitio}.origen`, JSON.stringify(
        ultima ? { o: "antes", q: "", d: hoy } : { o: origen === location.hostname ? "" : origen, q: etiqueta, d: hoy }));
    }
  } catch { /* sin almacenamiento: la primera página de cada carga cuenta como visitante */ }
  const app = matchMedia("(display-mode: standalone)").matches
    || (!!cookieApp && document.cookie.split("; ").includes(`${cookieApp}=1`));
  const cuerpo = JSON.stringify({
    s: sitio, r: location.pathname, p: primera, o: origen, q: etiqueta, n: nuevo, a: app,
    m: matchMedia("(pointer: coarse)").matches, i: navigator.language,
  });
  primera = false;
  // Texto plano a propósito: así el beacon a otro dominio no necesita permiso previo (CORS).
  try {
    if (!navigator.sendBeacon(DESTINO, cuerpo)) void fetch(DESTINO, { method: "POST", body: cuerpo, keepalive: true, mode: "no-cors" });
  } catch { /* sin beacon: no se cuenta */ }
}
