/**
 * Lo que comparten los gemelos en TypeScript de los programas de los poemas
 * (tools/comerciales/poemas/<id>.py): el azar fijo por casilla, el poema que
 * se escribe solo y la forma de un dibujo para la página (sus cálculos, su
 * fondo y sus colores). Los cálculos tienen que dar las mismas letras que el
 * programa de Python; los colores sólo se parecen a los del vídeo.
 */
export type Color = [number, number, number];

export const mezcla = (a: Color, b: Color, k: number): Color =>
  [0, 1, 2].map((i) => Math.round(a[i] + (b[i] - a[i]) * k)) as Color;
export const css = (c: Color) => `rgb(${c[0]},${c[1]},${c[2]})`;

/** Un número fijo, de 0 a 1, para cada casilla. */
export function azar(x: number, y: number): number {
  let n = (Math.imul(x, 374761393) + Math.imul(y, 668265263)) >>> 0;
  n = Math.imul(n ^ (n >>> 13), 1274126177) >>> 0;
  return ((n ^ (n >>> 16)) >>> 0) / 0xffffffff;
}

/** Cuántas casillas ocupa un texto: un kanji o un kana, dos. */
export const casillas = (s: string) => [...s].reduce((n, c) => n + (c > "ÿ" ? 2 : 1), 0);

/** El resto de una división, siempre positivo, como `%` en Python. */
export const resto = (a: number, n: number) => ((a % n) + n) % n;

/**
 * El poema se escribe solo, letra por letra, centrado y con un hueco a cada
 * lado, desde la fila `fila0`; `paso` es lo rápido que se escribe.
 */
export function escribe(filas: string[], t: number, poema: string[], fila0: number, paso: number, ancho: number): string[] {
  let letras = Math.trunc(t * paso * poema.reduce((n, v) => n + [...v].length, 0));
  poema.forEach((verso, i) => {
    const visto = [...verso].slice(0, Math.max(0, letras)).join("");
    letras -= [...verso].length;
    const x = Math.floor((ancho - casillas(verso)) / 2) - 1;
    const fila = filas[fila0 + i];
    filas[fila0 + i] = fila.slice(0, x) + " " + visto + " " + fila.slice(x + casillas(visto) + 2);
  });
  return filas;
}

/** Un dibujo para la página: sus cálculos (los del programa de Python) y cómo pintarlo. */
export type Dibujo = {
  ANCHO: number;
  ALTO: number;
  /** La fila del primer verso. */
  FILA_POEMA: number;
  /** Lo rápido que se escribe el poema (el número de `escribe` en el programa). */
  PASO: number;
  /** Lo que dura la animación, como en el vídeo. */
  SEGUNDOS: number;
  /** Todo el dibujo en el instante t (de 0 a 1), fila por fila, con el poema escribiéndose. */
  cuadro: (t: number, poema: string[]) => string[];
  /** El fondo del lienzo (w x h, casillas de cw x ch). */
  fondo: (g: CanvasRenderingContext2D, t: number, w: number, h: number, cw: number, ch: number) => void;
  /** El color de cada letra en el instante t; `verso`: si es del poema. */
  color: (t: number) => (x: number, y: number, c: string, verso: boolean) => Color;
  /** El color de fondo mientras carga. */
  base: string;
};

/** Un degradado de arriba abajo con paradas en filas del dibujo. */
export function degradado(g: CanvasRenderingContext2D, h: number, alto: number, paradas: [number, Color][]) {
  const f = g.createLinearGradient(0, 0, 0, h);
  for (const [fila, c] of paradas) f.addColorStop(Math.min(1, Math.max(0, fila / alto)), css(c));
  return f;
}

/** Una mancha suave de luz. */
export function resplandor(g: CanvasRenderingContext2D, cx: number, cy: number, radio: number, color: Color, fuerza: number) {
  const luz = g.createRadialGradient(cx, cy, 0, cx, cy, radio);
  const [r, v, a] = color;
  luz.addColorStop(0, `rgba(${r},${v},${a},${fuerza})`);
  luz.addColorStop(0.5, `rgba(${r},${v},${a},${fuerza * 0.2})`);
  luz.addColorStop(1, `rgba(${r},${v},${a},0)`);
  g.fillStyle = luz;
  g.fillRect(cx - radio, cy - radio, radio * 2, radio * 2);
}
