/**
 * «Cultivo una rosa blanca» (Martí) en el navegador: los mismos cálculos que el
 * programa del vídeo (tools/comerciales/poemas/rosa.py), letra por letra. Al
 * cambiar uno, cambiar el otro y comparar los cuadros
 * (tools/comerciales/poemas/compara.mjs).
 */
import { azar, degradado, escribe, resplandor, resto, type Dibujo } from "./comun";

export const ANCHO = 56;
export const ALTO = 26;
export const CX = 28;
export const CY = 15;

/** Lo abierta que está la rosa: de 0 a 1. */
export function abre(t: number): number {
  const k = Math.min(1, t / 0.85);
  return k * k * (3 - 2 * k);
}

/** La flor; "" fuera de ella. */
export function flor(x: number, y: number, t: number): string {
  const a = abre(t);
  const dx = (x - CX) / 2;
  const dy = (y - CY) / (1.3 - 0.3 * a);
  const r = Math.hypot(dx, dy), giro = Math.atan2(dy, dx);
  if (r < 0.8) return "@";
  for (let capa = 0; capa < 3; capa++) {
    const e = Math.min(1, Math.max(0, (a - 0.2 * capa) / 0.5));
    const radio = 1 + 1.45 * capa * e * e * (3 - 2 * e);
    const ola = Math.abs(Math.sin((2 + capa) * giro + capa + a));
    const borde = radio * (1 + 0.24 * ola);
    if (Math.abs(r - borde) < 0.38) {
      const lado = resto(Math.floor(giro / Math.PI * 4 + 0.5), 4);
      if (lado === 0) return dx > 0 ? ")" : "(";
      return "/-\\"[lado - 1];
    }
    if (r < borde) return r < borde - 1.1 ? " " : ".";
  }
  return "";
}

/** El tallo y sus dos hojas; "" fuera de ellos. */
export function tallo(x: number, y: number): string {
  const sx = CX + Math.floor(0.8 * Math.sin((y - CY) * 0.5));
  if (x === sx) return "|";
  for (const [ly, lado] of [[22, -1], [24, 1]]) {
    const u = (x - sx) * lado / 9;
    const v = y - ly + 1.5 * u;
    const ancho = 0 < u && u < 1 ? 1.1 * Math.sin(Math.PI * u) : 0;
    if (Math.abs(v) < ancho) return Math.abs(v) < 0.3 ? "~" : "=";
  }
  const espina = sx + resto(y, 2) * 2 - 1;
  if (resto(y - CY, 3) === 1 && x === espina) return x < sx ? "<" : ">";
  return "";
}

function jardin(x: number, y: number, t: number): string {
  const brillo = azar(x, y);
  if (brillo > 0.965) {
    const guino = Math.sin(t * 40 + brillo * 99);
    return "*+."[(guino < 0.5 ? 1 : 0) + (guino < -0.5 ? 1 : 0)];
  }
  return " ";
}

/** Todo el dibujo en el instante t, fila por fila, con el poema escribiéndose. */
export function cuadro(t: number, poema: string[]): string[] {
  const filas: string[] = [];
  for (let y = 0; y < ALTO; y++) {
    let fila = "";
    for (let x = 0; x < ANCHO; x++) {
      let letra = flor(x, y, t);
      if (!letra && y > CY) letra = tallo(x, y);
      fila += letra || jardin(x, y, t);
    }
    filas.push(fila);
  }
  return escribe(filas, t, poema, 1, 2.2, ANCHO);
}

// ── para la página: el fondo y los colores del vídeo (poema.py, colores_rosa y fondo_rosa) ──
export const dibujo: Dibujo = {
  ANCHO, ALTO, FILA_POEMA: 1, PASO: 2.2, SEGUNDOS: 52, cuadro, base: "#120c1e",
  fondo(g, t, w, h, cw, ch) {
    g.fillStyle = degradado(g, h, ALTO, [[0, [18, 12, 30]], [8, [22, 22, 40]], [20, [14, 40, 34]], [ALTO, [10, 26, 24]]]);
    g.fillRect(0, 0, w, h);
    const a = abre(t);
    resplandor(g, (CX + 0.5) * cw, (CY + 0.5) * ch, cw * 18 * (0.55 + 0.45 * a), [255, 232, 226], 0.43 * (0.45 + 0.55 * a));
  },
  color(t) {
    return (x, y, c, verso) => {
      if (verso) return c > "ÿ" ? [255, 208, 218] : [255, 250, 242];
      if (flor(x, y, t)) return c === "@" ? [255, 226, 186] : c === "." ? [214, 196, 200] : [255, 253, 248];
      if (y > CY && tallo(x, y))
        return c === "|" ? [104, 164, 104] : c === "~" ? [156, 206, 132] : c === "=" ? [74, 140, 86] : [178, 138, 100];
      return c === "*" ? [246, 238, 170] : c === "+" ? [190, 204, 146] : [122, 146, 124];
    };
  },
};
