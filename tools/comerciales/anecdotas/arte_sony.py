#!/usr/bin/env python3
"""Las escenas pixel de la anécdota de los inicios de Sony (la olla arrocera que no salía bien), dibujadas aquí con
código: nada de logotipos, fotos ni capturas. Lienzos de 150x150 a 5x (750x750), con las herramientas de
lo-conoces/arte_sweet_home.py, anecdotas/arte_atari.py y anecdotas/arte_intel.py. Lo único escrito dentro de los
dibujos son años y las dos palabras de donde sale el nombre, para que sirvan en los dos idiomas.

  "/Users/jadhasfuh/Documents/code challenge/.venv/bin/python" tools/comerciales/anecdotas/arte_sony.py
"""
import os, random, sys
from PIL import ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'lo-conoces')); sys.path.insert(0, AQUI)
import arte_sweet_home as b
from arte_sweet_home import lienzo, guardar, texto, NEGRO, T
from arte_atari import CREMA, GRIS, PLATA, ORO, ROJO, MADERA, MADERA2
from arte_intel import persona2

b.SALIDA = os.path.join(AQUI, 'sony')
CENIZA, CENIZA2, CENIZA3 = (70, 64, 70), (96, 88, 92), (128, 118, 118)
ALUMINIO = (200, 204, 214)
ARROZ, CRUDO, QUEMADO = (246, 244, 236), (214, 206, 176), (40, 30, 26)


def vapor(d, x, y, n=3, color=(230, 230, 236)):
    for i in range(n):
        cx = x + i * 6
        for j in range(4):
            d.point((cx + (1 if j % 2 else -1), y - j * 3), fill=color); d.point((cx + (1 if j % 2 else -1), y - j * 3 - 1), fill=color)


def humo(d, x, y, color=(150, 150, 156)):
    for i, (dx, dy, r) in enumerate(((0, 0, 3), (3, -6, 4), (-1, -13, 5), (4, -21, 4))):
        d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=color)


def escena_taller():
    im, d = lienzo((44, 34, 52))
    for y0, c in ((0, (44, 34, 52)), (40, (80, 54, 64)), (70, (130, 80, 70))):
        d.rectangle([0, y0, T, T], fill=c)
    r = random.Random(3)
    for x0, an, al in ((0, 18, 30), (16, 14, 18), (112, 16, 26), (128, 22, 40)):                      # las ruinas
        d.rectangle([x0, 120 - al, x0 + an, 120], fill=(30, 26, 34))
        for k in range(4):
            px = x0 + r.randrange(an); d.polygon([(px, 120 - al), (px + 3, 120 - al - r.randrange(2, 7)), (px + 6, 120 - al)], fill=(30, 26, 34))
    d.rectangle([34, 30, 110, 120], fill=CENIZA)                                                     # la tienda departamental, quemada
    d.rectangle([34, 30, 110, 34], fill=CENIZA3)
    for piso in range(4):
        for c in range(5):
            x, y = 40 + c * 14, 40 + piso * 20
            lit = (piso, c) == (1, 3)
            d.rectangle([x, y, x + 8, y + 10], fill=(250, 206, 110) if lit else (24, 20, 28))
    d.rectangle([82, 60, 90, 70], fill=(250, 206, 110)); d.rectangle([84, 64, 88, 68], fill=(120, 80, 40))   # la luz del taller y el radio
    d.line([(46, 30), (50, 44), (47, 52), (52, 66)], fill=(40, 36, 44)); d.line([(100, 34), (96, 50), (102, 58)], fill=(40, 36, 44))   # las grietas
    d.line([(60, 96), (64, 108), (60, 120)], fill=(40, 36, 44))
    d.rectangle([0, 120, T, T], fill=(56, 48, 50))
    for _ in range(40):                                                                              # los escombros
        x, y = r.randrange(T), r.randrange(122, T); d.rectangle([x, y, x + r.randrange(1, 4), y + 1], fill=r.choice((CENIZA2, CENIZA3, (40, 34, 36))))
    b.persona(d, 66, 140, (110, 120, 90)); b.persona(d, 80, 142, (90, 100, 130), 1)
    texto(d, (75, 8), '1945', CREMA, 16)
    guardar(im, '1-taller.png')


