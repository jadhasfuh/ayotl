#!/usr/bin/env python
"""Saca las versiones en inglés y japonés de cada poema (luna.py → moon.py y tsuki.py, sol.py → sun.py y hatsuhi.py,
rosa.py → rose.py y bara.py, nieve.py → snow.py y yuki.py): los mismos cálculos, con los nombres en inglés y los
comentarios y el poema en su idioma. Así las tres versiones del vídeo enseñan código que corre y dibuja lo mismo.

    python idiomas.py              → escribe los ocho y comprueba que el dibujo (sin el poema) sale idéntico
    python idiomas.py sol rosa     → sólo esos

`NOMBRES[poema]` también lo usa poema.py, para leer los programas en inglés con los nombres en español.
"""
import importlib
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

COMUNES = {'ANCHO': 'WIDTH', 'ALTO': 'HEIGHT', 'POEMA': 'POEM', 'azar': 'rand', 'escribe': 'write', 'cuadro': 'frame',
           'letras': 'letters', 'verso': 'line', 'visto': 'shown', 'ancho': 'width', 'hecho': 'done', 'filas': 'rows',
           'fila': 'row', 'letra': 'char', 'paso': 'step', 'dibujo': 'picture', 'resto': 'rest'}
NOMBRES = {
    # la luna, tal cual salió el 19-dic (moon.py y tsuki.py ya están publicados)
    'luna': {'ANCHO': 'WIDTH', 'ALTO': 'HEIGHT', 'AGUA': 'WATER', 'TONOS': 'SHADES', 'POEMA': 'POEM', 'azar': 'rand',
             'luna': 'moon', 'cielo': 'sky', 'estanque': 'pond', 'orilla': 'shore', 'escribe': 'write', 'cuadro': 'frame',
             'lx': 'mx', 'ly': 'my', 'mar': 'sea', 'luz': 'light', 'noche': 'night', 'brillo': 'glow', 'guino': 'wink',
             'onda': 'wave', 'camino': 'path', 'junco': 'reed', 'letras': 'letters', 'verso': 'line', 'visto': 'shown',
             'ancho': 'width', 'hecho': 'done', 'filas': 'rows', 'fila': 'row', 'letra': 'char', 'paso': 'step',
             'dibujo': 'picture'},
    'sol': dict(COMUNES, PUEBLO='VILLAGE', TONOS='SHADES', PAPALOTE='KITE', sol='sun', monte='ridge', pico='peak',
                otro='other', cielo='sky', rayo='ray', lado='side', nube='cloud', brillo='glow', guino='wink',
                sierra='hills', alto='top', cuesta='slope', pueblo='village', casa='house', techo='roof', luz='light',
                vuelo='flight', vuela='fly', trozo='piece'),
    'rosa': dict(COMUNES, abre='bloom', flor='flower', giro='ang', capa='ring', radio='radius', ola='wave',
                 borde='edge', lado='side', tallo='stem', espina='thorn', jardin='garden', brillo='glow',
                 guino='wink'),
    'nieve': dict(COMUNES, RAIZ='ROOT', HOJAS='LEAVES', FLORES='FLOWERS', peso='weight', cielo='sky', caida='fall',
                  copo='flake', fuerza='strength', suelo='ground', ola='wave', alto='depth', traza='trace',
                  largo='length', giro='lean', curva='curve', blanco='white', angulo='angle', lado='side',
                  arriba='above', libre='free', narciso='narcissus', cae='droop'),
}

# los textos de cada programa en su idioma: (archivo, [(español, traducción), ...]); cada español sale una sola vez
EN_COMUNES = [
    ('"""Un número fijo, de 0 a 1, para cada casilla."""', '"""A fixed number, 0 to 1, for each cell."""'),
    ('# una letra mide el doble de alto que de ancho', '# a letter is twice as tall as it is wide'),
    ('"""El poema se escribe solo, letra por letra."""', '"""The poem types itself, letter by letter."""'),
    ('# un kanji ocupa dos casillas', '# a kanji takes two cells'),
    ('# centrado, con un hueco a cada lado', '# centered, with a gap on each side'),
    ('"""Todo el dibujo en el instante t."""', '"""The whole picture at instant t."""'),
]
JA_COMUNES = [
    ('"""Un número fijo, de 0 a 1, para cada casilla."""', '"""マスごとに決まった 0 から 1 の数。"""'),
    ('# una letra mide el doble de alto que de ancho', '# 文字は縦が横の二倍'),
    ('"""El poema se escribe solo, letra por letra."""', '"""句が一文字ずつ現れる。"""'),
    ('# un kanji ocupa dos casillas', '# 漢字は二マス分'),
    ('# centrado, con un hueco a cada lado', '# 中央に、両側を一マス空けて'),
    ('"""Todo el dibujo en el instante t."""', '"""時刻 t の絵ぜんぶ。"""'),
]


