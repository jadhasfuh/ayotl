import contenido from "@/content/poemas.json";
import type { Tramo } from "@/lib/aprende/resaltar";
import type { Idioma } from "@/lib/idioma";

/**
 * «Poemas en ASCII»: un poema corto dibujado con letras por un programa de
 * Python, que es el que se ve en el vídeo. `src/content/poemas.json` lo deja
 * tools/comerciales/poemas/exportar.py con el mismo código que sale en
 * pantalla; el dibujo de la página lo hace su gemelo de lib/poemas/<id>.ts.
 */
export type Poema = {
  id: string;
  titulo: Record<Idioma, string>;
  autor: string;
  /** El poema en su lengua, verso por verso; `lengua`: la suya («ja» si no se dice). */
  original: string[];
  lengua?: "ja" | "es";
  /** Cómo se lee el original, si está en japonés. */
  lectura: string;
  resumen: Record<Idioma, string>;
  intro: Record<Idioma, string>;
  version: Record<Idioma, string>;
  correr: Record<Idioma, string>;
  musica: Record<Idioma, string>;
  /** El poema tal como lo escribe el programa, fila por fila. */
  poema: Record<Idioma, string[]>;
  codigo: Record<Idioma, { archivo: string; texto: string; lineas: Tramo[][] }>;
  /** El id de YouTube por idioma y desde cuándo es público. */
  video: Partial<Record<Idioma, { id: string; desde: string }>>;
};

export const POEMAS = contenido as unknown as Poema[];

export const rutaPoema = (p: Poema, idioma: Idioma) =>
  `${idioma === "es" ? "/aprende" : "/en/learn"}/poemas/${p.id}`;

/** El id del vídeo en ese idioma, si ya es público (antes de esa hora es privado). */
export function videoDe(p: Poema, idioma: Idioma, ahora = Date.now()): string | null {
  const v = p.video?.[idioma];
  return v && Date.parse(v.desde) <= ahora ? v.id : null;
}
