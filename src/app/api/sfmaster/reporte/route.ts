import { ayotl } from "@/lib/supabase-servidor";

export const dynamic = "force-dynamic";

/**
 * Reportes de preguntas de la app SF Master (~/Documents/sf-master): el botón «Reportar esta pregunta»
 * manda aquí el id de la pregunta, el motivo elegido y un comentario opcional, y se guardan en
 * `ayotl.sfmaster_reportes` (migración 20261231010000_ayotl_sfmaster_reportes.sql, con las consultas).
 *
 * La app no tiene cuentas: no llega nombre, correo ni identificador del aparato, y aquí no se guarda la
 * IP (sólo se mira para frenar a quien manda decenas). El país lo pone Cloudflare.
 *
 * La app llama desde un WebView (`https://localhost` en Android, `capacitor://localhost` en iOS) con
 * `mode: "no-cors"` y cuerpo de texto, así que no hay preflight ni cabeceras CORS que contestar.
 * Siempre contesta 204, pase lo que pase: a quien prueba a mano no le dice qué se aceptó.
 */

const MOTIVOS = new Set(["respuesta", "confusa", "desactualizada", "redaccion", "traduccion", "otro"]);
const PLATAFORMAS = new Set(["android", "ios", "web"]);

// Tope por IP: 12 reportes por hora. Vive en memoria; si el servidor reinicia, se olvida, y no pasa nada.
const TOPE = 12;
const VENTANA = 60 * 60 * 1000;
const vistos = new Map<string, number[]>();
function frenado(ip: string | null): boolean {
  if (!ip) return false;
  const ahora = Date.now();
  const marcas = (vistos.get(ip) ?? []).filter((t) => ahora - t < VENTANA);
  if (marcas.length >= TOPE) { vistos.set(ip, marcas); return true; }
  marcas.push(ahora);
  vistos.set(ip, marcas);
  if (vistos.size > 5000) for (const [k, v] of vistos) if (!v.some((t) => ahora - t < VENTANA)) vistos.delete(k);
  return false;
}

const nada = () => new Response(null, { status: 204 });
const corto = (v: unknown, max: number) => (typeof v === "string" && v.length >= 1 && v.length <= max && /^[\w .'-]+$/.test(v) ? v : null);

export async function POST(req: Request) {
  const ip = req.headers.get("cf-connecting-ip") || req.headers.get("x-forwarded-for")?.split(",")[0].trim() || null;
  const texto = await req.text().catch(() => "");
  if (!texto || texto.length > 2000) return nada();
  let c: Record<string, unknown>;
  try { c = JSON.parse(texto); } catch { return nada(); }
  if (!c || typeof c !== "object") return nada();

  const pregunta = typeof c.p === "string" && /^[a-z]{3}-[a-z]{3}-[0-9]{4}$/.test(c.p) ? c.p : null;
  const motivo = typeof c.m === "string" && MOTIVOS.has(c.m) ? c.m : null;
  const versionApp = corto(c.v, 20);
  const versionContenido = corto(c.k, 20);
  const idioma = typeof c.i === "string" && /^[a-z]{2}$/.test(c.i) ? c.i : null;
  const plataforma = typeof c.o === "string" && PLATAFORMAS.has(c.o) ? c.o : null;
  if (!pregunta || !motivo || !versionApp || !versionContenido || !idioma || !plataforma) return nada();
  if (frenado(ip)) return nada();

  // El comentario es texto libre de quien reporta: se recorta y se le quitan los caracteres de control.
  let comentario: string | null = null;
  if (typeof c.c === "string") {
    const limpio = c.c.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, "").trim().slice(0, 500);
    comentario = limpio || null;
  }
  const pais = (req.headers.get("cf-ipcountry") ?? "").toUpperCase();

  const base = ayotl();
  if (!base) return nada();
  const { error } = await base.from("sfmaster_reportes").insert({
    pregunta, motivo, comentario, version_app: versionApp, version_contenido: versionContenido, idioma, plataforma,
    pais: /^[A-Z0-9]{2}$/.test(pais) ? pais : "XX",
  });
  // Si la migración aún no está aplicada, falla en silencio.
  if (error) console.warn("sfmaster reporte:", error.message);
  return nada();
}
