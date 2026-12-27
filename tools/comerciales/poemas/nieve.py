"""Primera nevada: un haiku de Bashō,
dibujado con letras.

Se corre tal cual:  python3 nieve.py
"""
from math import sin, cos, pi, atan2, floor
import time

ANCHO, ALTO, RAIZ = 56, 26, 23
POEMA = ["初雪や水仙の葉のたわむまで",
         "",
         "Primera nevada:",
         "lo justo para doblar",
         "las hojas del narciso."]
# cada hoja: dónde nace, cuánto mide, hacia
# dónde se inclina y de qué lado cae
HOJAS = [(-1, 9, -0.3, -1), (0, 11, -0.1, -1),
         (1, 10, 0.2, 1), (2, 8, 0.4, 1),
         (-2, 7, -0.5, -1), (0, 12, 0.1, 1)]
FLORES = [(0, 12, -0.08), (1, 13, 0.12)]


def azar(x, y):
    """Un número fijo, de 0 a 1, para cada casilla."""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def peso(t):
    """La nieve que ya cayó: de 0 a 1."""
    k = min(1, t / 0.9)
    return k * k * (3 - 2 * k)


def cielo(x, y, t):
    """Los copos bajan, cada columna a su paso."""
    caida = t * (40 + 25 * azar(x, 9))
    copo = azar(x, floor(y - caida))
    fuerza = max(0, sin(pi * min(1, t * 1.15)))
    if copo > 1 - 0.02 - 0.06 * fuerza:
        return "*" if copo > 0.985 else "."
    return " "


def suelo(x, y, t):
    """La nieve del suelo, cada vez más alta."""
    ola = 1 + sin(x * 0.3) / 8 + sin(x * 0.9) / 12
    alto = (0.6 + 1.8 * peso(t)) * ola
    if y < ALTO - alto:
        return ""
    return "_" if y < ALTO - alto + 1 else ":"


def traza(filas, x, y, largo, giro, curva, blanco):
    """Una hoja (o un tallo) que se dobla."""
    for paso in range(int(largo * 4)):
        s = paso / (largo * 4)
        angulo = giro + curva * s * s
        # una letra mide el doble de alto que de ancho
        dx, dy = 2 * sin(angulo), -cos(angulo)
        x, y = x + dx / 4, y + dy / 4
        cx, cy = floor(x + 0.5), floor(y + 0.5)
        lado = floor(atan2(dy, dx) / pi * 4 + 0.5)
        filas[cy][cx] = "-\\|/"[lado % 4]
        arriba = filas[cy - 1]
        libre = arriba[cx] in " .*"
        if libre and azar(cx, cy) < blanco * s:
            arriba[cx] = ","      # nieve en la hoja
    return x, y


def narciso(filas, t):
    """Las hojas se doblan con el peso de la nieve."""
    curva, blanco = 0.2 + 1.5 * peso(t), peso(t)
    for base, largo, giro, cae in HOJAS:
        traza(filas, 28 + base, RAIZ, largo, giro,
              cae * curva, blanco)
    for base, largo, giro in FLORES:
        x, y = traza(filas, 28 + base, RAIZ, largo,
                     giro, giro * 4 * curva, blanco)
        cx, cy = floor(x + 0.5), floor(y + 0.5)
        filas[cy][cx - 1:cx + 2] = list("*o*")
    return filas


def escribe(filas, t):
    """El poema se escribe solo, letra por letra."""
    letras = int(t * 2.4 * sum(map(len, POEMA)))
    for i, verso in enumerate(POEMA):
        visto = verso[:max(0, letras)]
        letras -= len(verso)
        # un kanji ocupa dos casillas
        ancho = sum(1 + (c > "ÿ") for c in verso)
        hecho = sum(1 + (c > "ÿ") for c in visto)
        # centrado, con un hueco a cada lado
        x = (ANCHO - ancho) // 2 - 1
        fila = filas[2 + i]
        resto = fila[x + hecho + 2:]
        fila = fila[:x] + " " + visto + " " + resto
        filas[2 + i] = fila
    return filas


def cuadro(t):
    """Todo el dibujo en el instante t."""
    filas = []
    for y in range(ALTO):
        fila = [suelo(x, y, t) or cielo(x, y, t)
                for x in range(ANCHO)]
        filas.append(fila)
    filas = ["".join(f) for f in narciso(filas, t)]
    return escribe(filas, t)


if __name__ == "__main__":
    for paso in range(501):
        dibujo = "\n".join(cuadro(paso / 500))
        print("\033[H\033[J" + dibujo)
        time.sleep(0.1)
