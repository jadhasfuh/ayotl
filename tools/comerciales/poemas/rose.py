"""I grow a white rose: José Martí,
drawn with letters.

Run it as is:  python3 rose.py
"""
from math import sin, cos, pi, hypot, atan2, floor
import time

WIDTH, HEIGHT, CX, CY = 56, 26, 28, 15
POEM = ["I grow a white rose",
        "in July as in January",
        "for the sincere friend",
        "who gives me his honest hand.",
        "And for the cruel one who tears out",
        "the heart with which I live,",
        "I grow neither thistle nor weed:",
        "I grow the white rose."]


def rand(x, y):
    """A fixed number, 0 to 1, for each cell."""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def bloom(t):
    """How open the rose is: 0 to 1."""
    k = min(1, t / 0.85)
    return k * k * (3 - 2 * k)


def flower(x, y, t):
    a = bloom(t)
    # a letter is twice as tall as it is wide
    # and the bud is taller than it is wide
    dx = (x - CX) / 2
    dy = (y - CY) / (1.3 - 0.3 * a)
    r, ang = hypot(dx, dy), atan2(dy, dx)
    if r < 0.8:
        return "@"                    # the heart
    # three layers of petals, opening one by one
    for ring in range(3):
        e = min(1, max(0, (a - 0.2 * ring) / 0.5))
        radius = 1 + 1.45 * ring * e * e * (3 - 2 * e)
        wave = abs(sin((2 + ring) * ang + ring + a))
        edge = radius * (1 + 0.24 * wave)
        if abs(r - edge) < 0.38:     # the edge
            side = floor(ang / pi * 4 + 0.5) % 4
            if side == 0:
                return ")" if dx > 0 else "("
            return "/-\\"[side - 1]
        if r < edge:
            return " " if r < edge - 1.1 else "."
    return ""                     # outside the flower


def stem(x, y):
    """The stem and its two leaves."""
    sx = CX + floor(0.8 * sin((y - CY) * 0.5))
    if x == sx:
        return "|"
    for ly, side in ((22, -1), (24, 1)):
        # u goes from 0 (the stem) to 1 (the tip)
        u = (x - sx) * side / 9
        v = y - ly + 1.5 * u
        width = 1.1 * sin(pi * u) if 0 < u < 1 else 0
        if abs(v) < width:
            return "~" if abs(v) < 0.3 else "="
    thorn = sx + (y % 2) * 2 - 1     # the thorns
    if (y - CY) % 3 == 1 and x == thorn:
        return "<" if x < sx else ">"
    return ""


def garden(x, y, t):
    """Little lights that come and go."""
    glow = rand(x, y)
    if glow > 0.965:
        wink = sin(t * 40 + glow * 99)
        return "*+."[(wink < 0.5) + (wink < -0.5)]
    return " "


def write(rows, t):
    """The poem types itself, letter by letter."""
    letters = int(t * 2.2 * sum(map(len, POEM)))
    for i, line in enumerate(POEM):
        shown = line[:max(0, letters)]
        letters -= len(line)
        # a kanji takes two cells
        width = sum(1 + (c > "ÿ") for c in line)
        done = sum(1 + (c > "ÿ") for c in shown)
        # centered, with a gap on each side
        x = (WIDTH - width) // 2 - 1
        row = rows[1 + i]
        resto = row[x + done + 2:]
        row = row[:x] + " " + shown + " " + resto
        rows[1 + i] = row
    return rows


def frame(t):
    """The whole picture at instant t."""
    rows = []
    for y in range(HEIGHT):
        row = ""
        for x in range(WIDTH):
            char = flower(x, y, t)
            if not char and y > CY:
                char = stem(x, y)
            row += char or garden(x, y, t)
        rows.append(row)
    return write(rows, t)


if __name__ == "__main__":
    for step in range(501):
        picture = "\n".join(frame(step / 500))
        print("\033[H\033[J" + picture)
        time.sleep(0.1)
