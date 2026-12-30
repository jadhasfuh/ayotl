#!/usr/bin/env python
"""Deja en src/content/poemas.json lo que la página ayotl.dev/aprende/poemas/<id> necesita de cada poema: los textos,
el poema tal como lo escribe el programa y el código de Python (para copiar y ya coloreado), en español y en inglés.

    python exportar.py

Los ids de YouTube van en VIDEOS: la página enseña el vídeo desde la hora en que deja de ser privado.
"""
import importlib
import io
import json
import keyword
import os
import sys
import tokenize

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
SALIDA = os.path.join(AQUI, '..', '..', '..', 'src', 'content', 'poemas.json')
PROPIAS = {'range', 'sum', 'map', 'len', 'max', 'int', 'print', 'round', 'enumerate', 'abs', 'sin', 'hypot',
           'min', 'cos', 'atan2', 'exp', 'floor', 'list'}

VIDEOS = {
    'luna': {'es': {'id': '2Gkj3ebhjXs', 'desde': '2026-12-21T21:00:00-06:00'},
             'en': {'id': 'lbBfNS0kCn8', 'desde': '2026-12-21T21:20:00-06:00'}},   # el japonés: tI9lKmt06yk, 21:40
    # al subirlos, sus ids:
    'sol': {'es': {'id': 'EjFU1Jw1h94', 'desde': '2027-01-01T21:00:00-06:00'},
            'en': {'id': 'MaOGKVtxAec', 'desde': '2027-01-01T21:20:00-06:00'}},   # el japonés: suCWbC-StTg, 21:40
    'rosa': {'es': {'id': '512xeFLMu0g', 'desde': '2027-01-04T21:00:00-06:00'},
             'en': {'id': '2dNSLOxWjrw', 'desde': '2027-01-04T21:20:00-06:00'}},   # el japonés: 1OjhRLHEGhE, 21:40
    'nieve': {'es': {'id': 'F25guG03img', 'desde': '2027-01-11T21:00:00-06:00'},
              'en': {'id': '2gbCdbcpnV0', 'desde': '2027-01-11T21:20:00-06:00'}},   # el japonés: Z2lTUZY1viw, 21:40
}

