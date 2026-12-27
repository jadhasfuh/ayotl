"""First snow: a haiku by Bashō,
drawn with letters.

Run it as is:  python3 snow.py
"""
from math import sin, cos, pi, atan2, floor
import time

WIDTH, HEIGHT, ROOT = 56, 26, 23
POEM = ["初雪や水仙の葉のたわむまで",
        "",
        "First snow:",
        "just enough to bend",
        "the narcissus leaves."]
# each leaf: where it grows, how long it is,
# which way it leans and which side it droops to
LEAVES = [(-1, 9, -0.3, -1), (0, 11, -0.1, -1),
         (1, 10, 0.2, 1), (2, 8, 0.4, 1),
         (-2, 7, -0.5, -1), (0, 12, 0.1, 1)]
FLOWERS = [(0, 12, -0.08), (1, 13, 0.12)]


def rand(x, y):
    """A fixed number, 0 to 1, for each cell."""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def weight(t):
    """The snow that has fallen: 0 to 1."""
    k = min(1, t / 0.9)
    return k * k * (3 - 2 * k)


def sky(x, y, t):
    """Flakes fall, each column at its own pace."""
    fall = t * (40 + 25 * rand(x, 9))
    flake = rand(x, floor(y - fall))
    strength = max(0, sin(pi * min(1, t * 1.15)))
    if flake > 1 - 0.02 - 0.06 * strength:
        return "*" if flake > 0.985 else "."
    return " "


def ground(x, y, t):
    """The snow on the ground, deeper and deeper."""
    wave = 1 + sin(x * 0.3) / 8 + sin(x * 0.9) / 12
    depth = (0.6 + 1.8 * weight(t)) * wave
    if y < HEIGHT - depth:
        return ""
    return "_" if y < HEIGHT - depth + 1 else ":"


def trace(rows, x, y, length, lean, curve, white):
    """A leaf (or a stalk) that bends."""
    for step in range(int(length * 4)):
        s = step / (length * 4)
        angle = lean + curve * s * s
        # a letter is twice as tall as it is wide
        dx, dy = 2 * sin(angle), -cos(angle)
        x, y = x + dx / 4, y + dy / 4
        cx, cy = floor(x + 0.5), floor(y + 0.5)
        side = floor(atan2(dy, dx) / pi * 4 + 0.5)
        rows[cy][cx] = "-\\|/"[side % 4]
        above = rows[cy - 1]
        free = above[cx] in " .*"
        if free and rand(cx, cy) < white * s:
            above[cx] = ","      # snow on the leaf
    return x, y


def narcissus(rows, t):
    """The leaves bend under the weight of snow."""
    curve, white = 0.2 + 1.5 * weight(t), weight(t)
    for base, length, lean, droop in LEAVES:
        trace(rows, 28 + base, ROOT, length, lean,
              droop * curve, white)
    for base, length, lean in FLOWERS:
        x, y = trace(rows, 28 + base, ROOT, length,
                     lean, lean * 4 * curve, white)
        cx, cy = floor(x + 0.5), floor(y + 0.5)
        rows[cy][cx - 1:cx + 2] = list("*o*")
    return rows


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
        row = rows[2 + i]
        resto = row[x + done + 2:]
        row = row[:x] + " " + shown + " " + resto
        rows[2 + i] = row
    return rows


def frame(t):
    """The whole picture at instant t."""
    rows = []
    for y in range(HEIGHT):
        row = [ground(x, y, t) or sky(x, y, t)
                for x in range(WIDTH)]
        rows.append(row)
    rows = ["".join(f) for f in narcissus(rows, t)]
    return write(rows, t)


if __name__ == "__main__":
    for step in range(501):
        picture = "\n".join(frame(step / 500))
        print("\033[H\033[J" + picture)
        time.sleep(0.1)
