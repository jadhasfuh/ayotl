#!/usr/bin/env python3
"""Las escenas pixel de la anécdota de Nintendo y Sony (la «Play Station» con lector de CD para la Super Nintendo,
presentada en el CES de 1991), dibujadas aquí con código: nada de logotipos, fotos, capturas ni la forma exacta de
ninguna consola (son cajas genéricas). Lienzos de 150x150 a 5x (750x750), con las herramientas de
lo-conoces/arte_sweet_home.py, anecdotas/arte_atari.py y anecdotas/arte_intel.py. Lo único escrito dentro de los
dibujos son años, cifras y «CES», para que sirvan en los dos idiomas.

  "/Users/jadhasfuh/Documents/code challenge/.venv/bin/python" tools/comerciales/anecdotas/arte_nintendo_sony.py
"""
import os, random, sys
from PIL import ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'lo-conoces')); sys.path.insert(0, AQUI)
import arte_sweet_home as b
from arte_sweet_home import lienzo, guardar, texto, NEGRO, T
from arte_atari import CREMA, GRIS, PLATA, ORO, ROJO, MADERA, MADERA2
from arte_intel import persona2, chip

b.SALIDA = os.path.join(AQUI, 'nintendo-sony')
GRIS_C, GRIS_C2, GRIS_C3 = (204, 204, 210), (168, 168, 178), (120, 120, 132)
MORADO = (110, 90, 160)


def consola_cd(d, x, y, esc=1):
    """Una consola genérica de cartucho con lector de CD arriba: la caja gris, la ranura y la bandeja del disco."""
    k = lambda v: round(v * esc)
    d.rounded_rectangle([x, y + k(10), x + k(64), y + k(34)], k(3), fill=GRIS_C, outline=GRIS_C3)
    d.rectangle([x + k(4), y + k(14), x + k(60), y + k(16)], fill=GRIS_C2)
    d.rectangle([x + k(6), y + k(4), x + k(30), y + k(12)], fill=GRIS_C2, outline=GRIS_C3)          # la ranura del cartucho
    d.rectangle([x + k(9), y + k(6), x + k(27), y + k(8)], fill=(50, 50, 58))
    d.ellipse([x + k(34), y - k(4), x + k(62), y + k(14)], fill=GRIS_C2, outline=GRIS_C3)         # la tapa del CD
    d.ellipse([x + k(44), y + k(2), x + k(52), y + k(8)], fill=GRIS_C3)
    for i, c in enumerate(((200, 60, 60), (60, 160, 90))):
        d.rectangle([x + k(8 + 8 * i), y + k(22), x + k(13 + 8 * i), y + k(26)], fill=c)            # los botones
    d.rectangle([x + k(36), y + k(22), x + k(58), y + k(30)], fill=(60, 60, 70))                   # la bandeja
    d.rectangle([x + k(38), y + k(25), x + k(56), y + k(26)], fill=GRIS_C3)


def disco(d, x, y, r=10):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(214, 220, 232), outline=GRIS_C3)
    d.arc([x - r + 2, y - r + 2, x + r - 2, y + r - 2], 200, 260, fill=(150, 200, 240), width=2)
    d.arc([x - r + 3, y - r + 3, x + r - 3, y + r - 3], 20, 80, fill=(240, 180, 200), width=2)
    d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(40, 40, 48))


def escenario(d, foco=True):
    d.rectangle([0, 0, T, T], fill=(16, 14, 30))
    d.rectangle([0, 96, T, 108], fill=(70, 50, 90)); d.rectangle([0, 96, T, 98], fill=(110, 86, 140))   # la tarima
    for x in range(0, T, 30):                                                                            # el telón
        d.rectangle([x, 0, x + 14, 92], fill=(60, 26, 50)); d.rectangle([x + 14, 0, x + 30, 92], fill=(74, 32, 60))
    if foco:
        d.polygon([(60, 0), (90, 0), (118, 96), (32, 96)], fill=(70, 56, 80))
        d.polygon([(66, 0), (84, 0), (104, 96), (46, 96)], fill=(96, 80, 104))