def tazon(d, x, y, relleno, granos):
    d.chord([x, y - 6, x + 30, y + 18], 0, 180, fill=(170, 60, 50)); d.chord([x + 2, y - 4, x + 28, y + 10], 180, 360, fill=relleno)
    d.rectangle([x + 2, y + 2, x + 28, y + 3], fill=relleno)
    r = random.Random(x)
    for _ in range(14):
        d.point((x + 5 + r.randrange(20), y - 2 + r.randrange(5)), fill=granos)
    d.rectangle([x + 10, y + 18, x + 20, y + 20], fill=(140, 50, 40))


def escena_olla():
    im, d = lienzo((40, 36, 50)); d.rectangle([0, 112, T, T], fill=MADERA)
    for i in range(4):
        d.line([(0, 118 + 9 * i), (T, 118 + 9 * i)], fill=MADERA2)
    # la tina de madera, con el arroz y las dos placas de aluminio en el fondo
    d.polygon([(42, 40), (108, 40), (102, 104), (48, 104)], fill=(176, 120, 66))
    for x in range(48, 104, 8):
        d.line([(x, 41), (x + (2 if x > 75 else -1), 103)], fill=(140, 92, 48))
    for y in (52, 88):
        d.rectangle([44, y, 106, y + 3], fill=(90, 90, 100))
    d.ellipse([42, 34, 108, 46], fill=(140, 92, 48)); d.ellipse([46, 36, 104, 44], fill=(200, 210, 220))   # el agua con el arroz
    for i in range(18):
        d.point((50 + (i * 13) % 52, 38 + (i * 7) % 5), fill=ARROZ)
    d.rectangle([56, 22, 60, 39], fill=ALUMINIO); d.rectangle([90, 22, 94, 39], fill=ALUMINIO)        # las placas
    d.line([(58, 22), (58, 14), (120, 14), (128, 30)], fill=(30, 30, 34), width=2)
    d.line([(92, 22), (92, 18), (116, 18), (124, 32)], fill=(30, 30, 34), width=2)
    d.rectangle([120, 30, 132, 38], fill=(230, 226, 214)); d.rectangle([123, 38, 124, 42], fill=PLATA); d.rectangle([128, 38, 129, 42], fill=PLATA)   # la clavija
    vapor(d, 64, 30); d.line([(108, 6), (114, 10), (110, 12), (116, 16)], fill=ORO)                  # la chispa
    tazon(d, 8, 120, CRUDO, (180, 170, 140))                                                          # crudo…
    tazon(d, 112, 120, QUEMADO, (80, 60, 50)); humo(d, 126, 108)                                    # …o quemado
    guardar(im, '2-olla.png')


def cojin(d, x, y):
    d.rounded_rectangle([x, y, x + 34, y + 16], 5, fill=(150, 70, 60)); d.rounded_rectangle([x + 2, y + 2, x + 32, y + 14], 4, outline=(110, 50, 44))
    for i in range(5):
        d.line([(x + 5 + 6 * i, y + 4), (x + 8 + 6 * i, y + 12)], fill=(240, 160, 70))
    d.line([(x + 34, y + 10), (x + 42, y + 14), (x + 46, y + 24)], fill=(30, 30, 34), width=2)


def escena_fundacion():
    im, d = lienzo((70, 62, 76)); d.rectangle([0, 104, T, T], fill=(110, 90, 76))
    for x in range(0, T, 10):
        d.line([(x, 104), (x, T)], fill=(96, 78, 66))
    d.rectangle([18, 14, 74, 50], fill=CREMA, outline=(140, 130, 110))                              # el calendario
    d.rectangle([18, 14, 74, 24], fill=ROJO); texto(d, (46, 15), '1946', CREMA, 8)
    texto(d, (46, 30), '7', NEGRO, 16)
    d.rectangle([92, 20, 136, 52], fill=(40, 46, 60), outline=(130, 120, 110))                     # la ventana con escombros
    d.polygon([(92, 52), (96, 40), (104, 46), (112, 36), (122, 44), (136, 38), (136, 52)], fill=(30, 26, 34))
    persona2(im, 36, 112, (110, 120, 90)); persona2(im, 62, 112, (70, 80, 110))                     # Ibuka y Morita
    d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rectangle([50, 82, 62, 85], fill=b.PIEL)                                                       # el apretón de manos
    cojin(d, 92, 112)                                                                                # el cojín eléctrico, echando humo
    humo(d, 104, 104); humo(d, 116, 100, (130, 130, 136))
    d.rectangle([20, 126, 52, 142], fill=(176, 140, 90)); d.line([(20, 126), (52, 142)], fill=(140, 100, 60))   # una caja
    guardar(im, '3-fundacion.png')


