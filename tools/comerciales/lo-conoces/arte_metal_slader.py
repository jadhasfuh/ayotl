#!/usr/bin/env python3
"""Las escenas pixel de «¿Lo conoces?» para Metal Slader Glory (メタルスレイダーグローリー; HAL Laboratory, Famicom, 1991),
dibujadas aquí con código: nada de capturas, carátulas ni sprites del juego, y el robot es un diseño nuestro (no el
GLORY de Yoshimiru). Lienzos de 150x150 a 5x (750x750), con las herramientas de arte_sweet_home.py. El único texto
dentro del dibujo es el nombre del juego y los años.

  "/Users/jadhasfuh/Documents/code challenge/.venv/bin/python" tools/comerciales/lo-conoces/arte_metal_slader.py
"""
import math, os, random
import arte_sweet_home as b
from arte_sweet_home import lienzo, guardar, texto, NEGRO, T

b.SALIDA = os.path.join(b.AQUI, 'metal-slader')
ORO, ROJO, CREMA, GRIS, PLATA = (240, 200, 80), (214, 48, 48), (236, 230, 206), (154, 154, 168), (206, 210, 224)
AMARILLO, AMARILLO2, CIAN, AZUL = (236, 176, 40), (180, 124, 24), (90, 220, 230), (60, 110, 200)
BLANCO, BLANCO2 = (226, 232, 244), (150, 160, 186)
OVEROL = (70, 110, 170)   # el overol del muchacho
ELINA, AZUSA = ((226, 226, 236), (70, 110, 220)), ((240, 150, 170), (110, 60, 40))   # (ropa, pelo): Elina tiene el pelo azul


def estrellas(d, semilla=5, n=40, color=(40, 36, 70)):
    r = random.Random(semilla)
    for _ in range(n):
        d.point((r.randrange(T), r.randrange(T)), fill=color)


def muchacho(d, x, y, espalda=False):
    """El muchacho del taller: overol azul y una llave inglesa."""
    b.persona(d, x, y, OVEROL, espalda=espalda)
    d.rectangle([x, y - 21, x + 7, y - 20], fill=(200, 60, 50))                 # la banda de la frente
    if not espalda:
        d.line([(x + 9, y - 12), (x + 12, y - 16)], fill=PLATA); d.point([(x + 12, y - 17), (x + 13, y - 16)], fill=PLATA)


def chica(d, x, y, ropa, pelo, chica_=0):
    """Una muchacha de 8x19 (o más bajita) con los pies en y, de frente."""
    y0 = y - 19 + chica_
    d.rectangle([x + 1, y0, x + 6, y0 + 5], fill=b.PIEL)
    d.rectangle([x, y0, x + 7, y0 + 1], fill=pelo); d.rectangle([x, y0 + 2, x, y0 + 9], fill=pelo); d.rectangle([x + 7, y0 + 2, x + 7, y0 + 9], fill=pelo)
    d.point([(x + 2, y0 + 3), (x + 5, y0 + 3)], fill=NEGRO)
    d.rectangle([x + 1, y0 + 6, x + 6, y - 6], fill=ropa); d.rectangle([x, y - 7, x + 7, y - 4], fill=ropa)
    d.rectangle([x + 1, y - 3, x + 2, y], fill=(40, 40, 60)); d.rectangle([x + 5, y - 3, x + 6, y], fill=(40, 40, 60))


def robot_trabajo(d, x, y):
    """Un robot de trabajo amarillo, cuadrado, de unos 44x70 con los pies en y (dibujo nuestro)."""
    d.rectangle([x + 6, y - 22, x + 16, y], fill=AMARILLO2); d.rectangle([x + 28, y - 22, x + 38, y], fill=AMARILLO2)   # piernas
    d.rectangle([x + 3, y - 4, x + 18, y], fill=(60, 60, 70)); d.rectangle([x + 26, y - 4, x + 41, y], fill=(60, 60, 70))
    d.rectangle([x + 2, y - 52, x + 42, y - 22], fill=AMARILLO)                                                           # cuerpo
    for i in range(0, 40, 8):   # franjas de peligro
        d.polygon([(x + 2 + i, y - 26), (x + 6 + i, y - 26), (x + 2 + i, y - 22)], fill=NEGRO)
    d.rectangle([x + 12, y - 48, x + 32, y - 36], fill=(30, 50, 70)); d.rectangle([x + 13, y - 47, x + 20, y - 44], fill=(90, 130, 160))   # la cabina
    d.rectangle([x + 14, y - 64, x + 30, y - 52], fill=AMARILLO2); d.rectangle([x + 17, y - 60, x + 27, y - 57], fill=(30, 30, 40))       # la cabeza
    d.point((x + 22, y - 59), fill=ROJO); d.rectangle([x + 20, y - 68, x + 24, y - 64], fill=(250, 140, 40))                             # el faro
    d.rectangle([x - 6, y - 50, x + 1, y - 26], fill=AMARILLO2); d.rectangle([x + 43, y - 50, x + 50, y - 26], fill=AMARILLO2)          # brazos
    d.rectangle([x - 8, y - 26, x + 2, y - 20], fill=(80, 80, 92)); d.rectangle([x + 42, y - 26, x + 52, y - 20], fill=(80, 80, 92))      # pinzas


