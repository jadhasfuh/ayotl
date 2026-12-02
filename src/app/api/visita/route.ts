import { ayotl } from "@/lib/supabase-servidor";

export const dynamic = "force-dynamic";

/**
 * Contador de visitas de toda la casa: ayotl.dev, Daily Challenge (con sus
 * juegos extra), jlptest y Mercadito mandan aquí un beacon por página vista
 * (`src/components/Visitas.tsx` en cada repo, `public/visita.js` en los juegos
 * de Daily) y aquí se suma uno en `ayotl.visitas` / `ayotl.visitantes`. Ver la
 * migración 20261021230000_ayotl_visitas.sql para las consultas. Los eventos
 * (`e`, sólo los de `EVENTOS`) van a `ayotl.eventos` (20261030190000_ayotl_eventos.sql).
 *
 * De qué red llegan los que juegan el reto de Daily (los que vuelven = reto − estreno):
 *   select origen, sum(veces) filter (where evento = 'reto') as retos,
 *          sum(veces) filter (where evento = 'estreno') as estrenos,
 *          sum(veces) filter (where evento = 'aviso') as avisos
 *     from ayotl.eventos where sitio = 'dc' and fecha >= current_date - 14 group by 1 order by 2 desc;
 *
 * Vive en ayotl.dev porque es el único sitio detrás de Cloudflare: el país lo
 * pone Cloudflare en `cf-ipcountry` y la IP no se mira para nada más que para
 * frenar a quien manda cientos. Nada de lo que llega se guarda tal cual: la
 * ruta se recorta y se le quitan los identificadores, y de dónde se llegó
 * queda sólo como sitio ('google', 'ayotl.dev'…).
 *
 * Los enlaces que ponemos nosotros en los perfiles llevan una etiqueta de origen
 * (`?o=tiktok`, `?o=ig`…, ver ETIQUETAS): TikTok e Instagram abren los enlaces
 * sin decir de dónde vienen y todo caía en «directo». El navegador la manda en
 * `q` y aquí manda sobre la referencia.
 *
 * Siempre contesta 204, pase lo que pase: el beacon no lee la respuesta y a
 * quien prueba a mano no le dice qué se aceptó.
 */

// Qué sitios puede anotar cada origen. Los juegos extra viven dentro de Daily.
const SITIOS: Record<string, string[]> = {
  "ayotl.dev": ["ayotl"],
  "dailychallenge.click": ["dc", "warzone", "kazan", "procesion", "zanei", "panpam"],
  // Kazan se juega en su subdominio desde el 24-oct-2026 (DC manda allá): sin esto no se contaba.
  "kazan.dailychallenge.click": ["kazan"],
  "jlptest.org": ["jlptest"],
  "mercadito.cx": ["mercadito"],
};
const EXTRAS = new Set(["warzone", "kazan", "procesion", "zanei", "panpam"]);

// Lo que se cuenta además de las páginas, por sitio: crear una cuenta en jlptest… Sólo cuántas veces
// por día, con el sitio del que llegó esa persona ese día y su país; nunca quién (ver la migración
// 20261030190000_ayotl_eventos.sql). Un evento que no esté aquí no se anota.
const EVENTOS: Record<string, string[]> = {
  jlptest: ["cuenta"],
  // Daily Challenge (2-dic-2026): de qué red llega quien JUEGA, no sólo quien entra. «reto» = jugó el reto
  // del día (una vez por día y jugador); «estreno» = es su primer día con partida (los que vuelven son
  // reto − estreno); «aviso» = activó los avisos push. El origen es el de la PRIMERA entrada de ese navegador.
  dc: ["reto", "estreno", "aviso"],
};

// Etiquetas de origen de nuestros enlaces (`?o=`): la clave es lo que va en el enlace, el valor es el
// origen que se anota, el mismo nombre que saldría por la referencia (así un enlace del perfil y una
// publicación compartida de la misma red suman juntos). Una etiqueta que no esté aquí no cuenta: nadie
// puede escribir lo que quiera en la columna de origen.
const ETIQUETAS: Record<string, string> = {
  tiktok: "tiktok", tt: "tiktok",
  ig: "instagram", instagram: "instagram",
  yt: "youtube", youtube: "youtube",
  fb: "facebook", facebook: "facebook",
  x: "x", tw: "x",
  wa: "whatsapp", whatsapp: "whatsapp",
  threads: "threads",
  qr: "qr",
  correo: "correo",
};