def carrete(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 58, 62)); d.ellipse([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], fill=(120, 84, 50))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=ALUMINIO)
    for a, bb in ((-1, -1), (1, 1), (1, -1), (-1, 1)):
        d.line([(cx, cy), (cx + a * (r - 5), cy + bb * (r - 5))], fill=(60, 58, 62))


def escena_grabadora():
    im, d = lienzo((36, 40, 58)); d.rectangle([0, 118, T, T], fill=(70, 62, 66))
    d.rectangle([20, 104, 130, 118], fill=MADERA); d.rectangle([24, 118, 30, 146], fill=MADERA2); d.rectangle([120, 118, 126, 146], fill=MADERA2)   # la mesa
    d.rectangle([26, 34, 124, 104], fill=(150, 130, 100), outline=(100, 84, 60))                    # la grabadora, enorme
    d.rectangle([30, 38, 120, 72], fill=(200, 190, 170))
    carrete(d, 52, 54, 15); carrete(d, 98, 54, 15)
    d.line([(52, 69), (66, 74), (84, 74), (98, 69)], fill=(90, 60, 30), width=2)                    # la cinta
    d.rectangle([68, 72, 82, 78], fill=(60, 58, 62))
    for i in range(4):                                                                               # las perillas
        d.ellipse([36 + i * 12, 84, 44 + i * 12, 92], fill=(60, 58, 62)); d.point((40 + i * 12, 85), fill=CREMA)
    d.rectangle([90, 82, 118, 98], fill=(70, 60, 50))
    for i in range(5):
        d.line([(92, 84 + 3 * i), (116, 84 + 3 * i)], fill=(110, 96, 80))
    b.persona(d, 6, 146, (110, 120, 90))                                                             # para medirla
    d.polygon([(132, 20), (146, 20), (146, 34), (132, 34), (128, 27)], fill=ORO); d.point((131, 27), fill=NEGRO)   # la etiqueta del precio
    d.line([(128, 27), (120, 36)], fill=CREMA)
    texto(d, (139, 23), '$', NEGRO, 8)
    texto(d, (70, 8), '1950', CREMA, 16)
    guardar(im, '4-grabadora.png')


def radio(d, x, y, esc=2):
    k = lambda v: v * esc
    d.rounded_rectangle([x, y, x + k(22), y + k(32)], k(3), fill=(40, 40, 46))
    d.rounded_rectangle([x + k(1), y + k(1), x + k(21), y + k(31)], k(2), fill=(170, 40, 40))
    for f in range(5):                                                                               # la rejilla
        for c in range(5):
            d.rectangle([x + k(4 + c * 3), y + k(4 + f * 3), x + k(4 + c * 3) + esc - 1, y + k(4 + f * 3) + esc - 1], fill=(60, 20, 24))
    d.rectangle([x + k(3), y + k(21), x + k(19), y + k(23)], fill=CREMA)                             # el dial
    d.ellipse([x + k(13), y + k(24), x + k(19), y + k(30)], fill=ORO); d.ellipse([x + k(15), y + k(26), x + k(17), y + k(28)], fill=(160, 120, 40))


def transistor(d, x, y):
    d.rectangle([x, y, x + 8, y + 9], fill=(60, 60, 66)); d.rectangle([x, y, x + 8, y + 1], fill=(120, 120, 130))
    for i in range(3):
        d.line([(x + 1 + i * 3, y + 10), (x + 1 + i * 3, y + 18)], fill=PLATA)


