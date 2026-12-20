"""名月や：芭蕉の句を文字で描く。

そのまま動きます：  python3 tsuki.py
"""
from math import sin, pi, hypot
import time

WIDTH, HEIGHT, WATER = 56, 26, 20
SHADES = " .:-=+*#%@"
POEM = ["名月や",
        "池をめぐりて",
        "夜もすがら",
        "",
        "めいげつや いけをめぐりて よもすがら"]


def rand(x, y):
    """マスごとに決まった 0 から 1 の数。"""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def moon(t):
    """月が空を渡る。t は 0 から 1 まで。"""
    return 9 + 38 * t, 8 - 3.5 * sin(pi * t)


def sky(x, y, t):
    mx, my = moon(t)
    # 文字は縦が横の二倍
    d = hypot((x - mx) / 2, y - my)
    if d < 4:                   # 月面とその海
        sea = rand(x // 4, y // 2) > 0.62
        light = 1 - 0.3 * sea - 0.25 * (d / 4) ** 3
        return SHADES[round(light * 9)]
    if d < 5.5 and rand(x, y) > 0.55:      # 月の暈
        return "."
    night = 1 - max(0, t - 0.8) * 5   # やがて夜明け
    glow = rand(x, y)
    if glow > 1 - 0.07 * night:      # 星
        wink = sin(t * 50 + glow * 99)
        return "*+."[(wink < 0.5) + (wink < -0.5)]
    return " "


def pond(x, y, t):
    mx, _ = moon(t)
    wave = sin(x * 0.6 + y * 2 + t * 70)
    path = 1.5 + (y - WATER) * 1.6   # 水に映る月
    if abs(x - mx + 2 * wave) < path:
        return "=" if wave > 0 else "~"
    return "-  ~"[(wave > -0.9) + (wave > 0.8) * 2]


def shore(x):
    reed = rand(x, 7)
    return "_,|"[(reed > 0.75) + (reed > 0.9)]


def write(rows, t):
    """句が一文字ずつ現れる。"""
    letters = int(t * 2.4 * sum(map(len, POEM)))
    for i, line in enumerate(POEM):
        shown = line[:max(0, letters)]
        letters -= len(line)
        # 漢字は二マス分
        width = sum(1 + (c > "ÿ") for c in line)
        done = sum(1 + (c > "ÿ") for c in shown)
        # 中央に、両側を一マス空けて
        x = (WIDTH - width) // 2 - 1
        row = rows[13 + i]
        resto = row[x + done + 2:]
        row = row[:x] + " " + shown + " " + resto
        rows[13 + i] = row
    return rows


def frame(t):
    """時刻 t の絵ぜんぶ。"""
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