def taller(d):
    d.rectangle([0, 0, T, 112], fill=(40, 38, 50))
    for x in range(0, T, 30):
        d.line([(x, 0), (x, 112)], fill=(48, 46, 60))
    d.rectangle([0, 112, T, T], fill=(56, 54, 62))
    for x in range(-40, T, 16):
        d.line([(x, T), (x + 40, 112)], fill=(64, 62, 70))
    # la cortina del taller, abierta: afuera, el cielo con colonias
    d.rectangle([90, 14, 146, 82], fill=(14, 12, 34)); estrellas_en(d, 91, 15, 145, 81)
    d.ellipse([124, 22, 138, 36], fill=(220, 220, 200)); d.ellipse([127, 25, 131, 29], fill=(190, 190, 170))
    d.rectangle([90, 10, 146, 16], fill=(80, 80, 92))
    for y in range(10, 16, 2):
        d.line([(90, y), (146, y)], fill=(100, 100, 112))
    # el tablero de herramientas
    d.rectangle([6, 20, 40, 50], fill=(70, 56, 40))
    for hx, hy in ((10, 24), (18, 24), (26, 24), (34, 24), (12, 38), (24, 38), (32, 38)):
        d.line([(hx, hy), (hx, hy + 8)], fill=PLATA); d.point((hx, hy), fill=GRIS)


def estrellas_en(d, x0, y0, x1, y1, semilla=3):
    r = random.Random(semilla)
    for _ in range(18):
        d.point((r.randrange(x0, x1), r.randrange(y0, y1)), fill=(200, 200, 230))


def escena_taller():
    im, d = lienzo((40, 38, 50)); taller(d)
    robot_trabajo(d, 56, 140)
    muchacho(d, 26, 142)
    guardar(im, '1-taller.png')


