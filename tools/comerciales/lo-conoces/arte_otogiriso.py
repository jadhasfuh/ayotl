#!/usr/bin/env python3
"""Las escenas pixel de «¿Lo conoces?» para Otogirisō (弟切草; Chunsoft, Super Famicom, 1992), dibujadas aquí con código:
nada de capturas, carátulas ni sprites del juego. Lienzos de 150x150 a 5x (750x750), con las herramientas de
arte_sweet_home.py. El único texto dentro del dibujo es el nombre del juego y los años.

  "/Users/jadhasfuh/Documents/code challenge/.venv/bin/python" tools/comerciales/lo-conoces/arte_otogiriso.py
"""
import os, random
import arte_sweet_home as b
from arte_sweet_home import lienzo, guardar, texto, NEGRO, T

b.SALIDA = os.path.join(b.AQUI, 'otogiriso')
ORO, ROJO, CREMA, GRIS, PLATA = (240, 200, 80), (214, 48, 48), (236, 230, 206), (154, 154, 168), (206, 210, 224)
FLOR, FLOR2, HOJA, HOJA2 = (250, 214, 60), (214, 160, 30), (40, 78, 44), (60, 108, 58)   # la flor amarilla y sus hojas
PIEL = b.PIEL
NAMI = ((200, 70, 90), (60, 34, 30))   # (vestido, pelo) de Nami
EL = (60, 96, 180)                       # la chamarra del protagonista


def florecita(d, x, y, k=1):
    """Una flor amarilla vista de lejos (k=1: un punto con centro) o de cerca (k=2: cinco pétalos)."""
    if k == 1:
        d.point((x, y), fill=FLOR); d.point((x + 1, y), fill=FLOR2)
        return
    d.rectangle([x - 1, y - 2, x + 1, y + 2], fill=FLOR); d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=FLOR)
    d.point((x, y), fill=FLOR2)


def nami(d, x, y, espalda=True):
    """Nami: una muchacha de 8x19 con los pies en y, pelo largo y vestido."""
    vestido, pelo = NAMI; y0 = y - 19
    d.rectangle([x + 1, y0, x + 6, y0 + 5], fill=PIEL)
    d.rectangle([x, y0, x + 7, y0 + (7 if espalda else 1)], fill=pelo)
    d.rectangle([x, y0 + 2, x, y0 + 10], fill=pelo); d.rectangle([x + 7, y0 + 2, x + 7, y0 + 10], fill=pelo)
    if not espalda:
        d.point([(x + 2, y0 + 3), (x + 5, y0 + 3)], fill=NEGRO)
    d.polygon([(x + 1, y0 + 7), (x + 6, y0 + 7), (x + 8, y - 4), (x - 1, y - 4)], fill=vestido)
    if espalda:
        d.rectangle([x + 1, y0 + 7, x + 6, y0 + 10], fill=pelo)
    d.rectangle([x + 1, y - 3, x + 2, y], fill=PIEL); d.rectangle([x + 5, y - 3, x + 6, y], fill=PIEL)


def coche(d, x, y, luces=True):
    """Un coche visto por detrás, de 34x18, con las ruedas en y."""
    d.rectangle([x + 2, y - 4, x + 7, y], fill=(16, 16, 20)); d.rectangle([x + 27, y - 4, x + 32, y], fill=(16, 16, 20))   # ruedas
    d.rectangle([x, y - 12, x + 34, y - 3], fill=(150, 40, 50))                                                          # carrocería
    d.polygon([(x + 5, y - 12), (x + 9, y - 19), (x + 25, y - 19), (x + 29, y - 12)], fill=(120, 30, 40))                # techo
    d.polygon([(x + 8, y - 12), (x + 11, y - 17), (x + 23, y - 17), (x + 26, y - 12)], fill=(30, 40, 60))                # medallón
    d.rectangle([x + 12, y - 8, x + 22, y - 5], fill=CREMA)                                                              # placa
    col = (255, 70, 60) if luces else (110, 30, 30)
    d.rectangle([x + 1, y - 10, x + 5, y - 7], fill=col); d.rectangle([x + 29, y - 10, x + 33, y - 7], fill=col)


