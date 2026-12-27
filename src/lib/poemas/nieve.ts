/**
 * «Primera nevada» (Bashō) en el navegador: los mismos cálculos que el programa
 * del vídeo (tools/comerciales/poemas/nieve.py), letra por letra. Al cambiar
 * uno, cambiar el otro y comparar los cuadros (tools/comerciales/poemas/compara.mjs).
 */
import { azar, degradado, escribe, mezcla, resto, type Color, type Dibujo } from "./comun";

export const ANCHO = 56;
export const ALTO = 26;
const RAIZ = 23;
/** Cada hoja: dónde nace, cuánto mide, hacia dónde se inclina y de qué lado cae. */
const HOJAS: [number, number, number, number][] = [[-1, 9, -0.3, -1], [0, 11, -0.1, -1], [1, 10, 0.2, 1], [2, 8, 0.4, 1],
  [-2, 7, -0.5, -1], [0, 12, 0.1, 1]];
const FLORES: [number, number, number][] = [[0, 12, -0.08], [1, 13, 0.12]];

/** La nieve que ya cayó: de 0 a 1. */
export function peso(t: number): number {
  const k = Math.min(1, t / 0.9);
  return k * k * (3 - 2 * k);
}

/** Los copos bajan, cada columna a su paso. */
function cielo(x: number, y: number, t: number): string {
  const caida = t * (40 + 25 * azar(x, 9));
  const copo = azar(x, Math.floor(y - caida));
  const fuerza = Math.max(0, Math.sin(Math.PI * Math.min(1, t * 1.15)));
  if (copo > 1 - 0.02 - 0.06 * fuerza) return copo > 0.985 ? "*" : ".";
  return " ";
}

/** La nieve del suelo, cada vez más alta; "" encima de ella. */
export function suelo(x: number, y: number, t: number): string {
  const ola = 1 + Math.sin(x * 0.3) / 8 + Math.sin(x * 0.9) / 12;
  const alto = (0.6 + 1.8 * peso(t)) * ola;
  if (y < ALTO - alto) return "";
  return y < ALTO - alto + 1 ? "_" : ":";
}

/** Una hoja (o un tallo) que se dobla, sobre una rejilla de letras. */
function traza(filas: string[][], x: number, y: number, largo: number, giro: number, curva: number, blanco: number): [number, number] {
  for (let paso = 0; paso < Math.trunc(largo * 4); paso++) {
    const s = paso / (largo * 4);
    const angulo = giro + curva * s * s;
    const dx = 2 * Math.sin(angulo), dy = -Math.cos(angulo);
    x = x + dx / 4;
    y = y + dy / 4;
    const cx = Math.floor(x + 0.5), cy = Math.floor(y + 0.5);
    filas[cy][cx] = "-\\|/"[resto(Math.floor(Math.atan2(dy, dx) / Math.PI * 4 + 0.5), 4)];
    const arriba = filas[cy - 1];
    if (" .*".includes(arriba[cx]) && azar(cx, cy) < blanco * s) arriba[cx] = ",";
  }
  return [x, y];
}

/** Las hojas se doblan con el peso de la nieve. */
export function narciso(filas: string[][], t: number): string[][] {
  const curva = 0.2 + 1.5 * peso(t), blanco = peso(t);
  for (const [base, largo, giro, cae] of HOJAS) traza(filas, 28 + base, RAIZ, largo, giro, cae * curva, blanco);
  for (const [base, largo, giro] of FLORES) {
    const [x, y] = traza(filas, 28 + base, RAIZ, largo, giro, giro * 4 * curva, blanco);
    const cx = Math.floor(x + 0.5), cy = Math.floor(y + 0.5);
    filas[cy].splice(cx - 1, 3, "*", "o", "*");
  }
  return filas;
}

/** Todo el dibujo en el instante t, fila por fila, con el poema escribiéndose. */
export function cuadro(t: number, poema: string[]): string[] {
  const filas: string[][] = [];
  for (let y = 0; y < ALTO; y++) {
    const fila: string[] = [];
    for (let x = 0; x < ANCHO; x++) fila.push(suelo(x, y, t) || cielo(x, y, t));
    filas.push(fila);
  }
  return escribe(narciso(filas, t).map((f) => f.join("")), t, poema, 2, 2.4, ANCHO);
}

// ── para la página: el fondo y los colores del vídeo (poema.py, colores_nieve y fondo_nieve) ──
export const dibujo: Dibujo = {
  ANCHO, ALTO, FILA_POEMA: 2, PASO: 2.4, SEGUNDOS: 52, cuadro, base: "#121828",
  fondo(g, t, w, h, cw, ch) {
    const claro = Math.max(0, t - 0.75) * 4;
    g.fillStyle = degradado(g, h, ALTO, [[0, mezcla([18, 24, 40], [40, 50, 72], claro)],
      [13, mezcla([34, 42, 62], [66, 78, 102], claro)], [ALTO, mezcla([54, 64, 86], [92, 104, 128], claro)]]);
    g.fillRect(0, 0, w, h);
    // el banco de nieve, debajo de sus letras
    g.fillStyle = `rgb(${mezcla([70, 80, 106], [112, 124, 150], peso(t)).join(",")})`;
    g.beginPath();
    g.moveTo(0, h);
    for (let x = 0; x < ANCHO; x++) {
      let y = 0;
      while (y < ALTO && !suelo(x, y, t)) y++;
      g.lineTo(x * cw, (y + 0.45) * ch);
      g.lineTo((x + 1) * cw, (y + 0.45) * ch);
    }
    g.lineTo(w, h);
    g.fill();
  },
  color(t) {
    const planta = narciso(Array.from({ length: ALTO }, () => Array(ANCHO).fill(" ")), t);
    return (x, y, c, verso): Color => {
      if (verso) return c > "ÿ" ? [200, 222, 255] : [240, 246, 255];
      const p = planta[y]?.[x] ?? " ";
      if (p !== " " && c === p) {
        if (c === "o") return [255, 206, 84];
        if (c === "*" || c === ",") return [255, 255, 250];
        return mezcla([86, 150, 100], [112, 150, 120], peso(t));
      }
      if (suelo(x, y, t)) return c === "_" ? [230, 238, 250] : [178, 192, 216];
      return c === "*" ? [255, 255, 255] : [186, 200, 228];
    };
  },
};
