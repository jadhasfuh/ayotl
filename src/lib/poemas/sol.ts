/**
 * «Mi año nuevo» (Issa) en el navegador: los mismos cálculos que el programa
 * del vídeo (tools/comerciales/poemas/sol.py), letra por letra. Al cambiar uno,
 * cambiar el otro y comparar los cuadros (tools/comerciales/poemas/compara.mjs).
 */
import { azar, degradado, escribe, mezcla, resplandor, resto, type Color, type Dibujo } from "./comun";

export const ANCHO = 56;
export const ALTO = 26;
export const PUEBLO = 21;
const TONOS = " .:-=+*#%@";
const PAPALOTE = [" /\\ ", "<##>", " \\/ "];

/** El primer sol del año sale tras el monte. */
export function sol(t: number): [number, number] {
  return [28, 22 - 10 * Math.sin(Math.PI / 2 * Math.min(1, t / 0.8))];
}

/** La fila de la cumbre en cada columna. */
export function monte(x: number): number {
  const pico = 6 * Math.exp(-(((x - 11) / 9) ** 2));
  const otro = 5 * Math.exp(-(((x - 46) / 8) ** 2));
  return 17.5 - pico - otro + 0.4 * Math.sin(x * 0.7);
}

function cielo(x: number, y: number, t: number): string {
  const [sx, sy] = sol(t);
  const dx = (x - sx) / 2, dy = y - sy;
  const d = Math.hypot(dx, dy);
  if (d < 3.5) return TONOS[Math.trunc(9.5 - 5 * (d / 3.5) ** 2)];
  const rayo = Math.sin(Math.atan2(dy, dx) * 9 + t * 4);
  if (d < 3.5 + 5 * t && rayo > 0.85) return "-\\|/"[resto(Math.floor(Math.atan2(dy, dx) / Math.PI * 4 + 0.5), 4)];
  const nube = Math.sin(x * 0.17 + y * 2.3 - t * 6);
  if (12 < y && y < 16 && nube + Math.sin(x * 0.07) > 1.4) return nube > 0.9 ? "~" : "-";
  const brillo = azar(x, y);
  if (brillo > 1 - 0.07 * Math.max(0, 1 - 2 * t)) {
    const guino = Math.sin(t * 50 + brillo * 99);
    return "*+."[(guino < 0.5 ? 1 : 0) + (guino < -0.5 ? 1 : 0)];
  }
  return " ";
}

function sierra(x: number, y: number): string {
  const alto = monte(x);
  if (y - alto < 1) {
    const cuesta = monte(x + 1) - monte(x - 1);
    if (Math.abs(cuesta) < 0.3) return "^";
    return cuesta < 0 ? "/" : "\\";
  }
  if (alto < 14 && y - alto < 2.5) return azar(x, y) > 0.5 ? ":" : ".";
  return azar(x, y) > 0.6 ? "^" : " ";
}

/** Cinco casas; al salir el sol, apagan la luz. "" donde no hay casa. */
export function pueblo(x: number, y: number, t: number): string {
  const casa = Math.floor(x / 11);
  const dx = x - 11 * casa - 5, techo = PUEBLO + (casa % 2);
  if (y === techo - 1 && Math.abs(dx) < 3) return "_";
  if (y < techo || Math.abs(dx) > 4) return "";
  if (y === techo) return Math.abs(dx) < 4 ? "=" : dx < 0 ? "/" : "\\";
  if (Math.abs(dx) > 2) return Math.abs(dx) === 3 ? "|" : "";
  if (y !== techo + 2 || Math.abs(dx) === 2) return " ";
  if (dx !== 0) return dx < 0 ? "[" : "]";
  return azar(casa, 3) > t * 1.6 ? "#" : " ";
}

/** Un papalote que sube con el día. */
export function vuelo(t: number): [number, number] {
  return [43 + 3 * Math.sin(t * 7), 22.5 - 15 * t];
}

/** Las casillas de la cola del papalote. */
function cola(t: number): [number, number][] {
  const [cx, cy] = vuelo(t);
  const x = Math.trunc(cx), y = Math.trunc(cy);
  const casillas: [number, number][] = [];
  for (let k = 1; k < 5; k++) {
    const fila = y + 1 + k;
    if (fila < PUEBLO - 1) casillas.push([x - Math.floor(k / 2) + Math.floor(Math.sin(t * 40 - k) + 0.5), fila]);
  }
  return casillas;
}

function vuela(filas: string[], t: number): string[] {
  if (t < 0.3) return filas;
  const [cx, cy] = vuelo(t);
  const x = Math.trunc(cx), y = Math.trunc(cy);
  PAPALOTE.forEach((trozo, i) => {
    const f = filas[y - 1 + i];
    filas[y - 1 + i] = f.slice(0, x - 1) + trozo + f.slice(x + 3);
  });
  for (const [c, fila] of cola(t)) filas[fila] = filas[fila].slice(0, c) + "~" + filas[fila].slice(c + 1);
  return filas;
}

/** Todo el dibujo en el instante t, fila por fila, con el poema escribiéndose. */
export function cuadro(t: number, poema: string[]): string[] {
  const filas: string[] = [];
  for (let y = 0; y < ALTO; y++) {
    let fila = "";
    for (let x = 0; x < ANCHO; x++) {
      const casa = y >= PUEBLO - 1 ? pueblo(x, y, t) : "";
      fila += casa ? casa : y >= monte(x) ? sierra(x, y) : cielo(x, y, t);
    }
    filas.push(fila);
  }
  return escribe(vuela(filas, t), t, poema, 2, 2.4, ANCHO);
}