POEMAS = [{
    'id': 'luna',
    'modulo': {'es': ('luna', 'POEMA'), 'en': ('moon', 'POEM')},
    'titulo': {'es': 'Luna de otoño', 'en': 'Harvest moon'},
    'autor': 'Matsuo Bashō, 1686',
    'original': ['名月や', '池をめぐりて', '夜もすがら'],
    'lectura': 'meigetsu ya / ike o megurite / yomosugara',
    'resumen': {
        'es': 'Un haiku de Bashō dibujado con letras: la luna cruza el cielo sobre el estanque mientras el poema se '
              'escribe solo. Con el programa de Python que lo dibuja, para copiarlo y correrlo.',
        'en': 'A haiku by Bashō drawn with letters: the moon crosses the sky above the pond while the poem types '
              'itself. With the Python program that draws it, to copy and run.',
    },
    'intro': {
        'es': 'La luna cruza el cielo sobre el estanque, el poema se escribe solo y, al final, amanece. Todo el dibujo '
              'está hecho con letras, y cada letra sale de una cuenta: lo hace un programa de Python de unas cien '
              'líneas que no necesita instalar nada.',
        'en': 'The moon crosses the sky above the pond, the poem types itself and, at the end, dawn comes. The whole '
              'picture is made of letters, and every letter comes out of a calculation: a Python program of about a '
              'hundred lines draws it, with nothing to install.',
    },
    'version': {'es': 'La versión en español es de Ayotl.', 'en': 'The English version is by Ayotl.'},
    'correr': {
        'es': 'Guarda el código como `luna.py` y córrelo con `python3 luna.py` en una terminal de al menos 56 '
              'columnas y 26 filas. Cambia los números de `luna(t)` y la luna tomará otro camino.',
        'en': 'Save the code as `moon.py` and run it with `python3 moon.py` in a terminal at least 56 columns wide '
              'and 26 rows tall. Change the numbers in `moon(t)` and the moon will take another path.',
    },
    'musica': {
        'es': 'En el vídeo suena el primer movimiento de la sonata «Claro de luna» de Beethoven (1801), sintetizado '
              'desde una partitura de dominio público.',
        'en': 'The video plays the first movement of Beethoven\'s "Moonlight" Sonata (1801), synthesized from a '
              'public-domain score.',
    },
}, {
    'id': 'sol',
    'modulo': {'es': ('sol', 'POEMA'), 'en': ('sun', 'POEM')},
    'titulo': {'es': 'Mi año nuevo', 'en': 'My New Year'},
    'autor': 'Kobayashi Issa, 1819',
    'original': ['めでたさも', '中位なり', 'おらが春'],
    'lectura': 'medetasa mo / chūkurai nari / ora ga haru',
    'resumen': {
        'es': 'Un haiku de Issa dibujado con letras: el primer sol del año sale tras los montes, sobre un pueblo que '
              'despierta, mientras el poema se escribe solo. Con el programa de Python que lo dibuja, para copiarlo y '
              'correrlo.',
        'en': 'A haiku by Issa drawn with letters: the first sun of the year rises behind the hills over a waking '
              'village while the poem types itself. With the Python program that draws it, to copy and run.',
    },
    'intro': {
        'es': 'Amanece el primer día del año: se apagan las estrellas, el sol sale entre los dos montes, en el pueblo '
              'se apagan las ventanas y sube un papalote. Issa lo escribió en 1819 con su «así nomás» de hombre de '
              'campo: la dicha del año nuevo, sin exagerar. En el calendario japonés de entonces el año empezaba con '
              'la primavera, y por eso el original dice «mi primavera» (おらが春). Todo el dibujo está hecho con letras, '
              'y cada letra sale de una cuenta: lo hace un programa de Python que no necesita instalar nada.',
        'en': 'Dawn on the first day of the year: the stars fade, the sun comes up between the two hills, the village '
              'windows go dark and a kite climbs. Issa wrote it in 1819 with a countryman\'s shrug: New Year\'s joy, '
              'nothing to make a fuss about. In the Japanese calendar of his time the year began with the spring, so '
              'the original says "my spring" (おらが春). The whole picture is made of letters, and every letter comes '
              'out of a calculation: a Python program draws it, with nothing to install.',
    },
    'version': {'es': 'La versión en español es nuestra.', 'en': 'The English version is ours.'},
    'correr': {
        'es': 'Guarda el código como `sol.py` y córrelo con `python3 sol.py` en una terminal de al menos 56 columnas '
              'y 26 filas. Cambia los números de `monte(x)` y tendrás otra sierra.',
        'en': 'Save the code as `sun.py` and run it with `python3 sun.py` in a terminal at least 56 columns wide and '
              '26 rows tall. Change the numbers in `ridge(x)` and you will get other hills.',
    },
    'musica': {
        'es': 'En el vídeo suena «Glückes genug» («Felicidad suficiente»), de las Escenas infantiles de Robert '
              'Schumann (1838), dos veces seguidas y sintetizada desde una partitura de dominio público.',
        'en': 'The video plays "Glückes genug" ("Happy Enough") from Robert Schumann\'s Scenes from Childhood (1838), '
              'twice through, synthesized from a public-domain score.',
    },
}, {
    'id': 'rosa',
    'modulo': {'es': ('rosa', 'POEMA'), 'en': ('rose', 'POEM')},
    'titulo': {'es': 'Cultivo una rosa blanca', 'en': 'I grow a white rose'},
    'autor': 'José Martí, 1891',
    'original': ['Cultivo una rosa blanca,', 'en julio como en enero,', 'para el amigo sincero',
                 'que me da su mano franca.', 'Y para el cruel que me arranca', 'el corazón con que vivo,',
                 'cardo ni oruga cultivo:', 'cultivo la rosa blanca.'],
    'lengua': 'es',
    'lectura': '',
    'resumen': {
        'es': 'El poema XXXIX de los Versos sencillos de José Martí, dibujado con letras: una rosa blanca se abre '
              'mientras el poema se escribe solo. Con el programa de Python que lo dibuja, para copiarlo y correrlo.',
        'en': 'Poem XXXIX of José Martí\'s Simple Verses drawn with letters: a white rose opens while the poem types '
              'itself. With the Python program that draws it, to copy and run.',
    },
    'intro': {
        'es': 'Un botón se abre capa por capa hasta ser una rosa blanca, y arriba el poema se escribe solo. Martí lo '
              'publicó en Nueva York en 1891, en sus Versos sencillos: la rosa es para el amigo sincero y también '
              'para quien le arranca el corazón. Todo el dibujo está hecho con letras, y cada letra sale de una '
              'cuenta: lo hace un programa de Python que no necesita instalar nada.',
        'en': 'A bud opens layer by layer into a white rose while the poem types itself above it. Martí published it '
              'in New York in 1891, in his Simple Verses: the rose is for the sincere friend and also for whoever '
              'tears out his heart. The whole picture is made of letters, and every letter comes out of a '
              'calculation: a Python program draws it, with nothing to install.',
    },
    'version': {
        'es': 'Tal como salió en la primera edición (Nueva York, 1891), que dice «cardo ni oruga»: la oruga también '
              'es una planta. Muchas ediciones de hoy dicen «ortiga».',
        'en': 'As printed in the first edition (New York, 1891), which reads "cardo ni oruga": the oruga, or rocket, '
              'is a plant too, and many editions today say "ortiga", nettle. The English version is ours.',
    },
    'correr': {
        'es': 'Guarda el código como `rosa.py` y córrelo con `python3 rosa.py` en una terminal de al menos 56 '
              'columnas y 26 filas. Cambia el 3 de `range(3)` en `flor` y la rosa tendrá más o menos capas.',
        'en': 'Save the code as `rose.py` and run it with `python3 rose.py` in a terminal at least 56 columns wide '
              'and 26 rows tall. Change the 3 in `range(3)` inside `flower` and the rose will have more or fewer '
              'layers.',
    },
    'musica': {
        'es': 'En el vídeo suena «Les roses d\'Ispahan» («Las rosas de Isfahán»), de Gabriel Fauré (1884); el piano '
              'toca también la parte de la voz. Sintetizada desde una partitura de dominio público.',
        'en': 'The video plays "Les roses d\'Ispahan" ("The Roses of Isfahan") by Gabriel Fauré (1884), with the '
              'piano also taking the voice part, synthesized from a public-domain score.',
    },
}, {
    'id': 'nieve',
    'modulo': {'es': ('nieve', 'POEMA'), 'en': ('snow', 'POEM')},
    'titulo': {'es': 'Primera nevada', 'en': 'First snow'},
    'autor': 'Matsuo Bashō, 1686',
    'original': ['初雪や', '水仙の葉の', 'たわむまで'],
    'lectura': 'hatsuyuki ya / suisen no ha no / tawamu made',
    'resumen': {
        'es': 'Un haiku de Bashō dibujado con letras: cae la primera nieve y las hojas del narciso se van doblando '
              'con su peso, mientras el poema se escribe solo. Con el programa de Python que lo dibuja, para copiarlo '
              'y correrlo.',
        'en': 'A haiku by Bashō drawn with letters: the first snow falls and the narcissus leaves bend under its '
              'weight while the poem types itself. With the Python program that draws it, to copy and run.',
    },
    'intro': {
        'es': 'Cae la primera nieve, se junta en el suelo y en las hojas del narciso, que se van doblando poco a poco; '
              'al final deja de nevar. Bashō lo escribió en 1686. Todo el dibujo está hecho con letras, y cada letra '
              'sale de una cuenta: lo hace un programa de Python que no necesita instalar nada.',
        'en': 'The first snow falls and gathers on the ground and on the narcissus leaves, which bend little by '
              'little; at the end it stops snowing. Bashō wrote it in 1686. The whole picture is made of letters, and '
              'every letter comes out of a calculation: a Python program draws it, with nothing to install.',
    },
    'version': {'es': 'La versión en español es nuestra.', 'en': 'The English version is ours.'},
    'correr': {
        'es': 'Guarda el código como `nieve.py` y córrelo con `python3 nieve.py` en una terminal de al menos 56 '
              'columnas y 26 filas. Cambia los números de `HOJAS` y tendrás otra mata.',
        'en': 'Save the code as `snow.py` and run it with `python3 snow.py` in a terminal at least 56 columns wide '
              'and 26 rows tall. Change the numbers in `LEAVES` and you will get another plant.',
    },
    'musica': {
        'es': 'En el vídeo suena «Enero: junto a la chimenea», de Las estaciones de Piotr Ilich Chaikovski (1876), '
              'sintetizado desde una partitura de dominio público.',
        'en': 'The video plays "January: At the Fireside" from Pyotr Ilyich Tchaikovsky\'s The Seasons (1876), '
              'synthesized from a public-domain score.',
    },
}]


