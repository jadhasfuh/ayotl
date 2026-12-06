#!/usr/bin/env python3
"""Las escenas pixel de la anécdota de Kodak y la cámara digital de 1975 (Steven Sasson), dibujadas aquí con código:
nada de logotipos (ni el de Kodak ni sus colores de caja), fotos ni capturas; la cámara es un dibujo nuestro a partir de
lo que cuentan las fuentes (una caja con la lente de una cámara de cine, tarjetas de circuito, 16 pilas AA y una
grabadora de casete). Lienzos de 150x150 a 5x (750x750), con las herramientas de lo-conoces/arte_sweet_home.py,
lo-conoces/arte_clock_tower.py, anecdotas/arte_atari.py, arte_intel.py y arte_sony.py. Lo único escrito dentro de los
dibujos son años, «100x100» y «23 s», para que sirvan en los dos idiomas.

  "/Users/jadhasfuh/Documents/code challenge/.venv/bin/python" tools/comerciales/anecdotas/arte_kodak.py
"""
import os, random, sys
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'lo-conoces')); sys.path.insert(0, AQUI)
import arte_sweet_home as b
from arte_sweet_home import lienzo, guardar, texto, NEGRO, T
from arte_atari import CREMA, GRIS, PLATA, ORO, ROJO, MADERA, MADERA2
from arte_intel import persona2, chip, VERDE, VERDE_OSC
from arte_sony import carrete
from arte_clock_tower import nina

b.SALIDA = os.path.join(AQUI, 'kodak')   # después de los import: cada arte_* pone el suyo al cargarse
PARED, PARED2, PISO, PISO2 = (46, 58, 66), (56, 70, 78), (86, 82, 76), (72, 68, 64)
CAJA, CAJA2, CAJA3 = (78, 104, 156), (58, 80, 126), (110, 136, 186)     # la caja azul del prototipo
PLACA, PLACA2 = (40, 110, 70), (30, 84, 54)                              # las tarjetas de circuito
BATA, TRAJE, TRAJE2 = (226, 228, 234), (62, 66, 86), (84, 70, 62)
CANAS = (176, 172, 168)
PANTALLA = (34, 40, 38)


