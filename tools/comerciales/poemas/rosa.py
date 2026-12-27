"""Cultivo una rosa blanca: José Martí,
dibujado con letras.

Se corre tal cual:  python3 rosa.py
"""
from math import sin, cos, pi, hypot, atan2, floor
import time

ANCHO, ALTO, CX, CY = 56, 26, 28, 15
POEMA = ["Cultivo una rosa blanca,",
         "en julio como en enero,",
         "para el amigo sincero",
         "que me da su mano franca.",
         "Y para el cruel que me arranca",
         "el corazón con que vivo,",
         "cardo ni oruga cultivo:",
         "cultivo la rosa blanca."]


def azar(x, y):
    """Un número fijo, de 0 a 1, para cada casilla."""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def abre(t):
    """Lo abierta que está la rosa: de 0 a 1."""
    k = min(1, t / 0.85)
    return k * k * (3 - 2 * k)


def flor(x, y, t):
    a = abre(t)
    # una letra mide el doble de alto que de ancho
    # y el botón es más alto que ancho
    dx = (x - CX) / 2
    dy = (y - CY) / (1.3 - 0.3 * a)
    r, giro = hypot(dx, dy), atan2(dy, dx)
    if r < 0.8:
        return "@"                    # el corazón
    # tres capas de pétalos que se van abriendo
    for capa in range(3):
        e = min(1, max(0, (a - 0.2 * capa) / 0.5))
        radio = 1 + 1.45 * capa * e * e * (3 - 2 * e)
        ola = abs(sin((2 + capa) * giro + capa + a))
        borde = radio * (1 + 0.24 * ola)
        if abs(r - borde) < 0.38:     # la orilla
            lado = floor(giro / pi * 4 + 0.5) % 4
            if lado == 0:
                return ")" if dx > 0 else "("
            return "/-\\"[lado - 1]
        if r < borde:
            return " " if r < borde - 1.1 else "."
    return ""                     # fuera de la flor


def tallo(x, y):
    """El tallo y sus dos hojas."""
    sx = CX + floor(0.8 * sin((y - CY) * 0.5))
    if x == sx:
        return "|"
    for ly, lado in ((22, -1), (24, 1)):
        # u va de 0 (el tallo) a 1 (la punta)
        u = (x - sx) * lado / 9
        v = y - ly + 1.5 * u
        ancho = 1.1 * sin(pi * u) if 0 < u < 1 else 0
        if abs(v) < ancho:
            return "~" if abs(v) < 0.3 else "="
    espina = sx + (y % 2) * 2 - 1     # las espinas
    if (y - CY) % 3 == 1 and x == espina:
        return "<" if x < sx else ">"
    return ""


def jardin(x, y, t):
    """Lucecitas que van y vienen."""
    brillo = azar(x, y)
    if brillo > 0.965:
        guino = sin(t * 40 + brillo * 99)
        return "*+."[(guino < 0.5) + (guino < -0.5)]
    return " "


def escribe(filas, t):
    """El poema se escribe solo, letra por letra."""
    letras = int(t * 2.2 * sum(map(len, POEMA)))
    for i, verso in enumerate(POEMA):
        visto = verso[:max(0, letras)]
        letras -= len(verso)
        # un kanji ocupa dos casillas
        ancho = sum(1 + (c > "ÿ") for c in verso)
        hecho = sum(1 + (c > "ÿ") for c in visto)
        # centrado, con un hueco a cada lado
        x = (ANCHO - ancho) // 2 - 1
        fila = filas[1 + i]
        resto = fila[x + hecho + 2:]
        fila = fila[:x] + " " + visto + " " + resto
        filas[1 + i] = fila
    return filas


def cuadro(t):
    """Todo el dibujo en el instante t."""
    filas = []
    for y in range(ALTO):
        fila = ""
        for x in range(ANCHO):
            letra = flor(x, y, t)
            if not letra and y > CY:
                letra = tallo(x, y)
            fila += letra or jardin(x, y, t)
        filas.append(fila)
    return escribe(filas, t)


if __name__ == "__main__":
    for paso in range(501):
        dibujo = "\n".join(cuadro(paso / 500))
        print("\033[H\033[J" + dibujo)
        time.sleep(0.1)
