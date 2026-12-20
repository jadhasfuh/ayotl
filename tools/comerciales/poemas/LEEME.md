# Poemas en ASCII

Idea de Adrián (2-dic-2026): un poema corto (a una flor, a la luna), arriba un dibujo animado hecho con letras y abajo
el código que lo genera, subiendo poco a poco; música clásica de partitura. Para Instagram, Facebook, YouTube y TikTok.

- `luna.py`: el programa que se enseña en el vídeo y que de verdad hace el dibujo (`cuadro(t)`); corre solo en una
  terminal (`python3 luna.py`). Líneas de 54 columnas como mucho: es lo que cabe en el panel.
- `poema.py luna`: le da color, lo pinta con PixelMplus12, sintetiza la música y monta el vídeo (1080x1920, 52 s).
  `--cuadro 0.4` saca sólo un PNG de ese instante.

Piloto (19-dic-2026): «Luna de otoño», el haiku de Bashō (1686; la versión en español es nuestra) con el primer
movimiento del «Claro de luna» de Beethoven. El MIDI es `moonlight-guitar-duo.mid`, del Mutopia Project (arreglo para
dos guitarras de Jeffrey Olson, 2016, licencia «Public Domain»; el mismo de `zanei/tools/fuentes-musica`), bajado un
semitono a su tono original y con la octava del bajo del piano.

Para otro poema: su `nombre.py` con `ANCHO`, `ALTO`, `cuadro(t)`, una entrada en `POEMAS` y su función de colores.
Regla de la música: sólo partitura de dominio público (compositor muerto hace más de cien años y edición libre).
Regla del poema: autor muerto hace más de cien años, o texto propio.
