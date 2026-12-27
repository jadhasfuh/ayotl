"use client";

import { useEffect, useRef } from "react";
import { casillas, css, escribe } from "@/lib/poemas/comun";
import { DIBUJOS } from "@/lib/poemas/dibujos";

const PAUSA = 4;       // el final se queda un momento antes de volver a empezar

/**
 * Un poema en ASCII corriendo en la página: el mismo dibujo del vídeo, letra
 * por letra en un lienzo (así un kanji ocupa justo dos casillas con cualquier
 * fuente). Diez cuadros por segundo. Con «reducir movimiento» se queda quieto
 * a media animación, con el poema entero.
 */
export function PoemaVivo({ id, poema, etiqueta }: { id: string; poema: string[]; etiqueta: string }) {
  const lienzo = useRef<HTMLCanvasElement>(null);
  const d = DIBUJOS[id];

  useEffect(() => {
    const el = lienzo.current;
    const g = el?.getContext("2d");
    if (!el || !g || !d) return;
    const quieto = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let cw = 8, ultimo = -1, cuadroPedido = 0;
    const inicio = performance.now();
    const vacias = () => Array.from({ length: d.ALTO }, () => " ".repeat(d.ANCHO));

    const medir = () => {
      const dpr = window.devicePixelRatio || 1;
      cw = Math.max(4, Math.floor((el.clientWidth * dpr) / d.ANCHO));
      el.width = cw * d.ANCHO;
      el.height = cw * 2 * d.ALTO;
      ultimo = -1;
    };

    const pintar = (t: number) => {
      const ch = cw * 2;
      d.fondo(g, t, el.width, el.height, cw, ch);
      g.font = `${Math.round(ch * 0.82)}px ui-monospace, "SF Mono", Menlo, Consolas, "Noto Sans Mono", monospace`;
      g.textAlign = "center";
      g.textBaseline = "middle";
      const color = d.color(t);
      // dónde va ya escrito el poema, para pintarlo de otro color (como pinta_arte en poema.py)
      const solo = escribe(vacias(), t, poema, d.FILA_POEMA, d.PASO, d.ANCHO);
      d.cuadro(t, poema).forEach((fila, y) => {
        const verso = solo[y].trim();
        const ini = solo[y].length - solo[y].trimStart().length;
        const fin = ini + casillas(verso);
        let x = 0;
        for (const c of fila) {
          const ancho = c > "ÿ" ? 2 : 1;
          if (c !== " ") {
            g.fillStyle = css(color(x, y, c, verso !== "" && x >= ini && x < fin));
            g.fillText(c, (x + ancho / 2) * cw, (y + 0.5) * ch);
          }
          x += ancho;
        }
      });
    };

    const paso = () => {
      const seg = ((performance.now() - inicio) / 1000) % (d.SEGUNDOS + PAUSA);
      const n = Math.min(Math.floor(seg * 10), d.SEGUNDOS * 10);
      if (n !== ultimo) { ultimo = n; pintar(n / (d.SEGUNDOS * 10)); }
      cuadroPedido = requestAnimationFrame(paso);
    };

    medir();
    const alCambiar = () => { medir(); if (quieto) pintar(0.5); };
    window.addEventListener("resize", alCambiar);
    if (quieto) pintar(0.5); else cuadroPedido = requestAnimationFrame(paso);
    return () => { cancelAnimationFrame(cuadroPedido); window.removeEventListener("resize", alCambiar); };
  }, [d, poema]);

  if (!d) return null;
  return (
    <canvas ref={lienzo} role="img" aria-label={etiqueta}
            style={{ display: "block", width: "100%", maxWidth: 560, aspectRatio: `${d.ANCHO} / ${d.ALTO * 2}`, borderRadius: 6, background: d.base, margin: "0 auto" }} />
  );
}
