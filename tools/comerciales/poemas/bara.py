"""白いバラを育てる：マルティの詩を文字で描く。

そのまま動きます：  python3 bara.py
"""
from math import sin, cos, pi, hypot, atan2, floor
import time

WIDTH, HEIGHT, CX, CY = 56, 26, 28, 15
POEM = ["白いバラを育てる",
        "七月にも 一月にも",
        "まっすぐ手を差しのべる",
        "誠実な友のために。",
        "そして わたしの生きる心を",
        "引きちぎる むごい人にも",
        "アザミも苦い草も植えない。",
        "白いバラを育てる。"]


def rand(x, y):
    """マスごとに決まった 0 から 1 の数。"""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def bloom(t):
    """バラの開き具合。0 から 1 まで。"""
    k = min(1, t / 0.85)
    return k * k * (3 - 2 * k)


def flower(x, y, t):
    a = bloom(t)
    # 文字は縦が横の二倍
    # つぼみは横より縦に長い
    dx = (x - CX) / 2
    dy = (y - CY) / (1.3 - 0.3 * a)
    r, ang = hypot(dx, dy), atan2(dy, dx)
    if r < 0.8:
        return "@"                    # 花の芯
    # 少しずつ開く三重の花びら
    for ring in range(3):
        e = min(1, max(0, (a - 0.2 * ring) / 0.5))
        radius = 1 + 1.45 * ring * e * e * (3 - 2 * e)
        wave = abs(sin((2 + ring) * ang + ring + a))
        edge = radius * (1 + 0.24 * wave)
        if abs(r - edge) < 0.38:     # 花びらの縁
            side = floor(ang / pi * 4 + 0.5) % 4
            if side == 0:
                return ")" if dx > 0 else "("
            return "/-\\"[side - 1]
        if r < edge:
            return " " if r < edge - 1.1 else "."
    return ""                     # 花の外


def stem(x, y):
    """茎と二枚の葉。"""
    sx = CX + floor(0.8 * sin((y - CY) * 0.5))
    if x == sx:
        return "|"
    for ly, side in ((22, -1), (24, 1)):
        # u は 0（茎）から 1（葉先）まで
        u = (x - sx) * side / 9
        v = y - ly + 1.5 * u
        width = 1.1 * sin(pi * u) if 0 < u < 1 else 0
        if abs(v) < width:
            return "~" if abs(v) < 0.3 else "="
    thorn = sx + (y % 2) * 2 - 1     # とげ
    if (y - CY) % 3 == 1 and x == thorn:
        return "<" if x < sx else ">"
    return ""


def garden(x, y, t):
    """瞬く小さな光。"""
    glow = rand(x, y)
    if glow > 0.965:
        wink = sin(t * 40 + glow * 99)
        return "*+."[(wink < 0.5) + (wink < -0.5)]
    return " "


def write(rows, t):
    """詩が一文字ずつ現れる。"""
    letters = int(t * 2.2 * sum(map(len, POEM)))
    for i, line in enumerate(POEM):
        shown = line[:max(0, letters)]
        letters -= len(line)
        # 漢字は二マス分
        width = sum(1 + (c > "ÿ") for c in line)
        done = sum(1 + (c > "ÿ") for c in shown)
        # 中央に、両側を一マス空けて
        x = (WIDTH - width) // 2 - 1
        row = rows[1 + i]
        resto = row[x + done + 2:]
        row = row[:x] + " " + shown + " " + resto
        rows[1 + i] = row
    return rows


def frame(t):
    """時刻 t の絵ぜんぶ。"""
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