def colorea(texto):
    """→ una lista de líneas, cada una una lista de [trozo, clase] con las clases del editor del sitio."""
    lineas = texto.split('\n')
    clase = [['ws' if c == ' ' else 'ident' for c in l] for l in lineas]
    previo = None
    for tok in tokenize.generate_tokens(io.StringIO(texto).readline):
        k = None
        if tok.type == tokenize.COMMENT:
            k = 'comment'
        elif tok.type == tokenize.STRING:
            k = 'string'
        elif tok.type == tokenize.NUMBER:
            k = 'number'
        elif tok.type == tokenize.OP:
            k = 'punct'
        elif tok.type == tokenize.NAME:
            k = ('kw' if keyword.iskeyword(tok.string) else 'func' if previo == 'def'
                 else 'builtin' if tok.string in PROPIAS else None)
        if tok.type in (tokenize.NAME, tokenize.OP):
            previo = tok.string
        if not k:
            continue
        (f0, c0), (f1, c1) = tok.start, tok.end
        for f in range(f0, min(f1, len(lineas)) + 1):
            for c in range(c0 if f == f0 else 0, c1 if f == f1 else len(lineas[f - 1])):
                clase[f - 1][c] = k
    salida = []
    for l, ks in zip(lineas, clase):
        tramos = []
        for c, k in zip(l, ks):
            if tramos and tramos[-1][1] == k:
                tramos[-1][0] += c
            else:
                tramos.append([c, k])
        salida.append(tramos)
    return salida


if __name__ == '__main__':
    fuera = []
    for p in POEMAS:
        q = {k: v for k, v in p.items() if k != 'modulo'}
        q['poema'], q['codigo'] = {}, {}
        for idioma, (archivo, lista) in p['modulo'].items():
            mod = importlib.import_module(archivo)
            texto = open(os.path.join(AQUI, archivo + '.py'), encoding='utf-8').read().rstrip('\n')
            q['poema'][idioma] = getattr(mod, lista)
            q['codigo'][idioma] = {'archivo': archivo + '.py', 'texto': texto, 'lineas': colorea(texto)}
        q['video'] = VIDEOS.get(p['id'], {})
        fuera.append(q)
    json.dump(fuera, open(SALIDA, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('→', os.path.normpath(SALIDA), len(fuera), 'poema(s)')