def publico(d, y0=112, colores=None):
    r = random.Random(y0)
    for fila in range(3):
        for i in range(10):
            x = 2 + i * 15 + (7 if fila % 2 else 0) + r.randrange(-2, 3); y = y0 + fila * 13
            d.rectangle([x + 2, y, x + 8, y + 6], fill=(30, 22, 20)); d.rectangle([x, y + 6, x + 10, y + 14], fill=r.choice(colores or ((60, 70, 110), (110, 60, 60), (70, 100, 70), (90, 90, 100))))


def escena_ces():
    im, d = lienzo((0, 0, 0)); escenario(d)
    d.rectangle([52, 78, 98, 96], fill=(40, 36, 60), outline=(120, 110, 150))                          # el pedestal
    consola_cd(d, 43, 46, 1)
    disco(d, 112, 40, 9)
    for x, y in ((24, 30), (128, 20), (36, 60), (118, 66)):                                             # los destellos
        d.line([(x - 3, y), (x + 3, y)], fill=ORO); d.line([(x, y - 3), (x, y + 3)], fill=ORO)
    texto(d, (75, 6), 'CES 1991', CREMA, 8)
    publico(d)
    guardar(im, '1-ces.png')


def escena_sorpresa():
    im, d = lienzo((0, 0, 0)); escenario(d)
    d.rectangle([92, 70, 110, 96], fill=(80, 64, 50)); d.rectangle([90, 66, 112, 70], fill=(110, 90, 70))   # el atril
    d.line([(100, 66), (96, 58)], fill=GRIS); d.ellipse([93, 55, 98, 59], fill=(40, 40, 46))
    persona2(im, 114, 96, (50, 56, 80))
    d = ImageDraw.Draw(im); d.fontmode = '1'
    disco(d, 40, 50, 14)                                                                                # el CD, que se va con otro
    d.line([(58, 50), (82, 50)], fill=CREMA, width=2); d.polygon([(82, 45), (90, 50), (82, 55)], fill=CREMA)
    publico(d)
    for x in (18, 62, 106):
        texto(d, (x, 98), '!', ORO, 8)
    texto(d, (75, 6), 'CES 1991', CREMA, 8)
    guardar(im, '2-sorpresa.png')


def escena_contrato():
    im, d = lienzo((40, 36, 52)); d.rectangle([0, 104, T, T], fill=MADERA)
    for i in range(5):
        d.line([(0, 112 + 9 * i), (T, 112 + 9 * i)], fill=MADERA2)
    d.polygon([(34, 10), (110, 10), (118, 120), (26, 120)], fill=CREMA)                                 # el contrato
    for i in range(9):
        d.line([(40, 22 + 8 * i), (104 - (i * 7) % 24, 22 + 8 * i)], fill=GRIS)
    d.line([(40, 106), (64, 104), (58, 110), (70, 108)], fill=(40, 60, 150), width=1)                  # una firma
    d.line([(80, 106), (90, 102), (98, 110)], fill=(150, 40, 40), width=1)
    d.line([(26, 16), (120, 116)], fill=ROJO, width=4)                                                  # roto
    disco(d, 128, 30, 12)
    for i in range(3):                                                                                  # el dinero de los CD
        d.ellipse([118 + 6 * i, 58 + 4 * i, 128 + 6 * i, 64 + 4 * i], fill=ORO, outline=(170, 130, 40))
    guardar(im, '3-contrato.png')


def escena_chip():
    im, d = lienzo((26, 40, 34))
    for i in range(10):                                                                                 # la tarjeta de circuito
        d.line([(0, 12 + 14 * i), (T, 12 + 14 * i)], fill=(36, 60, 48))
        d.line([(12 + 14 * i, 0), (12 + 14 * i, T)], fill=(36, 60, 48))
    chip(d, 40, 50, 70, 34, patas=10, pata=ORO)
    for i, (x, y) in enumerate(((20, 24), (126, 30), (24, 116), (124, 112))):                           # las notas: es el chip del sonido
        d.ellipse([x, y + 8, x + 7, y + 13], fill=CREMA); d.rectangle([x + 6, y - 4, x + 7, y + 10], fill=CREMA)
        d.polygon([(x + 7, y - 4), (x + 12, y - 1), (x + 12, y + 1), (x + 7, y - 2)], fill=CREMA)
    for i in range(3):                                                                                  # las ondas del sonido
        d.arc([84 + 6 * i, 54 - 4 * i, 104 + 10 * i, 80 + 4 * i], -50, 50, fill=(160, 220, 240), width=2)
    persona2(im, 24, 146, (230, 230, 236))                                                              # el ingeniero, de bata
    guardar(im, '4-chip.png')


