"""Paint Ali from Cairo at his stall (public/ali.webp) as pixel art, companion to tools/guff_portrait.py.

Needs Pillow and numpy:  py tools/ali_portrait.py [output]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

W, H, SCALE = 192, 128, 4
rng = np.random.default_rng(3)
Y, X = np.mgrid[0:H, 0:W].astype(float)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47
DITHER = np.tile(BAYER, (H // 4, W // 4))
img = np.zeros((H, W, 3))
INK = (14, 12, 26)

def ramp(*cols):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in cols], float)
SKIN = ramp("331a20", "5c3028", "8a4e34", "b87448", "d99a62", "f4c68c")
HAIR = ramp("0c0a14", "181420", "2a2230", "443644", "665060")
SILK = ramp("0c2230", "12404c", "1c6468", "2f8c84", "5ab8a4", "a4e4c8")
ROBE = ramp("1e0c22", "3c1434", "641e40", "8e2f48", "b84c50", "e07c60")
CREAM = ramp("5a4448", "8c7464", "c0a884", "e4d0a4", "f8ecc8", "fffbe8")
GOLD = ramp("3c2418", "74461e", "b07a2a", "e0b044", "ffdc7c", "fff4c0")
WOOD = ramp("14101e", "2a1a22", "482a26", "68402c", "8c5c38", "b08048")
FIRE = ramp("a04c18", "dc842c", "ffc050", "ffe690", "fffbe0")
RED = ramp("2c0c1c", "5c1626", "922434", "c03c40", "e8685c")

def fill(mask, cols, light, soft=0.7):
    n = len(cols) - 1
    k = np.clip(np.round(np.clip(light, 0, 1) * n + DITHER * soft), 0, n).astype(int)
    img[mask] = cols[k][mask]
def flat(mask, col):
    img[mask] = col
def grow(m):
    r = m.copy()
    r[1:] |= m[:-1]; r[:-1] |= m[1:]; r[:, 1:] |= m[:, :-1]; r[:, :-1] |= m[:, 1:]
    return r
def ell(cx, cy, rx, ry, rot=0.0):
    a = np.deg2rad(rot)
    u = ((X - cx) * np.cos(a) + (Y - cy) * np.sin(a)) / rx
    v = (-(X - cx) * np.sin(a) + (Y - cy) * np.cos(a)) / ry
    return u * u + v * v <= 1
def lit(cx, cy, rx, ry, base=0.5, gain=0.45):
    u, v = (X - cx) / rx, (Y - cy) / ry
    z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    return base + gain * (-0.62 * u - 0.42 * v + 0.6 * z - 0.25)
def poly(pts):
    m = np.zeros((H, W), bool)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if y1 != y2:
            m ^= (Y >= min(y1, y2)) & (Y < max(y1, y2)) & (X < x1 + (Y - y1) * (x2 - x1) / (y2 - y1))
    return m
def stroke(points, w):
    m = np.zeros((H, W), bool)
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        for t in np.linspace(0, 1, 20):
            m |= ell(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w, w)
    return m

# ── Night over the city ──────────────────────────────────────────
fill(np.ones((H, W), bool), ramp("0e1230", "182250", "283a72", "465a94", "8a6a92"), Y / 120)
for _ in range(46):
    x, y = int(rng.integers(0, W)), int(rng.integers(20, 62))
    img[y, x] = (214, 220, 250) if rng.random() < 0.3 else (120, 134, 190)
moon = ell(161, 38, 8, 8) & ~ell(165, 36, 7, 7)
flat(moon, (255, 244, 200))
TOWN = ramp("0e1024", "1a1a38", "2a2850", "403a66", "5c4c78")
def dome(cx, base, r, col=0.4):
    m = ell(cx, base - r * 0.6, r, r * 0.95) & (Y < base) | (np.abs(X - cx) < 1) & (Y > base - r * 2.3) & (Y < base)
    m |= (np.abs(X - cx) < r * 0.35 * np.clip((Y - base + r * 2) / r, 0, 1)) & (Y < base)
    fill(m, TOWN, lit(cx, base - r * 0.6, r, r, col + 0.2, 0.5))
def block(x, y, w, col=0.4):
    m = (X >= x) & (X < x + w) & (Y >= y)
    fill(m, TOWN, col - (X - x) / (w * 5) + 0 * Y)
    for wy in range(y + 5, 100, 9):
        for wx in range(x + 3, x + w - 3, 7):
            if rng.random() < 0.55:
                flat((X >= wx) & (X < wx + 2) & (Y >= wy) & (Y < wy + 4) & m, (255, 188, 84))
for a in ((0, 72, 26, .3), (22, 80, 24, .5), (142, 74, 24, .45), (164, 66, 28, .3)):
    block(*a)
dome(13, 72, 10); dome(177, 66, 11); dome(153, 75, 8)
for x, top in ((40, 46), (138, 44)):         # minaret-like towers
    block(x, top, 7, .55); dome(x + 3.5, top + 1, 4, .6)
    flat((np.abs(X - x - 3) < 5.5) & (np.abs(Y - top - 9) < 1.2), tuple(TOWN[4]))
# ── Stall: posts, back rail with rugs, awning, lanterns ──────────
for x in (9, 183):
    m = np.abs(X - x) < 4
    flat(grow(m), INK); fill(m, WOOD, 0.75 - (X - x + 4) / 14 + 0.08 * np.sin(Y / 3 + X))
def rug(x, w, h, cols, trim):
    m = (X >= x) & (X < x + w) & (Y >= 24) & (Y < 24 + h)
    fringe = (X >= x) & (X < x + w) & (Y >= 24 + h) & (Y < 27 + h) & (X.astype(int) % 2 == 0)
    flat(grow(m), INK); flat(fringe, trim)
    fill(m, cols, 0.55 - (X - x) / (w * 3) + 0.05 * np.sin(X))
    u, v = np.abs(X - x - w / 2 + 0.5), np.abs((Y - 24) % 16 - 8)
    flat(m & (np.abs(u + v - 7) < 0.8), trim); flat(m & (u + v < 2.4), tuple(cols[-1]))
    flat(m & ((u > w / 2 - 2.6) & (u < w / 2 - 1.2)), trim)
rug(17, 21, 52, ROBE, (240, 196, 110)); rug(155, 21, 46, SILK, (236, 214, 150))
stripes = (np.floor((X + 4) / 14) % 2) == 0
sag = 15 + 3.5 * np.abs(np.sin((X + 4) / 14 * np.pi))
awn = Y < sag + 6
flat(grow(awn), INK)
shade = 0.86 - Y / 34 - np.abs(X - 60) / 420
fill(awn & stripes, RED, shade); fill(awn & ~stripes, CREAM, shade)
flat(awn & (Y > sag + 4), (224, 176, 68)); flat((Y > 13) & (Y < 15), (90, 26, 38))
def lantern(cx, cy, r, glass):
    halo = np.exp(-(((X - cx) / (r * 4.4)) ** 2 + ((Y - cy) / (r * 4)) ** 2))
    img[:] = np.clip(img + halo[..., None] * np.array([104, 58, 14]), 0, 255)
    flat((np.abs(X - cx) < 0.8) & (Y > 20) & (Y < cy - r), tuple(GOLD[2]))
    b = ell(cx, cy, r, r * 1.2); t = poly([(cx - r * .7, cy - r), (cx, cy - r * 2), (cx + r * .8, cy - r)])
    flat(grow(b | t), INK); fill(b, glass, 1.05 - np.hypot(X - cx, Y - cy) / (r * 1.5)); fill(t, GOLD, 0.7 - (X - cx) / (r * 3))
    flat(b & (np.abs((X - cx + Y - cy) % 5) < 1), tuple(GOLD[1])); flat(b & (np.abs(Y - cy) < 0.6), tuple(GOLD[3]))
lantern(52, 42, 7, FIRE); lantern(140, 38, 6, ramp("7a1c28", "c03c3c", "ff8a5a", "ffd08a", "fff0c8"))
lantern(16, 92, 5, FIRE)

# ── Robe and vest ────────────────────────────────────────────────
body = poly([(46, 128), (50, 104), (64, 93), (84, 86), (112, 86), (132, 93), (146, 104), (150, 128)])
flat(grow(grow(body)), INK)
fill(body, CREAM, 0.66 - (X - 60) / 170 + 0.13 * np.sin((X - 98) / 4.2) * np.clip((Y - 90) / 20, 0, 1))
for pts in ([(62, 128), (62, 94), (84, 86), (92, 98), (94, 128)], [(134, 128), (134, 94), (112, 86), (105, 98), (103, 128)]):
    m = poly(pts); flat(grow(m), INK)
    fill(m, ROBE, 0.70 - (X - 62) / 120 - (Y - 92) / 170)
    rim = m & ~(np.roll(m, 3, 1) & np.roll(m, -3, 1))
    fill(rim, GOLD, 0.72 - (X - 62) / 160 + 0.2 * (Y % 4 < 2))
    flat(m & (np.abs((X + Y) % 12 - 6) + np.abs((X - Y) % 12 - 6) < 2.5) & ~rim, tuple(GOLD[2]))
neck = poly([(88, 74), (110, 74), (112, 92), (98, 100), (85, 92)])
flat(grow(neck), INK); fill(neck, SKIN, 0.42 - (X - 88) / 70)
beads = np.zeros((H, W), bool)
for t in np.linspace(-1, 1, 15):
    b = ell(98 + 15 * t, 100 - 9 * t * t, 1.7, 1.7); flat(grow(b), INK); fill(b, GOLD, lit(98 + 15 * t, 100 - 9 * t * t, 2, 2, 0.8))
m = ell(98, 104, 3.4, 4); flat(grow(m), INK); fill(m, SILK, lit(98, 104, 3.4, 4, 0.75, 0.6))

# ── Head ─────────────────────────────────────────────────────────
for x, d in ((77, 0), (121, .22)):
    m = ell(x, 58, 3.6, 5.5); flat(grow(m), INK); fill(m, SKIN, lit(x, 58, 4, 6, 0.55 - d))
m = ell(77, 66, 1.9, 2.3); flat(grow(m), INK); fill(m, GOLD, lit(77, 66, 2, 2, 0.8))
face = ell(99, 56, 20, 25) | poly([(80, 50), (118, 50), (114, 74), (99, 83), (85, 74)])
flat(grow(face), INK); fill(face, SKIN, lit(98, 56, 24, 31, 0.56, 0.52))
# trimmed beard and moustache with curled tips
beard = poly([(79, 56), (83, 66), (91, 68), (99, 66), (107, 68), (115, 66), (119, 56), (118, 74), (110, 84), (99, 95), (88, 84), (80, 74)])
flat(grow(beard) & ~face, INK)
fill(beard, HAIR, 0.55 - (X - 80) / 80 - (Y - 60) / 120 + 0.14 * np.sin(X * 1.2 + np.sin(Y / 3) * 2))
smile = [(91, 72), (96, 74.5), (102, 74.5), (109, 71), (112, 68.5)]     # lopsided smile
flat(stroke(smile, 1.9) & (Y > 69), (92, 34, 38)); flat(stroke([(94, 73), (100, 74), (107, 71.5)], 0.9), (250, 240, 218))
img[73, 105] = (255, 210, 90); img[72, 105] = (255, 236, 150)          # one gold tooth
st = np.zeros((H, W), bool)
for s in (-1, 1):
    st |= stroke([(99 + s, 66), (99 + s * 8, 66.5), (99 + s * 15, 69), (99 + s * 20, 65), (99 + s * 20, 61.5)], 1.0)
    st |= stroke([(99 + s, 66), (99 + s * 8, 67)], 1.9)
flat(grow(st), (30, 16, 24)); fill(st, HAIR, 0.85 - (X - 80) / 80)
# eyes: half closed, sizing you up
for cx, lid in ((90, 0), (108, 1)):
    flat(ell(cx, 52, 5.8, 4.2), tuple(SKIN[1] + 12))
    e_ = ell(cx, 53, 4.6, 2.9); flat(e_, (240, 230, 212))
    flat(ell(cx + 1.2, 52.8, 2.1, 2.5) & e_, (108, 62, 26)); flat(ell(cx + 1.2, 52.8, 1.1, 1.4), INK)
    flat(e_ & (Y < 51 + lid * 1.2), tuple(SKIN[2])); flat(ell(cx, 53, 5.2, 3.4) & (np.abs(Y - 50.6 - lid * 1.2) < 0.8), INK)
    img[52, int(cx)] = (255, 255, 255)
for a in ([(82, 47), (88, 44.5), (96, 47.5)], [(103, 45), (109, 40.5), (117, 43)]):
    m = stroke(a, 1.5); fill(m, HAIR, 0.45 - (X - 82) / 120)
nose = poly([(97, 48), (102, 48), (106, 61), (102, 65), (94, 64), (93, 61)])
fill(nose, SKIN, lit(97, 57, 8, 12, 0.70, 0.5)); flat(ell(105, 61, 1.3, 2.6), tuple(SKIN[1])); flat((Y == 65) & (np.abs(X - 99) < 4), tuple(SKIN[1]))
fill(ell(96, 60, 1.6, 1.8), SKIN, np.ones((H, W)))
for cx, v in ((85, .4), (114, .22)):
    m = ell(cx, 60, 4, 2.6); img[m] = img[m] * (1 - v) + np.array((214, 104, 78)) * v
# ── Turban with jewel and feather ────────────────────────────────
feather = stroke([(101, 32), (107, 25), (116, 21), (124, 24)], 2.6) | stroke([(107, 26), (116, 23)], 3.6)
flat(grow(feather), INK); fill(feather, ramp("5a2a50", "a04870", "e07a8c", "ffc0a8"), 0.85 - (X - 100) / 40 + 0.2 * np.sin(X * 1.5 + Y))
turban = ell(99, 34, 26, 14) | ell(99, 29, 19, 11) | ell(99, 41, 24, 7)
flat(grow(turban), INK)
wrap = np.sin((Y - 34) * 0.95 + (X - 99) * 0.34 * np.sign(99 - X) + 0.9 * np.cos((X - 99) / 12))
fill(turban, SILK, lit(96, 34, 28, 19, 0.52, 0.5) + 0.17 * wrap)
band = turban & (np.abs(Y - 43 + 4.5 * np.cos((X - 99) / 17)) < 1.7)
fill(band, GOLD, 0.8 - (X - 74) / 90 + 0.2 * (X % 4 < 2))
m = ell(99, 37, 4.6, 5.4); flat(grow(m), INK); fill(m, GOLD, lit(99, 37, 5, 6, 0.75))
fill(ell(99, 37, 3, 3.8), RED, lit(99, 37, 3, 4, 0.75, 0.8)); img[35, 98] = (255, 240, 230)

# ── Counter with cards, coins and wares ──────────────────────────
counter = Y >= 113
flat(Y == 112, INK); fill(counter, WOOD, 0.70 - X / 360 + 0.09 * np.sin(X / 8 + Y * 1.1)); flat(Y == 113, (176, 124, 74))
cloth = (np.abs(X - 98) < 52) & (Y >= 114)
fill(cloth, RED, 0.66 - np.abs(X - 90) / 150 - (Y - 114) / 60); flat(cloth & (np.abs(Y - 116) < 0.8), tuple(GOLD[3]))
def mcard(cx, cy, rot, tone):
    a = np.deg2rad(rot); u = (X - cx) * np.cos(a) + (Y - cy) * np.sin(a); v = -(X - cx) * np.sin(a) + (Y - cy) * np.cos(a)
    m = (np.abs(u) < 7) & (np.abs(v) < 9.6)
    flat(grow(m), INK); flat(m, (30, 24, 30)); flat((np.abs(u) < 5.8) & (np.abs(v) < 8.4), tone)
    flat((np.abs(u) < 4.6) & (v > -6.4) & (v < 0.6), tuple(np.array(tone) * 0.55 + 40)); flat((np.abs(u) < 4.6) & (v > 2) & (v < 7), (232, 214, 170))
    flat((np.abs(u) < 3.8) & (np.abs((v - 3.5) % 2) < 0.7) & (v > 3) & (v < 6.6), (130, 104, 90))
for i, (tone) in enumerate(((206, 190, 140), (70, 120, 180), (76, 66, 84), (188, 78, 56), (82, 136, 78))):
    mcard(78 + i * 10, 115 + abs(i - 2) * 1.6, (i - 2) * 11, tone)
# hand on the cards, the other flips a coin
def fist(cx, cy, s, d):
    cuff = ell(cx - s * 11, cy + 5, 8, 7); flat(grow(cuff), INK); fill(cuff, CREAM, 0.7 - d - (Y - cy) / 30)
    palm = ell(cx - s * 3, cy + 2, 6, 5); flat(grow(palm), INK); fill(palm, SKIN, lit(cx - s * 3, cy, 7, 6, 0.6 - d))
fist(65, 110, 1, 0)
for i in range(4):
    m = ell(69 + i * .6, 105.5 + i * 3.4, 5.6, 1.9, 8); flat(grow(m), (44, 22, 26)); fill(m, SKIN, lit(68, 105 + i * 3.4, 7, 3, 0.66))
arm = poly([(134, 128), (131, 106), (138, 94), (150, 96), (156, 112), (154, 128)])
flat(grow(arm), INK); fill(arm, CREAM, 0.60 - (X - 132) / 60 + 0.12 * np.sin(X * 0.7 + Y * 0.4))
cuff = ell(143, 93, 8, 4); flat(grow(cuff), INK); fill(cuff, GOLD, 0.7 - (X - 136) / 24)
palm = ell(143, 84, 6, 7); flat(grow(palm), INK); fill(palm, SKIN, lit(142, 84, 7, 8, 0.58))
for i in range(3):
    m = ell(146 + i * 0.6, 79 + i * 3.8, 4.6, 1.9, -12); flat(grow(m), (44, 22, 26)); fill(m, SKIN, lit(145, 79 + i * 3.8, 6, 3, 0.52))
m = stroke([(139, 82), (138, 75), (141, 72)], 2.0); flat(grow(m), INK); fill(m, SKIN, lit(139, 77, 5, 7, 0.62))
glow = np.exp(-(((X - 142) / 12) ** 2 + ((Y - 63) / 11) ** 2)); img[:] = np.clip(img + glow[..., None] * np.array([80, 54, 10]), 0, 255)
m = ell(142, 63, 4.6, 5.4); flat(grow(m), INK); fill(m, GOLD, lit(142, 63, 5, 6, 0.8, 0.6)); flat(ell(142, 63, 2, 2.8) & ~ell(142, 63, 1.1, 1.8), tuple(GOLD[1]))
for dx, dy in ((-8, -5), (8, -4), (0, -10)):
    x, y = 142 + dx, 63 + dy; img[y, x] = (255, 250, 210); img[y, x - 1] = img[y, x + 1] = img[y - 1, x] = img[y + 1, x] = (240, 190, 90)
def coins(cx, base, n):
    for i in range(n):
        m = ell(cx + (i % 2) * 0.8, base - i * 2.6, 6, 2.4); flat(grow(m), INK); fill(m, GOLD, 0.85 - (X - cx + 6) / 18 + 0.12 * (i % 2))
coins(170, 121, 5); coins(182, 123, 3); coins(160, 124, 2)
jar = ell(30, 109, 9, 9) | ((np.abs(X - 30) < 4) & (Y > 95) & (Y < 104)) | ell(30, 96, 6, 1.8)
flat(grow(jar), INK); fill(jar, ramp("101c30", "1a3a58", "28607c", "4a94a0", "a0dcd0"), lit(30, 108, 10, 13, 0.6))
flat(jar & (np.abs(Y - 108 + 1.5 * np.sin(X)) < 1), tuple(GOLD[3]))
m = poly([(44, 122), (47, 112), (56, 112), (60, 122)]) ; flat(grow(m), INK); fill(m, WOOD, 0.85 - (X - 44) / 22)
m = ell(51.5, 111, 6, 3.4); flat(grow(m), INK); fill(m, ramp("7a2c18", "c05a20", "f09a34", "ffd070"), lit(51, 110, 7, 4, 0.7))

for x, y in ((68, 38), (124, 70), (34, 86), (126, 52), (60, 70), (150, 54)):
    img[y, x] = (255, 226, 130)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        img[y + dy, x + dx] = np.clip(img[y + dy, x + dx] * 0.5 + np.array([120, 78, 24]), 0, 255)
v = 1 - 0.42 * np.clip(np.hypot((X - 96) / 120, (Y - 62) / 84) - 0.55, 0, 1)
img = np.clip(img * v[..., None], 0, 255)
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "public" / "ali.webp"
Image.fromarray(img.astype("uint8")).resize((W * SCALE, H * SCALE), Image.NEAREST).save(out, lossless=True)
print(out, out.stat().st_size // 1024, "KB")
