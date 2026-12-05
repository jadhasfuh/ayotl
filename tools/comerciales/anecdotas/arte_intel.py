#!/usr/bin/env python3
"""Las escenas pixel de la anécdota de Intel y Busicom (el encargo de una calculadora que acabó en el 4004), dibujadas
aquí con código: nada de logotipos, fotos ni capturas. Lienzos de 150x150 a 5x (750x750), con las herramientas de
lo-conoces/arte_sweet_home.py y anecdotas/arte_atari.py. Lo único escrito dentro de los dibujos son años, cifras y
nombres de chips, para que sirvan en los dos idiomas.

  "/Users/jadhasfuh/Documents/code challenge/.venv/bin/python" tools/comerciales/anecdotas/arte_intel.py
"""
import os, random, sys
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'lo-conoces')); sys.path.insert(0, AQUI)
import arte_sweet_home as b
from arte_sweet_home import lienzo, guardar, texto, NEGRO, T
from arte_atari import CREMA, GRIS, PLATA, ORO, ROJO, MADERA, MADERA2

b.SALIDA = os.path.join(AQUI, 'intel')
BEIGE, BEIGE2, BEIGE3 = (222, 212, 188), (196, 184, 158), (150, 138, 114)
VERDE, VERDE_OSC = (110, 240, 140), (12, 34, 20)
AZUL, AZUL2, AZUL3 = (24, 34, 70), (36, 52, 104), (60, 84, 150)
CERAMICA, CERAMICA2 = (236, 234, 226), (186, 184, 176)
PELO_GRIS = (120, 112, 108)


