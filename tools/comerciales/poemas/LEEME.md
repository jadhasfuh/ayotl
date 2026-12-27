# Poemas en ASCII

Idea de Adrián (2-dic-2026): un poema corto (a una flor, a la luna), arriba un dibujo animado hecho con letras y abajo
el código que lo genera, subiendo poco a poco; música clásica de partitura. Para Instagram, Facebook, YouTube y TikTok.

- `luna.py`, `sol.py`, `rosa.py`, `nieve.py`: el programa que se enseña en el vídeo y que de verdad hace el dibujo
  (`cuadro(t)`); corre solo en una terminal (`python3 sol.py`). Líneas de 54 columnas como mucho (un kanji cuenta dos):
  es lo que cabe en el panel.
- `idiomas.py`: saca de cada uno su versión en inglés y en japonés (moon/tsuki, sun/hatsuhi, rose/bara, snow/yuki), con
  los mismos cálculos, los nombres en inglés y los comentarios y el poema en su idioma; comprueba que el dibujo coincide.
  Al cambiar un programa en español, correrlo otra vez.
- `poema.py sol` (o `sol-en`, `sol-ja`…): le da color (`colores_<poema>`) y fondo (`fondo_<poema>`), lo pinta con
  PixelMplus12, sintetiza la música y monta el vídeo (1080x1920, de 56 a 61 s). `--cuadro 0.4` saca sólo un PNG de ese
  instante. Es pesado: uno a la vez, y no mientras se monta otro vídeo.
- `exportar.py`: deja `src/content/poemas.json` para la página (ayotl.dev/aprende/poemas/<id>); los ids de YouTube van
  en su `VIDEOS`.
- La página dibuja con el gemelo en TypeScript de cada programa (`src/lib/poemas/<id>.ts`, con sus colores);
  `node compara.mjs` comprueba, cuadro por cuadro, que Python y TypeScript dan las mismas letras.

Para otro poema: su `nombre.py` con `ANCHO`, `ALTO`, `cuadro(t)` y `escribe`, sus textos en `idiomas.py`, su entrada en
`POEMAS` y `OTROS` de `poema.py` con sus funciones de color y de fondo, su gemelo en `src/lib/poemas/` (registrado en
`dibujos.ts`) y su entrada en `exportar.py`.

## Los poemas

| id | poema | dibujo | música | vídeo |
|---|---|---|---|---|
| luna | Bashō, «名月や», 1686 | la luna cruza el cielo sobre el estanque; amanece | Beethoven, «Claro de luna», I | 21-dic-2026 |
| sol | Issa, «めでたさも中位なりおらが春», 1819 | el primer sol del año sale tras los montes; el pueblo apaga las ventanas; sube un papalote | Schumann, «Glückes genug» (dos veces) | 1-ene-2027 |
| rosa | José Martí, «Cultivo una rosa blanca», Versos sencillos XXXIX, 1891 | un botón que se abre en rosa blanca | Fauré, «Les roses d'Ispahan» (el piano canta la voz) | 4-ene-2027 |
| nieve | Bashō, «初雪や水仙の葉のたわむまで», 1686 | cae la primera nieve y dobla las hojas del narciso | Chaikovski, «Enero» de Las estaciones | 11-ene-2027 |

Las versiones en español, inglés y japonés que no son del autor son nuestras. Martí va como en la primera edición
(Nueva York, 1891; facsímil en poesi.as, de la Digital Library of the Caribbean): «cardo ni oruga», no «ortiga» como en
muchas ediciones de hoy (la oruga también es una planta). La página lo explica.

## La música y sus fuentes

Regla: sólo partitura de dominio público, con el compositor muerto hace más de cien años (en México, vida + 100) y la
edición también libre: MIDI del Mutopia Project (mutopiaproject.org) cuyo `.ly` diga `copyright = "Public Domain"`.
Nada de CC BY-SA ni BY-NC, ni de memoria. Cada MIDI se bajó del FTP de Mutopia el 27-dic-2026 y su `.ly` se revisó:

| archivo | obra | edición de origen | tipografiado en Mutopia | licencia |
|---|---|---|---|---|
| `moonlight-guitar-duo.mid` | Beethoven (m. 1827), Sonata n.º 14 «Claro de luna», I, arreglo para dos guitarras | — | Jeffrey Olson, 2016 (el mismo de `zanei/tools/fuentes-musica`) | Public Domain |
| `schumann-glueckes-genug.mid` | Schumann (m. 1856), Kinderszenen op. 15 n.º 5 «Glückes genug», 1838 | «Leichte Stücke», 1900 | Ying-Chun Liu, 2006 (Mutopia-2006/02/01-372) | Public Domain |
| `faure-roses-ispahan.mid` | Fauré (m. 1924), «Les roses d'Ispahan» op. 39 n.º 4, 1884 | J. Hamelle, 1885 (IMSLP) | Calixte Faure, 2011 (Mutopia-2011/11/13-1795) | Public Domain |
| `tchaikovsky-enero.mid` | Chaikovski (m. 1893), Las estaciones op. 37a, «Enero: junto a la chimenea», 1876 | Rob. Forberg, Leipzig | Till Rettig, 2006 (Mutopia-2007/11/26-1171) | Public Domain |

URLs: `https://www.mutopiaproject.org/ftp/SchumannR/O15/SchumannOp15No05/`,
`https://www.mutopiaproject.org/ftp/FaureG/O39/les_roses_d_ispahan/` y
`https://www.mutopiaproject.org/ftp/TchaikovskyPI/O37/Tschaikowsky-op37.1/` (el `.mid` y el `.ly` de cada carpeta).

Cómo suena cada una (`POEMAS[...]` en `poema.py`): el piano sencillo de `sintetiza`, con `voces` (volumen por pista del
MIDI), `canto` (la nota de arriba de esa pista suena más), `pedal` (cuánto sigue sonando la cuerda), `tempo` y `vueltas`.
«Glückes genug» dura 29 s a ese paso: suena dos veces, y la segunda entra en la anacrusa como un da capo.
