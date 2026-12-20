"""Luna de otoño: un haiku de Bashō,
dibujado con letras.

Se corre tal cual:  python3 luna.py
"""
from math import sin, pi, hypot
import time

ANCHO, ALTO, AGUA = 56, 26, 20
TONOS = " .:-=+*#%@"
POEMA = ["名月や池をめぐりて夜もすがら",
         "",
         "Luna de otoño.",
         "Toda la noche anduve",
         "rodeando el estanque."]


def azar(x, y):
    """Un número fijo, de 0 a 1, para cada casilla."""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def luna(t):
    """La luna cruza el cielo: t va de 0 a 1."""
    return 9 + 38 * t, 8 - 3.5 * sin(pi * t)


def cielo(x, y, t):
    lx, ly = luna(t)
    # una letra mide el doble de alto que de ancho
    d = hypot((x - lx) / 2, y - ly)
    if d < 4:                   # el disco y sus mares
        mar = azar(x // 4, y // 2) > 0.62
        luz = 1 - 0.3 * mar - 0.25 * (d / 4) ** 3
        return TONOS[round(luz * 9)]
    if d < 5.5 and azar(x, y) > 0.55:      # el halo
        return "."
    noche = 1 - max(0, t - 0.8) * 5   # luego amanece
    brillo = azar(x, y)
    if brillo > 1 - 0.07 * noche:      # una estrella
        guino = sin(t * 50 + brillo * 99)
        return "*+."[(guino < 0.5) + (guino < -0.5)]
    return " "


def estanque(x, y, t):
    lx, _ = luna(t)
    onda = sin(x * 0.6 + y * 2 + t * 70)
    camino = 1.5 + (y - AGUA) * 1.6   # el reflejo
    if abs(x - lx + 2 * onda) < camino:
        return "=" if onda > 0 else "~"
    return "-  ~"[(onda > -0.9) + (onda > 0.8) * 2]


def orilla(x):
    junco = azar(x, 7)
    return "_,|"[(junco > 0.75) + (junco > 0.9)]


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
        fila = filas[13 + i]
        resto = fila[x + hecho + 2:]
        fila = fila[:x] + " " + visto + " " + resto
        filas[13 + i] = fila
    return filas


def cuadro(t):
    """Todo el dibujo en el instante t."""
    filas = []
    for y in range(ALTO):
        if y < AGUA - 1:
            letra = lambda x: cielo(x, y, t)
        elif y == AGUA - 1:
            letra = orilla
        else:
            letra = lambda x: estanque(x, y, t)
        fila = [letra(x) for x in range(ANCHO)]
        filas.append("".join(fila))
    return escribe(filas, t)


if __name__ == "__main__":
    for paso in range(481):
        dibujo = "\n".join(cuadro(paso / 480))
        print("\033[H\033[J" + dibujo)
        time.sleep(0.1)
