import math, random, sys
from PIL import Image
random.seed(11)
src, out, preview = sys.argv[1], sys.argv[2], sys.argv[3]
world = Image.open(src).convert("RGB")
wp = world.load()
X0, Y0, P = 377, 920, 3
W, H = 128, 86
pal = {
 "out": (24, 20, 34), "r0": (42, 38, 56), "r1": (60, 55, 78), "r2": (84, 78, 104), "r3": (112, 104, 132), "r4": (146, 138, 160),
 "m0": (58, 92, 52), "m1": (92, 128, 64), "m2": (132, 160, 82),
 "void": (10, 6, 12), "in1": (26, 14, 20), "in2": (44, 20, 24),
 "g0": (92, 22, 22), "g1": (150, 40, 28), "g2": (214, 86, 40), "g3": (252, 176, 96),
 "s0": (138, 100, 56), "s1": (176, 134, 76), "s2": (206, 168, 102), "s3": (232, 202, 138),
 "st0": (64, 78, 98), "st1": (118, 138, 160), "st2": (190, 208, 222), "k0": (16, 10, 20), "k1": (60, 46, 72),
}
grid = [[None] * W for _ in range(H)]
def put(x, y, c):
    if 0 <= x < W and 0 <= y < H: grid[y][x] = c
# smooth value noise
cells = {}
def vn(x, y, s):
    gx, gy = x / s, y / s
    x0, y0 = int(gx), int(gy)
    def r(i, j):
        if (i, j, s) not in cells: cells[(i, j, s)] = random.random()
        return cells[(i, j, s)]
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = r(x0, y0) * (1 - fx) + r(x0 + 1, y0) * fx
    b = r(x0, y0 + 1) * (1 - fx) + r(x0 + 1, y0 + 1) * fx
    return a * (1 - fy) + b * fy
cx = 64
def skyline(x):   # top edge of the rock mound
    d = (x - cx) / 60
    return 6 + 36 * d * d + 5 * vn(x, 0, 6) + 2 * vn(x, 3, 2)
def footline(x):  # where rock meets sand
    return 58 + 3 * vn(x, 9, 7)
def height(x, y):
    return -y * 0.9 + 9 * vn(x, y, 9) + 4 * vn(x, y, 4)
# rock with light from the upper left
for y in range(H):
    for x in range(W):
        if skyline(x) <= y <= footline(x):
            hx = height(x + 1, y) - height(x - 1, y)
            hy = height(x, y + 1) - height(x, y - 1)
            light = -hx * 0.55 - hy * 0.8 + 0.15 * (1 - (y - skyline(x)) / 40)
            c = "r4" if light > 1.25 else "r3" if light > 0.85 else "r2" if light > 0.45 else "r1" if light > 0.05 else "r0"
            put(x, y, c)
# dark outline along the skyline, moss on the ridge, cracks
for x in range(W):
    top = math.ceil(skyline(x))
    put(x, top, "out")
    if vn(x, 7, 4) > 0.45:
        depth = 1 + int(3 * vn(x, 2, 3))
        for i in range(depth):
            put(x, top + 1 + i, "m2" if i == 0 else "m1" if i < 2 else "m0")
for sx in (22, 41, 90, 104):
    y = int(skyline(sx)) + 8
    x = sx
    for _ in range(14):
        put(x, y, "out"); y += 1; x += random.choice((-1, 0, 0, 1))
# cave mouth
by = 58
def cave(x, y):
    rx = 21 + 1.5 * math.sin(y * 0.7)
    ry = 32
    t = (y - by) / ry
    return y <= by and ((x - cx) / rx) ** 2 + t * t < 1 and y > by - ry + 2 * vn(x, 5, 2)
