"""My New Year: a haiku by Issa,
drawn with letters.

Run it as is:  python3 sun.py
"""
from math import sin, pi, hypot, atan2, exp, floor
import time

WIDTH, HEIGHT, VILLAGE = 56, 26, 21
SHADES = " .:-=+*#%@"
KITE = [" /\\ ", "<##>", " \\/ "]
POEM = ["めでたさも中位なりおらが春",
        "",
        "Even the joy",
        "is only so-so:",
        "my New Year."]


def rand(x, y):
    """A fixed number, 0 to 1, for each cell."""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def sun(t):
    """The year's first sun rises behind the hill."""
    return 28, 22 - 10 * sin(pi / 2 * min(1, t / 0.8))


def ridge(x):
    """The row of the ridge in each column."""
    peak = 6 * exp(-((x - 11) / 9) ** 2)
    other = 5 * exp(-((x - 46) / 8) ** 2)
    return 17.5 - peak - other + 0.4 * sin(x * 0.7)


def sky(x, y, t):
    sx, sy = sun(t)
    # a letter is twice as tall as it is wide
    dx, dy = (x - sx) / 2, y - sy
    d = hypot(dx, dy)
    if d < 3.5:                       # the disc
        return SHADES[int(9.5 - 5 * (d / 3.5) ** 2)]
    ray = sin(atan2(dy, dx) * 9 + t * 4)
    if d < 3.5 + 5 * t and ray > 0.85:   # the rays
        side = floor(atan2(dy, dx) / pi * 4 + 0.5)
        return "-\\|/"[side % 4]
    cloud = sin(x * 0.17 + y * 2.3 - t * 6)
    if 12 < y < 16 and cloud + sin(x * 0.07) > 1.4:
        return "~" if cloud > 0.9 else "-"
    # the stars fade as the sky grows light
    glow = rand(x, y)
    if glow > 1 - 0.07 * max(0, 1 - 2 * t):
        wink = sin(t * 50 + glow * 99)
        return "*+."[(wink < 0.5) + (wink < -0.5)]
    return " "


def hills(x, y):
    top = ridge(x)
    if y - top < 1:                  # the ridge
        slope = ridge(x + 1) - ridge(x - 1)
        if abs(slope) < 0.3:
            return "^"
        return "/" if slope < 0 else "\\"
    if top < 14 and y - top < 2.5:  # the snow
        return ":" if rand(x, y) > 0.5 else "."
    return "^" if rand(x, y) > 0.6 else " "


def village(x, y, t):
    """Five houses; at sunrise, the lights go out."""
    house = x // 11
    dx, roof = x - 11 * house - 5, VILLAGE + house % 2
    if y == roof - 1 and abs(dx) < 3:
        return "_"
    if y < roof or abs(dx) > 4:
        return ""                     # no house
    if y == roof:
        if abs(dx) < 4:
            return "="
        return "/" if dx < 0 else "\\"
    if abs(dx) > 2:
        return "|" if abs(dx) == 3 else ""
    if y != roof + 2 or abs(dx) == 2:
        return " "
    if dx != 0:
        return "[" if dx < 0 else "]"
    light = rand(house, 3) > t * 1.6     # the window
    return "#" if light else " "


def flight(t):
    """A kite that climbs with the day."""
    return 43 + 3 * sin(t * 7), 22.5 - 15 * t


def fly(rows, t):
    if t < 0.3:
        return rows
    cx, cy = flight(t)
    x, y = int(cx), int(cy)
    for i, piece in enumerate(KITE):
        f = rows[y - 1 + i]
        f = f[:x - 1] + piece + f[x + 3:]
        rows[y - 1 + i] = f
    for k in range(1, 5):             # the tail
        row = y + 1 + k
        c = x - k // 2 + floor(sin(t * 40 - k) + 0.5)
        if row < VILLAGE - 1:
            f = rows[row]
            rows[row] = f[:c] + "~" + f[c + 1:]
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
        row = ""
        for x in range(WIDTH):
            house = ""
            if y >= VILLAGE - 1:
                house = village(x, y, t)
            if house:
                row += house
            elif y >= ridge(x):
                row += hills(x, y)
            else:
                row += sky(x, y, t)
        rows.append(row)
    return write(fly(rows, t), t)


if __name__ == "__main__":
    for step in range(501):
        picture = "\n".join(frame(step / 500))
        print("\033[H\033[J" + picture)
        time.sleep(0.1)
