"""初雪や：芭蕉の句を文字で描く。

そのまま動きます：  python3 yuki.py
"""
from math import sin, cos, pi, atan2, floor
import time

WIDTH, HEIGHT, ROOT = 56, 26, 23
POEM = ["初雪や",
        "水仙の葉の",
        "たわむまで",
        "",
        "はつゆきや すいせんのはの たわむまで"]
# 葉ごとに：生える位置、長さ、
# 傾く向き、垂れる側
LEAVES = [(-1, 9, -0.3, -1), (0, 11, -0.1, -1),
         (1, 10, 0.2, 1), (2, 8, 0.4, 1),
         (-2, 7, -0.5, -1), (0, 12, 0.1, 1)]
FLOWERS = [(0, 12, -0.08), (1, 13, 0.12)]


def rand(x, y):
    """マスごとに決まった 0 から 1 の数。"""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def weight(t):
    """積もった雪の量。0 から 1 まで。"""
    k = min(1, t / 0.9)
    return k * k * (3 - 2 * k)


def sky(x, y, t):
    """雪が降る。列ごとに速さが違う。"""
    fall = t * (40 + 25 * rand(x, 9))
    flake = rand(x, floor(y - fall))
    strength = max(0, sin(pi * min(1, t * 1.15)))
    if flake > 1 - 0.02 - 0.06 * strength:
        return "*" if flake > 0.985 else "."
    return " "


def ground(x, y, t):
    """地面の雪がだんだん深くなる。"""
    wave = 1 + sin(x * 0.3) / 8 + sin(x * 0.9) / 12
    depth = (0.6 + 1.8 * weight(t)) * wave
    if y < HEIGHT - depth:
        return ""
    return "_" if y < HEIGHT - depth + 1 else ":"


def trace(rows, x, y, length, lean, curve, white):
    """たわむ葉（または花の茎）。"""
    for step in range(int(length * 4)):
        s = step / (length * 4)
        angle = lean + curve * s * s
        # 文字は縦が横の二倍
        dx, dy = 2 * sin(angle), -cos(angle)
        x, y = x + dx / 4, y + dy / 4
        cx, cy = floor(x + 0.5), floor(y + 0.5)
        side = floor(atan2(dy, dx) / pi * 4 + 0.5)
        rows[cy][cx] = "-\\|/"[side % 4]
        above = rows[cy - 1]
        free = above[cx] in " .*"
        if free and rand(cx, cy) < white * s:
            above[cx] = ","      # 葉に積もる雪
    return x, y


def narcissus(rows, t):
    """雪の重みで葉がたわむ。"""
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
        row = rows[2 + i]
        resto = row[x + done + 2:]
        row = row[:x] + " " + shown + " " + resto
        rows[2 + i] = row
    return rows


def frame(t):
    """時刻 t の絵ぜんぶ。"""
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