def figura2(im, x, y, dibujar, *args, esc=2, an=12, al=21):
    """Cualquier figurita de 8 px de ancho (nina, b.persona…) al doble, con los pies en y: se dibuja en chico y se pega
    escalada, como persona2 de arte_intel."""
    p = Image.new('RGBA', (an, al), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    dibujar(d, 2, al - 1, *args)
    p = p.resize((an * esc, al * esc), Image.NEAREST)
    im.paste(p, (x - 2 * esc, y - (al - 1) * esc - esc + 1), p)


def rollo(d, x, y):
    """Un rollo de película genérico de 35 mm (el cartucho negro con su tapa gris y la lengüeta), de 8x12."""
    d.rectangle([x, y + 1, x + 7, y + 11], fill=(30, 30, 34)); d.rectangle([x + 1, y + 2, x + 2, y + 10], fill=(60, 60, 66))
    d.rectangle([x - 1, y, x + 8, y + 1], fill=PLATA); d.rectangle([x - 1, y + 11, x + 8, y + 12], fill=PLATA)
    d.rectangle([x + 2, y - 2, x + 4, y], fill=PLATA)
    d.rectangle([x + 8, y + 4, x + 11, y + 9], fill=(120, 80, 40))


def tira(d, puntos, ancho=6):
    """Una tira de película (café, con sus perforaciones) que pasa por los puntos dados."""
    for a, c in zip(puntos, puntos[1:]):
        d.line([a, c], fill=(112, 74, 38), width=ancho)
    for a, c in zip(puntos, puntos[1:]):
        n = max(1, int(((c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2) ** 0.5 // 4))
        for i in range(n):
            t = (i + 0.5) / n
            d.point((round(a[0] + (c[0] - a[0]) * t), round(a[1] + (c[1] - a[1]) * t) - ancho // 2 + 1), fill=(60, 40, 20))


def ccd(d, x, y, an, al, patas=8):
    """El sensor CCD: un chip con la ventana de vidrio y la rejilla de píxeles a la vista."""
    chip(d, x, y, an, al, cuerpo=(196, 186, 160), patas=patas, pata=ORO)
    vx, vy = x + an // 4, y + al // 4
    d.rectangle([vx, vy, x + an - an // 4, y + al - al // 4], fill=(70, 60, 110))
    for gx in range(vx + 2, x + an - an // 4, 3):
        d.line([(gx, vy + 1), (gx, y + al - al // 4 - 1)], fill=(110, 100, 160))
    for gy in range(vy + 2, y + al - al // 4, 3):
        d.line([(vx + 1, gy), (x + an - an // 4 - 1, gy)], fill=(110, 100, 160))
    d.line([(vx + 1, vy + 1), (vx + 4, vy + 1)], fill=(200, 200, 240))   # el brillo del vidrio


def pila(d, x, y, chica=False):
    """Una pila AA de pie: 4x9 (o 2x5, `chica`)."""
    if chica:
        d.rectangle([x, y, x + 1, y + 4], fill=(60, 60, 66)); d.point((x, y), fill=(200, 160, 60)); return
    d.rectangle([x, y + 1, x + 3, y + 8], fill=(60, 60, 66)); d.rectangle([x, y + 1, x + 3, y + 3], fill=(200, 160, 60))
    d.rectangle([x + 1, y, x + 2, y], fill=PLATA)


def prototipo(d, x, y, esc=1.0, pilas=True):
    """La cámara de Sasson, vista de lado, a nuestro modo: la caja azul con la lente a la izquierda, la grabadora de
    casete encima, las tarjetas de circuito debajo y, si `pilas`, la fila de 16 pilas AA. (x, y) es la esquina de
    arriba a la izquierda de la grabadora; mide unos 64x52 a esc 1."""
    k = lambda v: round(v * esc)
    # la grabadora de casete, encima
    d.rectangle([x + k(22), y, x + k(58), y + k(14)], fill=(150, 150, 160), outline=(90, 90, 100))
    d.rectangle([x + k(26), y + k(3), x + k(46), y + k(11)], fill=(30, 30, 36))
    for cx in (31, 41):
        d.ellipse([x + k(cx - 2), y + k(5), x + k(cx + 2), y + k(9)], fill=PLATA)
    for i in range(2):
        d.rectangle([x + k(49 + 4 * i), y + k(4), x + k(51 + 4 * i), y + k(8)], fill=(60, 60, 70))
    # la caja azul
    d.rectangle([x + k(12), y + k(14), x + k(62), y + k(34)], fill=CAJA, outline=CAJA2)
    d.rectangle([x + k(12), y + k(14), x + k(62), y + k(16)], fill=CAJA3)
    for i in range(4):
        d.line([(x + k(44), y + k(20 + 3 * i)), (x + k(58), y + k(20 + 3 * i))], fill=CAJA2)          # la rejilla
    d.ellipse([x + k(16), y + k(19), x + k(21), y + k(24)], fill=ROJO)                                 # el botón
    # la lente de la cámara de cine
    d.rectangle([x + k(2), y + k(18), x + k(12), y + k(30)], fill=(40, 40, 46))
    for i in range(3):
        d.line([(x + k(4 + 3 * i), y + k(18)), (x + k(4 + 3 * i), y + k(30))], fill=(80, 80, 88))
    d.ellipse([x, y + k(19), x + k(4), y + k(29)], fill=(90, 120, 170), outline=(30, 30, 36))
    d.point((x + k(1), y + k(21)), fill=(220, 230, 250))
    # las tarjetas de circuito, una sobre otra
    for i in range(3):
        yy = y + k(35 + 4 * i)
        d.rectangle([x + k(10), yy, x + k(64), yy + k(2)], fill=PLACA, outline=PLACA2)
        for j in range(4):
            d.rectangle([x + k(16 + 12 * j), yy - k(1), x + k(20 + 12 * j), yy], fill=(30, 30, 34))
    for px in (12, 62):
        d.rectangle([x + k(px), y + k(34), x + k(px + 1), y + k(47)], fill=PLATA)                    # los postes
    if pilas:                                                                                           # las 16 pilas AA, en dos filas
        chica = esc < 1
        paso, alto = (3, 6) if chica else (6, 11)
        for i in range(16):
            pila(d, x + k(14) + (i % 8) * paso, y + k(48) + (i // 8) * alto, chica)


def tostadora(d, x, y):
    """Una tostadora cromada de 34x26 con dos panes saltando."""
    for i, px in enumerate((x + 6, x + 19)):
        d.rounded_rectangle([px, y - 12 + 3 * i, px + 10, y + 4], 2, fill=(214, 160, 90)); d.rectangle([px + 1, y - 11 + 3 * i, px + 9, y - 9 + 3 * i], fill=(170, 110, 50))
    d.rounded_rectangle([x, y, x + 34, y + 26], 5, fill=(196, 200, 210), outline=(120, 124, 136))
    d.rectangle([x + 5, y + 1, x + 16, y + 3], fill=(60, 60, 66)); d.rectangle([x + 18, y + 1, x + 29, y + 3], fill=(60, 60, 66))
    d.line([(x + 4, y + 8), (x + 4, y + 20)], fill=(236, 240, 248))                                    # el brillo
    d.rectangle([x + 34, y + 8, x + 37, y + 12], fill=(40, 40, 46))                                    # la palanca
    d.rectangle([x + 4, y + 26, x + 8, y + 28], fill=(40, 40, 46)); d.rectangle([x + 26, y + 26, x + 30, y + 28], fill=(40, 40, 46))


def tele(d, x, y, an=72, al=60):
    """Una tele de los 70 con mueble de madera y patas; devuelve el rectángulo de la pantalla."""
    d.rectangle([x, y, x + an, y + al], fill=MADERA, outline=MADERA2)
    d.rectangle([x + 2, y + 2, x + an - 2, y + 3], fill=(160, 104, 58))
    pant = [x + 5, y + 5, x + an - 18, y + al - 6]
    d.rounded_rectangle([pant[0] - 2, pant[1] - 2, pant[2] + 2, pant[3] + 2], 6, fill=(30, 26, 24))
    d.rounded_rectangle(pant, 5, fill=PANTALLA)
    for i in range(2):                                                                                  # las perillas
        d.ellipse([x + an - 13, y + 8 + 12 * i, x + an - 5, y + 16 + 12 * i], fill=(50, 40, 30)); d.point((x + an - 9, y + 9 + 12 * i), fill=CREMA)
    for i in range(3):
        d.line([(x + an - 13, y + al - 16 + 3 * i), (x + an - 5, y + al - 16 + 3 * i)], fill=MADERA2)
    d.line([(x + 6, y + al), (x + 2, y + al + 8)], fill=(40, 30, 24), width=2); d.line([(x + an - 6, y + al), (x + an - 2, y + al + 8)], fill=(40, 30, 24), width=2)
    return pant


def casete(d, x, y, esc=1.0, color=(58, 58, 72)):
    """Un casete genérico de 40x26 a esc 1."""
    k = lambda v: round(v * esc)
    d.rounded_rectangle([x, y, x + k(40), y + k(26)], k(2), fill=color, outline=(24, 24, 30))
    d.rectangle([x + k(4), y + k(3), x + k(36), y + k(12)], fill=CREMA); d.rectangle([x + k(4), y + k(3), x + k(36), y + k(5)], fill=(90, 170, 160))
    d.rectangle([x + k(10), y + k(14), x + k(30), y + k(21)], fill=(20, 20, 26))
    for cx in (15, 25):
        d.ellipse([x + k(cx - 3), y + k(15), x + k(cx + 3), y + k(21)], fill=(200, 200, 212)); d.point((x + k(cx), y + k(18)), fill=(20, 20, 26))
    d.polygon([(x + k(10), y + k(26)), (x + k(30), y + k(26)), (x + k(28), y + k(23)), (x + k(12), y + k(23))], fill=(24, 24, 30))


def cronometro(d, cx, cy, r=13):
    d.rectangle([cx - 2, cy - r - 5, cx + 2, cy - r], fill=PLATA); d.rectangle([cx - 4, cy - r - 7, cx + 4, cy - r - 5], fill=PLATA)
    d.line([(cx + r - 3, cy - r + 1), (cx + r, cy - r - 2)], fill=PLATA, width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PLATA); d.ellipse([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2], fill=CREMA)
    for a in range(12):
        import math
        t = a * math.pi / 6
        d.point((round(cx + (r - 4) * math.sin(t)), round(cy - (r - 4) * math.cos(t))), fill=GRIS)
    # 23 s de 60: la manecilla un poco antes de las ocho del reloj (138°) y la tajada recorrida
    d.pieslice([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], -90, -90 + 138, fill=(240, 190, 120))
    import math
    t = math.radians(138)
    d.line([(cx, cy), (round(cx + (r - 3) * math.sin(t)), round(cy - (r - 3) * math.cos(t)))], fill=ROJO, width=1)
    d.point((cx, cy), fill=NEGRO)


def ejecutivo(im, x, y, traje=TRAJE, corbata=ROJO):
    persona2(im, x, y, traje, pelo=CANAS)
    d = ImageDraw.Draw(im)
    d.rectangle([x + 6, y - 28, x + 9, y - 27], fill=(236, 236, 240))                                 # la camisa
    d.rectangle([x + 7, y - 27, x + 8, y - 20], fill=corbata)


def escena_encargo():
    im, d = lienzo(PARED); d.rectangle([0, 112, T, T], fill=PISO)
    for x in range(0, T, 16):
        d.line([(x, 112), (x, T)], fill=PISO2)
    for x in range(0, T, 10):
        d.line([(x, 34), (x, 112)], fill=PARED2)
    # la repisa con los rollos de película: el negocio de la casa
    for yy in (52, 82):
        d.rectangle([4, yy, 44, yy + 2], fill=MADERA2)
    for i in range(3):
        rollo(d, 6 + i * 12, 39)
    for i in range(3):
        d.rectangle([5 + i * 13, 68, 15 + i * 13, 82], fill=(200, 196, 184), outline=(140, 136, 126)); d.rectangle([7 + i * 13, 72, 13 + i * 13, 76], fill=(120, 116, 110))
    # la mesa con el osciloscopio
    d.rectangle([106, 96, 146, 99], fill=(150, 150, 160)); d.rectangle([108, 99, 110, 128], fill=(110, 110, 120)); d.rectangle([142, 99, 144, 128], fill=(110, 110, 120))
    d.rectangle([110, 70, 144, 96], fill=(180, 176, 160), outline=(120, 116, 104))
    d.rectangle([113, 73, 133, 92], fill=VERDE_OSC)
    pts = [(113 + i, 82 + round(5 * __import__('math').sin(i / 2.2))) for i in range(21)]
    d.line(pts, fill=VERDE)
    for i in range(3):
        d.ellipse([136, 74 + 7 * i, 141, 79 + 7 * i], fill=(60, 60, 66))
    # el jefe le da el CCD a Sasson (de bata)
    persona2(im, 52, 142, BATA)
    ejecutivo(im, 84, 142, TRAJE2, (60, 90, 150))
    d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rectangle([70, 115, 82, 117], fill=b.PIEL)
    ccd(d, 72, 110, 8, 5, patas=3)
    # la lupa: el CCD en grande
    d.ellipse([46, 36, 104, 94], fill=(28, 30, 44), outline=CREMA, width=2)
    ccd(d, 59, 52, 32, 26, patas=6)
    d.line([(68, 93), (74, 106)], fill=CREMA); d.line([(82, 93), (78, 106)], fill=CREMA)
    texto(d, (75, 8), '1975', CREMA, 16)
    guardar(im, '1-encargo.png')


def escena_tostadora():
    im, d = lienzo((36, 40, 58))
    d.rectangle([0, 0, T, 30], fill=(44, 48, 68))
    d.rectangle([0, 112, T, T], fill=MADERA)
    for i in range(4):
        d.line([(0, 120 + 9 * i), (T, 120 + 9 * i)], fill=MADERA2)
    prototipo(d, 6, 28, 1.25)
    tostadora(d, 104, 84)
    guardar(im, '2-tostadora.png')


def foto_baja():
    """La «foto»: una taza de café humeante, dibujada en 25x25 grises y agrandada (cada píxel de la foto, un bloque)."""
    p = Image.new('L', (25, 25), 70); d = ImageDraw.Draw(p)
    d.rectangle([0, 17, 24, 24], fill=120)
    d.rectangle([6, 9, 16, 20], fill=210); d.rectangle([6, 9, 16, 10], fill=240)
    d.ellipse([15, 11, 21, 17], outline=200, width=2)
    d.rectangle([7, 10, 15, 11], fill=60)
    for i, x in enumerate((9, 13)):
        d.point([(x, 6), (x + 1, 4), (x, 2)], fill=170)
    r = random.Random(4)
    for _ in range(40):                                                                                  # el ruido del sensor
        xx, yy = r.randrange(25), r.randrange(25); v = p.getpixel((xx, yy)); p.putpixel((xx, yy), max(0, min(255, v + r.choice((-30, 30)))))
    return p.convert('RGB')


def escena_pixeles():
    im, d = lienzo((24, 22, 36))
    texto(d, (75, 6), '100x100', CREMA, 16)
    d.rectangle([46, 28, 104, 86], fill=CREMA)                                                           # el marco
    im.paste(foto_baja().resize((50, 50), Image.NEAREST), (50, 32))
    d.rectangle([49, 31, 100, 82], outline=(60, 60, 70))
    d.line([(75, 90), (75, 98)], fill=CREMA, width=2); d.polygon([(70, 98), (80, 98), (75, 103)], fill=CREMA)   # a la cinta
    casete(d, 20, 106, 1.2)
    d.line([(74, 122), (90, 122)], fill=CREMA, width=2); d.polygon([(90, 118), (95, 122), (90, 126)], fill=CREMA)
    cronometro(d, 116, 118, 15)
    texto(d, (116, 138), '23 s', ORO, 8)
    guardar(im, '3-pixeles.png')


def escena_primera():
    im, d = lienzo(PARED); d.rectangle([0, 112, T, T], fill=PISO)
    for x in range(0, T, 16):
        d.line([(x, 112), (x, T)], fill=PISO2)
    for x in range(0, T, 10):
        d.line([(x, 0), (x, 112)], fill=PARED2)
    pant = tele(d, 8, 26, 82, 66)
    # en la pantalla: el pelo se ve; la cara, pura estática
    x0, y0, x1, y1 = pant; cx = (x0 + x1) // 2
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=(84, 90, 88))
    d.polygon([(cx - 14, y1 - 14), (cx + 14, y1 - 14), (cx + 26, y1 - 2), (cx - 26, y1 - 2)], fill=(44, 48, 48))   # los hombros
    d.ellipse([cx - 16, y0 + 5, cx + 16, y0 + 41], fill=(14, 14, 16))                                   # el pelo, hasta los hombros
    d.rectangle([cx - 16, y0 + 23, cx - 9, y1 - 10], fill=(14, 14, 16)); d.rectangle([cx + 9, y0 + 23, cx + 16, y1 - 10], fill=(14, 14, 16))
    r = random.Random(12)
    for yy in range(y0 + 12, y0 + 38):                                                                  # la cara: estática
        for xx in range(cx - 10, cx + 11):
            if ((xx - cx) / 10.5) ** 2 + ((yy - y0 - 25) / 13.5) ** 2 <= 1:
                v = r.choice((40, 90, 140, 200, 240)); d.point((xx, yy), fill=(v, v, v))
    # el aparato que lee el casete, con su cable
    d.rectangle([16, 102, 70, 114], fill=(150, 150, 160), outline=(90, 90, 100)); d.rectangle([22, 105, 46, 111], fill=(30, 30, 36))
    d.ellipse([52, 105, 57, 110], fill=ROJO); d.ellipse([60, 105, 65, 110], fill=(60, 60, 70))
    d.line([(70, 108), (84, 108), (86, 100)], fill=(20, 20, 24), width=2)
    # Joy Marshall, con el veredicto en el globo: una llave de tuercas (le falta trabajo)
    figura2(im, 112, 142, nina, (150, 110, 170), (70, 44, 30))
    d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rounded_rectangle([100, 52, 140, 82], 6, fill=CREMA); d.polygon([(114, 82), (122, 82), (116, 92)], fill=CREMA)
    d.line([(108, 74), (126, 60)], fill=(110, 110, 120), width=3)                                       # la llave
    d.ellipse([123, 54, 133, 64], fill=(110, 110, 120)); d.rectangle([127, 55, 130, 59], fill=CREMA)
    d.ellipse([104, 71, 111, 78], fill=(110, 110, 120)); d.point((107, 74), fill=CREMA)
    texto(d, (75, 6), '1975', CREMA, 16)
    guardar(im, '4-primera.png')


def escena_jefes():
    im, d = lienzo((70, 48, 42))
    for x in range(0, T, 15):                                                                           # la pared de madera
        d.rectangle([x, 0, x + 13, 100], fill=(84, 58, 48)); d.line([(x + 14, 0), (x + 14, 100)], fill=(56, 38, 32))
    # el cuadro de la pared: un rollo de película, el negocio
    d.rectangle([8, 10, 52, 46], fill=ORO); d.rectangle([11, 13, 49, 43], fill=(30, 34, 50))
    rollo(d, 16, 22); tira(d, [(28, 28), (36, 24), (46, 30)], 5)
    # los tres jefes, detrás de la mesa
    for i, (x, corb) in enumerate(((10, ROJO), (40, (60, 90, 150)), (120, (90, 140, 80)))):
        ejecutivo(im, x, 124, TRAJE if i != 1 else TRAJE2, corb)
    d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rectangle([0, 104, T, 112], fill=(96, 60, 36)); d.rectangle([0, 112, T, T], fill=(60, 38, 24))   # la mesa
    d.rectangle([0, 104, T, 105], fill=(130, 86, 52))
    prototipo(d, 66, 84, 0.65, pilas=False)
    # ¿quién querría ver sus fotos en una tele?
    d.ellipse([92, 8, 146, 50], fill=CREMA)
    d.ellipse([124, 54, 130, 60], fill=CREMA); d.ellipse([126, 64, 130, 68], fill=CREMA)
    p = tele(d, 104, 14, 30, 24)
    d.rectangle([p[0] + 1, p[1] + 1, p[2] - 1, p[3] - 1], fill=(90, 120, 150))
    texto(d, ((p[0] + p[2]) // 2 + 1, (p[1] + p[3]) // 2 + 1), '?', ORO, 8, 'mm')
    guardar(im, '5-jefes.png')


def escena_patente():
    im, d = lienzo((40, 36, 52)); d.rectangle([0, 116, T, T], fill=MADERA)
    for i in range(4):
        d.line([(0, 124 + 9 * i), (T, 124 + 9 * i)], fill=MADERA2)
    # la patente: el papel con el dibujo de la cámara en cajitas y el sello
    d.polygon([(14, 30), (80, 28), (84, 132), (16, 134)], fill=CREMA)
    for i in range(4):
        d.line([(22, 38 + 6 * i), (74 - (i * 9) % 20, 37 + 6 * i)], fill=GRIS)
    for (x0, y0, x1, y1) in ((24, 66, 40, 80), (46, 66, 62, 80), (36, 88, 54, 102)):
        d.rectangle([x0, y0, x1, y1], outline=(60, 70, 120))
    d.line([(40, 73), (46, 73)], fill=(60, 70, 120)); d.line([(54, 80), (46, 88)], fill=(60, 70, 120))
    d.ellipse([26, 70, 32, 76], outline=(60, 70, 120))
    d.polygon([(56, 110), (62, 128), (66, 120), (70, 128), (74, 110)], fill=ROJO)                     # el sello
    d.ellipse([54, 100, 76, 120], fill=ORO, outline=(170, 130, 40)); d.ellipse([59, 105, 71, 115], outline=(200, 150, 50))
    # y la cámara, guardada en un cajón
    d.rectangle([94, 40, 146, 116], fill=(120, 124, 136), outline=(80, 84, 96))
    for yy in (44, 68):
        d.rectangle([98, yy, 142, yy + 20], fill=(140, 144, 156), outline=(90, 94, 106)); d.rectangle([114, yy + 8, 126, yy + 10], fill=PLATA)
    d.polygon([(92, 92), (148, 92), (146, 116), (94, 116)], fill=(100, 104, 116))                    # el cajón abierto
    d.rectangle([96, 86, 144, 92], fill=(150, 154, 166))
    prototipo(d, 100, 76, 0.6, pilas=False)
    d.rectangle([92, 92, 148, 116], fill=(150, 154, 166), outline=(90, 94, 106)); d.rectangle([112, 101, 128, 104], fill=PLATA)
    texto(d, (75, 6), '1978', CREMA, 16)
    guardar(im, '6-patente.png')


def telefono(d, x, y):
    d.rounded_rectangle([x, y, x + 13, y + 24], 3, fill=(30, 30, 36), outline=(90, 90, 100))
    d.rectangle([x + 2, y + 3, x + 11, y + 19], fill=(70, 110, 160)); d.rectangle([x + 2, y + 3, x + 11, y + 6], fill=(110, 150, 200))
    d.ellipse([x + 5, y + 20, x + 8, y + 23], fill=(70, 70, 80))


def escena_quiebra():
    im, d = lienzo((50, 40, 70))
    for i, c in enumerate(((50, 40, 70), (80, 56, 84), (120, 76, 88), (160, 96, 84))):               # el atardecer
        d.rectangle([0, 30 + i * 14, T, T], fill=c)
    # la fábrica, apagada y con candado
    d.rectangle([8, 60, 96, 122], fill=(48, 42, 52))
    for i in range(4):
        d.polygon([(8 + 22 * i, 60), (8 + 22 * i, 46), (30 + 22 * i, 60)], fill=(48, 42, 52))
    d.rectangle([74, 22, 84, 50], fill=(48, 42, 52)); d.rectangle([72, 20, 86, 23], fill=(64, 56, 66))   # la chimenea, sin humo
    for f in range(2):
        for c in range(5):
            x, y = 14 + c * 16, 68 + f * 16
            d.rectangle([x, y, x + 9, y + 9], fill=(26, 24, 30))
            if (f, c) in ((0, 1), (1, 3)):
                d.line([(x, y), (x + 9, y + 9)], fill=(70, 66, 76)); d.line([(x + 9, y), (x + 3, y + 6)], fill=(70, 66, 76))   # rotas
    d.rectangle([34, 100, 68, 122], fill=(30, 28, 34))
    for x in range(36, 68, 4):
        d.line([(x, 100), (x, 122)], fill=(90, 88, 96))
    d.rectangle([47, 108, 55, 114], fill=ORO); d.arc([48, 103, 54, 110], 180, 360, fill=ORO)           # el candado
    d.rectangle([0, 122, T, T], fill=(58, 50, 54))
    rollo(d, 12, 128); tira(d, [(24, 134), (40, 138), (56, 132), (70, 140), (86, 136)])               # la película, desenrollada
    # y las patentes, que se van a los teléfonos
    for i in range(3):
        d.rectangle([100 + i * 2, 104 - i * 3, 118 + i * 2, 118 - i * 3], fill=CREMA, outline=(150, 140, 120))
    d.rectangle([102, 108, 122, 110], fill=ROJO)
    for i in range(3):
        telefono(d, 104 + i * 15, 56 + (i % 2) * 6)
    d.line([(112, 98), (118, 88)], fill=CREMA, width=2); d.polygon([(114, 87), (121, 84), (120, 91)], fill=CREMA)
    texto(d, (75, 6), '2012', CREMA, 16)
    guardar(im, '7-quiebra.png')


def compacta(d, x, y):
    d.rounded_rectangle([x, y, x + 26, y + 16], 3, fill=(190, 194, 204), outline=(120, 124, 136))
    d.ellipse([x + 9, y + 3, x + 19, y + 13], fill=(60, 60, 70)); d.ellipse([x + 11, y + 5, x + 17, y + 11], fill=(90, 120, 170))
    d.rectangle([x + 2, y + 3, x + 6, y + 6], fill=CREMA); d.rectangle([x + 18, y - 2, x + 23, y], fill=(60, 60, 70))


def reflex(d, x, y):
    d.rectangle([x, y + 4, x + 30, y + 22], fill=(36, 36, 42)); d.polygon([(x + 10, y + 4), (x + 13, y - 2), (x + 21, y - 2), (x + 24, y + 4)], fill=(36, 36, 42))
    d.rectangle([x, y + 4, x + 6, y + 22], fill=(26, 26, 30))
    d.ellipse([x + 9, y + 6, x + 27, y + 24], fill=(20, 20, 24)); d.ellipse([x + 13, y + 10, x + 23, y + 20], fill=(70, 100, 150))
    d.point((x + 15, y + 12), fill=(220, 230, 250)); d.rectangle([x + 24, y + 1, x + 28, y + 4], fill=ROJO)


def escena_pregunta():
    im, d = lienzo((20, 18, 44)); r = random.Random(11)
    for _ in range(50):
        d.point((r.randrange(T), r.randrange(80)), fill=(90, 86, 140))
    d.rectangle([0, 112, T, T], fill=MADERA)
    for i in range(4):
        d.line([(0, 120 + 9 * i), (T, 120 + 9 * i)], fill=MADERA2)
    d.rectangle([4, 92, 146, 96], fill=MADERA2)                                                        # la repisa: de la caja de 1975 al teléfono
    prototipo(d, 6, 56, 0.6)
    compacta(d, 52, 76); reflex(d, 84, 70)
    d.rectangle([120, 68, 130, 92], fill=(40, 44, 60)); d.rectangle([122, 70, 128, 78], fill=(90, 140, 120)); d.rectangle([120, 78, 130, 80], fill=(60, 64, 80))   # el de tapa
    for f in range(3):
        for c in range(2):
            d.point((123 + c * 3, 83 + f * 3), fill=(120, 124, 140))
    telefono(d, 134, 68)
    d.rounded_rectangle([46, 116, 104, 146], 2, fill=CREMA); im.paste(foto_baja().resize((50, 25), Image.NEAREST).crop((0, 0, 50, 25)), (50, 118))   # una foto impresa
    d.rectangle([50, 118, 99, 142], outline=(60, 60, 70))
    texto(d, (75, 6), '?', CREMA, 24)
    guardar(im, '8-pregunta.png')


if __name__ == '__main__':
    for f in (escena_encargo, escena_tostadora, escena_pixeles, escena_primera, escena_jefes, escena_patente, escena_quiebra, escena_pregunta):
        f()
    print('listo:', b.SALIDA)
