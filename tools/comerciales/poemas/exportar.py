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
PROPIAS = {'range', 'sum', 'map', 'len', 'max', 'int', 'print', 'round', 'enumerate', 'abs', 'sin', 'hypot'}

VIDEOS = {
    'luna': {'es': {'id': '2Gkj3ebhjXs', 'desde': '2026-12-21T21:00:00-06:00'},
             'en': {'id': 'lbBfNS0kCn8', 'desde': '2026-12-21T21:20:00-06:00'}},   # el japonés: tI9lKmt06yk, 21:40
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