// ── para la página: el fondo y los colores del vídeo (poema.py, colores_sol y fondo_sol) ──
const BLANCO: Color = [255, 255, 255];
const dia = (t: number) => Math.min(1, t / 0.9);
/** Un color que va cambiando con el día: [k, color] en orden. */
function porDia(k: number, claves: [number, Color][]): Color {
  for (let i = 0; i < claves.length - 1; i++) {
    const [k0, c0] = claves[i], [k1, c1] = claves[i + 1];
    if (k <= k1) return mezcla(c0, c1, Math.max(0, (k - k0) / (k1 - k0)));
  }
  return claves[claves.length - 1][1];
}

export const dibujo: Dibujo = {
  ANCHO, ALTO, FILA_POEMA: 2, PASO: 2.4, SEGUNDOS: 56, cuadro, base: "#06081a",
  fondo(g, t, w, h, cw, ch) {
    const k = dia(t);
    g.fillStyle = degradado(g, h, ALTO, [
      [0, porDia(k, [[0, [6, 8, 26]], [0.45, [24, 30, 80]], [1, [30, 60, 128]]])],
      [6, porDia(k, [[0, [20, 18, 52]], [0.45, [120, 76, 120]], [1, [150, 178, 224]]])],
      [17, porDia(k, [[0, [40, 28, 66]], [0.45, [240, 132, 86]], [1, [255, 206, 150]]])],
      [18, porDia(k, [[0, [10, 10, 24]], [1, [40, 36, 60]]])],
    ]);
    g.fillRect(0, 0, w, h);
    const [sx, sy] = sol(t);
    resplandor(g, (sx + 0.5) * cw, (sy + 0.5) * ch, cw * 20, [255, 196, 120], 0.47);
    // la sierra, en silueta; las casas, un poco más claras
    g.fillStyle = `rgb(${mezcla([14, 14, 38], [56, 54, 100], k).join(",")})`;
    g.beginPath();
    g.moveTo(0, (monte(0) + 0.5) * ch);
    for (let x = 0; x < ANCHO; x++) g.lineTo((x + 0.5) * cw, (monte(x) + 0.5) * ch);
    g.lineTo(w, (monte(ANCHO - 1) + 0.5) * ch);
    g.lineTo(w, h);
    g.lineTo(0, h);
    g.fill();
    const pared = mezcla([36, 28, 40], [104, 78, 70], k), techo = mezcla([26, 26, 48], [70, 66, 104], k);
    for (let casa = 0; casa < 5; casa++) {
      const x = 11 * casa + 5, y = PUEBLO + (casa % 2);
      g.fillStyle = `rgb(${pared.join(",")})`;
      g.fillRect((x - 3) * cw, (y + 1) * ch, 7 * cw, h - (y + 1) * ch);
      g.fillStyle = `rgb(${techo.join(",")})`;
      g.beginPath();
      g.moveTo((x - 4) * cw, (y + 1) * ch);
      g.lineTo((x - 2.5) * cw, (y - 0.3) * ch);
      g.lineTo((x + 3.5) * cw, (y - 0.3) * ch);
      g.lineTo((x + 5) * cw, (y + 1) * ch);
      g.fill();
    }
  },
  color(t) {
    const k = dia(t);
    const [sx, sy] = sol(t);
    const [vx, vy] = vuelo(t);
    const px = Math.trunc(vx), py = Math.trunc(vy);
    const enCola = new Set(t >= 0.3 ? cola(t).map(([x, y]) => `${x},${y}`) : []);
    return (x, y, c, verso) => {
      if (verso) return c > "ÿ" ? [255, 196, 140] : BLANCO;
      if (t >= 0.3 && py - 1 <= y && y <= py + 1 && px - 1 <= x && x <= px + 2 && c !== " ")
        return c === "#" ? [232, 58, 66] : [255, 236, 214];
      if (enCola.has(`${x},${y}`) && c === "~") return [255, 128, 112];
      if (y >= PUEBLO - 1 && pueblo(x, y, t)) {
        if (c === "#") return [255, 206, 96];
        if (c === "[" || c === "]") return mezcla([120, 96, 80], [170, 130, 100], k);
        if (c === "|") return mezcla([104, 84, 76], [176, 136, 108], k);
        return mezcla([96, 98, 140], [176, 150, 160], k);
      }
      if (y >= monte(x)) {
        if (c === "^" && y - monte(x) >= 1) return mezcla([34, 54, 64], [62, 104, 92], k);
        if (c === ":" || c === ".") return mezcla([150, 150, 196], [255, 214, 206], k);
        return mezcla([96, 92, 150], [255, 176, 150], k);
      }
      const d = Math.hypot((x - sx) / 2, y - sy);
      if (d < 3.5) return mezcla([255, 96, 54], [255, 250, 222], (TONOS.indexOf(c) - 4) / 5);
      if (d < 3.5 + 5 * t && "-\\|/".includes(c)) return mezcla([255, 226, 150], [236, 150, 96], (d - 3.5) / 5);
      if (c === "~" || c === "-") return mezcla([98, 92, 156], [255, 180, 156], k);
      return c === "*" ? BLANCO : c === "+" ? [186, 198, 232] : [120, 132, 170];
    };
  },
};
