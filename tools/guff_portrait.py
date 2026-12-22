"""Paint Commodore Guff's portrait (public/guff.webp) as pixel art in the mood of the title image.

Needs Pillow and numpy:  py tools/guff_portrait.py [output]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

W, H, SCALE = 192, 128, 4
rng = np.random.default_rng(7)
Y, X = np.mgrid[0:H, 0:W].astype(float)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47
DITHER = np.tile(BAYER, (H // 4, W // 4))
img = np.zeros((H, W, 3))
INK = (14, 12, 26)

def ramp(*cols):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in cols], float)

SKIN = ramp("4a2430", "7d4038", "b0684a", "d99462", "f2bd84", "ffe0ac")
HAIR = ramp("38141c", "6a2420", "9c3e22", "cb6428", "eb9440", "ffc872")
COAT = ramp("180c1e", "2c1228", "481a30", "6a2638", "8f3a40", "b8564a")
GOLD = ramp("3c2418", "74461e", "b07a2a", "e0b044", "ffdc7c", "fff4c0")
PAGE = ramp("5a4a48", "8c7560", "bfa67c", "e4cf9c", "f8ebc4", "fffbe6")
LEAF = ramp("14101e", "2a1a22", "482a26", "68402c", "8c5c38", "b08048")
CLOTH = ramp("3c4062", "666c90", "9a9ebc", "c8cad8", "ecebec", "ffffff")

def fill(mask, colours, light, soft=0.7):
    """Shade a mask with a ramp. Values between two steps are dithered."""
    n = len(colours) - 1
    k = np.clip(np.round(np.clip(light, 0, 1) * n + DITHER * soft), 0, n).astype(int)
    img[mask] = colours[k][mask]

def flat(mask, col):
    img[mask] = col

def grow(mask):
    m = mask.copy()
    m[1:] |= mask[:-1]; m[:-1] |= mask[1:]; m[:, 1:] |= mask[:, :-1]; m[:, :-1] |= mask[:, 1:]
    return m

def ell(cx, cy, rx, ry, rot=0.0):
    a = np.deg2rad(rot)
    u = ((X - cx) * np.cos(a) + (Y - cy) * np.sin(a)) / rx
    v = (-(X - cx) * np.sin(a) + (Y - cy) * np.cos(a)) / ry
    return u, v, u * u + v * v <= 1

def lit(cx, cy, rx, ry, base=0.5, gain=0.45):
    """Warm key light from the lantern on the left, slightly above."""
    u, v = (X - cx) / rx, (Y - cy) / ry
    z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    return base + gain * (-0.62 * u - 0.42 * v + 0.6 * z - 0.25)

def poly(points):
    m = np.zeros((H, W), bool)
    n = len(points)
    for i in range(n):
        (x1, y1), (x2, y2) = points[i], points[(i + 1) % n]
        if y1 != y2:
            m ^= ((Y >= min(y1, y2)) & (Y < max(y1, y2)) & (X < x1 + (Y - y1) * (x2 - x1) / (y2 - y1)))
    return m

def line(x1, y1, x2, y2, col):
    n = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for t in np.linspace(0, 1, n):
        x, y = int(round(x1 + (x2 - x1) * t)), int(round(y1 + (y2 - y1) * t))
        if 0 <= x < W and 0 <= y < H:
            img[y, x] = col

# ── Library at night ─────────────────────────────────────────────
glow = np.exp(-(((X - 30) / 62) ** 2 + ((Y - 78) / 52) ** 2))
flat(np.ones((H, W), bool), (15, 17, 36))
spines = [(52, 30, 50), (34, 48, 80), (30, 62, 66), (78, 40, 44), (72, 58, 44), (44, 40, 74), (88, 66, 46)]
for top in range(-6, 128, 25):
    x = 0
    while x < W:
        w, h = int(rng.integers(4, 8)), int(rng.integers(15, 21))
        c = np.array(spines[rng.integers(len(spines))], float) * rng.uniform(0.75, 1.1)
        m = (X >= x) & (X < x + w - 1) & (Y >= top + 21 - h) & (Y < top + 21)
        shade = np.where(X == x, 1.3, np.where(X == x + w - 2, 0.65, 1.0))
        img[m] = (c * shade[..., None])[m]
        band = m & ((Y == top + 24 - h) | (Y == top + 18))
        img[band] = c * 1.6
        x += w
    m = (Y >= top + 21) & (Y < top + 25)
    img[m] = np.where((Y == top + 21)[..., None], (74, 52, 52), (36, 26, 38))[m]
# arched window with the moon of the title image
arch = ((X > 143) & (X < 183) & (Y > 26) & (Y < 78)) | ell(163, 27, 20, 20)[2]
flat(grow(grow(grow(arch))), (42, 44, 66)); flat(grow(arch), INK)
sky = ramp("16204a", "1e2f62", "2c4680", "4668a0", "6c8cb8")
fill(arch, sky, (Y - 5) / 85 + 0.12 * np.sin(X / 7 + Y / 3))
_, _, moon = ell(168, 26, 9, 9)
fill(moon & arch, ramp("c8b078", "e8d49a", "fff0c0", "fffbe0"), lit(168, 26, 9, 9, 0.7))
for cx, cy, r in ((168, 25, 2), (171, 30, 1.5), (164, 29, 1.2)):
    flat(ell(cx, cy, r, r)[2], (212, 188, 132))
hill = arch & (Y > 64 - 7 * np.abs(np.sin(X / 9)) - 0.25 * (X - 143))
fill(hill, ramp("101a38", "1a2a4e", "263c62"), 0.9 - (Y - 50) / 34)
flat(arch & ((np.abs(X - 163) < 1) | (np.abs(Y - 46) < 1)), (24, 24, 42))
# lantern light on the shelves
img[:] = np.clip(img * (0.62 + 1.25 * glow[..., None]) + glow[..., None] * np.array([54, 26, 2]), 0, 255) * np.where(arch, 0, 1)[..., None] + img * np.where(arch, 1, 0)[..., None]

# ── Coat ─────────────────────────────────────────────────────────
coat = poly([(52, 128), (55, 104), (66, 92), (86, 85), (114, 85), (134, 92), (146, 104), (150, 128)])
flat(grow(grow(coat)), INK)
folds = 0.10 * np.sin((X - 100) / 5.5) * np.clip((Y - 92) / 24, 0, 1)
fill(coat, COAT, 0.62 - (X - 60) / 150 - (Y - 90) / 150 + folds)
# epaulettes
for cx, dx in ((62, 0), (138, 0.22)):
    _, _, m = ell(cx, 99, 13, 5.5)
    fringe = (np.abs(X - cx) < 13) & (Y >= 100) & (Y < 109 - ((X - cx) / 5) ** 2 * 0.5)
    flat(grow(m | fringe), INK)
    fill(fringe, GOLD, 0.55 - dx + 0.25 * (X % 3 == 0) - 0.25 * (X % 3 == 2))
    fill(m, GOLD, lit(cx, 99, 13, 5.5, 0.62 - dx))
# cravat, lapels and buttons
cravat = poly([(88, 88), (112, 88), (108, 128), (92, 128)])
fill(cravat, CLOTH, 0.55 - (X - 92) / 60 + 0.12 * np.sin(Y / 2))
for pts in ([(84, 86), (91, 90), (97, 128), (78, 128)], [(116, 86), (109, 90), (103, 128), (122, 128)]):
    m = poly(pts)
    flat(grow(m), INK)
    fill(m, COAT, 0.72 - (X - 80) / 90)
for y in (112, 121):
    for x in (74, 126):
        fill(ell(x, y, 2.4, 2.4)[2], GOLD, lit(x, y, 2.4, 2.4, 0.7))

# ── Head ─────────────────────────────────────────────────────────
def strands(cx, cy, k=1.0):
    ang = np.arctan2(Y - cy, X - cx)
    rad = np.hypot(X - cx, Y - cy)
    return 0.13 * k * np.sin(ang * 26 + 1.6 * np.sin(rad / 4)) + 0.05 * np.sin(ang * 61)

# wild side hair behind the ears
tufts = np.zeros((H, W), bool)
for cx, cy, rx, ry, r in ((77, 42, 9, 13, 25), (72, 51, 9, 10, -10), (77, 60, 9, 11, 0), (71, 37, 6, 4, 35),
                          (123, 42, 9, 13, -25), (128, 51, 9, 10, 10), (123, 60, 9, 11, 0), (129, 37, 6, 4, -35)):
    tufts |= ell(cx, cy, rx, ry, r)[2]
flat(grow(tufts), INK)
fill(tufts, HAIR, 0.60 - (X - 70) / 130 - (Y - 30) / 150 + strands(100, 52, 1.2))
_, _, skull = ell(100, 45, 21, 27)
jaw = poly([(79, 44), (121, 44), (117, 70), (83, 70)])
face = skull | jaw
flat(grow(face), INK)
fill(face, SKIN, lit(100, 48, 25, 33, 0.56, 0.52))
for y, a in ((29, 0), (33, 1)):          # thinking wrinkles
    line(91 + a, y, 107 - a, y - 1, (190, 122, 84))
for cx, s in ((97, 1), (103, -1)):        # a few heroic hairs on top
    line(cx, 18, cx + 4 * s, 13, (156, 62, 34)); line(cx + 1, 18, cx + 7 * s, 15, (235, 148, 64))
fill(ell(92, 26, 5, 3, -25)[2], SKIN, np.full((H, W), 0.97))

# eyes
for cx in (91, 109):
    flat(ell(cx, 47, 5.6, 4.4)[2], (112, 56, 52))
    m = ell(cx, 47.4, 4.4, 2.9)[2]
    flat(m, (236, 228, 214)); flat(m & (Y < 46), (168, 152, 160))
    flat(ell(cx - 0.6, 47.4, 2.1, 2.3)[2], (44, 92, 124)); flat(ell(cx - 0.6, 47.4, 1.1, 1.3)[2], INK)
    img[46, int(cx - 1.6)] = (255, 255, 255)
flat((np.abs(X - 109) < 5) & (np.abs(Y - 44) < 1), (150, 82, 62))   # sceptical lid
# nose
nose = ell(99, 57, 5.5, 5)[2] | poly([(97, 46), (102, 46), (104, 57), (95, 57)])
fill(nose, SKIN, lit(98, 55, 7, 10, 0.72, 0.5))
flat(ell(104, 58, 1.6, 3)[2], (140, 72, 58)); flat((Y == 62) & (np.abs(X - 99) < 4), (112, 50, 48))
fill(ell(97, 55, 1.6, 1.6)[2], SKIN, np.full((H, W), 1.0))
# cheeks
for cx, v in ((85, 0.62), (115, 0.4)):
    m = ell(cx, 57, 4, 2.6)[2]
    img[m] = img[m] * 0.6 + np.array((226, 124, 92) if v > 0.5 else (158, 78, 66)) * 0.4

# beard and moustache
beard = poly([(79, 56), (84, 63), (99, 66), (115, 63), (121, 56), (126, 74), (121, 92), (111, 104), (104, 112), (99, 105),
              (94, 111), (88, 103), (78, 92), (74, 74)])
beard |= ell(100, 78, 25, 20)[2]
beard &= ~((Y < 63) & (np.abs(X - 100) < 17))
flat(grow(beard), INK)
fill(beard, HAIR, 0.66 - (X - 76) / 105 - (Y - 62) / 130 + strands(100, 48, 1.3))
flat(ell(100, 73, 5, 2.4)[2], (70, 22, 34)); flat((np.abs(X - 100) < 4) & (Y == 72), (222, 206, 186))
stache = np.zeros((H, W), bool)
for s in (-1, 1):
    for t in np.linspace(0, 1, 40):
        x = 100 + s * (3 + 27 * t); y = 66 + 5 * np.sin(t * 3.0) - 9 * t ** 3
        stache |= ell(x, y, 4.6 * (1 - t) ** 0.55 + 1.0, 4.6 * (1 - t) ** 0.55 + 1.0)[2]
flat(grow(stache), (56, 18, 24))
fill(stache, HAIR, 0.86 - (X - 72) / 110 - (Y - 60) / 45 + 0.12 * np.sin(X * 1.1 + Y * 1.7))
# eyebrows, the right one raised in doubt
for pts, lift in (((81, 41, 97, 42), 0), ((104, 38, 120, 35), 1)):
    x1, y1, x2, y2 = pts
    m = np.zeros((H, W), bool)
    for t in np.linspace(0, 1, 24):
        m |= ell(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t - 2.2 * np.sin(np.pi * t), 1.6, 2.1)[2]
    flat(grow(m) & ~m & (Y > 38), (96, 46, 42))
    fill(m, HAIR, 0.80 - 0.18 * lift + 0.18 * np.sin(X * 1.7))

# monocle
r = np.hypot(X - 109, Y - 47)
lens = r < 7.4
img[lens] = img[lens] * 0.86 + np.array([26, 36, 44])
flat(lens & (np.abs((X - 109) + (Y - 47) + 5) < 1.4), (232, 246, 255))
ring = (r >= 7.2) & (r < 9)
fill(ring, GOLD, 0.62 - (X - 109) / 34 - (Y - 47) / 30)
for i in range(46):                       # chain
    x, y = 117 + i * 0.36 + 3 * np.sin(i / 14), 51 + i * 1.02
    if i % 3 < 2:
        img[int(y), int(x)] = GOLD[4 if i % 3 == 0 else 2]

# ── Desk, books and lantern ──────────────────────────────────────
desk = Y >= 120
fill(desk, LEAF, 0.62 - (X / 330) + 0.10 * np.sin(X / 9 + Y))
flat(Y == 119, INK); flat(Y == 120, (150, 104, 62))
def tome(x, y, w, h, col):
    m = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)
    flat(grow(m), INK)
    fill(m, col, 0.72 - (X - x) / (w * 2.4) - (Y - y) / (h * 3))
    pages = m & (X >= x + 3) & (Y >= y + 2) & (Y < y + h - 1) & (X < x + w)
    flat(pages & (X >= x + w - 3), (216, 194, 148))
    flat(m & ((X == x + 6) | (X == x + 8)), (224, 176, 68))
tome(10, 111, 42, 8, COAT); tome(14, 103, 35, 7, ramp("101c30", "1a3048", "28506a", "3e7484", "66a09a"))
tome(148, 110, 38, 9, ramp("141a24", "20342e", "33543c", "527a48", "80a460"))
tome(152, 102, 30, 7, COAT)
# lantern, as carried by the traveller of the title image
IRON = ramp("120e18", "2a1c20", "4a3228", "72502e", "9a7038")
body = (np.abs(X - 31) < 9) & (Y >= 78) & (Y < 100)
cap = poly([(20, 78), (31, 68), (43, 78)]); foot = (np.abs(X - 31) < 11) & (Y >= 100) & (Y < 103)
hoop = (np.hypot(X - 31, (Y - 67) * 1.0) < 6) & (np.hypot(X - 31, Y - 67) > 4.3) & (Y < 68)
flat(grow(body | cap | foot), INK)
fill(body, ramp("a04c18", "dc842c", "ffc050", "ffe690", "fffbe0"), 1.05 - np.hypot(X - 31, (Y - 90) * 0.8) / 12)
flat(ell(31, 91, 2, 5)[2], (255, 255, 240))
fill(cap | foot | hoop, IRON, 0.8 - (X - 20) / 34)
flat(body & ((X == 23) | (X == 31) & (Y < 82) | (X == 39)), (48, 30, 30))
# open book in front of him
for s in (-1, 1):
    m = poly([(100, 112), (100 + s * 38, 108), (100 + s * 40, 124), (100, 128)] if s > 0 else
             [(100 + s * 38, 108), (100, 112), (100, 128), (100 + s * 40, 124)])
    flat(grow(grow(m)), INK)
    fill(m, PAGE, 0.90 - (X - 62) / 170 - 0.35 * np.exp(-np.abs(X - 100) / 5))
    slope = 112 - np.abs(X - 100) * 0.105
    text = m & (((Y - slope).astype(int) % 3) == 0) & (Y - slope > 2) & (np.abs(X - 100) > 6) & (np.abs(X - 100) < 33) & (rng.random((H, W)) > 0.16)
    flat(text, (128, 100, 88))
# hands holding the book
for cx, s, d in ((64, 1, 0), (136, -1, 0.2)):
    cuff = ell(cx - s * 6, 123, 7, 7)[2]
    flat(grow(cuff), INK); fill(cuff, GOLD, 0.6 - d - (Y - 118) / 40)
    for i in range(4):
        m = ell(cx + s * (4 - i * 0.9), 111 + i * 4, 5.4, 2.3)[2]
        flat(grow(m), (62, 28, 34)); fill(m, SKIN, lit(cx, 110 + i * 4, 7, 4, 0.64 - d))

# dust motes glowing like the fireflies of the title image
for x, y in ((52, 30), (18, 46), (60, 62), (44, 88), (8, 92), (134, 20), (57, 14)):
    img[y, x] = (255, 226, 130)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= x + dx < W:
            img[y + dy, x + dx] = img[y + dy, x + dx] * 0.45 + np.array([130, 84, 24])
# vignette
v = 1 - 0.42 * np.clip(np.hypot((X - 96) / 120, (Y - 62) / 84) - 0.55, 0, 1)
img = np.clip(img * v[..., None], 0, 255)

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "public" / "guff.webp"
Image.fromarray(img.astype("uint8")).resize((W * SCALE, H * SCALE), Image.NEAREST).save(out, lossless=True)
print(out, out.stat().st_size // 1024, "KB")
