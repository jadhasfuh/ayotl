#!/usr/bin/env python
"""Poemas en ASCII (idea de Adrián, 2-dic-2026): arriba el dibujo hecho con letras, animado; abajo, el código que lo
genera, subiendo poco a poco; de fondo, música clásica de partitura (MIDI de dominio público, sintetizado aquí).

    python poema.py luna                 → salida/poema-luna.mp4 (vertical, 1080x1920)
    python poema.py luna --cuadro 0.4    → sólo un PNG de ese instante (para revisar sin montar el vídeo)
    python poema.py sol-en …             → el mismo poema en inglés (-ja, en japonés)

El dibujo lo hace de verdad el programa que se enseña (luna.py, sol.py, rosa.py, nieve.py: `cuadro(t)` devuelve las
filas de texto); aquí sólo se le da color (`colores_<pintor>`), se le pone el fondo (`fondo_<pintor>`), se pinta con la
fuente pixel y se monta. La música: ver POEMAS[...]['midi'] y LEEME.md (Mutopia, «Public Domain»). Un solo ffmpeg, por
tubería, y se cierra al acabar.
"""
import argparse
import importlib
import io
import keyword
import os
import struct
import subprocess
import sys
import tokenize
import wave
from math import floor, hypot, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from idiomas import NOMBRES

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
FUENTE = os.path.join(AQUI, '..', 'fuentes', 'PixelMplus12-Regular.ttf')     # 6x12 y 12x12, con japonés; libre
FFMPEG = os.path.expanduser('~/Documents/code challenge/.venv/lib/python3.14/site-packages/imageio_ffmpeg/binaries/'
                            'ffmpeg-macos-aarch64-v7.1')
W, H, FPS = 1080, 1920, 30
TAM = 36                    # la fuente a 3x: casilla de 18x36
CW, CH = TAM // 2, TAM
ARTE_Y = 196
CODIGO = (36, 1176, 1044, 1806)      # el panel del código
CABECERA = 54

POEMAS = {
    'luna': {
        'titulo': 'LUNA DE OTOÑO', 'autor': 'haiku de Matsuo Bashō, 1686',
        'musica': 'Beethoven: Claro de luna', 'midi': 'moonlight-guitar-duo.mid',
        # el arreglo de Mutopia está en Re menor: un semitono abajo vuelve a Do sostenido menor, y el bajo recupera la
        # octava de la mano izquierda del piano
        'transponer': -1, 'bajo_octava': True,
        'segundos': 48, 'pintor': 'luna', 'usa': ['luna', 'AGUA', 'TONOS'],
    },
    # 1-ene-2027: el primer sol del año sobre el pueblo, con «Glückes genug» («Felicidad suficiente») de las Escenas
    # infantiles de Schumann, que va con el «así nomás» de Issa; dos veces seguidas, porque dura 29 s (la segunda
    # entra en la anacrusa, como un da capo: el último acorde de la primera se corta una corchea antes)
    'sol': {
        'titulo': 'MI AÑO NUEVO', 'autor': 'haiku de Kobayashi Issa, 1819',
        'musica': 'Schumann: Glückes genug', 'midi': 'schumann-glueckes-genug.mid',
        'tempo': 1.2, 'vueltas': 2, 'anacrusa': 0.357, 'pedal': 0.45, 'voces': {1: (0.3, 0.5), 2: (0.34, 0.44)},
        'canto': 1,
        'segundos': 56, 'pintor': 'sol', 'sombra': True, 'usa': ['sol', 'monte', 'pueblo', 'vuelo', 'PUEBLO', 'TONOS'],
    },
    # 4-ene-2027: la rosa blanca de Martí que se abre, con «Les roses d'Ispahan» de Fauré (la voz la canta el piano)
    'rosa': {
        'titulo': 'CULTIVO UNA ROSA BLANCA', 'autor': 'José Martí, Versos sencillos, 1891',
        'musica': "Fauré: Les roses d'Ispahan", 'midi': 'faure-roses-ispahan.mid',
        'tempo': 1.0, 'pedal': 1.0, 'voces': {1: (0.62, 0.7), 2: (0.2, 0.26), 3: (0.3, 0.36)},
        'segundos': 52, 'pintor': 'rosa', 'sombra': True, 'usa': ['flor', 'tallo', 'abre', 'CX', 'CY'],
    },
    # 11-ene-2027: el primer nevado y el narciso, con «Enero» de Las estaciones de Chaikovski
    'nieve': {
        'titulo': 'PRIMERA NEVADA', 'autor': 'haiku de Matsuo Bashō, 1686',
        'musica': 'Chaikovski: Enero, junto a la chimenea', 'midi': 'tchaikovsky-enero.mid',
        'tempo': 0.92, 'pedal': 1.2, 'voces': {1: (0.3, 0.5), 2: (0.3, 0.38)}, 'canto': 1,
        'segundos': 52, 'pintor': 'nieve', 'sombra': True, 'usa': ['narciso', 'suelo', 'peso'],
    },
}
# las versiones en inglés y japonés: el mismo programa con los nombres en inglés (salen de idiomas.py) y los rótulos
# en su idioma
OTROS = {
    'luna': {'en': ('moon', 'HARVEST MOON', 'a haiku by Matsuo Bashō, 1686', 'Beethoven: Moonlight Sonata'),
             'ja': ('tsuki', '名月や', '松尾芭蕉の句（1686年）', 'ベートーヴェン「月光」')},
    'sol': {'en': ('sun', 'MY NEW YEAR', 'a haiku by Kobayashi Issa, 1819', 'Schumann: Glückes genug'),
            'ja': ('hatsuhi', 'めでたさも', '小林一茶の句（1819年）', 'シューマン「満足」')},
    'rosa': {'en': ('rose', 'I GROW A WHITE ROSE', 'José Martí, Simple Verses, 1891', "Fauré: Les roses d'Ispahan"),
             'ja': ('bara', '白いバラを育てる', 'ホセ・マルティの詩（1891年）', 'フォーレ「イスパハンのばら」')},
    'nieve': {'en': ('snow', 'FIRST SNOW', 'a haiku by Matsuo Bashō, 1686', 'Tchaikovsky: January, At the Fireside'),
              'ja': ('yuki', '初雪や', '松尾芭蕉の句（1686年）', 'チャイコフスキー「1月 炉ばたにて」')},
}
for _es, _idiomas in OTROS.items():
    for _idioma, (_modulo, _titulo, _autor, _musica) in _idiomas.items():
        POEMAS[f'{_es}-{_idioma}'] = dict(POEMAS[_es], modulo=_modulo, titulo=_titulo, autor=_autor, musica=_musica)


