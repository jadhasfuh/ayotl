"""Mi año nuevo: un haiku de Issa,
dibujado con letras.

Se corre tal cual:  python3 sol.py
"""
from math import sin, pi, hypot, atan2, exp, floor
import time

ANCHO, ALTO, PUEBLO = 56, 26, 21
TONOS = " .:-=+*#%@"
PAPALOTE = [" /\\ ", "<##>", " \\/ "]
POEMA = ["めでたさも中位なりおらが春",
         "",
         "La dicha, también,",
         "así nomás:",
         "mi año nuevo."]


def azar(x, y):
    """Un número fijo, de 0 a 1, para cada casilla."""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def sol(t):
    """El primer sol del año sale tras el monte."""
    return 28, 22 - 10 * sin(pi / 2 * min(1, t / 0.8))


def monte(x):
    """La fila de la cumbre en cada columna."""
    pico = 6 * exp(-((x - 11) / 9) ** 2)
    otro = 5 * exp(-((x - 46) / 8) ** 2)
    return 17.5 - pico - otro + 0.4 * sin(x * 0.7)


def cielo(x, y, t):
    sx, sy = sol(t)
    # una letra mide el doble de alto que de ancho
    dx, dy = (x - sx) / 2, y - sy
    d = hypot(dx, dy)
    if d < 3.5:                       # el disco
        return TONOS[int(9.5 - 5 * (d / 3.5) ** 2)]
    rayo = sin(atan2(dy, dx) * 9 + t * 4)
    if d < 3.5 + 5 * t and rayo > 0.85:   # los rayos
        lado = floor(atan2(dy, dx) / pi * 4 + 0.5)
        return "-\\|/"[lado % 4]
    nube = sin(x * 0.17 + y * 2.3 - t * 6)
    if 12 < y < 16 and nube + sin(x * 0.07) > 1.4:
        return "~" if nube > 0.9 else "-"
    # las estrellas se apagan al clarear
    brillo = azar(x, y)
    if brillo > 1 - 0.07 * max(0, 1 - 2 * t):
        guino = sin(t * 50 + brillo * 99)
        return "*+."[(guino < 0.5) + (guino < -0.5)]
    return " "


def sierra(x, y):
    alto = monte(x)
    if y - alto < 1:                  # la cumbre
        cuesta = monte(x + 1) - monte(x - 1)
        if abs(cuesta) < 0.3:
            return "^"
        return "/" if cuesta < 0 else "\\"
    if alto < 14 and y - alto < 2.5:  # la nieve
        return ":" if azar(x, y) > 0.5 else "."
    return "^" if azar(x, y) > 0.6 else " "


def pueblo(x, y, t):
    """Cinco casas; al salir el sol, apagan la luz."""
    casa = x // 11
    dx, techo = x - 11 * casa - 5, PUEBLO + casa % 2
    if y == techo - 1 and abs(dx) < 3:
        return "_"
    if y < techo or abs(dx) > 4:
        return ""                     # no hay casa
    if y == techo:
        if abs(dx) < 4:
            return "="
        return "/" if dx < 0 else "\\"
    if abs(dx) > 2:
        return "|" if abs(dx) == 3 else ""
    if y != techo + 2 or abs(dx) == 2:
        return " "
    if dx != 0:
        return "[" if dx < 0 else "]"
    luz = azar(casa, 3) > t * 1.6     # la ventana
    return "#" if luz else " "


def vuelo(t):
    """Un papalote que sube con el día."""
    return 43 + 3 * sin(t * 7), 22.5 - 15 * t


def vuela(filas, t):
    if t < 0.3:
        return filas
    cx, cy = vuelo(t)
    x, y = int(cx), int(cy)
    for i, trozo in enumerate(PAPALOTE):
        f = filas[y - 1 + i]
        f = f[:x - 1] + trozo + f[x + 3:]
        filas[y - 1 + i] = f
    for k in range(1, 5):             # la cola
        fila = y + 1 + k
        c = x - k // 2 + floor(sin(t * 40 - k) + 0.5)
        if fila < PUEBLO - 1:
            f = filas[fila]
            filas[fila] = f[:c] + "~" + f[c + 1:]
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
        fila = ""
        for x in range(ANCHO):
            casa = ""
            if y >= PUEBLO - 1:
                casa = pueblo(x, y, t)
            if casa:
                fila += casa
            elif y >= monte(x):
                fila += sierra(x, y)
            else:
                fila += cielo(x, y, t)
        filas.append(fila)
    return escribe(vuela(filas, t), t)


if __name__ == "__main__":
    for paso in range(501):
        dibujo = "\n".join(cuadro(paso / 500))
        print("\033[H\033[J" + dibujo)
        time.sleep(0.1)
