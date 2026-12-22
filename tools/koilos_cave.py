"""Paint the Caves of Koilos onto the world map, using rocks from the map itself.

Needs only the WebP command line tools (dwebp, cwebp).
Usage: python3 tools/koilos_cave.py original.webp out.webp
The original is the first map in the history: git show e91dd76:public/world.webp
"""
import math
import random
import subprocess
import sys

random.seed(7)
SRC, OUT = sys.argv[1], sys.argv[2]
raw = subprocess.run(["dwebp", "-quiet", SRC, "-ppm", "-o", "-"], check=True, capture_output=True).stdout
N = 1254
src = raw[-N * N * 3:]
img = bytearray(src)
P = 3  # size of one drawn pixel


def get(x, y, data=src):
    i = (y * N + x) * 3
    return data[i], data[i + 1], data[i + 2]


def put(x, y, c):
    if 0 <= x < N and 0 <= y < N:
        i = (y * N + x) * 3
        img[i:i + 3] = bytes(max(0, min(255, int(v))) for v in c)


noise = {}


def rough(x, y, s):
    """Blocky value noise from -1 to 1, so that every edge has pixel steps."""
    x, y = x // P, y // P
    gx, gy = x / s, y / s
    i, j = math.floor(gx), math.floor(gy)
    f, h = gx - i, gy - j

    def r(a, b):
        return noise.setdefault((a, b, s), random.uniform(-1, 1))

    return (r(i, j) * (1 - f) + r(i + 1, j) * f) * (1 - h) + (r(i, j + 1) * (1 - f) + r(i + 1, j + 1) * f) * h


def paste(sx, sy, w, h, dx, dy, flip=False, tone=1.0, cut=(8, 4, 8, 4), bend=0):
    """Copy a piece of the map with rough edges. cut = roughness left, top, right, bottom.
    bend lets a ledge rise and fall by that many pixels."""
    left, top, right, bottom = cut
    for y in range(h):
        for x in range(w):
            X = dx + x
            Y = dy + y + round(bend * math.sin(X * 0.021 + dy) / P) * P
            if x < left * (1 + rough(7, Y, 3)) or x > w - right * (1 + rough(90, Y, 3)):
                continue
            if y < top * (1 + rough(X, 40, 3)) or y > h - bottom * (1 + rough(X, 77, 3)):
                continue
            c = get(sx + (w - 1 - x if flip else x), sy + y)
            if c[2] > 62 and c[2] > c[0] * 1.9 and c[1] > c[0] * 1.35 and sy < 400:
                c = (30, 27, 45)      # sea and lighthouse behind the cliff
            put(X, Y, [v * tone for v in c])


# 1. Trees instead of the chimney smoke, meadow and rock instead of the mine headframe.
paste(692, 886, 74, 98, 540, 888, cut=(5, 4, 5, 6))
paste(700, 900, 62, 84, 508, 904, flip=True, cut=(5, 6, 5, 6))
paste(692, 926, 74, 56, 594, 934, flip=True, cut=(6, 6, 6, 6))

# 2. Terraces of basalt columns, from the back to the front.
paste(985, 264, 200, 42, 470, 976, tone=0.84, cut=(9, 1, 9, 2), bend=6)
paste(985, 264, 200, 42, 400, 999, flip=True, tone=0.9, cut=(9, 1, 9, 2), bend=7)
paste(1010, 264, 175, 42, 508, 1008, tone=0.94, cut=(9, 1, 9, 2), bend=7)
paste(1000, 280, 180, 26, 372, 1026, flip=True, tone=0.9, cut=(8, 3, 8, 2))
paste(985, 266, 200, 40, 374, 1040, tone=0.96, cut=(8, 1, 8, 2), bend=6)
paste(985, 266, 170, 40, 516, 1042, flip=True, tone=0.98, cut=(8, 1, 8, 2), bend=6)
paste(1000, 280, 180, 26, 372, 1068, flip=True, cut=(8, 3, 8, 2), bend=3)
paste(1000, 280, 160, 26, 516, 1070, cut=(8, 3, 8, 2), bend=3)
paste(1000, 280, 160, 27, 374, 1088, cut=(8, 3, 8, 3))
paste(1010, 280, 140, 27, 530, 1088, flip=True, cut=(8, 3, 8, 3))