def persona2(im, x, y, color, esc=2, espalda=False, pelo=None):
    """La persona de 8x20 de Sweet Home al doble (o a `esc`), con los pies en y; `pelo` cambia el color del pelo."""
    p = Image.new('RGBA', (10, 21), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    viejo = b.PELO
    if pelo:
        b.PELO = pelo
    b.persona(d, 1, 20, color, 0, espalda)
    b.PELO = viejo
    p = p.resize((10 * esc, 21 * esc), Image.NEAREST)
    im.paste(p, (x - esc, y - 20 * esc), p)


def calculadora(d, x, y, pantalla='', esc=1):
    """Una calculadora de escritorio con impresora: el rollo de papel atrás, la pantalla verde y el teclado."""
    k = lambda v: round(v * esc)
    d.rectangle([x + k(14), y, x + k(50), y + k(10)], fill=CREMA, outline=BEIGE3)                     # el rollo de papel
    for i in range(3):
        d.line([(x + k(18), y + k(3 + 2 * i)), (x + k(38 - 6 * i), y + k(3 + 2 * i))], fill=GRIS)
    d.polygon([(x + k(4), y + k(10)), (x + k(60), y + k(10)), (x + k(64), y + k(58)), (x, y + k(58))], fill=BEIGE)
    d.rectangle([x, y + k(54), x + k(64), y + k(58)], fill=BEIGE3)
    d.rectangle([x + k(6), y + k(13), x + k(58), y + k(27)], fill=VERDE_OSC, outline=BEIGE3)            # la pantalla
    if pantalla:
        texto(d, (x + k(32), y + k(20)), pantalla, VERDE, 16 if esc >= 1.25 else 8, 'mm')
    for f in range(4):                                                                                   # el teclado
        for c in range(5):
            tx, ty = x + k(8 + c * 10), y + k(29 + f * 6)
            d.rectangle([tx, ty, tx + k(7), ty + k(4)], fill=(240, 150, 60) if c == 4 else (70, 66, 62))


def chip(d, x, y, an, al, cuerpo=(34, 32, 38), patas=6, pata=PLATA, etiqueta=None, color_et=CREMA):
    """Un chip visto desde arriba: el cuerpo, la muesca y las patas por los dos lados largos (arriba y abajo)."""
    paso = an / (patas + 1)
    for i in range(patas):
        px = round(x + paso * (i + 1)) - 1
        d.rectangle([px, y - 3, px + 2, y], fill=pata); d.rectangle([px, y + al, px + 2, y + al + 3], fill=pata)
    d.rectangle([x, y, x + an, y + al], fill=cuerpo)
    d.rectangle([x + 2, y + 2, x + 3, y + 3], fill=tuple(min(255, c + 60) for c in cuerpo))                   # la marca de la pata 1
    if etiqueta:
        texto(d, (x + an // 2 + 1, y + al // 2), etiqueta, color_et, 8, 'mm')


def foco(d, x, y):
    """Un foco encendido (la idea), centrado en x, con la punta de arriba en y."""
    for r, c in ((15, (60, 58, 40)), (12, (120, 110, 50))):   # el halo
        d.ellipse([x - r, y - 2 - (r - 10), x + r, y + 20 + (r - 10) - 6], outline=c)
    d.ellipse([x - 8, y, x + 8, y + 16], fill=(255, 236, 130)); d.ellipse([x - 4, y + 3, x - 1, y + 7], fill=(255, 252, 220))
    d.rectangle([x - 4, y + 15, x + 4, y + 21], fill=PLATA)
    for i in range(3):
        d.line([(x - 4, y + 16 + 2 * i), (x + 4, y + 16 + 2 * i)], fill=GRIS)
    for a, bb in (((-14, 2), (-19, -2)), ((14, 2), (19, -2)), ((0, -4), (0, -9)), ((-11, -3), (-14, -8)), ((11, -3), (14, -8))):   # los rayos
        d.line([(x + a[0], y + a[1]), (x + bb[0], y + bb[1])], fill=(255, 236, 130))


def palmera(d, x, y):
    d.line([(x, y), (x + 2, y - 10), (x + 5, y - 22)], fill=(120, 80, 44), width=2)
    for dx, dy in ((-10, -18), (-8, -26), (4, -30), (14, -24), (16, -16)):
        d.line([(x + 5, y - 23), (x + 5 + dx, y - 23 + dy + 20)], fill=(50, 140, 70), width=2)


def escena_encargo():
    im, d = lienzo((150, 200, 236))
    d.rectangle([0, 34, T, T], fill=(178, 216, 240))
    d.rectangle([0, 56, T, 74], fill=(52, 110, 170)); r = random.Random(5)
    for _ in range(26):
        x, y = r.randrange(T), r.randrange(58, 72); d.line([(x, y), (x + 3, y)], fill=(120, 170, 214))
    d.polygon([(0, 56), (0, 40), (34, 40), (44, 56)], fill=(96, 150, 96))                                  # Japón, a la izquierda
    d.rectangle([8, 20, 30, 50], fill=(210, 206, 200)); d.rectangle([8, 20, 30, 23], fill=(150, 146, 140))
    for f in range(4):
        for c in range(3):
            d.rectangle([11 + c * 7, 26 + f * 6, 14 + c * 7, 28 + f * 6], fill=(80, 110, 150))
    d.polygon([(T, 56), (T, 42), (112, 42), (104, 56)], fill=(214, 186, 120))                              # California, a la derecha
    d.rectangle([118, 34, 144, 50], fill=(236, 232, 220)); d.rectangle([118, 34, 144, 36], fill=(180, 170, 150))
    for c in range(4):
        d.rectangle([121 + c * 6, 40, 124 + c * 6, 44], fill=(80, 110, 150))
    palmera(d, 108, 52)
    for i in range(11):                                                                                    # la ruta del encargo
        t = i / 10; px = 24 + t * 96; py = 18 - 40 * t * (1 - t)
        if i % 2 == 0:
            d.rectangle([px, py, px + 2, py + 1], fill=CREMA)
    d.polygon([(124, 14), (132, 16), (124, 18)], fill=CREMA); d.line([(126, 12), (128, 20)], fill=CREMA)   # el avión
    d.rectangle([0, 74, T, T], fill=MADERA)                                                                # el escritorio
    for i in range(6):
        d.line([(0, 84 + 12 * i), (T, 84 + 12 * i)], fill=MADERA2)
    calculadora(d, 33, 74, '1969', 1.3)
    guardar(im, '1-encargo.png')


def escena_idea():
    im, d = lienzo(AZUL); d.rectangle([0, 128, T, T], fill=AZUL2)
    for f in range(4):                                                                                     # los muchos chips de Busicom
        for c in range(3):
            chip(d, 6 + c * 15, 62 + f * 14, 11, 7, patas=3)
    d.line([(2, 56), (52, 120)], fill=ROJO, width=3); d.line([(52, 56), (2, 120)], fill=ROJO, width=3)
    d.polygon([(58, 86), (68, 86), (68, 81), (78, 90), (68, 99), (68, 94), (58, 94)], fill=CREMA)           # la flecha
    chip(d, 86, 62, 22, 12, patas=6); chip(d, 116, 62, 22, 12, patas=6); chip(d, 86, 88, 22, 12, patas=6)
    d.rectangle([113, 84, 143, 106], fill=(90, 80, 30)); chip(d, 116, 88, 24, 14, cuerpo=(60, 52, 30), patas=6, pata=ORO)   # el que se programa
    d.rectangle([120, 91, 136, 98], fill=ORO)
    texto(d, (115, 114), '4', ORO, 16)
    persona2(im, 72, 146, (90, 140, 200))
    d = ImageDraw.Draw(im); d.fontmode = '1'
    foco(d, 81, 10)
    guardar(im, '2-idea.png')


def escena_vacio():
    im, d = lienzo((58, 62, 80)); d.rectangle([0, 112, T, T], fill=(92, 84, 80))
    for x in range(0, T, 12):
        d.line([(x, 112), (x - 8, T)], fill=(80, 72, 70))
    d.rectangle([96, 12, 138, 48], fill=CREMA, outline=(120, 110, 100)); d.rectangle([96, 12, 138, 21], fill=ROJO)   # el calendario
    texto(d, (117, 13), '1970', CREMA, 8)
    for s in range(3):
        for dia in range(6):
            d.rectangle([100 + dia * 6, 25 + s * 7, 103 + dia * 6, 28 + s * 7], fill=(214, 206, 180))
    d.polygon([(52, 74), (118, 74), (124, 86), (46, 86)], fill=(206, 200, 186))                              # la mesa de dibujo, vacía
    d.rectangle([60, 76, 108, 84], fill=(246, 244, 236)); d.rectangle([54, 86, 57, 112], fill=GRIS); d.rectangle([113, 86, 116, 112], fill=GRIS)
    d.line([(112, 74), (124, 62)], fill=GRIS); d.line([(124, 62), (124, 74)], fill=(150, 150, 160))         # telaraña en la esquina de la mesa
    for i in range(3):
        d.line([(114 + 3 * i, 74), (124, 64 + 3 * i)], fill=(200, 200, 210))
    d.rectangle([70, 98, 100, 112], fill=(70, 66, 62)); d.rectangle([72, 94, 98, 98], fill=(90, 86, 82))   # la silla
    persona2(im, 18, 140, (60, 70, 90))                                                                    # Shima, recién llegado
    d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rectangle([34, 116, 46, 134], fill=(150, 90, 50), outline=(100, 60, 30)); d.rectangle([37, 113, 43, 116], outline=(100, 60, 30))   # la maleta
    texto(d, (24, 74), '!', ROJO, 16)
    for x, y in ((8, 82), (36, 80)):                                                                       # el vapor
        d.ellipse([x, y, x + 6, y + 5], fill=(220, 220, 228)); d.ellipse([x + 3, y - 4, x + 8, y + 1], fill=(220, 220, 228))
    guardar(im, '3-vacio.png')


def bolsa(d, x, y):
    d.ellipse([x, y + 8, x + 30, y + 36], fill=(196, 160, 100)); d.rectangle([x + 10, y + 2, x + 20, y + 10], fill=(176, 140, 84))
    d.line([(x + 8, y + 10), (x + 22, y + 10)], fill=(120, 90, 50), width=2)
    texto(d, (x + 15, y + 18), '$', (60, 120, 60), 16)


def escena_descuento():
    im, d = lienzo((30, 30, 44))
    d.rectangle([8, 8, 142, 76], fill=(236, 236, 230), outline=GRIS)                                         # la gráfica: el precio cae
    d.line([(18, 14), (18, 68)], fill=NEGRO); d.line([(18, 68), (136, 68)], fill=NEGRO)
    puntos = [(22, 22), (42, 26), (62, 36), (82, 46), (102, 56), (128, 62)]
    for a, c in zip(puntos, puntos[1:]):
        d.line([a, c], fill=ROJO, width=2)
    d.polygon([(122, 56), (134, 64), (120, 66)], fill=ROJO)
    calculadora(d, 30, 14, esc=0.4); calculadora(d, 98, 40, esc=0.3)
    bolsa(d, 12, 96)                                                                                         # el dinero de vuelta
    texto(d, (30, 136), '60,000', ORO, 8)
    for i in range(3):
        d.polygon([(50 + 6 * i, 110), (56 + 6 * i, 114), (50 + 6 * i, 118)], fill=CREMA)
    chip(d, 76, 104, 30, 18, patas=7)                                                                        # y el chip, libre
    d.ellipse([110, 96, 122, 108], outline=ORO, width=2); d.rectangle([120, 101, 140, 103], fill=ORO)       # la llave
    d.rectangle([132, 103, 134, 108], fill=ORO); d.rectangle([137, 103, 139, 107], fill=ORO)
    guardar(im, '4-descuento.png')


def escena_anuncio():
    im, d = lienzo((214, 208, 190))
    for i in range(14):                                                                                      # el periódico
        if 4 <= i <= 11:
            continue
        for col in range(2):
            d.rectangle([8 + col * 72, 10 + i * 9, 8 + col * 72 + (58 if (i + col) % 3 else 40), 13 + i * 9], fill=(160, 152, 136))
    texto(d, (75, 6), '1971', NEGRO, 8)
    d.rectangle([20, 40, 130, 104], fill=(214, 208, 190))
    # el chip: cerámica blanca, raya gris y patas doradas; la ventana con el silicio
    for i in range(8):
        px = 32 + i * 12
        d.rectangle([px, 44, px + 4, 52], fill=ORO); d.rectangle([px, 92, px + 4, 100], fill=ORO)
    d.rectangle([24, 52, 126, 92], fill=CERAMICA, outline=CERAMICA2)
    d.rectangle([24, 52, 126, 56], fill=CERAMICA2); d.ellipse([20, 66, 28, 78], fill=CERAMICA2)
    d.rectangle([60, 60, 90, 84], fill=(110, 100, 70)); d.rectangle([62, 62, 88, 82], fill=(150, 156, 150))
    r = random.Random(4)
    for _ in range(26):
        x, y = r.randrange(63, 86), r.randrange(63, 80)
        d.line([(x, y), (x + r.randrange(1, 5), y)] if r.random() < .5 else [(x, y), (x, y + r.randrange(1, 4))], fill=r.choice(((90, 110, 140), (190, 160, 90), (120, 130, 120))))
    texto(d, (109, 72), '4004', (90, 90, 96), 8, 'mm')
    d.ellipse([92, 104, 140, 148], fill=(236, 236, 230), outline=(60, 56, 52), width=3)                      # la lupa: las iniciales
    d.line([(96, 140), (84, 148)], fill=(60, 56, 52), width=5)
    texto(d, (116, 120), 'FF', (60, 70, 100), 16)
    d.line([(87, 82), (100, 106)], fill=(60, 56, 52))
    texto(d, (44, 114), '2,300', NEGRO, 8)
    guardar(im, '5-anuncio.png')


def maquinita(d, x, y):
    """Una máquina de arcade genérica (sin personajes): el mueble, la pantalla con un laberinto de puntos y la palanca."""
    d.polygon([(x, y), (x + 40, y), (x + 40, y + 96), (x, y + 96)], fill=(40, 60, 150))
    d.rectangle([x + 2, y + 2, x + 38, y + 12], fill=(250, 210, 60))
    d.rectangle([x + 5, y + 16, x + 35, y + 48], fill=NEGRO)
    for f in range(4):
        for c in range(4):
            if (f, c) not in ((1, 1), (1, 2), (2, 1), (2, 2)):
                d.point((x + 9 + c * 7, y + 20 + f * 8), fill=(250, 200, 160))
    d.rectangle([x + 15, y + 27, x + 25, y + 37], outline=(60, 90, 240))
    d.rectangle([x + 5, y + 16, x + 35, y + 48], outline=(60, 90, 240))
    d.polygon([(x - 2, y + 52), (x + 42, y + 52), (x + 44, y + 60), (x - 4, y + 60)], fill=(30, 46, 120))
    d.rectangle([x + 10, y + 46, x + 11, y + 54], fill=NEGRO); d.ellipse([x + 8, y + 43, x + 13, y + 48], fill=ROJO)
    for i in range(2):
        d.ellipse([x + 22 + i * 7, y + 54, x + 26 + i * 7, y + 58], fill=(250, 210, 60))
    d.rectangle([x + 14, y + 74, x + 26, y + 80], fill=NEGRO); d.rectangle([x + 18, y + 76, x + 22, y + 78], fill=ORO)


def escena_despues():
    im, d = lienzo((26, 22, 44)); d.rectangle([0, 124, T, T], fill=(56, 50, 64))
    d.rectangle([6, 56, 62, 124], fill=(150, 140, 130)); d.polygon([(2, 56), (66, 56), (60, 46), (8, 46)], fill=(110, 90, 80))   # Busicom: cerrado
    d.rectangle([12, 72, 56, 124], fill=(120, 116, 112))
    for i in range(12):
        d.line([(12, 74 + 4 * i), (56, 74 + 4 * i)], fill=(96, 92, 90))
    d.rectangle([18, 60, 50, 70], fill=CREMA); texto(d, (34, 61), '1974', ROJO, 8)
    d.line([(14, 96), (54, 110)], fill=(170, 130, 70), width=3); d.line([(14, 110), (54, 96)], fill=(170, 130, 70), width=3)
    maquinita(d, 92, 28)
    chip(d, 70, 12, 40, 18, patas=8, etiqueta='Z80', color_et=ORO)                                          # el chip de después
    for x, y in ((66, 8), (114, 10), (112, 32)):
        d.point((x, y), fill=ORO); d.point((x + 1, y + 1), fill=ORO)
    guardar(im, '6-despues.png')


def escena_pregunta():
    im, d = lienzo((20, 18, 44)); r = random.Random(8)
    for _ in range(50):
        d.point((r.randrange(T), r.randrange(80)), fill=(90, 86, 140))
    d.rectangle([0, 112, T, T], fill=MADERA)
    for i in range(4):
        d.line([(0, 120 + 9 * i), (T, 120 + 9 * i)], fill=MADERA2)
    calculadora(d, 27, 34, '?', 1.5)
    for x, (cu, et) in ((8, ((34, 32, 38), '')), (118, ((60, 52, 30), ''))):
        chip(d, x, 126, 24, 12, cuerpo=cu, patas=6, pata=ORO if x > 100 else PLATA)
    guardar(im, '7-pregunta.png')


if __name__ == '__main__':
    for f in (escena_encargo, escena_idea, escena_vacio, escena_descuento, escena_anuncio, escena_despues, escena_pregunta):
        f()
    print('listo:', b.SALIDA)