def poema_es(poema):
    """El bloque `POEMA = [...]` del programa en español, tal cual."""
    fuente = open(os.path.join(AQUI, poema + '.py'), encoding='utf-8').read()
    return re.search(r'^POEMA = \[.*?\]\n', fuente, re.S | re.M).group(0)


def bloque(versos):
    """`POEM = [...]` con los versos alineados como en el original."""
    lineas = [f'POEM = ["{versos[0]}",'] + [f'        "{v}",' for v in versos[1:]]
    return '\n'.join(lineas)[:-1] + ']\n'


TEXTOS = {
    'luna': {
        'en': ('moon', [
            ('"""Luna de otoño: un haiku de Bashō,\ndibujado con letras.\n\nSe corre tal cual:  python3 luna.py\n"""',
             '"""Harvest moon: a haiku by Bashō,\ndrawn with letters.\n\nRun it as is:  python3 moon.py\n"""'),
            ('POEMA', bloque(['名月や池をめぐりて夜もすがら', '', 'Harvest moon:', 'all night long I wandered',
                              'around the pond.'])),
            ('"""La luna cruza el cielo: t va de 0 a 1."""', '"""The moon crosses the sky: t goes 0 to 1."""'),
            ('# el disco y sus mares', '# the disc and its seas'),
            ('# el halo', '# the halo'),
            ('# luego amanece', '# then dawn comes'),
            ('# una estrella', '# a star'),
            ('# el reflejo', '# the reflection'),
        ] + EN_COMUNES),
        'ja': ('tsuki', [
            ('"""Luna de otoño: un haiku de Bashō,\ndibujado con letras.\n\nSe corre tal cual:  python3 luna.py\n"""',
             '"""名月や：芭蕉の句を文字で描く。\n\nそのまま動きます：  python3 tsuki.py\n"""'),
            ('POEMA', bloque(['名月や', '池をめぐりて', '夜もすがら', '', 'めいげつや いけをめぐりて よもすがら'])),
            ('"""La luna cruza el cielo: t va de 0 a 1."""', '"""月が空を渡る。t は 0 から 1 まで。"""'),
            ('# el disco y sus mares', '# 月面とその海'),
            ('# el halo', '# 月の暈'),
            ('# luego amanece', '# やがて夜明け'),
            ('# una estrella', '# 星'),
            ('# el reflejo', '# 水に映る月'),
        ] + JA_COMUNES),
    },
    'sol': {
        'en': ('sun', [
            ('"""Mi año nuevo: un haiku de Issa,\ndibujado con letras.\n\nSe corre tal cual:  python3 sol.py\n"""',
             '"""My New Year: a haiku by Issa,\ndrawn with letters.\n\nRun it as is:  python3 sun.py\n"""'),
            ('POEMA', bloque(['めでたさも中位なりおらが春', '', 'Even the joy', 'is only so-so:', 'my New Year.'])),
            ('"""El primer sol del año sale tras el monte."""', '"""The year\'s first sun rises behind the hill."""'),
            ('"""La fila de la cumbre en cada columna."""', '"""The row of the ridge in each column."""'),
            ('# el disco', '# the disc'),
            ('# los rayos', '# the rays'),
            ('# las estrellas se apagan al clarear', '# the stars fade as the sky grows light'),
            ('# la cumbre', '# the ridge'),
            ('# la nieve', '# the snow'),
            ('"""Cinco casas; al salir el sol, apagan la luz."""', '"""Five houses; at sunrise, the lights go out."""'),
            ('# no hay casa', '# no house'),
            ('# la ventana', '# the window'),
            ('"""Un papalote que sube con el día."""', '"""A kite that climbs with the day."""'),
            ('# la cola', '# the tail'),
        ] + EN_COMUNES),
        'ja': ('hatsuhi', [
            ('"""Mi año nuevo: un haiku de Issa,\ndibujado con letras.\n\nSe corre tal cual:  python3 sol.py\n"""',
             '"""めでたさも：一茶の句を文字で描く。\n\nそのまま動きます：  python3 hatsuhi.py\n"""'),
            ('POEMA', bloque(['めでたさも', '中位なり', 'おらが春', '', 'めでたさも ちゅうくらいなり おらがはる'])),
            ('"""El primer sol del año sale tras el monte."""', '"""初日が山の向こうから昇る。"""'),
            ('"""La fila de la cumbre en cada columna."""', '"""列ごとに、山の稜線がある行。"""'),
            ('# el disco', '# 日輪'),
            ('# los rayos', '# 光の筋'),
            ('# las estrellas se apagan al clarear', '# 空が白むと星が消える'),
            ('# la cumbre', '# 稜線'),
            ('# la nieve', '# 雪'),
            ('"""Cinco casas; al salir el sol, apagan la luz."""', '"""五軒の家。日が昇ると明かりを消す。"""'),
            ('# no hay casa', '# 家はない'),
            ('# la ventana', '# 窓'),
            ('"""Un papalote que sube con el día."""', '"""日とともに高く上がる凧。"""'),
            ('# la cola', '# 凧の尾'),
        ] + JA_COMUNES),
    },
    'rosa': {
        'en': ('rose', [
            ('"""Cultivo una rosa blanca: José Martí,\ndibujado con letras.\n\nSe corre tal cual:  python3 rosa.py\n"""',
             '"""I grow a white rose: José Martí,\ndrawn with letters.\n\nRun it as is:  python3 rose.py\n"""'),
            ('POEMA', bloque(['I grow a white rose', 'in July as in January', 'for the sincere friend',
                              'who gives me his honest hand.', 'And for the cruel one who tears out',
                              'the heart with which I live,', 'I grow neither thistle nor weed:',
                              'I grow the white rose.'])),
            ('"""Lo abierta que está la rosa: de 0 a 1."""', '"""How open the rose is: 0 to 1."""'),
            ('# y el botón es más alto que ancho', '# and the bud is taller than it is wide'),
            ('# el corazón', '# the heart'),
            ('# tres capas de pétalos que se van abriendo', '# three layers of petals, opening one by one'),
            ('# la orilla', '# the edge'),
            ('# fuera de la flor', '# outside the flower'),
            ('"""El tallo y sus dos hojas."""', '"""The stem and its two leaves."""'),
            ('# u va de 0 (el tallo) a 1 (la punta)', '# u goes from 0 (the stem) to 1 (the tip)'),
            ('# las espinas', '# the thorns'),
            ('"""Lucecitas que van y vienen."""', '"""Little lights that come and go."""'),
        ] + EN_COMUNES),
        'ja': ('bara', [
            ('"""Cultivo una rosa blanca: José Martí,\ndibujado con letras.\n\nSe corre tal cual:  python3 rosa.py\n"""',
             '"""白いバラを育てる：マルティの詩を文字で描く。\n\nそのまま動きます：  python3 bara.py\n"""'),
            ('POEMA', bloque(['白いバラを育てる', '七月にも 一月にも', 'まっすぐ手を差しのべる', '誠実な友のために。',
                              'そして わたしの生きる心を', '引きちぎる むごい人にも', 'アザミも苦い草も植えない。',
                              '白いバラを育てる。'])),
            ('"""Lo abierta que está la rosa: de 0 a 1."""', '"""バラの開き具合。0 から 1 まで。"""'),
            ('# y el botón es más alto que ancho', '# つぼみは横より縦に長い'),
            ('# el corazón', '# 花の芯'),
            ('# tres capas de pétalos que se van abriendo', '# 少しずつ開く三重の花びら'),
            ('# la orilla', '# 花びらの縁'),
            ('# fuera de la flor', '# 花の外'),
            ('"""El tallo y sus dos hojas."""', '"""茎と二枚の葉。"""'),
            ('# u va de 0 (el tallo) a 1 (la punta)', '# u は 0（茎）から 1（葉先）まで'),
            ('# las espinas', '# とげ'),
            ('"""Lucecitas que van y vienen."""', '"""瞬く小さな光。"""'),
            ('"""El poema se escribe solo, letra por letra."""', '"""詩が一文字ずつ現れる。"""'),
        ] + [p for p in JA_COMUNES if 'El poema' not in p[0]]),
    },
    'nieve': {
        'en': ('snow', [
            ('"""Primera nevada: un haiku de Bashō,\ndibujado con letras.\n\nSe corre tal cual:  python3 nieve.py\n"""',
             '"""First snow: a haiku by Bashō,\ndrawn with letters.\n\nRun it as is:  python3 snow.py\n"""'),
            ('POEMA', bloque(['初雪や水仙の葉のたわむまで', '', 'First snow:', 'just enough to bend',
                              'the narcissus leaves.'])),
            ('# cada hoja: dónde nace, cuánto mide, hacia\n# dónde se inclina y de qué lado cae',
             '# each leaf: where it grows, how long it is,\n# which way it leans and which side it droops to'),
            ('"""La nieve que ya cayó: de 0 a 1."""', '"""The snow that has fallen: 0 to 1."""'),
            ('"""Los copos bajan, cada columna a su paso."""', '"""Flakes fall, each column at its own pace."""'),
            ('"""La nieve del suelo, cada vez más alta."""', '"""The snow on the ground, deeper and deeper."""'),
            ('"""Una hoja (o un tallo) que se dobla."""', '"""A leaf (or a stalk) that bends."""'),
            ('# nieve en la hoja', '# snow on the leaf'),
            ('"""Las hojas se doblan con el peso de la nieve."""', '"""The leaves bend under the weight of snow."""'),
        ] + EN_COMUNES),
        'ja': ('yuki', [
            ('"""Primera nevada: un haiku de Bashō,\ndibujado con letras.\n\nSe corre tal cual:  python3 nieve.py\n"""',
             '"""初雪や：芭蕉の句を文字で描く。\n\nそのまま動きます：  python3 yuki.py\n"""'),
            ('POEMA', bloque(['初雪や', '水仙の葉の', 'たわむまで', '', 'はつゆきや すいせんのはの たわむまで'])),
            ('# cada hoja: dónde nace, cuánto mide, hacia\n# dónde se inclina y de qué lado cae',
             '# 葉ごとに：生える位置、長さ、\n# 傾く向き、垂れる側'),
            ('"""La nieve que ya cayó: de 0 a 1."""', '"""積もった雪の量。0 から 1 まで。"""'),
            ('"""Los copos bajan, cada columna a su paso."""', '"""雪が降る。列ごとに速さが違う。"""'),
            ('"""La nieve del suelo, cada vez más alta."""', '"""地面の雪がだんだん深くなる。"""'),
            ('"""Una hoja (o un tallo) que se dobla."""', '"""たわむ葉（または花の茎）。"""'),
            ('# nieve en la hoja', '# 葉に積もる雪'),
            ('"""Las hojas se doblan con el peso de la nieve."""', '"""雪の重みで葉がたわむ。"""'),
        ] + JA_COMUNES),
    },
}


