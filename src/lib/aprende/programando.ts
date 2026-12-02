import parte1 from "@/content/programando-snake-1.json";
import parte2 from "@/content/programando-snake-2.json";
import type { Idioma } from "../idioma";
import { rutaCurso } from "./index";
import type { T, VideoLeccion } from "./tipos";

/**
 * El código de los vídeos largos de «Programando …», para copiarlo y jugarlo
 * (Adrián, 24-nov-2026). El JSON no se escribe a mano: lo deja
 * tools/comerciales/programando/exportar.py con el mismo código que se ve
 * escribirse en el vídeo; `junto` es ese código en un solo .html, que es lo
 * que corre en la página.
 */
export type Programando = {
  curso: string;            // de qué curso cuelga: /aprende/<curso>/codigo/<id>
  id: string;
  titulo: T;
  resumen: T;
  intro: T;
  archivo: string;          // cómo se llama «todo en uno»
  video: VideoLeccion | null;
  archivos: { nombre: string; texto: string }[];
  lineas: number;
  junto: string;
};

export const PROGRAMANDO: Programando[] = [
  {
    curso: "snake",
    id: "parte-1",
    titulo: { es: "Programando Snake, parte 1", en: "Coding Snake, part 1" },
    resumen: {
      es: `Las ${parte1.lineas} líneas del vídeo para copiarlas y jugarlas: un Snake en JavaScript, sin motor ni librerías, en cinco archivos.`,
      en: `The video's ${parte1.lineas} lines, to copy and play: a Snake in JavaScript, with no engine or libraries, in five files.`,
    },
    intro: {
      es: "Es el código del vídeo, tal cual: un Snake jugable en JavaScript, sin motor ni librerías. Los nombres y la lógica son los del [Snake de Daily Challenge](https://dailychallenge.click/juegos/snake). Lo que le falta (los mapas con muros, el bicho de premio, el hambre, el sonido y el servidor) es la [parte 2](/aprende/snake/codigo/parte-2).",
      en: "This is the video's code, as is: a playable Snake in JavaScript, with no engine or libraries. The names and the logic are those of [Daily Challenge's Snake](https://dailychallenge.click/juegos/snake). What's missing (the maps with walls, the bonus bug, the hunger, the sound and the server) is [part 2](/en/learn/snake/codigo/parte-2).",
    },
    archivo: "snake.html",
    video: { es: { id: "37O_Kdo0ebw", desde: "2026-11-29T18:00:00-06:00" }, en: { id: "R0ey0G_VfUI", desde: "2026-11-29T18:20:00-06:00" } },
    archivos: parte1.archivos,
    lineas: parte1.lineas,
    junto: parte1.junto,
  },
  {
    curso: "snake",
    id: "parte-2",
    titulo: { es: "Programando Snake, parte 2", en: "Coding Snake, part 2" },
    resumen: {
      es: `Las ${parte2.lineas} líneas del vídeo para copiarlas y jugarlas: el Snake de Daily Challenge, con mapas, semilla, bicho de premio, hambre, sonido y la partida que se vuelve a jugar, en nueve archivos.`,
      en: `The video's ${parte2.lineas} lines, to copy and play: Daily Challenge's Snake, with maps, a seed, a bonus bug, hunger, sound and the game that gets replayed, in nine files.`,
    },
    intro: {
      es: "Es el código del vídeo, tal cual: el de la [parte 1](/aprende/snake/codigo/parte-1) convertido en el [Snake de Daily Challenge](https://dailychallenge.click/juegos/snake), con los mismos nombres y la misma lógica. El mapa es de texto, con sus muros; el azar sale de una semilla, la fecha de hoy, así que hoy todas las partidas empiezan igual (y mañana, otra); cada día caen tres muros extra; cada cinco frutas sale un bicho de premio, y treinta segundos sin comer acaban la partida. Al chocar, `verifyRun` vuelve a jugar la partida con sus mismas teclas, como el servidor, y escribe el resultado en la consola del navegador.",
      en: "This is the video's code, as is: the one from [part 1](/en/learn/snake/codigo/parte-1) turned into [Daily Challenge's Snake](https://dailychallenge.click/juegos/snake), with the same names and the same logic. The map is text, with its walls; the randomness comes from a seed, today's date, so today every game starts the same (and tomorrow, another); every day three extra walls show up; every five fruits a bonus bug appears, and thirty seconds without eating end the game. When you crash, `verifyRun` replays the game with the very same keys, like the server, and writes the result to the browser's console.",
    },
    archivo: "snake-2.html",
    video: { es: { id: "FtoClcs76dA", desde: "2026-12-06T18:00:00-06:00" }, en: { id: "p-X5VCn5SPI", desde: "2026-12-06T18:20:00-06:00" } },
    archivos: parte2.archivos,
    lineas: parte2.lineas,
    junto: parte2.junto,
  },
];

export const programandoDe = (curso: string) => PROGRAMANDO.filter((p) => p.curso === curso);

/** /aprende/snake/codigo/parte-1 (y /en/learn/snake/codigo/parte-1). */
export const rutaCodigo = (p: Programando, idioma: Idioma) => `${rutaCurso(p.curso, idioma)}/codigo/${p.id}`;

/** El id del vídeo en ese idioma, si ya es público (antes de esa hora es privado). */
export function videoDe(p: Programando, idioma: Idioma, ahora = Date.now()): string | null {
  const v = p.video?.[idioma];
  return v && Date.parse(v.desde) <= ahora ? v.id : null;
}

/** El programa en un solo archivo, vestido para jugarse dentro de la página: sin márgenes y a lo ancho de su marco. */
export const paraJugar = (p: Programando) =>
  p.junto.replace("</style>", "  html, body { margin: 0; background: #000; overflow: hidden; }\n  canvas { width: 100%; height: auto; display: block; }\n</style>")
  + `\n<script>addEventListener("keydown", (e) => { if (e.code.startsWith("Arrow")) e.preventDefault(); });</script>`;