def escena_camino():
    """El camino de montaña al anochecer, con flores amarillas a los lados y un coche que viene de frente."""
    im, d = lienzo((40, 24, 60))
    for y0, c in ((0, (36, 22, 62)), (22, (70, 36, 80)), (40, (130, 60, 80)), (52, (200, 110, 70)), (58, (236, 160, 80))):
        d.rectangle([0, y0, T, 62], fill=c)
    r = random.Random(4)
    for _ in range(18):
        d.point((r.randrange(T), r.randrange(30)), fill=(200, 190, 230))
    d.polygon([(0, 62), (0, 46), (22, 36), (48, 50), (70, 40), (100, 52), (126, 38), (150, 48), (150, 62)], fill=(50, 34, 70))   # montes
    d.rectangle([0, 62, T, T], fill=(16, 22, 20))
    # el camino: de ancho abajo a un punto en el horizonte
    d.polygon([(70, 62), (80, 62), (150, 150), (0, 150)], fill=(46, 44, 52))
    for i in range(6):
        y = 66 + i * i * 3
        d.line([(75, y), (75, y + 1 + i)], fill=(200, 190, 140))
    # los árboles oscuros a los dos lados
    for x0, lado in ((0, 1), (150, -1)):
        for j in range(5):
            x = x0 + lado * (4 + j * 9); al = 58 - j * 6
            d.polygon([(x, 64 - al), (x - 7 + j, 66), (x + 7 - j, 66)], fill=(10, 26, 20))
            d.polygon([(x, 64 - al + 10), (x - 9 + j, 74 - j * 2), (x + 9 - j, 74 - j * 2)], fill=(14, 32, 24))
    # las flores amarillas a la orilla: chicas al fondo, grandes al frente
    for _ in range(140):
        y = r.randrange(64, 150); t = (y - 62) / 88
        orilla = 75 - 75 * t - 2, 75 + 75 * t + 2
        lado = r.choice((0, 1)); ancho = 4 + int(30 * t)
        x = int(orilla[0] - r.randrange(ancho)) if lado == 0 else int(orilla[1] + r.randrange(ancho))
        if y < 115:
            florecita(d, x, y, 1)
        else:
            d.line([(x, y + 1), (x, y + 4)], fill=HOJA2); florecita(d, x, y, 2)
    # el otro coche, de frente, con los faros encendidos
    for k, c in ((9, (120, 110, 80)), (6, (200, 190, 130)), (3, (255, 250, 210))):
        d.ellipse([71 - k, 70 - k // 2, 71 + k, 70 + k // 2], fill=c); d.ellipse([79 - k, 70 - k // 2, 79 + k, 70 + k // 2], fill=c)
    d.polygon([(70, 72), (64, 92), (86, 92), (80, 72)], fill=(80, 76, 66))   # la luz en el asfalto
    coche(d, 58, 140)
    d.point([(66, 124), (70, 124)], fill=(60, 34, 30)); d.point([(82, 124), (85, 124)], fill=(60, 34, 30))   # las dos cabezas
    guardar(im, '1-camino.png')


def mansion(d):
    """La mansión de estilo europeo, de dos alas con picos y una sola ventana encendida."""
    d.rectangle([22, 62, 128, 112], fill=(14, 12, 22))
    d.polygon([(18, 64), (44, 40), (70, 64)], fill=(14, 12, 22)); d.polygon([(80, 64), (106, 40), (132, 64)], fill=(14, 12, 22))   # los picos
    d.polygon([(56, 62), (75, 48), (94, 62)], fill=(14, 12, 22))
    d.rectangle([40, 32, 46, 46], fill=(14, 12, 22)); d.rectangle([104, 30, 110, 46], fill=(14, 12, 22))                          # chimeneas
    for x in (30, 48, 92, 110):
        for y in (70, 90):
            d.rectangle([x, y, x + 8, y + 11], fill=(28, 26, 44)); d.line([(x + 4, y), (x + 4, y + 11)], fill=(14, 12, 22))
    d.rectangle([110, 70, 118, 81], fill=b.VENTANA); d.line([(114, 70), (114, 81)], fill=(14, 12, 22)); d.line([(110, 75), (118, 75)], fill=(14, 12, 22))
    d.rectangle([66, 88, 84, 112], fill=(40, 26, 20)); d.line([(75, 88), (75, 112)], fill=NEGRO); d.ellipse([66, 82, 84, 96], fill=(40, 26, 20))
    d.line([(75, 82), (75, 112)], fill=NEGRO)
    d.rectangle([40, 56, 46, 60], fill=(28, 26, 44)); d.rectangle([104, 54, 110, 60], fill=(28, 26, 44))


def escena_mansion():
    """La lluvia, el rayo y la mansión rodeada de flores; ellos dos, de espaldas, camino a la puerta."""
    im, d = lienzo((12, 12, 26))
    for y0, c in ((0, (12, 12, 26)), (40, (18, 18, 36)), (80, (24, 22, 44))):
        d.rectangle([0, y0, T, T], fill=c)
    d.line([(16, 0), (12, 14), (20, 16), (10, 36), (16, 38), (8, 56)], fill=(250, 246, 200), width=2)   # el rayo
    mansion(d)
    d.rectangle([0, 112, T, T], fill=(16, 26, 20))
    d.polygon([(66, 150), (86, 150), (80, 112), (72, 112)], fill=(44, 42, 50))
    r = random.Random(9)
    for _ in range(170):   # el campo de flores alrededor
        x, y = r.randrange(T), r.randrange(113, T)
        if 62 < x < 90 and y > 118:
            continue
        if y < 128:
            florecita(d, x, y, 1)
        else:
            d.point((x, y + 2), fill=HOJA2); florecita(d, x, y, 2)
    for _ in range(110):   # la lluvia
        x, y = r.randrange(T), r.randrange(T)
        d.line([(x, y), (x - 1, y + 4)], fill=(90, 96, 140))
    b.persona(d, 66, 146, EL, espalda=True); nami(d, 78, 146)
    guardar(im, '2-mansion.png')


def armadura(d, x, y):
    """Una armadura de pie, de 14x40, con los pies en y."""
    m, s = (150, 156, 172), (90, 96, 112)
    d.rectangle([x + 4, y - 40, x + 10, y - 32], fill=m); d.rectangle([x + 4, y - 37, x + 10, y - 36], fill=NEGRO)   # yelmo y visera
    d.point((x + 7, y - 42), fill=ROJO); d.line([(x + 7, y - 41), (x + 7, y - 40)], fill=ROJO)
    d.rectangle([x + 2, y - 31, x + 12, y - 18], fill=m); d.line([(x + 7, y - 31), (x + 7, y - 18)], fill=s)          # peto
    d.rectangle([x, y - 31, x + 1, y - 18], fill=s); d.rectangle([x + 13, y - 31, x + 14, y - 18], fill=s)            # brazos
    d.rectangle([x + 3, y - 17, x + 11, y - 14], fill=s)
    d.rectangle([x + 3, y - 13, x + 6, y], fill=m); d.rectangle([x + 8, y - 13, x + 11, y], fill=m)                   # piernas
    d.line([(x + 16, y - 46), (x + 16, y)], fill=(110, 80, 50)); d.polygon([(x + 14, y - 46), (x + 16, y - 52), (x + 18, y - 46)], fill=PLATA)   # la alabarda
    d.rectangle([x, y + 1, x + 18, y + 3], fill=(40, 28, 26))                                                          # el pedestal


def escena_adentro():
    """Adentro: una armadura, un acuario turbio y, en la silla del fondo, una momia; la vela la ilumina apenas."""
    im, d = lienzo((34, 22, 30))
    for x in range(0, T, 18):   # el tapiz
        d.line([(x, 0), (x, 108)], fill=(44, 28, 38))
        for y in range(6, 108, 14):
            d.point((x + 9, y), fill=(56, 36, 48))
    d.rectangle([0, 102, T, 108], fill=(56, 36, 28))
    d.rectangle([0, 108, T, T], fill=(28, 18, 20))
    for y in range(114, T, 8):
        d.line([(0, y), (T, y)], fill=(38, 24, 26))
    # el resplandor de la vela
    for k, c in ((40, (44, 30, 34)), (28, (58, 40, 40)), (16, (76, 54, 46))):
        d.ellipse([75 - k, 86 - k, 75 + k, 86 + k], fill=c)
    # la silla de respaldo alto y la momia
    d.rectangle([62, 58, 88, 104], fill=(70, 24, 34)); d.rectangle([60, 54, 90, 60], fill=(90, 34, 44))
    d.rectangle([58, 84, 92, 90], fill=(90, 34, 44)); d.rectangle([60, 90, 63, 108], fill=(40, 22, 20)); d.rectangle([87, 90, 90, 108], fill=(40, 22, 20))
    seca, sombra = (120, 96, 66), (80, 62, 44)
    d.rectangle([69, 62, 81, 74], fill=seca); d.rectangle([69, 62, 81, 63], fill=(170, 170, 160))                  # la cabeza, con pelo cano
    d.rectangle([68, 63, 69, 72], fill=(170, 170, 160)); d.rectangle([81, 63, 82, 72], fill=(170, 170, 160))
    d.rectangle([71, 66, 73, 68], fill=NEGRO); d.rectangle([77, 66, 79, 68], fill=NEGRO); d.rectangle([73, 71, 77, 72], fill=sombra)
    d.rectangle([67, 75, 83, 88], fill=(60, 50, 70)); d.polygon([(64, 88), (86, 88), (88, 98), (62, 98)], fill=(60, 50, 70))   # el vestido
    d.rectangle([69, 84, 72, 86], fill=seca); d.rectangle([78, 84, 81, 86], fill=seca)                                   # las manos
    # la vela
    d.rectangle([96, 96, 99, 104], fill=CREMA); d.point((97, 94), fill=ORO); d.point((97, 93), fill=(255, 240, 180))
    d.rectangle([94, 104, 101, 105], fill=(120, 90, 50))
    armadura(d, 14, 104)
    # el acuario turbio, con burbujas
    d.rectangle([112, 62, 146, 98], fill=(30, 30, 40)); d.rectangle([114, 64, 144, 94], fill=(44, 70, 50))
    d.rectangle([114, 64, 144, 68], fill=(60, 90, 64))
    r = random.Random(2)
    for _ in range(16):
        d.point((r.randrange(115, 144), r.randrange(70, 94)), fill=(70, 110, 76))
    for bx, by in ((122, 86), (123, 80), (121, 74), (136, 88), (137, 81)):
        d.point((bx, by), fill=(140, 180, 150))
    d.rectangle([116, 90, 142, 94], fill=(36, 50, 36))
    d.rectangle([110, 98, 148, 104], fill=(50, 32, 26))
    guardar(im, '3-adentro.png')


def escena_decisiones():
    """La pantalla: el texto encima del dibujo y un menú de opciones; abajo, el camino que se parte en muchos finales."""
    im, d = lienzo((16, 14, 34))
    r = random.Random(6)
    for _ in range(40):
        d.point((r.randrange(T), r.randrange(T)), fill=(40, 36, 70))
    d.rectangle([14, 10, 136, 92], fill=(30, 30, 40), outline=GRIS)
    d.rectangle([16, 12, 134, 90], fill=(20, 16, 36))
    # el dibujo del fondo: una puerta entreabierta
    d.rectangle([62, 22, 88, 80], fill=(60, 40, 30)); d.rectangle([66, 26, 84, 80], fill=(10, 8, 14))
    d.polygon([(66, 26), (76, 30), (76, 80), (66, 80)], fill=(84, 56, 36)); d.point((74, 54), fill=ORO)
    # el texto, encima (renglones sin letras) y el menú
    for i, an in enumerate((96, 80, 90)):
        d.rectangle([22, 18 + i * 7, 22 + an, 20 + i * 7], fill=(220, 220, 230))
    d.rectangle([30, 56, 120, 86], fill=(8, 8, 16), outline=(220, 220, 230))
    for i, an in enumerate((60, 48, 70)):
        d.rectangle([44, 61 + i * 8, 44 + an, 63 + i * 8], fill=ORO if i == 1 else (170, 170, 186))
    d.polygon([(36, 68), (40, 70), (36, 72)], fill=ORO)   # el cursor
    # el camino que se ramifica
    d.line([(75, 98), (75, 108)], fill=CREMA)
    for x1 in (35, 75, 115):
        d.line([(75, 108), (x1, 118)], fill=CREMA)
        for x2 in (x1 - 14, x1, x1 + 14):
            d.line([(x1, 118), (x2, 130)], fill=GRIS)
            d.rectangle([x2 - 2, 131, x2 + 2, 137], fill=ORO if (x1, x2) == (115, 129) else (96, 62, 40), outline=GRIS)
    guardar(im, '4-decisiones.png')


def cartucho_sfc(d, x, y, an, al, etiqueta=None, color_tira=(200, 150, 30)):
    """Un cartucho genérico de 16 bits (dibujo nuestro, no la carátula): gris, con muescas y la etiqueta."""
    d.rounded_rectangle([x, y, x + an, y + al], 6, fill=(90, 90, 104)); d.rounded_rectangle([x + 2, y + 2, x + an - 2, y + al - 4], 5, fill=(176, 176, 190))
    d.rectangle([x + 2, y + 2, x + an - 2, y + 5], fill=(206, 206, 218))
    d.rectangle([x + 10, y + 12, x + an - 10, y + al - 20], fill=(24, 20, 30)); d.rectangle([x + 10, y + 12, x + an - 10, y + 15], fill=color_tira)
    for xx in range(x + 10, x + an - 10, 10):
        d.rectangle([xx, y + al - 14, xx + 5, y + al - 8], fill=(120, 120, 134))
    return x + an // 2, y + 12 + (al - 32) // 2   # el centro de la etiqueta


def escena_cartucho():
    im, d = lienzo((16, 14, 34))
    r = random.Random(5)
    for _ in range(40):
        d.point((r.randrange(T), r.randrange(T)), fill=(40, 36, 70))
    cx, cy = cartucho_sfc(d, 20, 24, 110, 76)
    texto(d, (cx, 52), 'OTOGIRISO', CREMA)
    for fx, fy in ((40, 70), (52, 74), (98, 72), (110, 68), (75, 76)):   # flores en la etiqueta
        d.line([(fx, fy + 2), (fx, fy + 6)], fill=HOJA2); florecita(d, fx, fy, 2)
    texto(d, (75, 112), '1992', ORO, 16)
    d.rectangle([64, 134, 86, 147], fill=(238, 238, 238)); d.ellipse([71, 136, 79, 144], fill=ROJO)
    guardar(im, '5-cartucho.png')


def escena_novela():
    """La «novela sonora»: un libro abierto con un dibujo en la página, el texto encima, notas de música y una puerta que suena."""
    im, d = lienzo((16, 14, 34))
    r = random.Random(12)
    for _ in range(40):
        d.point((r.randrange(T), r.randrange(T)), fill=(40, 36, 70))
    # el libro abierto
    d.polygon([(14, 58), (75, 66), (75, 128), (14, 120)], fill=(236, 230, 206)); d.polygon([(136, 58), (75, 66), (75, 128), (136, 120)], fill=(226, 218, 190))
    d.line([(75, 66), (75, 128)], fill=(150, 130, 100)); d.line([(14, 120), (75, 128), (136, 120)], fill=(150, 130, 100), width=2)
    # en la página izquierda, el dibujo (la mansión de noche) con el texto encima
    d.polygon([(20, 64), (70, 71), (70, 120), (20, 114)], fill=(24, 22, 44))
    d.polygon([(30, 100), (42, 88), (54, 100)], fill=NEGRO); d.rectangle([32, 100, 52, 114], fill=NEGRO); d.point((46, 104), fill=b.VENTANA)
    for i in range(4):
        d.line([(24, 72 + i * 6), (64, 77 + i * 6)], fill=(230, 230, 240))
    # en la derecha, renglones de texto
    for i in range(7):
        d.line([(82, 74 + i * 6), (128, 69 + i * 6)], fill=(120, 110, 100))
    # las notas de música y las ondas del sonido
    for nx, ny, c in ((30, 30, ORO), (58, 18, CREMA), (100, 26, ORO)):
        d.ellipse([nx, ny + 8, nx + 5, ny + 12], fill=c); d.line([(nx + 5, ny), (nx + 5, ny + 10)], fill=c); d.line([(nx + 5, ny), (nx + 9, ny + 3)], fill=c)
    for k in (6, 11, 16):
        d.arc([118 - k, 40 - k, 118 + k, 40 + k], 300, 60, fill=(140, 140, 170))
    d.rectangle([110, 32, 116, 48], fill=(96, 62, 40)); d.point((114, 40), fill=ORO)   # la puerta que rechina
    guardar(im, '6-novela.png')


def escena_flor():
    """La flor de cerca: cinco pétalos amarillos y las hojas con manchitas negras."""
    im, d = lienzo((12, 10, 20))
    r = random.Random(21)
    for _ in range(30):
        d.point((r.randrange(T), r.randrange(T)), fill=(30, 26, 44))
    d.line([(75, 150), (75, 78)], fill=HOJA, width=3)
    for (x0, y0, x1, y1) in ((38, 108, 74, 122), (76, 96, 112, 110), (44, 132, 74, 142), (76, 124, 106, 134)):   # las hojas, en pares
        d.ellipse([x0, y0, x1, y1], fill=HOJA2); d.line([(x0 + 3, (y0 + y1) // 2), (x1 - 3, (y0 + y1) // 2)], fill=HOJA)
        for _ in range(6):
            d.point((r.randrange(x0 + 5, x1 - 4), r.randrange(y0 + 3, y1 - 2)), fill=(14, 12, 10))
    # la flor
    cx, cy = 75, 60
    for dx, dy in ((0, -16), (15, -5), (9, 13), (-9, 13), (-15, -5)):
        d.ellipse([cx + dx - 11, cy + dy - 11, cx + dx + 11, cy + dy + 11], fill=FLOR)
    for dx, dy in ((0, -16), (15, -5), (9, 13), (-9, 13), (-15, -5)):
        d.ellipse([cx + dx - 5, cy + dy - 5, cx + dx + 5, cy + dy + 5], fill=(252, 226, 100))
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=FLOR2)
    for _ in range(26):   # los estambres
        a, l = r.random() * 6.283, r.randrange(4, 12)
        import math
        d.line([(cx, cy), (cx + round(l * math.cos(a)), cy + round(l * math.sin(a)))], fill=(230, 180, 40))
        d.point((cx + round(l * math.cos(a)), cy + round(l * math.sin(a))), fill=(140, 80, 20))
    for px, py in ((60, 44), (92, 52), (70, 78), (84, 74)):   # puntitos negros también en los pétalos
        d.point((px, py), fill=(40, 20, 10))
    d.ellipse([110, 24, 116, 32], fill=(150, 20, 30)); d.polygon([(110, 27), (113, 18), (116, 27)], fill=(150, 20, 30))   # una gota roja
    guardar(im, '7-flor.png')


def cartucho_rojo(d, x, y):
    """El cartucho rojo de 8 bits del dibujo de Sweet Home (arte_sweet_home.escena_cartucho), en chico: 52x36."""
    d.rectangle([x + 1, y, x + 51, y + 36], fill=(60, 30, 40)); d.rectangle([x, y + 2, x + 52, y + 34], fill=(150, 40, 52))
    d.rectangle([x + 3, y + 4, x + 49, y + 25], fill=(236, 230, 206)); d.rectangle([x + 3, y + 4, x + 49, y + 5], fill=ORO)
    texto(d, (x + 26, y + 7), 'SWEET', (40, 20, 30), 8); texto(d, (x + 26, y + 16), 'HOME', (40, 20, 30), 8)
    for xx in range(x + 5, x + 48, 8):
        d.rectangle([xx, y + 28, xx + 4, y + 31], fill=(104, 26, 38))


def escena_legado():
    im, d = lienzo((16, 14, 34))
    r = random.Random(13)
    for _ in range(60):
        d.point((r.randrange(T), r.randrange(T)), fill=(40, 36, 70))
    # 1989: el cartucho de Sweet Home (el primero de la serie). 1992: el de Otogirisō
    cartucho_rojo(d, 6, 44)
    cartucho_sfc(d, 96, 38, 48, 50)
    for fx in (110, 120, 130):
        d.line([(fx, 59), (fx, 62)], fill=HOJA2); florecita(d, fx, 57, 2)
    texto(d, (32, 92), '1989', GRIS); texto(d, (120, 92), '1992', ORO)
    d.line([(60, 62), (84, 62)], fill=ORO, width=2); d.polygon([(84, 57), (92, 62), (84, 67)], fill=ORO)
    # el botón que da miedo apretar
    d.ellipse([60, 112, 90, 134], fill=(60, 20, 30)); d.ellipse([62, 110, 88, 130], fill=(200, 50, 60)); d.ellipse([67, 113, 79, 119], fill=(240, 120, 120))
    for sx, sy in ((52, 108), (96, 108), (54, 128), (94, 128)):
        d.line([(sx, sy), (sx + (2 if sx < 75 else -2), sy + 2)], fill=CREMA)
    guardar(im, '8-legado.png')


if __name__ == '__main__':
    escena_camino(); escena_mansion(); escena_adentro(); escena_decisiones(); escena_cartucho(); escena_novela(); escena_flor(); escena_legado()
    print('listo:', sorted(os.listdir(b.SALIDA)))