def casillas(s):
    return sum(1 + (c > 'ÿ' and c != 'ō') for c in s)


def traduce(poema, fuente, idioma):
    archivo, pares = TEXTOS[poema][idioma]
    for a, b in pares:
        if a == 'POEMA':
            a = poema_es(poema)
        assert fuente.count(a) == 1, (poema, idioma, a)
        fuente = fuente.replace(a, b)
    nombres = NOMBRES[poema]
    fuente = re.sub(r'\b(' + '|'.join(sorted(nombres, key=len, reverse=True)) + r')\b', lambda m: nombres[m.group(1)],
                    fuente)
    # los comentarios del final de línea, otra vez a dos espacios como poco y sin pasar de 54 casillas
    lineas = []
    for l in fuente.split('\n'):
        m = re.match(r'^(.*\S)(\s{2,})(# .*)$', l)
        if m and casillas(l) > 54:
            l = m.group(1) + ' ' * max(2, 54 - casillas(m.group(1)) - casillas(m.group(3))) + m.group(3)
        assert casillas(l) <= 54, (poema, idioma, casillas(l), l)
        lineas.append(l)
    return archivo, '\n'.join(lineas)


def comprueba(poema, mod_es, mod, idioma, versos):
    """El mismo dibujo, cuadro por cuadro, sin el poema; y el poema, el de la traducción."""
    assert mod.POEM == versos, (poema, idioma, mod.POEM)
    poema_es_, poema_otro = mod_es.POEMA, mod.POEM
    mod_es.POEMA, mod.POEM = [], []
    try:
        for paso in range(0, 501, 3):
            a, b = mod_es.cuadro(paso / 500), mod.frame(paso / 500)
            assert a == b, (poema, idioma, paso)
    finally:
        mod_es.POEMA, mod.POEM = poema_es_, poema_otro
    for paso in range(0, 501, 7):
        assert {casillas(f) for f in mod.frame(paso / 500)} == {mod.WIDTH}, (poema, idioma, paso)


if __name__ == '__main__':
    for poema in sys.argv[1:] or list(TEXTOS):
        fuente = open(os.path.join(AQUI, poema + '.py'), encoding='utf-8').read()
        mod_es = importlib.import_module(poema)
        for idioma in TEXTOS[poema]:
            archivo, texto = traduce(poema, fuente, idioma)
            open(os.path.join(AQUI, archivo + '.py'), 'w', encoding='utf-8').write(texto)
            mod = importlib.import_module(archivo)
            versos = next(eval(b[len('POEM = '):]) for a, b in TEXTOS[poema][idioma][1] if a == 'POEMA')
            comprueba(poema, mod_es, mod, idioma, versos)
            print(archivo + '.py', len(texto.split('\n')), 'líneas; el dibujo coincide con', poema + '.py')