class Programa:
    """El programa del poema, con sus nombres en español sea cual sea el idioma en que está escrito."""

    def __init__(self, mod, cfg):
        nombres = NOMBRES[cfg['pintor']] if cfg.get('modulo') else {}
        for es in ['cuadro', 'escribe', 'ANCHO', 'ALTO'] + cfg['usa']:
            setattr(self, es, getattr(mod, nombres.get(es, es)))

CREMA, TENUE, BLANCO = (255, 244, 200), (120, 132, 170), (255, 255, 255)


# ─────────────────────────── texto en casillas ───────────────────────────
_fuentes = {}


def fuente(tam=TAM):
    if tam not in _fuentes:
        _fuentes[tam] = ImageFont.truetype(FUENTE, tam)
    return _fuentes[tam]


def ancho_casillas(s):
    return sum(1 + (c > 'ÿ' and c != 'ō') for c in s)


def letra(d, x, y, c, color, tam=TAM):
    """Una letra en su casilla. La fuente no trae «ō»: se pinta la o y su raya."""
    if c == 'ō':
        d.text((x, y), 'o', font=fuente(tam), fill=color)
        u = tam // 12
        d.rectangle((x + u, y + 2 * u, x + 4 * u - 1, y + 3 * u - 1), fill=color)
    elif c != ' ':
        d.text((x, y), c, font=fuente(tam), fill=color)