def escena_1994():
    im, d = lienzo((24, 22, 40))
    r = random.Random(2)
    for _ in range(50):
        d.point((r.randrange(T), r.randrange(T)), fill=(70, 66, 110))
    d.rectangle([0, 112, T, T], fill=(56, 50, 70))
    # una consola de discos genérica: la caja gris con la tapa redonda abierta y su control
    d.rounded_rectangle([34, 70, 116, 104], 4, fill=GRIS_C, outline=GRIS_C3)
    d.ellipse([46, 50, 104, 74], fill=GRIS_C2, outline=GRIS_C3); d.ellipse([54, 54, 96, 70], fill=(60, 60, 70))
    disco(d, 75, 40, 16)
    d.rectangle([40, 90, 52, 96], fill=GRIS_C2); d.rectangle([98, 90, 110, 96], fill=GRIS_C2)
    d.line([(100, 104), (110, 114), (124, 116)], fill=(40, 40, 46), width=2)
    d.rounded_rectangle([118, 112, 146, 126], 5, fill=GRIS_C2, outline=GRIS_C3)
    for i, c in enumerate((GRIS_C3, GRIS_C3, GRIS_C3, GRIS_C3)):
        d.ellipse([134 + (i % 2) * 5, 114 + (i // 2) * 5, 137 + (i % 2) * 5, 117 + (i // 2) * 5], fill=c)
    texto(d, (75, 8), '1994', CREMA, 16)
    guardar(im, '5-1994.png')


def escena_subasta():
    im, d = lienzo((50, 30, 34)); d.rectangle([0, 108, T, T], fill=(90, 56, 46))
    for x in range(0, T, 16):
        d.rectangle([x, 0, x + 8, 108], fill=(58, 34, 40))
    d.rectangle([30, 82, 120, 108], fill=MADERA); d.rectangle([26, 78, 124, 84], fill=(150, 96, 52))      # la mesa
    consola_cd(d, 43, 44, 1)
    d.rectangle([100, 10, 106, 40], fill=(120, 76, 40)); d.rectangle([92, 6, 114, 16], fill=(150, 96, 52))   # el martillo
    d.line([(118, 8), (124, 4)], fill=ORO); d.line([(118, 14), (126, 14)], fill=ORO); d.line([(88, 8), (82, 4)], fill=ORO)
    texto(d, (75, 116), '$360,000', ORO, 8)
    texto(d, (40, 18), '2020', CREMA, 8)
    for i in range(4):
        b.persona(d, 8 + i * 38, 148, ((90, 140, 200), (200, 110, 70), (120, 160, 90), (180, 90, 180))[i], i % 2, True)
    guardar(im, '6-subasta.png')


def escena_pregunta():
    im, d = lienzo((20, 18, 44)); r = random.Random(5)
    for _ in range(50):
        d.point((r.randrange(T), r.randrange(90)), fill=(90, 86, 140))
    d.rectangle([0, 112, T, T], fill=MADERA)
    for i in range(4):
        d.line([(0, 120 + 9 * i), (T, 120 + 9 * i)], fill=MADERA2)
    consola_cd(d, 11, 84, 0.9)
    disco(d, 112, 96, 14)
    d.rectangle([76, 100, 92, 118], fill=(34, 32, 38)); d.rectangle([79, 104, 89, 112], fill=(200, 60, 60))   # un cartucho
    texto(d, (75, 20), '?', CREMA, 24)
    guardar(im, '7-pregunta.png')


if __name__ == '__main__':
    for f in (escena_ces, escena_sorpresa, escena_contrato, escena_chip, escena_1994, escena_subasta, escena_pregunta):
        f()
    print('listo:', b.SALIDA)