for y in range(H):
    for x in range(W):
        if cave(x, y):
            put(x, y, "void")
        elif any(cave(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) and y < by:
            put(x, y, "r4" if x < cx else "r2")
# depth inside the cave: rim shadow then darkness
for y in range(H):
    for x in range(W):
        if grid[y][x] == "void" and any(not cave(x + dx, y + dy) for dx, dy in ((3, 0), (-3, 0), (0, -3))):
            put(x, y, "in1")
# a tall broken Thran gate at the back, Phyrexia glowing through it
gx, gy, grx, gry = cx + 2, by - 13, 6.5, 11
def ingate(x, y):
    return ((x - gx) / grx) ** 2 + ((y - gy) / gry) ** 2 < 1
for y in range(H):
    for x in range(W):
        if grid[y][x] not in ("void", "in1"): continue
        if ingate(x, y):
            v = (y - (gy - gry)) / (2 * gry) + 0.25 * math.sin(x * 1.7 + y * 0.4)
            c = "g3" if v > 0.95 else "g2" if v > 0.7 else "g1" if v > 0.42 else "g0"
            if c == "g0" and (x + y) % 2: c = "in2"
            put(x, y, c)
        elif math.hypot(x - gx, (y - by) * 2.2) < 12 and (x + y) % 2 == 0:
            put(x, y, "in2")
for t in range(0, 360, 2):
    if 300 < t < 335 or 125 < t < 150: continue          # broken segments
    a = math.radians(t)
    x, y = round(gx + (grx + 1.2) * math.cos(a)), round(gy + (gry + 1.2) * math.sin(a))
    if y <= by and grid[y][x] in ("void", "in1", "in2"):
        put(x, y, "st2" if 180 < t < 300 else "st1")
        put(x + (1 if math.cos(a) > 0 else -1), y, "st0")
for i in range(4):                                       # fallen ring piece
    put(gx + 9 + i, by - i // 3, "st1"); put(gx + 9 + i, by - i // 3 - 1, "st0")
# sand fan in front of the cave
for y in range(44, H):
    for x in range(W):
        e = ((x - cx) / 56) ** 2 + ((y - 58) / 26) ** 2
        edge = 1 + 0.18 * (vn(x, y, 5) - 0.5)
        if e > edge or y < footline(x) - 1: continue
        wave = math.sin((y + 2.2 * math.sin(x * 0.13) + 1.2 * math.sin(x * 0.31)) * 1.25)
        c = "s2" if wave > 0.45 else "s1" if wave > -0.6 else "s0"
        if wave > 0.92 and x < cx: c = "s3"
        if e > edge - 0.16 and (x + y) % 2: continue   # dithered rim into the grass
        if abs(x - gx) < 9 - (y - by) * 0.7 and y >= by and (x + y) % 2 == 0: c = "g2" if y < by + 3 else "s3"
        put(x, y, c)
# a few black phyrexian spikes
for sx, sy, h in ((30, 72, 7), (99, 70, 8), (80, 79, 4)):
    for i in range(h):
        w = (h - i) // 3
        for dx in range(-w, w + 1):
            put(sx + dx + i // 3, sy - i, "k1" if dx == -w else "k0")
# paint onto the map
for y in range(H):
    for x in range(W):
        c = grid[y][x]
        if not c: continue
        for dy in range(P):
            for dx in range(P):
                wp[X0 + x * P + dx, Y0 + y * P + dy] = pal[c]
# the smithy's chimney smoke over the trees is replaced by the trees next to it
for y in range(860, 935):
    for x in range(500, 720):
        r, g_, b = wp[x, y]
        if max(r, g_, b) > 100 and max(r, g_, b) - min(r, g_, b) < 70 and b >= g_ - 10:
            wp[x, y] = wp[x + 190, y]
# leftovers of the chimney and the mine headframe above the ridge
for (x0, y0, x1, y1, off) in ((528, 922, 572, 960, 190), (628, 950, 668, 980, 60)):
    for y in range(y0, y1):
        for x in range(x0, x1):
            if wp[x, y] not in [pal[k] for k in pal]:
                wp[x, y] = wp[x + off, y - 40]
world.save(out, "WEBP", quality=92)
world.crop((300, 860, 860, 1254)).resize((1120, 788), Image.NEAREST).save(preview)