// Lo que no es una persona con un navegador (los que no corren JS ni llegan aquí).
const BOT = /bot\b|bot\/|crawl|spider|slurp|headless|lighthouse|pagespeed|preview|facebookexternalhit|whatsapp|telegram|curl|wget|python|node-fetch|undici|axios|go-http|java\//i;

// Los sitios de origen con varios dominios se juntan en uno.
const CONOCIDOS: [RegExp, string][] = [
  [/(^|\.)google\.[a-z.]+$|^com\.google\.android\.googlequicksearchbox$/, "google"],
  [/^com\.google\.android\.gm$/, "gmail"],
  [/(^|\.)bing\.com$/, "bing"],
  [/(^|\.)duckduckgo\.com$/, "duckduckgo"],
  [/(^|\.)yahoo\.[a-z.]+$/, "yahoo"],
  [/(^|\.)yandex\.[a-z.]+$/, "yandex"],
  [/(^|\.)ecosia\.org$/, "ecosia"],
  [/(^|\.)(facebook\.com|fb\.com|fb\.me)$|^com\.facebook\./, "facebook"],
  [/(^|\.)instagram\.com$|^com\.instagram\./, "instagram"],
  [/(^|\.)(t\.co|x\.com|twitter\.com)$/, "x"],
  [/(^|\.)(youtube\.com|youtu\.be)$|^com\.google\.android\.youtube$/, "youtube"],
  [/(^|\.)tiktok\.com$|^com\.zhiliaoapp\./, "tiktok"],
  [/(^|\.)reddit\.com$/, "reddit"],
  [/(^|\.)linkedin\.com$/, "linkedin"],
  [/(^|\.)whatsapp\.(com|net)$|^com\.whatsapp$/, "whatsapp"],
  [/(^|\.)chatgpt\.com$|(^|\.)openai\.com$/, "chatgpt"],
  [/(^|\.)perplexity\.ai$/, "perplexity"],
  [/(^|\.)play\.google\.com$|^com\.android\.vending$/, "google play"],
];

// Freno por IP en memoria: un humano no ve 120 páginas en 10 minutos.
const VENTANA_MS = 10 * 60_000;
const MAX_POR_VENTANA = 120;
const cuentas = new Map<string, { n: number; desde: number }>();

function frenado(ip: string | null): boolean {
  if (!ip) return false;
  const ahora = Date.now();
  if (cuentas.size > 5000) cuentas.clear();
  const c = cuentas.get(ip);
  if (!c || ahora - c.desde > VENTANA_MS) { cuentas.set(ip, { n: 1, desde: ahora }); return false; }
  return ++c.n > MAX_POR_VENTANA;
}

function hostDe(valor: string | null): string | null {
  if (!valor) return null;
  try { return new URL(valor).hostname.replace(/^www\./, ""); } catch { return null; }
}

