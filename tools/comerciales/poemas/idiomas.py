#!/usr/bin/env python
"""Saca moon.py (inglés) y tsuki.py (japonés) de luna.py: los mismos cálculos, con los nombres en inglés y los
comentarios y el poema en su idioma. Así las tres versiones del vídeo enseñan código que corre y dibuja lo mismo.

    python idiomas.py        → escribe moon.py y tsuki.py, y comprueba que el dibujo (sin el poema) sale idéntico
"""
import importlib
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

NOMBRES = {'ANCHO': 'WIDTH', 'ALTO': 'HEIGHT', 'AGUA': 'WATER', 'TONOS': 'SHADES', 'POEMA': 'POEM', 'azar': 'rand',
           'luna': 'moon', 'cielo': 'sky', 'estanque': 'pond', 'orilla': 'shore', 'escribe': 'write', 'cuadro': 'frame',
           'lx': 'mx', 'ly': 'my', 'mar': 'sea', 'luz': 'light', 'noche': 'night', 'brillo': 'glow', 'guino': 'wink',
           'onda': 'wave', 'camino': 'path', 'junco': 'reed', 'letras': 'letters', 'verso': 'line', 'visto': 'shown',
           'ancho': 'width', 'hecho': 'done', 'filas': 'rows', 'fila': 'row', 'letra': 'char', 'paso': 'step',
           'dibujo': 'picture'}

POEMA_ES = '''POEMA = ["名月や池をめぐりて夜もすがら",
         "",
         "Luna de otoño.",
         "Toda la noche anduve",
         "rodeando el estanque."]
'''
TEXTOS = {
    'en': ('moon', [
        ('"""Luna de otoño: un haiku de Bashō,\ndibujado con letras.\n\nSe corre tal cual:  python3 luna.py\n"""',
         '"""Harvest moon: a haiku by Bashō,\ndrawn with letters.\n\nRun it as is:  python3 moon.py\n"""'),
        (POEMA_ES, '''POEMA = ["名月や池をめぐりて夜もすがら",
        "",
        "Harvest moon:",
        "all night long I wandered",
        "around the pond."]
'''),
        ('"""Un número fijo, de 0 a 1, para cada casilla."""', '"""A fixed number, 0 to 1, for each cell."""'),
        ('"""La luna cruza el cielo: t va de 0 a 1."""', '"""The moon crosses the sky: t goes 0 to 1."""'),
        ('# una letra mide el doble de alto que de ancho', '# a letter is twice as tall as it is wide'),
        ('# el disco y sus mares', '# the disc and its seas'),
        ('# el halo', '# the halo'),
        ('# luego amanece', '# then dawn comes'),
        ('# una estrella', '# a star'),
        ('# el reflejo', '# the reflection'),
        ('"""El poema se escribe solo, letra por letra."""', '"""The poem types itself, letter by letter."""'),
        ('# un kanji ocupa dos casillas', '# a kanji takes two cells'),
        ('# centrado, con un hueco a cada lado', '# centered, with a gap on each side'),
        ('"""Todo el dibujo en el instante t."""', '"""The whole picture at instant t."""'),
    ]),
    'ja': ('tsuki', [
        ('"""Luna de otoño: un haiku de Bashō,\ndibujado con letras.\n\nSe corre tal cual:  python3 luna.py\n"""',
         '"""名月や：芭蕉の句を文字で描く。\n\nそのまま動きます：  python3 tsuki.py\n"""'),
        (POEMA_ES, '''POEMA = ["名月や",
        "池をめぐりて",
        "夜もすがら",
        "",
        "めいげつや いけをめぐりて よもすがら"]
'''),
        ('"""Un número fijo, de 0 a 1, para cada casilla."""', '"""マスごとに決まった 0 から 1 の数。"""'),
        ('"""La luna cruza el cielo: t va de 0 a 1."""', '"""月が空を渡る。t は 0 から 1 まで。"""'),
        ('# una letra mide el doble de alto que de ancho', '# 文字は縦が横の二倍'),
        ('# el disco y sus mares', '# 月面とその海'),
        ('# el halo', '# 月の暈'),
        ('# luego amanece', '# やがて夜明け'),
        ('# una estrella', '# 星'),
        ('# el reflejo', '# 水に映る月'),
        ('"""El poema se escribe solo, letra por letra."""', '"""句が一文字ずつ現れる。"""'),
        ('# un kanji ocupa dos casillas', '# 漢字は二マス分'),
        ('# centrado, con un hueco a cada lado', '# 中央に、両側を一マス空けて'),
        ('"""Todo el dibujo en el instante t."""', '"""時刻 t の絵ぜんぶ。"""'),
    ]),
}


def casillas(s):
    return sum(1 + (c > 'ÿ' and c != 'ō') for c in s)


def traduce(fuente, idioma):
    archivo, pares = TEXTOS[idioma]
    for a, b in pares:
        assert fuente.count(a) == 1, (idioma, a)
        fuente = fuente.replace(a, b)
    fuente = re.sub(r'\b(' + '|'.join(sorted(NOMBRES, key=len, reverse=True)) + r')\b', lambda m: NOMBRES[m.group(1)], fuente)
    # los comentarios del final de línea, otra vez a dos espacios como poco y sin pasar de 54 casillas
    lineas = []
    for l in fuente.split('\n'):
        m = re.match(r'^(.*\S)(\s{2,})(# .*)$', l)
        if m and casillas(l) > 54:
            l = m.group(1) + ' ' * max(2, 54 - casillas(m.group(1)) - casillas(m.group(3))) + m.group(3)
        assert casillas(l) <= 54, (idioma, casillas(l), l)
        lineas.append(l)
    return archivo, '\n'.join(lineas)


if __name__ == '__main__':
    fuente = open(os.path.join(AQUI, 'luna.py'), encoding='utf-8').read()
    luna = importlib.import_module('luna')
    for idioma in TEXTOS:
        archivo, texto = traduce(fuente, idioma)
        open(os.path.join(AQUI, archivo + '.py'), 'w', encoding='utf-8').write(texto)
        mod = importlib.import_module(archivo)
        for paso in range(0, 481, 7):
            a, b = luna.cuadro(paso / 480), mod.frame(paso / 480)
            assert a[:13] + a[18:] == b[:13] + b[18:], (idioma, paso)
            assert {casillas(f) for f in b} == {mod.WIDTH}, (idioma, paso)
        print(archivo + '.py', len(texto.split('\n')), 'líneas; el dibujo coincide con luna.py')