# Lava and brick colours that came along with the copies do not belong here.
for y in range(970, 1112):
    for x in range(372, 676):
        r, g, b = get(x, y, img)
        if r > 100 and r > g * 1.45:
            put(x, y, (52, 46, 66))

# 3. The cave mouth.
CX, BASE = 545, 1116
RX, RY = 56, 84


def inside(x, y, grow=0.0):
    """Below 1 inside the mouth. Vertical columns make the arch ragged."""
    if y > BASE:
        return 9
    rag = 0.13 * rough(x, 5, 3) + 0.05 * rough(x, y, 4)
    dx = (x - CX) / (RX + grow)
    dy = (y - BASE) / (RY + grow)
    return (abs(dx) ** 2.3 + abs(dy) ** 2.1) + rag


GX, GY, GRX, GRY = CX + 1, BASE - 34, 21, 32
for y in range(BASE - RY - 24, BASE + 1):
    for x in range(CX - RX - 24, CX + RX + 25):
        px, py = x // P * P, y // P * P
        d = inside(px, py)
        if d < 1:
            depth = 1 - d
            c = (9, 7, 17)
            if depth < 0.17:
                c = (44, 36, 58) if rough(px, 3, 2) > -0.1 else (28, 23, 42)
            elif depth < 0.36:
                c = (24, 18, 34) if rough(px, 8, 2) > 0 else (15, 11, 25)
            put(x, y, c)
        elif inside(px, py, 7) < 1:
            r, g, b = get(x, y, img)
            put(x, y, (r * 0.62, g * 0.58, b * 0.68))

# 4. The broken Thran gate and the light behind it, drawn with finer pixels.
Q = 2
for y in range(GY - GRY - 9, BASE + 1):
    for x in range(GX - GRX - 9, GX + GRX + 10):
        px, py = x // Q * Q + 1, y // Q * Q + 1
        if inside(px, py) >= 1:
            continue
        ex, ey = (px - GX) / GRX, (py - GY) / GRY
        r = math.hypot(ex, ey)
        a = math.degrees(math.atan2(ey, ex)) % 360
        if r < 0.84:
            swirl = math.sin(math.radians(a) * 3 + r * 8)
            v = 1 - r + 0.13 * swirl + 0.05 * ((px // Q + py // Q) % 2)
            c = ((255, 240, 186) if v > 0.88 else (255, 204, 110) if v > 0.68 else (244, 138, 52)
                 if v > 0.46 else (196, 72, 38) if v > 0.26 else (122, 34, 40))
            put(x, y, c)
        elif r < 1.13 and not (296 < a < 318 or 130 < a < 146):
            seam = int(a) % 30 < 5
            c = (52, 52, 74) if seam or r > 1.07 else (206, 200, 204) if 175 < a < 300 else (124, 122, 146)
            if r < 0.92:
                c = (232, 150, 78)
            put(x, y, c)

# 5. Warm light on the rocks and on the ground, as at the volcano and the campfires.
for y in range(BASE - 120, BASE + 60):
    for x in range(CX - 120, CX + 121):
        px, py = x // P * P, y // P * P
        if inside(px, py) < 0.83:
            continue
        d = math.hypot((px - GX) / 1.05, (py - (BASE - 8)) * (1.5 if py > BASE else 1.0))
        k = max(0, 1 - d / 112) ** 1.5
        k = round(k * 7) / 7
        if k:
            r, g, b = get(x, y, img)
            put(x, y, (r * (1 + 1.15 * k) + 54 * k, g * (1 + 0.45 * k) + 18 * k, b * (1 - 0.22 * k)))

# 6. Loose rocks beside the entrance.
paste(735, 1106, 52, 28, 456, 1096, flip=True, cut=(5, 5, 5, 3))
paste(735, 1106, 52, 28, 592, 1098, cut=(5, 5, 5, 3))

ppm = b"P6\n%d %d\n255\n" % (N, N) + bytes(img)
subprocess.run(["cwebp", "-quiet", "-q", "92", "-o", OUT, "--", "-"], input=ppm, check=True)