/** La ruta sin consulta, sin barra final y sin nada que parezca un identificador o un token. */
function limpiarRuta(r: unknown): string | null {
  if (typeof r !== "string" || !r.startsWith("/")) return null;
  let ruta = r.split(/[?#]/)[0];
  try { ruta = decodeURIComponent(ruta); } catch { /* se queda codificada */ }
  const partes = ruta.split("/");
  for (let i = 1; i < partes.length; i++) {
    const p = partes[i];
    // La mesa de Mercadito lleva un token en la dirección.
    if (partes[i - 1] === "mesa" && p) partes[i] = ":token";
    else if (/^\d{6,}$/.test(p) || /^[0-9a-f]{8}-[0-9a-f-]{20,}$/i.test(p) || (p.length >= 16 && /\d/.test(p) && /^[\w-]+$/.test(p))) partes[i] = ":id";
  }
  ruta = partes.join("/");
  if (ruta.length > 1) ruta = ruta.replace(/\/+$/, "");
  // Ni los paneles ni la API: eso es Adrián trabajando, no visitas.
  if (/^\/(admin|api)(\/|$)/.test(ruta)) return null;
  return ruta.slice(0, 120) || "/";
}

/**
 * De dónde llegó: 'interno', 'directo', 'app', 'dc' (a un juego extra desde Daily) o el sitio.
 * Si el enlace traía etiqueta (`q`, de `?o=`), manda la etiqueta. 'antes' es lo que guarda el navegador
 * de quien ya visitaba el sitio antes de que se recordara la primera entrada (sólo llega en eventos).
 */
function origenDe(o: unknown, primera: boolean, app: boolean, host: string, sitio: string, q?: unknown): string {
  if (!primera) return "interno";
  const etiqueta = typeof q === "string" ? ETIQUETAS[q.toLowerCase()] : undefined;
  if (etiqueta) return etiqueta;
  if (typeof o !== "string" || !o) return app ? "app" : "directo";
  let h = o.toLowerCase();
  const desdeApp = h.startsWith("android-app:");
  if (desdeApp) h = h.slice("android-app:".length);
  h = h.replace(/^www\./, "").replace(/^m\./, "").slice(0, 100);
  if (h === host) return EXTRAS.has(sitio) ? "dc" : "interno";
  if (h === "dailychallenge.click" && EXTRAS.has(sitio)) return "dc";   // a Kazan, desde Daily
  for (const [re, nombre] of CONOCIDOS) if (re.test(h)) return nombre;
  // Una app de Android que no conocemos: si es la nuestra (TWA), 'app'.
  if (desdeApp) return app ? "app" : "otra app";
  return /^[a-z0-9.-]+$/.test(h) ? h.slice(0, 60) : "otro";
}

const nada = () => new Response(null, { status: 204 });

export async function POST(req: Request) {
  const host = hostDe(req.headers.get("origin")) ?? hostDe(req.headers.get("referer"));
  if (!host || !SITIOS[host]) return nada();
  if (BOT.test(req.headers.get("user-agent") ?? "")) return nada();
  const ip = req.headers.get("cf-connecting-ip") || req.headers.get("x-forwarded-for")?.split(",")[0].trim() || null;
  if (frenado(ip)) return nada();

  const texto = await req.text().catch(() => "");
  if (texto.length > 2000) return nada();
  let c: Record<string, unknown>;
  try { c = JSON.parse(texto); } catch { return nada(); }
  if (!c || typeof c !== "object") return nada();

  const sitio = typeof c.s === "string" && SITIOS[host].includes(c.s) ? c.s : null;
  const app = c.a === true;
  const pais = (req.headers.get("cf-ipcountry") ?? "").toUpperCase();
  const paisLimpio = /^[A-Z0-9]{2}$/.test(pais) ? pais : "XX";

  // Un evento («e»): de dónde llegó es la entrada de esa persona ese día, que guarda su navegador.
  if (typeof c.e === "string") {
    const evento = sitio && EVENTOS[sitio]?.includes(c.e) ? c.e : null;
    const base = ayotl();
    if (!sitio || !evento || !base) return nada();
    const { error } = await base.rpc("sumar_evento", {
      p_sitio: sitio, p_evento: evento, p_origen: origenDe(c.o, true, app, host, sitio, c.q), p_pais: paisLimpio, p_app: app,
    });
    if (error) console.warn("evento:", error.message);
    return nada();
  }

  const ruta = limpiarRuta(c.r);
  if (!sitio || !ruta) return nada();
  const primera = c.p === true;
  const idioma = typeof c.i === "string" ? c.i.toLowerCase().split("-")[0] : "";

  const base = ayotl();
  if (!base) return nada();
  const { error } = await base.rpc("sumar_visita", {
    p_sitio: sitio,
    p_ruta: ruta,
    p_origen: origenDe(c.o, primera, app, host, sitio, c.q),
    p_app: app,
    p_nuevo: c.n === true,
    p_pais: paisLimpio,
    p_idioma: /^[a-z]{2,3}$/.test(idioma) ? idioma : "?",
    p_movil: c.m === true,
  });
  // Si la migración aún no está aplicada, falla en silencio (como /api/practica de Daily).
  if (error) console.warn("visita:", error.message);
  return nada();
}
