"""Paint the slab of the black market, a pentagram carved into old stone, to public/pentagram.webp.

Needs Pillow and numpy:  py tools/pentagram.py [output]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "public" / "pentagram.webp"
S, SCALE = 144, 4
Y, X = np.mgrid[0:S, 0:S].astype(float)
D = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47, (S // 4, S // 4))
rng = np.random.default_rng(13)
C = (S - 1) / 2

def ramp(*cols):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in cols], float)
STONE = ramp("0e0c18", "1c1a2a", "2c2a3c", "403e52", "5a586c", "7c7a8c")
FIRE = ramp("2a0818", "6a1030", "b82048", "f05068", "ffc0b0")
def value(step, seed):
    n = np.random.default_rng(seed).random((S // step + 2, S // step + 2))
    gx, gy = X / step, Y / step
    ix, iy = gx.astype(int), gy.astype(int); fx, fy = gx - ix, gy - iy
    return (n[iy, ix] * (1 - fx) + n[iy, ix + 1] * fx) * (1 - fy) + (n[iy + 1, ix] * (1 - fx) + n[iy + 1, ix + 1] * fx) * fy
def tone(cols, light, soft=0.8):
    n = len(cols) - 1
    return cols[np.clip(np.round(np.clip(light, 0, 1) * n + D * soft), 0, n).astype(int)]
def seg(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - a[0] - t * dx, Y - a[1] - t * dy)

rough = 0.5 * value(16, 1) + 0.3 * value(6, 2) + 0.2 * value(3, 3)
R = np.hypot(X - C, Y - C)
angle = np.arctan2(Y - C, X - C)
rim = 69 + 3.2 * (value(9, 4) - 0.5) - 3 * (rng.random(24)[((angle + np.pi) / (2 * np.pi) * 23.99).astype(int)] > 0.82)
slab = R < rim
light = 0.42 + 0.55 * (rough - 0.5) - (X - C) / 420 - (Y - C) / 340
light = np.where(R > rim - 4, light + 0.22 * (-(X - C) - (Y - C)) / (R + 1), light)
img = tone(STONE, light)
# cracks run in from the edge
for start in (0.5, 2.1, 3.6, 5.0):
    x, y, a = C + 68 * np.cos(start), C + 68 * np.sin(start), start + np.pi
    for _ in range(46):
        a += rng.normal(0, 0.28); x += np.cos(a); y += np.sin(a)
        img[int(y) % S, int(x) % S] = STONE[0]
        img[(int(y) + 1) % S, int(x) % S] = STONE[4]
pts = [(C + 47 * np.cos(-np.pi / 2 + i * 2 * np.pi / 5), C + 47 * np.sin(-np.pi / 2 + i * 2 * np.pi / 5)) for i in range(5)]
star = np.min([seg(pts[i], pts[(i + 2) % 5]) for i in range(5)], axis=0)
circles = np.minimum(np.abs(R - 47), np.abs(R - 62))
line = np.minimum(star, circles)
# the light in the grooves spills over the stone
spill = np.exp(-(line / 5.5) ** 2) * (0.55 + 0.5 * rough)
img = np.clip(img + spill[..., None] * np.array([92, 8, 34]), 0, 255)
groove = line < 1.9
img[groove] = tone(STONE, np.full((S, S), 0.02))[groove]
ember = line < 1.05
img[ember] = tone(FIRE, 0.62 + 0.75 * (rough - 0.5) + 0.12 * np.sin(angle * 7))[ember]
# runes between the two circles
for i in range(20):
    a = i * 2 * np.pi / 20 + 0.157
    cx, cy = C + 54.5 * np.cos(a), C + 54.5 * np.sin(a)
    if min(np.hypot(cx - p[0], cy - p[1]) for p in pts) < 14:
        continue
    bits = rng.random((5, 3)) > 0.45
    bits[:, 1] |= rng.random(5) > 0.5
    for r in range(5):
        for c in range(3):
            if bits[r, c]:
                img[int(cy) - 2 + r, int(cx) - 1 + c] = FIRE[3] if (r + c + i) % 3 else FIRE[2]
# five bowls for the colours
for x, y in pts:
    d = np.hypot(X - x, Y - y)
    img[d < 13.5] = STONE[0]
    ring = (d < 12.5) & (d > 9.5)
    img[ring] = tone(STONE, 0.62 - ((X - x) + (Y - y)) / 34)[ring]
    img[d <= 9.5] = tone(STONE, 0.10 + ((X - x) + (Y - y)) / 90)[d <= 9.5]
# wax and skull-pale dust in the middle: a watching eye
eye = ((X - C) / 11) ** 2 + ((Y - C) / 5.5) ** 2
img[(eye < 1.35)] = STONE[0]
img[eye < 1] = tone(FIRE, 0.9 - 0.7 * eye)[eye < 1]
img[(np.abs(X - C) / 2 + np.abs(Y - C) / 5.2) < 1] = (10, 4, 14)
alpha = np.where(slab, 255, 0)
alpha = np.where((R < rim + 1.4) & ~slab, 255, alpha); img[(R < rim + 1.4) & ~slab] = (6, 5, 12)
full = np.dstack([img, alpha]).astype("uint8")
Image.fromarray(full, "RGBA").resize((S * SCALE, S * SCALE), Image.NEAREST).save(out, "WEBP", lossless=True)
