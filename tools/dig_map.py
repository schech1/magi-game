"""Paint Tocasia's Dig Site into the lower left corner of public/world.webp.

Needs Pillow and numpy:  py tools/dig_map.py [map] [output]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / "public" / "world.webp"
src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT
world = np.array(Image.open(src).convert("RGB"))
X0, Y0, P, W, H = 10, 1062, 2, 160, 92
rng = np.random.default_rng(5)
Y, X = np.mgrid[0:H, 0:W].astype(float)
DITHER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47, (H // 4, W // 4))
img = world[Y0:Y0 + H * P:P, X0:X0 + W * P:P].astype(float).copy()
INK = (18, 14, 26)

def ramp(*cols):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in cols], float)
SAND = ramp("4a3230", "7a5238", "a97a48", "cfa35e", "e8c884", "f8e4b0")
ROCK = ramp("1c1a2a", "35324a", "524e68", "77708a", "9d95aa")
CANVAS = ramp("4a3038", "8a5a48", "c89a68", "ecd09a", "fff0c8")
WOOD = ramp("1e1218", "3c2420", "64402a", "8e6038", "b8864e")
METAL = ramp("16202e", "2e4456", "54788a", "8cb4bc", "d4ecec")
def fill(mask, cols, light, soft=0.8):
    n = len(cols) - 1
    k = np.clip(np.round(np.clip(light, 0, 1) * n + DITHER * soft), 0, n).astype(int)
    img[mask] = cols[k][mask]
def flat(mask, col):
    img[mask] = col
def grow(m):
    r = m.copy()
    r[1:] |= m[:-1]; r[:-1] |= m[1:]; r[:, 1:] |= m[:, :-1]; r[:, :-1] |= m[:, 1:]
    return r
def ell(cx, cy, rx, ry):
    return ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2
def poly(pts):
    m = np.zeros((H, W), bool)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if y1 != y2:
            m ^= (Y >= min(y1, y2)) & (Y < max(y1, y2)) & (X < x1 + (Y - y1) * (x2 - x1) / (y2 - y1))
    return m
def beam(x1, y1, x2, y2, w=1.3):
    dx, dy = x2 - x1, y2 - y1
    t = np.clip(((X - x1) * dx + (Y - y1) * dy) / (dx * dx + dy * dy), 0, 1)
    m = np.hypot(X - x1 - t * dx, Y - y1 - t * dy) < w
    flat(grow(m), INK); fill(m, WOOD, 0.75 - (Y - y1) / 160)
noise = rng.random((H // 4 + 2, W // 4 + 2))
gx, gy = X / 4, Y / 4
ix, iy = gx.astype(int), gy.astype(int); fx, fy = gx - ix, gy - iy
N = (noise[iy, ix] * (1 - fx) + noise[iy, ix + 1] * fx) * (1 - fy) + (noise[iy + 1, ix] * (1 - fx) + noise[iy + 1, ix + 1] * fx) * fy

# clearing: sand with a ragged, dithered rim that melts into the forest
edge = ell(80, 54, 74, 35) + 0.35 * (N - 0.5)
sand = edge < 1
trail = np.zeros((H, W), bool)     # joins the path that comes down from Shiv
for t in np.linspace(0, 1, 60):
    trail |= ell(129 + 7 * t + 2 * np.sin(t * 5), 32 - 22 * t, 3.4 - 0.8 * t, 1.8) < 1
trail &= ~sand
flat(grow(trail) & (DITHER > 0), (52, 60, 44))
fill(trail, SAND, 0.40 + 0.3 * (N - 0.5))
flat((edge < 1.10) & ~sand & ~trail & (DITHER > -0.1), (38, 52, 40))
fill(sand & ((edge < 0.9) | (DITHER > 0)), SAND, 0.62 + 0.16 * (N - 0.5) - (X - 80) / 420 + 0.05 * np.sin(Y * 1.3 + 2 * np.sin(X / 9)))
# stepped pit
for i, (rx, ry) in enumerate(((50, 23), (39, 17), (28, 11.5))):
    cy = 58 + i * 3
    lip = ell(82, cy, rx, ry) + 0.10 * (N - 0.5)
    pit = lip < 1
    wall = pit & (ell(82, cy + 5, rx, ry) + 0.10 * (N - 0.5) >= 1)
    fill(pit, SAND, 0.52 - i * 0.12 + 0.14 * (N - 0.5) + (Y - cy) / 130)
    fill(wall, ROCK if i == 2 else SAND, 0.20 + 0.12 * (X % 5 < 1) + (82 - X) / 400)
    flat(grow(pit) & ~pit, tuple(SAND[5]) if i == 0 else tuple(SAND[4 - i]))
# the find: a huge Thran construct, half buried, its power stone still alight
glow = np.exp(-ell(80, 60, 25, 14) * 1.6)
img[:] = np.where((ell(82, 62, 40, 19) < 1)[..., None], np.clip(img + glow[..., None] * np.array([10, 74, 82]), 0, 255), img)
for a in (-1, 1):       # ribs of the wing frame
    for j in range(3):
        x0 = 80 + a * (13 + j * 7)
        rib = (np.abs(np.hypot((X - x0) * 1.0, (Y - 70) * 0.62) - (13 - j * 2.4)) < 1.2) & (Y < 71) & ((X - x0) * a > -3)
        flat(grow(rib), INK); fill(rib, METAL, 0.72 - a * 0.14 - j * 0.08)
head = (ell(80, 62, 12, 13) < 1) & (Y < 71)
flat(grow(head), INK)
fill(head, METAL, 0.62 - (X - 80) / 34 - (Y - 58) / 40)
flat(head & ((np.abs(X - 80) < 1) | (np.abs(Y - 56) < 0.6)), tuple(METAL[1]))
for ex in (75, 85):
    flat(ell(ex, 61, 3.2, 2.2) < 1, INK); flat(ell(ex, 61, 2, 1.2) < 1, (120, 255, 240))
stone = np.abs(X - 80) / 2.6 + np.abs(Y - 53) / 3.6 < 1
flat(grow(stone), INK); flat(stone, (150, 255, 244)); img[52, 79] = (255, 255, 255)
fill((ell(80, 73, 24, 4) < 1) & (Y > 69), SAND, 0.5 + 0.2 * (N - 0.5) - (X - 80) / 160)
# crane over the pit
beam(118, 66, 126, 22); beam(134, 67, 126, 22); beam(127, 24, 96, 17); beam(121, 48, 131, 48, 0.9)
for y in range(19, 41):
    img[y, 98] = (206, 178, 118) if y % 2 else (120, 90, 62)
crate = (np.abs(X - 98) < 5) & (np.abs(Y - 44) < 4)
flat(grow(crate), INK); fill(crate, WOOD, 0.75 - (X - 93) / 26); flat(crate & (np.abs(X - 98) + np.abs(Y - 44) < 2), tuple(METAL[4]))
# ladder into the pit
for x in (47, 53):
    flat((np.abs(X - x - (Y - 48) * 0.35) < 0.8) & (Y > 42) & (Y < 66), tuple(WOOD[4]))
flat((Y > 43) & (Y < 65) & (Y % 4 < 1) & (X > 47 + (Y - 48) * 0.35) & (X < 53 + (Y - 48) * 0.35), tuple(WOOD[3]))
# Tocasia's tent, lamp light inside
for cx, base, w, h in ((33, 43, 21, 27), (60, 35, 12, 15)):
    tent = poly([(cx, base - h), (cx + w, base), (cx - w, base)])
    flat(grow(grow(tent)), INK)
    fill(tent, CANVAS, 0.78 - (X - cx + w) / (w * 3.2) + 0.10 * np.sin((X - cx) * 0.9 - (Y - base) * 0.2))
    door = poly([(cx, base - h * 0.62), (cx + w * 0.3, base), (cx - w * 0.3, base)])
    flat(grow(door) & tent, tuple(CANVAS[1])); fill(door, ramp("8a3c18", "dc842c", "ffc050", "fff0b0"), 0.35 + (Y - base + h * 0.6) / h)
    flat((np.abs(X - cx) < 1) & (Y > base - h - 5) & (Y <= base - h), tuple(WOOD[3]))
flag = poly([(34, 10), (45, 13), (34, 17)]); flat(grow(flag), INK); fill(flag, ramp("5a1a28", "a92c38", "e05a50"), 0.7 - (X - 34) / 24)
# spoil heap, crates, pots and torches
heap = (ell(22, 72, 15, 10) < 1) & (Y < 73); flat(grow(heap), INK); fill(heap, SAND, 0.75 - (X - 10) / 34 - (Y - 62) / 34 + 0.25 * (N - 0.5))
for x, y, s in ((48, 41, 4), (55, 43, 3), (139, 60, 5), (147, 62, 4), (142, 51, 4)):
    m = (np.abs(X - x) < s) & (np.abs(Y - y) < s)
    flat(grow(m), INK); fill(m, WOOD, 0.8 - (X - x + s) / (s * 4)); flat(m & (np.abs(Y - y) < 0.6), tuple(WOOD[1]))
for x, y in ((38, 76), (112, 82), (140, 40), (74, 38)):
    halo = np.exp(-ell(x, y - 7, 11, 9))
    img[:] = np.clip(img + halo[..., None] * np.array([92, 48, 8]), 0, 255)
    flat((np.abs(X - x) < 1) & (Y > y - 6) & (Y < y + 2), tuple(WOOD[1]))
    flat(ell(x, y - 7.5, 1.8, 3) < 1, (255, 196, 80)); img[y - 7, x] = (255, 250, 210)
big = np.repeat(np.repeat(np.clip(img, 0, 255), P, 0), P, 1).astype("uint8")
old = world[Y0:Y0 + H * P, X0:X0 + W * P]
touched = np.repeat(np.repeat(np.abs(img - world[Y0:Y0 + H * P:P, X0:X0 + W * P:P]).sum(2) > 0, P, 0), P, 1)
world[Y0:Y0 + H * P, X0:X0 + W * P] = np.where(touched[..., None], big, old)
Image.fromarray(world).save(out, "WEBP", quality=93)
if len(sys.argv) > 3:
    Image.fromarray(world[940:1254, 0:560]).resize((1120, 628), Image.NEAREST).save(sys.argv[3])
