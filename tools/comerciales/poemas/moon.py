"""Harvest moon: a haiku by Bashō,
drawn with letters.

Run it as is:  python3 moon.py
"""
from math import sin, pi, hypot
import time

WIDTH, HEIGHT, WATER = 56, 26, 20
SHADES = " .:-=+*#%@"
POEM = ["名月や池をめぐりて夜もすがら",
        "",
        "Harvest moon:",
        "all night long I wandered",
        "around the pond."]


def rand(x, y):
    """A fixed number, 0 to 1, for each cell."""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def moon(t):
    """The moon crosses the sky: t goes 0 to 1."""
    return 9 + 38 * t, 8 - 3.5 * sin(pi * t)


def sky(x, y, t):
    mx, my = moon(t)
    # a letter is twice as tall as it is wide
    d = hypot((x - mx) / 2, y - my)
    if d < 4:                  # the disc and its seas
        sea = rand(x // 4, y // 2) > 0.62
        light = 1 - 0.3 * sea - 0.25 * (d / 4) ** 3
        return SHADES[round(light * 9)]
    if d < 5.5 and rand(x, y) > 0.55:      # the halo
        return "."
    night = 1 - max(0, t - 0.8) * 5  # then dawn comes
    glow = rand(x, y)
    if glow > 1 - 0.07 * night:      # a star
        wink = sin(t * 50 + glow * 99)
        return "*+."[(wink < 0.5) + (wink < -0.5)]
    return " "


def pond(x, y, t):
    mx, _ = moon(t)
    wave = sin(x * 0.6 + y * 2 + t * 70)
    path = 1.5 + (y - WATER) * 1.6   # the reflection
    if abs(x - mx + 2 * wave) < path:
        return "=" if wave > 0 else "~"
    return "-  ~"[(wave > -0.9) + (wave > 0.8) * 2]


def shore(x):
    reed = rand(x, 7)
    return "_,|"[(reed > 0.75) + (reed > 0.9)]


def write(rows, t):
    """The poem types itself, letter by letter."""
    letters = int(t * 2.4 * sum(map(len, POEM)))
    for i, line in enumerate(POEM):
        shown = line[:max(0, letters)]
        letters -= len(line)
        # a kanji takes two cells
        width = sum(1 + (c > "ÿ") for c in line)
        done = sum(1 + (c > "ÿ") for c in shown)
        # centered, with a gap on each side
        x = (WIDTH - width) // 2 - 1
        row = rows[13 + i]
        resto = row[x + done + 2:]
        row = row[:x] + " " + shown + " " + resto
        rows[13 + i] = row
    return rows


def frame(t):
    """The whole picture at instant t."""
    rows = []
    for y in range(HEIGHT):
        if y < WATER - 1:
            char = lambda x: sky(x, y, t)
        elif y == WATER - 1:
            char = shore
        else:
            char = lambda x: pond(x, y, t)
        row = [char(x) for x in range(WIDTH)]
        rows.append("".join(row))
    return write(rows, t)


if __name__ == "__main__":
    for step in range(481):
        picture = "\n".join(frame(step / 480))
        print("\033[H\033[J" + picture)
        time.sleep(0.1)