def texto(d, x, y, s, color, tam=TAM):
    for c in s:
        letra(d, x, y, c, color, tam)
        x += (tam if (c > 'ÿ' and c != 'ō') else tam // 2)


def centrado(d, y, s, color, tam=TAM):
    texto(d, (W - ancho_casillas(s) * tam // 2) // 2, y, s, color, tam)


# ─────────────────────────── los dibujos ───────────────────────────
def mezcla(a, b, k):
    return tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))


def por_tiempo(t, claves):
    """Un color que va cambiando: claves = [(t, color), ...] en orden."""
    for (t0, c0), (t1, c1) in zip(claves, claves[1:]):
        if t <= t1:
            return mezcla(c0, c1, max(0.0, (t - t0) / (t1 - t0)))
    return claves[-1][1]


_recursos = {}


def recurso(clave, hacer):
    """Lo que se pinta igual en todos los cuadros, hecho una sola vez."""
    if clave not in _recursos:
        _recursos[clave] = hacer()
    return _recursos[clave]


def resplandor(radio=300, color=(255, 240, 196), fuerza=86):
    """Una mancha suave de luz para poner detrás de la luna (o del sol, o de la rosa)."""
    yy, xx = np.mgrid[-radio:radio, -radio:radio]
    r = np.sqrt(xx * xx + yy * yy) / radio
    a = np.clip(1 - r, 0, 1) ** 2.2 * fuerza
    im = np.zeros((2 * radio, 2 * radio, 4), np.uint8)
    im[..., 0], im[..., 1], im[..., 2], im[..., 3] = color[0], color[1], color[2], a.astype(np.uint8)
    return Image.fromarray(im, 'RGBA')


def degradado(arriba, abajo):
    k = np.linspace(0, 1, H)[:, None, None]
    f = (np.array(arriba)[None, None, :] * (1 - k) + np.array(abajo)[None, None, :] * k)
    return Image.fromarray(np.repeat(f, W, axis=1).astype(np.uint8), 'RGB')


def degradado_por(paradas):
    """Un fondo de arriba abajo con varias paradas: [(y en px, color), ...]."""
    ys = np.arange(H)
    col = np.stack([np.interp(ys, [p[0] for p in paradas], [p[1][i] for p in paradas]) for i in range(3)], 1)
    return Image.fromarray(np.repeat(col[:, None, :], W, axis=1).astype(np.uint8), 'RGB').convert('RGBA')


def en_pantalla(arte_x, x, y):
    """De casillas (pueden ser fracciones) a píxeles de la pantalla."""
    return arte_x + x * CW, ARTE_Y + y * CH


# · luna ·
def colores_luna(mod, t):
    """Devuelve color(casilla_x, fila, letra, es_poema)."""
    lx, ly = mod.luna(t)
    alba = max(0.0, t - 0.8) * 5

    def color(x, y, c, poema):
        if poema:
            return (255, 214, 150) if c > 'ÿ' else BLANCO
        if y >= mod.AGUA:
            return {'=': mezcla((236, 222, 170), (255, 230, 200), alba), '~': (112, 152, 204)}.get(c, (62, 92, 144))
        if y == mod.AGUA - 1:
            return mezcla((74, 104, 84), (120, 140, 110), alba)
        d = hypot((x - lx) / 2, y - ly)
        if d < 4:
            return mezcla((150, 136, 96), CREMA, mod.TONOS.index(c) / 9 if c in mod.TONOS else 1)
        if d < 5.5:
            return (150, 142, 112)
        return {'*': BLANCO, '+': (186, 198, 232)}.get(c, TENUE)
    return color


def fondo_luna(mod, t, arte_x):
    noche = recurso('noche', lambda: degradado((5, 8, 22), (14, 22, 50)))
    alba = recurso('alba', lambda: degradado((20, 28, 62), (92, 70, 86)))
    luz = recurso('luz', resplandor)
    k_alba = max(0.0, t - 0.8) * 5
    im = Image.blend(noche, alba, k_alba * 0.85).convert('RGBA') if k_alba > 0 else noche.convert('RGBA')
    lx, ly = mod.luna(t)
    im.alpha_composite(luz, (round(arte_x + lx * CW - luz.width / 2), round(ARTE_Y + (ly + .5) * CH - luz.height / 2)))
    return im


# · sol: el amanecer del primer día del año ·
def dia_sol(t):
    return min(1.0, t / 0.9)


def colores_sol(mod, t):
    k = dia_sol(t)
    sx, sy = mod.sol(t)
    px, py = mod.vuelo(t)
    px, py = int(px), int(py)
    cola = set()
    if t >= 0.3:
        for j in range(1, 5):
            cola.add((px - j // 2 + floor(sin(t * 40 - j) + 0.5), py + 1 + j))

    def color(x, y, c, poema):
        if poema:
            return (255, 196, 140) if c > 'ÿ' else BLANCO
        if t >= 0.3 and py - 1 <= y <= py + 1 and px - 1 <= x <= px + 2 and c != ' ':
            return (232, 58, 66) if c == '#' else (255, 236, 214)          # el papalote
        if (x, y) in cola and c == '~':
            return (255, 128, 112)
        if y >= mod.PUEBLO - 1 and mod.pueblo(x, y, t):
            if c == '#':
                return (255, 206, 96)                                       # una ventana encendida
            if c in '[]':
                return mezcla((120, 96, 80), (170, 130, 100), k)
            if c == '|':
                return mezcla((104, 84, 76), (176, 136, 108), k)
            return mezcla((96, 98, 140), (176, 150, 160), k)                  # los techos
        if y >= mod.monte(x):
            if c == '^' and y - mod.monte(x) >= 1:
                return mezcla((34, 54, 64), (62, 104, 92), k)                 # los árboles
            if c in ':.':
                return mezcla((150, 150, 196), (255, 214, 206), k)            # la nieve, rosada al alba
            return mezcla((96, 92, 150), (255, 176, 150), k)                  # la cumbre
        d = hypot((x - sx) / 2, y - sy)
        if d < 3.5:
            return mezcla((255, 96, 54), (255, 250, 222), (mod.TONOS.index(c) - 4) / 5)
        if d < 3.5 + 5 * t and c in '-\\|/':
            return mezcla((255, 226, 150), (236, 150, 96), (d - 3.5) / 5)     # los rayos
        if c in '~-':
            return mezcla((98, 92, 156), (255, 180, 156), k)                  # las nubes
        return {'*': BLANCO, '+': (186, 198, 232)}.get(c, TENUE)
    return color


def fondo_sol(mod, t, arte_x):
    k = dia_sol(t)
    horizonte = ARTE_Y + 17 * CH
    arriba = por_tiempo(k, [(0, (6, 8, 26)), (0.45, (24, 30, 80)), (1, (30, 60, 128))])
    medio = por_tiempo(k, [(0, (20, 18, 52)), (0.45, (120, 76, 120)), (1, (150, 178, 224))])
    cerca = por_tiempo(k, [(0, (40, 28, 66)), (0.45, (240, 132, 86)), (1, (255, 206, 150))])
    suelo = por_tiempo(k, [(0, (10, 10, 24)), (1, (40, 36, 60))])
    im = degradado_por([(0, arriba), (ARTE_Y + 6 * CH, medio), (horizonte, cerca), (horizonte + CH, suelo),
                        (H, (4, 6, 14))])
    sx, sy = mod.sol(t)
    luz = recurso('luz-sol', lambda: resplandor(360, (255, 196, 120), 120))
    cx, cy = en_pantalla(arte_x, sx + 0.5, sy + 0.5)
    im.alpha_composite(luz, (round(cx - luz.width / 2), round(cy - luz.height / 2)))
    d = ImageDraw.Draw(im)
    # la sierra, en silueta; las casas, un poco más claras
    monte = mezcla((14, 14, 38), (56, 54, 100), k)
    puntos = [en_pantalla(arte_x, x + 0.5, mod.monte(x) + 0.5) for x in range(mod.ANCHO)]
    d.polygon([en_pantalla(arte_x, 0, mod.monte(0) + 0.5)] + puntos + [
        en_pantalla(arte_x, mod.ANCHO, mod.monte(mod.ANCHO - 1) + 0.5), en_pantalla(arte_x, mod.ANCHO, mod.ALTO),
        en_pantalla(arte_x, 0, mod.ALTO)], fill=monte)
    pared, techo = mezcla((36, 28, 40), (104, 78, 70), k), mezcla((26, 26, 48), (70, 66, 104), k)
    for casa in range(5):
        x, y = 11 * casa + 5, mod.PUEBLO + casa % 2
        d.rectangle([*en_pantalla(arte_x, x - 3, y + 1), *en_pantalla(arte_x, x + 4, mod.ALTO)], fill=pared)
        d.polygon([en_pantalla(arte_x, x - 4, y + 1), en_pantalla(arte_x, x - 2.5, y - 0.3),
                   en_pantalla(arte_x, x + 3.5, y - 0.3), en_pantalla(arte_x, x + 5, y + 1)], fill=techo)
    return im


# · rosa ·
def colores_rosa(mod, t):
    def color(x, y, c, poema):
        if poema:
            return (255, 208, 218) if c > 'ÿ' else (255, 250, 242)
        if mod.flor(x, y, t):
            if c == '@':
                return (255, 226, 186)                                      # el corazón
            if c == '.':
                return (214, 196, 200)                                      # la sombra de los pétalos
            return (255, 253, 248)
        if y > mod.CY and mod.tallo(x, y):
            return {'|': (104, 164, 104), '~': (156, 206, 132), '=': (74, 140, 86)}.get(c, (178, 138, 100))
        return {'*': (246, 238, 170), '+': (190, 204, 146)}.get(c, (122, 146, 124))   # lucecitas del jardín
    return color


def fondo_rosa(mod, t, arte_x):
    a = mod.abre(t)
    im = recurso('jardin', lambda: degradado_por([(0, (18, 12, 30)), (ARTE_Y + 8 * CH, (22, 22, 40)),
                                                  (ARTE_Y + 20 * CH, (14, 40, 34)), (H, (6, 16, 16))])).copy()
    luz = recurso('luz-rosa', lambda: resplandor(330, (255, 232, 226), 110))
    tam = round(luz.width * (0.55 + 0.45 * a))
    halo = luz.resize((tam, tam))
    halo.putalpha(halo.getchannel('A').point(lambda v: v * (0.45 + 0.55 * a)))
    cx, cy = en_pantalla(arte_x, mod.CX + 0.5, mod.CY + 0.5)
    im.alpha_composite(halo, (round(cx - tam / 2), round(cy - tam / 2)))
    return im


# · nieve ·
def colores_nieve(mod, t):
    planta = mod.narciso([[' '] * mod.ANCHO for _ in range(mod.ALTO)], t)

    def color(x, y, c, poema):
        if poema:
            return (200, 222, 255) if c > 'ÿ' else (240, 246, 255)
        p = planta[y][x] if x < mod.ANCHO else ' '
        if p != ' ' and c == p:
            if c == 'o':
                return (255, 206, 84)                                       # la corona del narciso
            if c in '*,':
                return (255, 255, 250)                                      # pétalos y nieve en las hojas
            return mezcla((86, 150, 100), (112, 150, 120), mod.peso(t))     # las hojas
        if mod.suelo(x, y, t):
            return (230, 238, 250) if c == '_' else (178, 192, 216)
        return BLANCO if c == '*' else (186, 200, 228)
    return color


def fondo_nieve(mod, t, arte_x):
    claro = max(0.0, t - 0.75) * 4
    arriba = mezcla((18, 24, 40), (40, 50, 72), claro)
    medio = mezcla((34, 42, 62), (66, 78, 102), claro)
    abajo = mezcla((54, 64, 86), (92, 104, 128), claro)
    im = degradado_por([(0, arriba), (ARTE_Y + 13 * CH, medio), (ARTE_Y + 26 * CH, abajo), (H, (10, 12, 22))])
    # el banco de nieve, debajo de sus letras
    d = ImageDraw.Draw(im)
    cima = []
    for x in range(mod.ANCHO):
        y = next((y for y in range(mod.ALTO) if mod.suelo(x, y, t)), mod.ALTO)
        cima += [en_pantalla(arte_x, x, y + 0.45), en_pantalla(arte_x, x + 1, y + 0.45)]
    d.polygon(cima + [en_pantalla(arte_x, mod.ANCHO, mod.ALTO), en_pantalla(arte_x, 0, mod.ALTO)],
              fill=mezcla((70, 80, 106), (112, 124, 150), mod.peso(t)))
    return im


PINTORES = {'luna': (fondo_luna, colores_luna), 'sol': (fondo_sol, colores_sol), 'rosa': (fondo_rosa, colores_rosa),
            'nieve': (fondo_nieve, colores_nieve)}


def pinta_arte(mod, t, color_de):
    """El cuadro de texto → imagen RGBA del tamaño de la rejilla."""
    im = Image.new('RGBA', (mod.ANCHO * CW, mod.ALTO * CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    filas = mod.cuadro(t)
    limpias = mod.escribe([' ' * mod.ANCHO for _ in range(mod.ALTO)], t)   # sólo el poema
    color = color_de(mod, t)
    for y, fila in enumerate(filas):
        # dónde cae el verso de esta fila (en casillas), para pintarlo de otro color
        solo = limpias[y]
        ini = len(solo) - len(solo.lstrip(' '))
        fin = ini + ancho_casillas(solo.strip(' '))
        x = 0
        for c in fila:
            a = 2 if c > 'ÿ' else 1
            if c != ' ':
                letra(d, x * CW, y * CH, c, color(x, y, c, solo.strip() != '' and ini <= x < fin) + (255,))
            x += a
    return im


# ─────────────────────────── el código ───────────────────────────
C_COD = {'normal': (224, 230, 242), 'clave': (244, 124, 156), 'texto': (232, 196, 124), 'numero': (184, 156, 244),
         'nota': (112, 146, 126), 'def': (130, 204, 255), 'propia': (126, 222, 200), 'signo': (164, 176, 204)}
PROPIAS = {'range', 'sum', 'map', 'len', 'max', 'int', 'print', 'round', 'enumerate', 'abs', 'sin', 'hypot',
           'min', 'cos', 'atan2', 'exp', 'floor', 'list'}


def pinta_codigo(ruta):
    """Todo el código, coloreado, en una imagen alta (una fila de 36 px por línea)."""
    fuente_txt = open(ruta, encoding='utf-8').read()
    lineas = fuente_txt.split('\n')
    while lineas and not lineas[-1].strip():
        lineas.pop()
    cols = (CODIGO[2] - CODIGO[0] - 2 * CW) // CW
    largas = [(i + 1, len(l)) for i, l in enumerate(lineas) if ancho_casillas(l) > cols]
    if largas:
        raise SystemExit(f'líneas que no caben en {cols} columnas: {largas}')
    color = [[C_COD['normal']] * len(l) for l in lineas]
    previo = None
    for tok in tokenize.generate_tokens(io.StringIO(fuente_txt).readline):
        tipo = None
        if tok.type == tokenize.COMMENT:
            tipo = 'nota'
        elif tok.type == tokenize.STRING:
            tipo = 'texto'
        elif tok.type == tokenize.NUMBER:
            tipo = 'numero'
        elif tok.type == tokenize.OP:
            tipo = 'signo'
        elif tok.type == tokenize.NAME:
            tipo = ('clave' if keyword.iskeyword(tok.string) else 'def' if previo == 'def'
                    else 'propia' if tok.string in PROPIAS else None)
        if tok.type == tokenize.NAME or tok.type == tokenize.OP:
            previo = tok.string
        if not tipo:
            continue
        (f0, c0), (f1, c1) = tok.start, tok.end
        for f in range(f0, f1 + 1):
            if f - 1 >= len(lineas):
                break
            a = c0 if f == f0 else 0
            b = c1 if f == f1 else len(lineas[f - 1])
            for c in range(a, b):
                color[f - 1][c] = C_COD[tipo]
    im = Image.new('RGBA', (cols * CW, len(lineas) * CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y, l in enumerate(lineas):
        x = 0
        for i, c in enumerate(l):
            letra(d, x * CW, y * CH, c, color[y][i] + (255,))
            x += 2 if (c > 'ÿ' and c != 'ō') else 1
    return im, len(lineas)


# ─────────────────────────── la música ───────────────────────────
def _vlq(d, i):
    v = 0
    while True:
        b = d[i]; i += 1
        v = (v << 7) | (b & 0x7F)
        if not b & 0x80:
            return v, i


def leer_midi(ruta):
    """→ [(inicio_s, fin_s, nota, pista)] con el tempo del propio archivo."""
    d = open(ruta, 'rb').read()
    assert d[:4] == b'MThd', 'no es un MIDI'
    hl = struct.unpack('>I', d[4:8])[0]
    _f, ntr, div = struct.unpack('>HHH', d[8:14])
    i, tempos, crudas = 8 + hl, [], []
    for pista in range(ntr):
        if d[i:i + 4] != b'MTrk':
            break
        ln = struct.unpack('>I', d[i + 4:i + 8])[0]
        j, fin = i + 8, i + 8 + ln
        i = fin
        tick, estado, abiertas = 0, None, {}
        while j < fin:
            dt, j = _vlq(d, j)
            tick += dt
            b = d[j]
            if b == 0xFF:
                tipo = d[j + 1]
                ln2, k = _vlq(d, j + 2)
                if tipo == 0x51:
                    tempos.append((tick, int.from_bytes(d[k:k + ln2], 'big')))
                j = k + ln2
                continue
            if b in (0xF0, 0xF7):
                ln2, k = _vlq(d, j + 1)
                j = k + ln2
                continue
            if b & 0x80:
                estado = b
                j += 1
            tipo, can = estado & 0xF0, estado & 0x0F
            if tipo in (0xC0, 0xD0):
                j += 1
                continue
            x, y = d[j], d[j + 1]
            j += 2
            if tipo == 0x90 and y > 0:
                abiertas.setdefault((can, x), []).append(tick)
            elif tipo == 0x80 or (tipo == 0x90 and y == 0):
                pila = abiertas.get((can, x))
                if pila:
                    crudas.append((pila.pop(0), tick, x, pista))
    tempos = sorted(tempos) or [(0, 500000)]

    def seg(tick):
        s, t0, us = 0.0, 0, tempos[0][1]
        for tk, u in tempos:
            if tk >= tick:
                break
            s += (tk - t0) * us / 1e6 / div
            t0, us = tk, u
        return s + (tick - t0) * us / 1e6 / div
    return sorted((seg(a), seg(b), n, p) for a, b, n, p in crudas)


def sintetiza(notas, dur, ruta, sr=44100, pedal=2.2):
    """Un piano sencillo: parciales que se apagan, pedal puesto y algo de sala. → WAV estéreo de 16 bits."""
    n = int((dur + 4) * sr)
    izq, der = np.zeros(n), np.zeros(n)
    for t0, t1, m, vol in notas:
        if t0 >= dur:
            continue
        f = 440 * 2 ** ((m - 69) / 12)
        largo = min(t1 - t0 + pedal, 7.0)               # con pedal: la cuerda sigue sonando
        t = np.arange(int(largo * sr)) / sr
        tau = 1.5 * (261.6 / f) ** 0.45
        onda = np.zeros_like(t)
        for k in range(1, 9):
            if f * k > 7000:
                break
            fk = f * k * (1 + 0.0004 * k * k) ** 0.5    # la cuerda de verdad desafina un poco hacia arriba
            onda += np.sin(2 * np.pi * fk * t) / k ** 1.5 * np.exp(-t / (tau / k ** 0.75))
        onda *= (1 - np.exp(-t / 0.006)) * vol
        suelta = np.clip((largo - t) / 0.5, 0, 1)        # se apaga al final, sin chasquido
        onda *= suelta
        pan = np.clip((m - 40) / 50, 0.15, 0.85)
        a = int(t0 * sr)
        b = min(n, a + len(onda))
        izq[a:b] += onda[:b - a] * (1 - pan)
        der[a:b] += onda[:b - a] * pan
    # la sala: ruido que se apaga, por convolución
    rng = np.random.default_rng(7)
    cola = int(2.2 * sr)
    tc = np.arange(cola) / sr
    salida = []
    for canal in (izq, der):
        ir = rng.standard_normal(cola) * np.exp(-tc / 0.7)
        ir[:int(0.012 * sr)] = 0
        tam = 1 << int(np.ceil(np.log2(n + cola)))
        humedo = np.fft.irfft(np.fft.rfft(canal, tam) * np.fft.rfft(ir, tam), tam)[:n]
        humedo *= 0.16 * np.abs(canal).max() / (np.abs(humedo).max() or 1)
        salida.append(canal + humedo)
    x = np.stack(salida, 1)[:int(dur * sr)]
    tt = np.arange(len(x)) / sr
    x *= np.clip(tt / 0.4, 0, 1)[:, None] * np.clip((dur - tt) / 3.0, 0, 1)[:, None]
    x *= 0.7 / np.abs(x).max()
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def musica(cfg, dur, ruta):
    crudas = leer_midi(os.path.join(AQUI, cfg['midi']))
    notas = []
    if 'voces' not in cfg:                      # la luna, tal cual salió en el piloto
        for t0, t1, m, pista in crudas:
            m += cfg.get('transponer', 0)
            bajo = pista == 2
            notas.append((t0, t1, m, 0.5 if bajo else 0.34 if (t1 - t0) < 0.4 else 0.62))   # arpegio suave, canto arriba
            if bajo and cfg.get('bajo_octava') and t1 - t0 >= 1.5:
                notas.append((t0, t1, m - 12, 0.42))
        sintetiza(notas, dur, ruta)
        return
    # voces: {pista: (volumen de las notas cortas, de las largas)}; la nota más alta de cada acorde de la pista
    # `canto` suena un poco más; `vueltas`: la pieza entera otra vez, en seguida (desde la anacrusa, si la hay);
    # `tempo`: 1.2 = un 20 % más rápido
    tempo = cfg.get('tempo', 1.0)
    vuelta = max(t1 for _, t1, _, _ in crudas) - cfg.get('anacrusa', 0)
    vueltas = cfg.get('vueltas', 1)
    arriba = {}
    for t0, _, m, pista in crudas:
        arriba[(round(t0, 3), pista)] = max(arriba.get((round(t0, 3), pista), 0), m)
    for v in range(vueltas):
        for t0, t1, m, pista in crudas:
            if v < vueltas - 1:
                if t0 >= vuelta:
                    continue
                t1 = min(t1, vuelta)
            corta, larga = cfg['voces'].get(pista, (0, 0))
            vol = corta if (t1 - t0) / tempo < 0.3 else larga
            if pista == cfg.get('canto') and arriba[(round(t0, 3), pista)] == m:
                vol *= 1.3
            if vol > 0:
                notas.append(((t0 + v * vuelta) / tempo, (t1 + v * vuelta) / tempo, m + cfg.get('transponer', 0), vol))
    sintetiza(notas, dur, ruta, pedal=cfg.get('pedal', 2.2))


# ─────────────────────────── el montaje ───────────────────────────
def componer(nombre, salida, solo_cuadro=None):
    cfg = POEMAS[nombre]
    archivo = cfg.get('modulo', nombre)
    mod = Programa(importlib.import_module(archivo), cfg)
    fondo, colores = PINTORES[cfg['pintor']]
    anim = cfg['segundos']
    ENTRADA, COLA = 1.0, 3.5
    total = ENTRADA + anim + COLA
    codigo, n_lineas = pinta_codigo(os.path.join(AQUI, archivo + '.py'))
    x0, y0, x1, y1 = CODIGO
    alto_ventana = y1 - y0 - CABECERA - 18
    recorrido = max(0, n_lineas * CH - alto_ventana + CH)
    # la ventana del código se desvanece arriba y abajo
    vel = np.ones((alto_ventana, codigo.width), np.float32)
    borde = 44
    vel[:borde] *= np.linspace(0, 1, borde)[:, None]
    vel[-borde:] *= np.linspace(1, 0, borde)[:, None]
    arte_x = (W - mod.ANCHO * CW) // 2

    fijo = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(fijo)
    if cfg.get('sombra'):                       # sobre un cielo claro, el título y el autor llevan sombra
        centrado(d, 56, cfg['titulo'], (0, 0, 0, 140), 60)
        centrado(d, 131, cfg['autor'], (0, 0, 0, 150))
    centrado(d, 52, cfg['titulo'], CREMA, 60)
    centrado(d, 128, cfg['autor'], (150, 160, 196) if not cfg.get('sombra') else (196, 204, 230))
    d.rounded_rectangle((x0, y0, x1, y1), 18, fill=(8, 12, 28, 236), outline=(44, 58, 98, 255), width=3)
    d.line((x0 + 3, y0 + CABECERA, x1 - 3, y0 + CABECERA), fill=(44, 58, 98, 255), width=3)
    for i, c in enumerate(((236, 106, 94), (244, 190, 80), (98, 196, 84))):
        d.ellipse((x0 + 24 + i * 34, y0 + 17, x0 + 44 + i * 34, y0 + 37), fill=c + (255,))
    texto(d, x0 + 140, y0 + 9, archivo + '.py', (170, 182, 214))
    texto(d, x0, 1838, 'ayotl.dev', CREMA)
    texto(d, x1 - ancho_casillas(cfg['musica']) * CW, 1838, cfg['musica'], (150, 160, 196))

    cache = {}

    def cuadro(seg):
        ta = min(max(seg - ENTRADA, 0), anim)
        paso = int(ta * 10)                              # el dibujo cambia 10 veces por segundo
        t = paso / (anim * 10)
        if cache.get('paso') != paso:
            cache['paso'], cache['arte'] = paso, pinta_arte(mod, t, colores)
        im = fondo(mod, t, arte_x)
        im.alpha_composite(cache['arte'], (arte_x, ARTE_Y))
        im.alpha_composite(fijo)
        # el código, subiendo
        k = min(max((seg - 2.5) / (total - 2.5 - 3.0), 0), 1)
        dy = round(k * recorrido) - CH // 2
        tira = Image.new('RGBA', (codigo.width, alto_ventana), (0, 0, 0, 0))
        tira.paste(codigo, (0, -dy))
        a = np.asarray(tira).copy()
        a[..., 3] = (a[..., 3] * vel).astype(np.uint8)
        im.alpha_composite(Image.fromarray(a, 'RGBA'), (x0 + CW, y0 + CABECERA + 9))
        im = im.convert('RGB')
        negro = min(seg / 0.6, 1) * min((total - seg) / 1.0, 1)
        if negro < 1:
            im = Image.blend(Image.new('RGB', (W, H)), im, max(negro, 0))
        return im

    if solo_cuadro is not None:
        ruta = salida.replace('.mp4', f'-{solo_cuadro:.2f}.png')
        cuadro(ENTRADA + solo_cuadro * anim).save(ruta)
        print('cuadro →', ruta)
        return
    wav = salida.replace('.mp4', '.wav')
    musica(cfg, total, wav)
    print('música →', wav, f'({total:.1f} s)', flush=True)
    ff = subprocess.Popen([FFMPEG, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                           salida], stdin=subprocess.PIPE)
    try:
        cuadros = int(total * FPS)
        for i in range(cuadros):
            ff.stdin.write(cuadro(i / FPS).tobytes())
            if i % 150 == 0:
                print(f'  {i}/{cuadros}', flush=True)
    finally:
        ff.stdin.close()
        ff.wait()
    os.remove(wav)
    print('vídeo →', salida, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('poema', choices=sorted(POEMAS))
    ap.add_argument('--salida')
    ap.add_argument('--cuadro', type=float, help='sólo un PNG de ese instante (0 a 1)')
    a = ap.parse_args()
    componer(a.poema, a.salida or os.path.join(AQUI, '..', 'salida', f'poema-{a.poema}.mp4'), a.cuadro)
