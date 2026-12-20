"use client";

import { useEffect, useRef } from "react";
import { AGUA, ALTO, ANCHO, FILA_POEMA, TONOS, casillas, cuadro, luna } from "@/lib/poemas/luna";

const SEGUNDOS = 48;   // lo que dura la noche, como en el vídeo
const PAUSA = 4;       // el amanecer se queda un momento antes de volver a empezar

type Color = [number, number, number];
const mezcla = (a: Color, b: Color, k: number): Color => [0, 1, 2].map((i) => Math.round(a[i] + (b[i] - a[i]) * k)) as Color;
const css = (c: Color) => `rgb(${c[0]},${c[1]},${c[2]})`;
const CREMA: Color = [255, 244, 200];

/**
 * «Luna de otoño» corriendo en la página: el mismo dibujo del vídeo, letra por
 * letra en un lienzo (así un kanji ocupa justo dos casillas con cualquier
 * fuente). Diez cuadros por segundo. Con «reducir movimiento» se queda quieto
 * en media noche, con el poema entero.
 */
export function LunaViva({ poema, etiqueta }: { poema: string[]; etiqueta: string }) {
  const lienzo = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const el = lienzo.current;
    const g = el?.getContext("2d");
    if (!el || !g) return;
    const quieto = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let cw = 8, ultimo = -1, cuadroPedido = 0;
    const inicio = performance.now();

    const medir = () => {
      const dpr = window.devicePixelRatio || 1;
      cw = Math.max(4, Math.floor((el.clientWidth * dpr) / ANCHO));
      el.width = cw * ANCHO;
      el.height = cw * 2 * ALTO;
      ultimo = -1;
    };

    const pintar = (t: number) => {
      const ch = cw * 2, alba = Math.max(0, t - 0.8) * 5;
      const fondo = g.createLinearGradient(0, 0, 0, el.height);
      fondo.addColorStop(0, css(mezcla([5, 8, 22], [20, 28, 62], alba * 0.85)));
      fondo.addColorStop(1, css(mezcla([14, 22, 50], [92, 70, 86], alba * 0.85)));
      g.fillStyle = fondo;
      g.fillRect(0, 0, el.width, el.height);
      const [lx, ly] = luna(t);
      const cx = lx * cw, cy = (ly + 0.5) * ch, radio = cw * 17;
      const luz = g.createRadialGradient(cx, cy, 0, cx, cy, radio);
      luz.addColorStop(0, "rgba(255,240,196,0.34)");
      luz.addColorStop(0.5, "rgba(255,240,196,0.07)");
      luz.addColorStop(1, "rgba(255,240,196,0)");
      g.fillStyle = luz;
      g.fillRect(cx - radio, cy - radio, radio * 2, radio * 2);

      g.font = `${Math.round(ch * 0.82)}px ui-monospace, "SF Mono", Menlo, Consolas, "Noto Sans Mono", monospace`;
      g.textAlign = "center";
      g.textBaseline = "middle";
      const filas = cuadro(t, poema);
      filas.forEach((fila, y) => {
        const verso = poema[y - FILA_POEMA];
        const ini = verso ? Math.floor((ANCHO - casillas(verso)) / 2) : 0;
        const fin = verso ? ini + casillas(verso) : 0;
        let x = 0;
        for (const c of fila) {
          const ancho = c > "ÿ" ? 2 : 1;
          if (c !== " ") {
            let color: Color;
            if (verso && x >= ini && x < fin) color = c > "ÿ" ? [255, 214, 150] : [255, 255, 255];
            else if (y >= AGUA) color = c === "=" ? mezcla([236, 222, 170], [255, 230, 200], alba) : c === "~" ? [112, 152, 204] : [62, 92, 144];
            else if (y === AGUA - 1) color = mezcla([74, 104, 84], [120, 140, 110], alba);
            else {
              const d = Math.hypot((x - lx) / 2, y - ly);
              color = d < 4 ? mezcla([150, 136, 96], CREMA, Math.max(0, TONOS.indexOf(c)) / 9)
                : d < 5.5 ? [150, 142, 112]
                : c === "*" ? [255, 255, 255] : c === "+" ? [186, 198, 232] : [120, 132, 170];
            }
            g.fillStyle = css(color);
            g.fillText(c, (x + ancho / 2) * cw, (y + 0.5) * ch);
          }
          x += ancho;
        }
      });
    };

    const paso = () => {
      const seg = ((performance.now() - inicio) / 1000) % (SEGUNDOS + PAUSA);
      const n = Math.min(Math.floor(seg * 10), SEGUNDOS * 10);
      if (n !== ultimo) { ultimo = n; pintar(n / (SEGUNDOS * 10)); }
      cuadroPedido = requestAnimationFrame(paso);
    };

    medir();
    const alCambiar = () => { medir(); if (quieto) pintar(0.5); };
    window.addEventListener("resize", alCambiar);
    if (quieto) pintar(0.5); else cuadroPedido = requestAnimationFrame(paso);
    return () => { cancelAnimationFrame(cuadroPedido); window.removeEventListener("resize", alCambiar); };
  }, [poema]);

  return (
    <canvas ref={lienzo} role="img" aria-label={etiqueta}
            style={{ display: "block", width: "100%", maxWidth: 560, aspectRatio: `${ANCHO} / ${ALTO * 2}`, borderRadius: 6, background: "#050816", margin: "0 auto" }} />
  );
}
