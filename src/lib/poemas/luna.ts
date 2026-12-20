/**
 * «Luna de otoño» en el navegador: los mismos cálculos que el programa del
 * vídeo (tools/comerciales/poemas/luna.py), letra por letra. La página lo
 * pinta en un lienzo; el código que se enseña y se copia es el de Python.
 * `tools/comerciales/poemas/exportar.py` comprueba que los dos dibujan igual.
 */
export const ANCHO = 56;
export const ALTO = 26;
export const AGUA = 20;
export const TONOS = " .:-=+*#%@";
/** La fila del primer verso. */
export const FILA_POEMA = 13;

/** Un número fijo, de 0 a 1, para cada casilla. */
export function azar(x: number, y: number): number {
  let n = (Math.imul(x, 374761393) + Math.imul(y, 668265263)) >>> 0;
  n = Math.imul(n ^ (n >>> 13), 1274126177) >>> 0;
  return ((n ^ (n >>> 16)) >>> 0) / 0xffffffff;
}

/** La luna cruza el cielo: t va de 0 a 1. */
export function luna(t: number): [number, number] {
  return [9 + 38 * t, 8 - 3.5 * Math.sin(Math.PI * t)];
}

function cielo(x: number, y: number, t: number): string {
  const [lx, ly] = luna(t);
  const d = Math.hypot((x - lx) / 2, y - ly);
  if (d < 4) {
    const mar = azar(Math.floor(x / 4), Math.floor(y / 2)) > 0.62 ? 1 : 0;
    const luz = 1 - 0.3 * mar - 0.25 * (d / 4) ** 3;
    return TONOS[Math.round(luz * 9)];
  }
  if (d < 5.5 && azar(x, y) > 0.55) return ".";
  const noche = 1 - Math.max(0, t - 0.8) * 5;
  const brillo = azar(x, y);
  if (brillo > 1 - 0.07 * noche) {
    const guino = Math.sin(t * 50 + brillo * 99);
    return "*+."[(guino < 0.5 ? 1 : 0) + (guino < -0.5 ? 1 : 0)];
  }
  return " ";
}

function estanque(x: number, y: number, t: number): string {
  const [lx] = luna(t);
  const onda = Math.sin(x * 0.6 + y * 2 + t * 70);
  const camino = 1.5 + (y - AGUA) * 1.6;
  if (Math.abs(x - lx + 2 * onda) < camino) return onda > 0 ? "=" : "~";
  return "-  ~"[(onda > -0.9 ? 1 : 0) + (onda > 0.8 ? 2 : 0)];
}

function orilla(x: number): string {
  const junco = azar(x, 7);
  return "_,|"[(junco > 0.75 ? 1 : 0) + (junco > 0.9 ? 1 : 0)];
}

/** Cuántas casillas ocupa un texto: un kanji o un kana, dos. */
export const casillas = (s: string) => [...s].reduce((n, c) => n + (c > "ÿ" ? 2 : 1), 0);

/** Todo el dibujo en el instante t, fila por fila, con el poema escribiéndose. */
export function cuadro(t: number, poema: string[]): string[] {
  const filas: string[] = [];
  for (let y = 0; y < ALTO; y++) {
    let fila = "";
    for (let x = 0; x < ANCHO; x++) fila += y < AGUA - 1 ? cielo(x, y, t) : y === AGUA - 1 ? orilla(x) : estanque(x, y, t);
    filas.push(fila);
  }
  let letras = Math.trunc(t * 2.4 * poema.reduce((n, v) => n + v.length, 0));
  poema.forEach((verso, i) => {
    const visto = verso.slice(0, Math.max(0, letras));
    letras -= verso.length;
    const x = Math.floor((ANCHO - casillas(verso)) / 2) - 1;
    const fila = filas[FILA_POEMA + i];
    filas[FILA_POEMA + i] = fila.slice(0, x) + " " + visto + " " + fila.slice(x + casillas(visto) + 2);
  });
  return filas;
}