def escena_radio():
    im, d = lienzo((26, 50, 70))
    for i in range(6):
        d.rectangle([0, 92 + i * 10, T, T], fill=(30 + 6 * i, 60 + 4 * i, 80 + 2 * i))
    radio(d, 52, 34, 2)
    for i, r in enumerate((10, 18, 26)):                                                             # el sonido
        d.arc([118 - r, 66 - r, 118 + r, 66 + r], -45, 45, fill=CREMA, width=2)
        d.arc([32 - r, 66 - r, 32 + r, 66 + r], 135, 225, fill=CREMA, width=2)
    transistor(d, 16, 112); transistor(d, 30, 116); transistor(d, 120, 114)
    texto(d, (75, 8), '1955', CREMA, 16)
    guardar(im, '5-radio.png')


def escena_nombre():
    im, d = lienzo((30, 26, 48))
    r = random.Random(6)
    for _ in range(40):
        d.point((r.randrange(T), r.randrange(T)), fill=(70, 66, 110))
    # «sonus»: el sonido
    for i, rr in enumerate((6, 12, 18)):
        d.arc([20 - rr, 56 - rr, 20 + rr, 56 + rr], -50, 50, fill=(120, 200, 240), width=2)
    d.ellipse([28, 66, 38, 74], fill=CREMA); d.rectangle([36, 40, 38, 70], fill=CREMA); d.polygon([(38, 40), (48, 46), (48, 50), (38, 46)], fill=CREMA)   # la nota
    texto(d, (36, 92), 'SONUS', (120, 200, 240), 8)
    texto(d, (75, 50), '+', ORO, 16)
    # «sonny»: un chamaco con su gorra
    persona2(im, 104, 84, (220, 120, 60))
    d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rectangle([104, 44, 118, 48], fill=(60, 110, 200)); d.rectangle([116, 47, 124, 49], fill=(60, 110, 200))
    texto(d, (112, 92), 'SONNY', (240, 170, 90), 8)
    d.rectangle([20, 108, 130, 136], fill=CREMA, outline=ORO, width=2)                              # la placa: el radio con su nombre nuevo
    radio(d, 28, 111, 1); texto(d, (90, 118), '1958', NEGRO, 8)
    guardar(im, '6-nombre.png')


def escena_pregunta():
    im, d = lienzo((20, 18, 44)); r = random.Random(9)
    for _ in range(50):
        d.point((r.randrange(T), r.randrange(70)), fill=(90, 86, 140))
    d.rectangle([0, 112, T, T], fill=MADERA)
    for i in range(4):
        d.line([(0, 120 + 9 * i), (T, 120 + 9 * i)], fill=MADERA2)
    d.rectangle([8, 70, 142, 74], fill=MADERA2)                                                      # la repisa
    radio(d, 14, 38, 1)
    d.rectangle([44, 48, 78, 70], fill=(150, 130, 100)); carrete(d, 53, 57, 6); carrete(d, 69, 57, 6)   # la grabadora
    d.rectangle([88, 52, 116, 70], fill=(60, 60, 70)); d.rectangle([92, 56, 112, 62], fill=(30, 30, 36))  # un casete genérico
    d.ellipse([96, 57, 100, 61], fill=PLATA); d.ellipse([104, 57, 108, 61], fill=PLATA)
    d.rectangle([122, 58, 140, 70], fill=(70, 70, 80)); d.rectangle([125, 61, 137, 64], fill=(40, 40, 48))
    d.chord([52, 92, 98, 132], 0, 180, fill=(170, 60, 50)); d.ellipse([54, 104, 96, 118], fill=ARROZ)  # el tazón de arroz, bien hecho
    vapor(d, 66, 100)
    texto(d, (75, 6), '?', CREMA, 24)
    guardar(im, '7-pregunta.png')


if __name__ == '__main__':
    for f in (escena_taller, escena_olla, escena_fundacion, escena_grabadora, escena_radio, escena_nombre, escena_pregunta):
        f()
    print('listo:', b.SALIDA)