def escena_mensaje():
    """La cabina por dentro: el tablero y la pantalla con el aviso (un triángulo y la Tierra; las palabras van en el diálogo)."""
    im, d = lienzo((10, 12, 22))
    d.polygon([(0, 0), (150, 0), (130, 40), (20, 40)], fill=(20, 24, 40))
    d.polygon([(0, 150), (0, 70), (20, 40), (130, 40), (150, 70), (150, 150)], fill=(30, 34, 50))
    d.polygon([(10, 150), (24, 96), (126, 96), (140, 150)], fill=(44, 48, 66))   # el tablero
    # la pantalla
    for k, c in ((6, (30, 20, 30)), (3, (60, 30, 40))):
        d.rectangle([34 - k, 44 - k, 116 + k, 92 + k], fill=c)
    d.rectangle([34, 44, 116, 92], fill=(8, 10, 20), outline=ROJO)
    d.polygon([(52, 84), (66, 56), (80, 84)], fill=ROJO); d.rectangle([65, 63, 67, 75], fill=(250, 230, 230)); d.rectangle([65, 78, 67, 80], fill=(250, 230, 230))
    d.ellipse([86, 56, 108, 78], fill=AZUL); d.polygon([(90, 62), (98, 58), (100, 66), (94, 72)], fill=(70, 160, 90)); d.polygon([(101, 70), (106, 66), (104, 74)], fill=(70, 160, 90))
    for i in range(4):
        d.line([(40, 48 + i * 2), (40 + 20 + i * 6, 48 + i * 2)], fill=(120, 40, 50))
    # los botones y las palancas
    r = random.Random(8)
    for i in range(12):
        x, y = 30 + (i % 6) * 16, 104 + (i // 6) * 12
        d.rectangle([x, y, x + 6, y + 4], fill=r.choice((CIAN, ORO, (90, 200, 120), (80, 80, 96))))
    d.line([(20, 150), (32, 120)], fill=GRIS, width=3); d.ellipse([28, 114, 36, 122], fill=ROJO)
    d.line([(130, 150), (118, 120)], fill=GRIS, width=3); d.ellipse([114, 114, 122, 122], fill=ROJO)
    guardar(im, '2-mensaje.png')


def robot_guerra(d, x, y, medio=False):
    """El robot de guerra: alto, blanco y azul, de unos 50x96 con los pies en y; `medio` pinta sólo su mitad derecha
    (la izquierda sigue cubierta por la carcasa amarilla del robot de trabajo)."""
    c = x + 25
    def lado(pts, col):   # dibuja la pieza y su espejo
        d.polygon(pts, fill=col)
        if not medio:
            d.polygon([(2 * c - px, py) for px, py in pts], fill=col)
    lado([(c, y - 96), (c + 6, y - 92), (c + 7, y - 82), (c, y - 80)], BLANCO)                                   # la cabeza
    lado([(c, y - 79), (c + 16, y - 76), (c + 18, y - 58), (c + 10, y - 50), (c, y - 50)], BLANCO)              # el pecho
    lado([(c + 2, y - 72), (c + 12, y - 70), (c + 12, y - 62), (c + 2, y - 62)], AZUL)
    lado([(c + 18, y - 78), (c + 26, y - 74), (c + 25, y - 48), (c + 19, y - 50)], BLANCO2)                     # el hombro y el brazo
    lado([(c + 20, y - 48), (c + 26, y - 48), (c + 27, y - 34), (c + 21, y - 34)], BLANCO)
    lado([(c, y - 50), (c + 10, y - 50), (c + 12, y - 42), (c, y - 42)], (60, 66, 86))                         # la cintura
    lado([(c + 2, y - 42), (c + 12, y - 42), (c + 13, y - 18), (c + 3, y - 18)], BLANCO)                        # las piernas
    lado([(c + 3, y - 18), (c + 13, y - 18), (c + 16, y), (c + 1, y)], BLANCO2)
    lado([(c + 4, y - 30), (c + 11, y - 30), (c + 11, y - 26), (c + 4, y - 26)], AZUL)
    d.polygon([(c - 1, y - 96), (c, y - 106), (c + 1, y - 96)], fill=ORO); d.rectangle([c - 1, y - 97, c + 1, y - 95], fill=ORO)   # la cresta, una sola
    d.rectangle([c + 1, y - 89, c + 5, y - 87], fill=CIAN)                                                          # el ojo
    if not medio:
        d.rectangle([c - 5, y - 89, c - 1, y - 87], fill=CIAN)


def escena_robot():
    """La carcasa amarilla se cae a medias: debajo, el robot de guerra."""
    im, d = lienzo((40, 38, 50)); taller(d)
    for k, c in ((40, (50, 46, 66)), (28, (60, 56, 84))):
        d.ellipse([75 - k, 90 - k * 2, 75 + k, 90 + k], fill=c)
    robot_guerra(d, 50, 142)
    # la mitad izquierda, todavía con la carcasa de trabajo
    d.rectangle([52, 104, 74, 142], fill=AMARILLO2); d.rectangle([50, 60, 75, 104], fill=AMARILLO); d.rectangle([56, 46, 75, 60], fill=AMARILLO2)
    for i in range(0, 24, 8):
        d.polygon([(51 + i, 100), (55 + i, 100), (51 + i, 104)], fill=NEGRO)
    d.rectangle([60, 51, 66, 54], fill=(30, 30, 40))
    d.line([(75, 44), (75, 142)], fill=NEGRO)
    for px, py in ((44, 128), (40, 136), (36, 132), (110, 134), (116, 140)):   # pedazos de carcasa en el piso
        d.rectangle([px, py, px + 4, py + 2], fill=AMARILLO2)
    muchacho(d, 112, 144)
    d.text((110, 112), '!', fill=ORO)
    guardar(im, '3-robot.png')


def escena_viaje():
    """El espacio: la Tierra, la Luna, una colonia cilíndrica y la nave de carga que va hacia allá."""
    im, d = lienzo((8, 8, 22)); estrellas(d, 4, 70, (90, 90, 130))
    d.ellipse([-40, 96, 70, 206], fill=AZUL)
    for bx, by, bw, bh in ((-10, 110, 30, 18), (20, 128, 24, 14), (-20, 140, 18, 22), (34, 108, 14, 10)):
        d.ellipse([bx, by, bx + bw, by + bh], fill=(70, 160, 90))
    d.arc([-42, 94, 72, 208], 270, 360, fill=(140, 200, 250))
    d.ellipse([110, 10, 142, 42], fill=(200, 200, 186)); d.ellipse([118, 18, 124, 24], fill=(170, 170, 156)); d.ellipse([128, 30, 133, 35], fill=(170, 170, 156))
    # la colonia: un cilindro con franjas de ventanas y sus espejos
    d.polygon([(70, 40), (100, 22), (106, 32), (76, 50)], fill=(150, 156, 176))
    for i in range(4):
        d.line([(73 + i * 8, 44 - i * 5), (75 + i * 8, 47 - i * 5)], fill=CIAN)
    d.ellipse([98, 20, 108, 34], fill=(110, 116, 136)); d.line([(70, 40), (60, 30)], fill=PLATA); d.line([(76, 50), (64, 58)], fill=PLATA)
    # la nave de carga, con su estela
    for i in range(14):
        d.point((40 + i * 3, 96 - i * 2), fill=(240, 160 - i * 6, 60) if i < 6 else (90, 90, 130))
    d.polygon([(82, 70), (98, 62), (102, 68), (88, 78)], fill=PLATA); d.polygon([(84, 72), (78, 78), (88, 78)], fill=GRIS)
    d.rectangle([94, 64, 97, 66], fill=CIAN); d.point((82, 76), fill=(250, 200, 80))
    # los tres que viajan, en la ventana de la esquina
    d.rectangle([96, 102, 146, 146], fill=(20, 24, 40), outline=GRIS)
    muchacho(d, 102, 140); chica(d, 116, 140, *ELINA); chica(d, 130, 140, *AZUSA, chica_=4)
    guardar(im, '4-viaje.png')


def cartucho_fc(d, x, y, an, al, color=(200, 200, 206)):
    """Un cartucho genérico de 8 bits (dibujo nuestro, no la carátula): con las estrías de arriba y la etiqueta."""
    d.rectangle([x, y, x + an, y + al], fill=tuple(v - 70 for v in color)); d.rectangle([x + 2, y + 2, x + an - 2, y + al - 2], fill=color)
    for i in range(4):
        d.line([(x + 6, y + 5 + i * 3), (x + an - 6, y + 5 + i * 3)], fill=tuple(v - 40 for v in color))
    d.rectangle([x + 8, y + 18, x + an - 8, y + al - 10], fill=(18, 20, 38)); d.rectangle([x + 8, y + 18, x + an - 8, y + 20], fill=CIAN)
    return x + an // 2


def escena_cartucho():
    im, d = lienzo((16, 14, 34)); estrellas(d)
    cx = cartucho_fc(d, 24, 22, 102, 80)
    texto(d, (cx, 46), 'METAL', CREMA); texto(d, (cx, 57), 'SLADER', CREMA); texto(d, (cx, 70), 'GLORY', ORO)
    texto(d, (75, 112), '1991', ORO, 16)
    d.rectangle([64, 134, 86, 147], fill=(238, 238, 238)); d.ellipse([71, 136, 79, 144], fill=ROJO)
    guardar(im, '5-cartucho.png')


def cara_anime(d, x, y, lapiz=False):
    """Una cara de muchacha de anime (dibujo nuestro), de 40x44 en (x, y) la esquina; `lapiz`: sólo el contorno gris."""
    linea = (90, 90, 100) if lapiz else (30, 20, 40)
    pelo, pelo2 = (70, 110, 220), (40, 70, 170)
    if not lapiz:
        d.ellipse([x, y, x + 40, y + 34], fill=pelo); d.rectangle([x, y + 16, x + 6, y + 44], fill=pelo); d.rectangle([x + 34, y + 16, x + 40, y + 44], fill=pelo)
        d.line([(x + 3, y + 20), (x + 3, y + 42)], fill=pelo2); d.line([(x + 37, y + 20), (x + 37, y + 42)], fill=pelo2)
    cara = [(x + 7, y + 14), (x + 33, y + 14), (x + 32, y + 31), (x + 20, y + 41), (x + 8, y + 31)]
    d.polygon(cara, fill=None if lapiz else b.PIEL, outline=linea)
    flequillo = [(x + 5, y + 6), (x + 35, y + 6), (x + 34, y + 16), (x + 29, y + 12), (x + 24, y + 17), (x + 19, y + 11), (x + 14, y + 16), (x + 9, y + 12), (x + 6, y + 17)]
    if lapiz:
        d.arc([x, y, x + 40, y + 34], 180, 360, fill=linea); d.line(flequillo[2:] + [flequillo[0]], fill=linea)
    else:
        d.polygon(flequillo, fill=pelo); d.line([(x + 12, y + 7), (x + 16, y + 12)], fill=(150, 180, 250))
    for ox in (10, 23):   # los ojos grandes, con su brillo
        if lapiz:
            d.rectangle([x + ox, y + 20, x + ox + 6, y + 28], outline=linea); d.rectangle([x + ox + 2, y + 23, x + ox + 4, y + 26], fill=linea)
            continue
        d.rectangle([x + ox, y + 20, x + ox + 6, y + 29], fill=(240, 240, 250))
        d.rectangle([x + ox + 1, y + 21, x + ox + 6, y + 29], fill=(60, 90, 200)); d.rectangle([x + ox + 1, y + 26, x + ox + 6, y + 29], fill=(110, 150, 240))
        d.rectangle([x + ox + 3, y + 23, x + ox + 4, y + 27], fill=(20, 20, 50))
        d.rectangle([x + ox + 1, y + 22, x + ox + 2, y + 23], fill=(255, 255, 255))
        d.rectangle([x + ox - 1, y + 19, x + ox + 7, y + 20], fill=linea)
    if not lapiz:
        d.rectangle([x + 9, y + 31, x + 11, y + 32], fill=(240, 150, 150)); d.rectangle([x + 29, y + 31, x + 31, y + 32], fill=(240, 150, 150))
    d.line([(x + 18, y + 35), (x + 22, y + 35)], fill=linea if lapiz else (200, 80, 90))


def escena_dibujo():
    """Del lápiz a la tele: el boceto a la izquierda y la misma cara, en pixel y a color, en un televisor."""
    im, d = lienzo((16, 14, 34)); estrellas(d, 9)
    # la hoja con el boceto y el lápiz
    d.polygon([(8, 40), (62, 34), (66, 112), (12, 118)], fill=(236, 230, 206))
    cara_anime(d, 18, 50, lapiz=True)
    d.line([(46, 124), (70, 100)], fill=ORO, width=3); d.polygon([(44, 126), (46, 122), (48, 126)], fill=(60, 50, 40)); d.line([(68, 102), (71, 99)], fill=(230, 140, 150), width=3)
    # la flecha
    d.line([(68, 70), (80, 70)], fill=ORO, width=2); d.polygon([(80, 66), (86, 70), (80, 74)], fill=ORO)
    # el televisor
    d.rounded_rectangle([86, 36, 146, 104], 6, fill=(90, 70, 50)); d.rounded_rectangle([90, 40, 134, 98], 6, fill=(10, 10, 20))
    cara_anime(d, 92, 46)
    d.ellipse([137, 46, 143, 52], fill=(60, 50, 40)); d.ellipse([137, 56, 143, 62], fill=(60, 50, 40))
    d.line([(100, 104), (96, 112)], fill=(60, 50, 40), width=2); d.line([(132, 104), (136, 112)], fill=(60, 50, 40), width=2)
    d.line([(124, 44), (130, 50)], fill=(60, 60, 80)); d.line([(126, 44), (130, 48)], fill=(60, 60, 80))   # el reflejo del vidrio
    guardar(im, '6-dibujo.png')


def escena_legado():
    """La joya: el cartucho en una vitrina, con brillos; abajo, el año."""
    im, d = lienzo((16, 14, 34)); estrellas(d, 13, 60)
    for k, c in ((52, (26, 22, 50)), (40, (36, 30, 64)), (28, (48, 40, 80))):
        d.ellipse([75 - k, 66 - k, 75 + k, 66 + k], fill=c)
    d.polygon([(40, 104), (110, 104), (120, 120), (30, 120)], fill=(90, 60, 40)); d.rectangle([30, 120, 120, 126], fill=(70, 46, 30))   # el pedestal
    cx = cartucho_fc(d, 52, 52, 46, 50)
    d.rectangle([60, 70, 90, 71], fill=CREMA); d.rectangle([60, 76, 84, 77], fill=ORO)
    d.rectangle([44, 36, 106, 104], outline=(170, 200, 230))                                                  # la vitrina
    d.line([(48, 40), (58, 50)], fill=(200, 220, 240)); d.line([(50, 46), (54, 50)], fill=(200, 220, 240))
    for sx, sy in ((36, 40), (114, 50), (40, 92), (112, 86), (75, 28)):   # brillos
        d.line([(sx - 3, sy), (sx + 3, sy)], fill=ORO); d.line([(sx, sy - 3), (sx, sy + 3)], fill=ORO)
    texto(d, (75, 134), '1991', ORO)
    guardar(im, '7-legado.png')


if __name__ == '__main__':
    escena_taller(); escena_mensaje(); escena_robot(); escena_viaje(); escena_cartucho(); escena_dibujo(); escena_legado()
    print('listo:', sorted(os.listdir(b.SALIDA)))
