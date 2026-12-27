"""めでたさも：一茶の句を文字で描く。

そのまま動きます：  python3 hatsuhi.py
"""
from math import sin, pi, hypot, atan2, exp, floor
import time

WIDTH, HEIGHT, VILLAGE = 56, 26, 21
SHADES = " .:-=+*#%@"
KITE = [" /\\ ", "<##>", " \\/ "]
POEM = ["めでたさも",
        "中位なり",
        "おらが春",
        "",
        "めでたさも ちゅうくらいなり おらがはる"]


def rand(x, y):
    """マスごとに決まった 0 から 1 の数。"""
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def sun(t):
    """初日が山の向こうから昇る。"""
    return 28, 22 - 10 * sin(pi / 2 * min(1, t / 0.8))


def ridge(x):
    """列ごとに、山の稜線がある行。"""
    peak = 6 * exp(-((x - 11) / 9) ** 2)
    other = 5 * exp(-((x - 46) / 8) ** 2)
    return 17.5 - peak - other + 0.4 * sin(x * 0.7)


def sky(x, y, t):
    sx, sy = sun(t)
    # 文字は縦が横の二倍
    dx, dy = (x - sx) / 2, y - sy
    d = hypot(dx, dy)
    if d < 3.5:                       # 日輪
        return SHADES[int(9.5 - 5 * (d / 3.5) ** 2)]
    ray = sin(atan2(dy, dx) * 9 + t * 4)
    if d < 3.5 + 5 * t and ray > 0.85:   # 光の筋
        side = floor(atan2(dy, dx) / pi * 4 + 0.5)
        return "-\\|/"[side % 4]
    cloud = sin(x * 0.17 + y * 2.3 - t * 6)
    if 12 < y < 16 and cloud + sin(x * 0.07) > 1.4:
        return "~" if cloud > 0.9 else "-"
    # 空が白むと星が消える
    glow = rand(x, y)
    if glow > 1 - 0.07 * max(0, 1 - 2 * t):
        wink = sin(t * 50 + glow * 99)
        return "*+."[(wink < 0.5) + (wink < -0.5)]
    return " "


def hills(x, y):
    top = ridge(x)
    if y - top < 1:                  # 稜線
        slope = ridge(x + 1) - ridge(x - 1)
        if abs(slope) < 0.3:
            return "^"
        return "/" if slope < 0 else "\\"
    if top < 14 and y - top < 2.5:  # 雪
        return ":" if rand(x, y) > 0.5 else "."
    return "^" if rand(x, y) > 0.6 else " "


def village(x, y, t):
    """五軒の家。日が昇ると明かりを消す。"""
    house = x // 11
    dx, roof = x - 11 * house - 5, VILLAGE + house % 2
    if y == roof - 1 and abs(dx) < 3:
        return "_"
    if y < roof or abs(dx) > 4:
        return ""                     # 家はない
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
    light = rand(house, 3) > t * 1.6     # 窓
    return "#" if light else " "


def flight(t):
    """日とともに高く上がる凧。"""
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
    for k in range(1, 5):             # 凧の尾
        row = y + 1 + k
        c = x - k // 2 + floor(sin(t * 40 - k) + 0.5)
        if row < VILLAGE - 1:
            f = rows[row]
            rows[row] = f[:c] + "~" + f[c + 1:]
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
