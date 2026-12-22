"""Paint the Reflecting Pool, the shrine in the middle of the land, into public/world.webp.

Needs Pillow and numpy:  py tools/pool_map.py [map] [output] [preview]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / "public" / "world.webp"
src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT
world = np.array(Image.open(src).convert("RGB"))
X0, Y0, P, W, H = 556, 760, 2, 132, 84
rng = np.random.default_rng(9)
Y, X = np.mgrid[0:H, 0:W].astype(float)
DITHER = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47, (H // 4, W // 4))
img = world[Y0:Y0 + H * P:P, X0:X0 + W * P:P].astype(float).copy()
INK = (14, 16, 28)

def ramp(*cols):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in cols], float)
GRASS = ramp("142c30", "1c3c3a", "28513f", "3c6644", "5f8852")
STONE = ramp("23253a", "43455c", "6a6c80", "9698a4", "c8c8c8", "eeeade")
WATER = ramp("0a1838", "123064", "1f5a94", "3f94c0", "8ad8e8", "e4ffff")
PATH = ramp("6a5a4c", "8c7860", "ac9474", "ccb890")
GEMS = {"W": (255, 246, 200), "U": (90, 180, 255), "B": (190, 120, 255), "R": (255, 110, 70), "G": (110, 235, 120)}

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
noise = rng.random((H // 4 + 2, W // 4 + 2))
gx, gy = X / 4, Y / 4
ix, iy = gx.astype(int), gy.astype(int); fx, fy = gx - ix, gy - iy
N = (noise[iy, ix] * (1 - fx) + noise[iy, ix + 1] * fx) * (1 - fy) + (noise[iy + 1, ix] * (1 - fx) + noise[iy + 1, ix + 1] * fx) * fy

CX, CY = 62, 46
# a clearing in the forest, and a trail to the road in the east
edge = ell(CX, CY, 56, 33) + 0.5 * (N - 0.5)
clearing = edge < 1
flat((edge < 1.14) & ~clearing & (DITHER > -0.1), (14, 30, 34))
fill(clearing & ((edge < 0.88) | (DITHER > 0)), GRASS, 0.55 + 0.4 * (N - 0.5) - (X - CX) / 300)
trail = np.zeros((H, W), bool)
for t in np.linspace(0, 1, 90):
    trail |= ell(CX + 36 + 32 * t, CY + 8 + 9 * np.sin(t * 2.6), 3.2, 2) < 1
flat(grow(trail) & (DITHER > 0), (40, 62, 46))
fill(trail, PATH, 0.6 + 0.5 * (N - 0.5))
for x, y in rng.integers([16, 18], [110, 76], (46, 2)):      # flowers
    if clearing[y, x] and not trail[y, x]:
        img[y, x] = [(240, 236, 200), (190, 170, 240), (250, 210, 120)][(x + y) % 3]
# two broad steps, the rim and the water
for rx, ry, dy, base in ((41, 23, 4, 0.42), (35, 19, 1, 0.58), (30, 15.5, -1, 0.80)):
    ring = ell(CX, CY + dy, rx, ry) < 1
    side = (ell(CX, CY + dy + 3, rx, ry) < 1) & ~ring
    flat(grow(ring | side), INK)
    fill(side, STONE, 0.22 + 0.10 * (np.abs((np.arctan2(Y - CY, X - CX) * 9) % 1) < 0.2))
    fill(ring, STONE, base - (X - CX) / 190 - (Y - CY) / 160 + 0.22 * (N - 0.5))
    seams = np.abs((np.arctan2((Y - CY - dy) * rx / ry, X - CX) * 22 / (2 * np.pi)) % 1 - 0.5) < 0.05
    fill(ring & seams, STONE, 0.24)
water = ell(CX, CY - 1, 25, 12) < 1
flat(grow(water), INK)
fill(water, WATER, 0.34 + 0.16 * np.sin(Y * 1.5 + np.sin(X / 6) * 2) + 0.25 * (1 - ell(CX, CY - 1, 25, 12)))
# five colours lie on the water, the same way round as the regions on the ring
for i, col in enumerate(GEMS.values()):
    a = -np.pi / 2 + i * 2 * np.pi / 5
    x, y = CX + 15 * np.cos(a), CY - 1 + 6.5 * np.sin(a)
    halo = np.exp(-ell(x, y, 6.5, 3.4)) * water
    img[:] = img * (1 - 0.72 * halo[..., None]) + np.array(col) * 0.72 * halo[..., None]
    img[int(round(y)), int(round(x)) - 1:int(round(x)) + 2] = np.clip(np.array(col) + 60, 0, 255)
# five standing stones with a crystal each; back ones first
stones = []
for i, col in enumerate(GEMS.values()):
    a = -np.pi / 2 + i * 2 * np.pi / 5
    stones.append((CY + 25 * np.sin(a) + 4, CX + 43 * np.cos(a), col))
for y, x, col in sorted(stones, key=lambda s: s[0]):
    h = 19
    body = (np.abs(X - x) < 4.6 - (y - Y) * 0.06) & (Y <= y) & (Y > y - h + np.abs(X - x) * 0.7)
    shade = (ell(x + 3, y + 1, 9, 3) < 1) & ~body
    img[shade] *= 0.55
    flat(grow(body), INK)
    fill(body, STONE, 0.52 - (X - x) / 11 + 0.25 * (N - 0.5))
    glow = np.exp(-ell(x, y - 11, 9, 9)) * 0.75
    img[:] = np.clip(img + glow[..., None] * np.array(col) * 0.5, 0, 255)
    gem = np.abs(X - x) / 2.6 + np.abs(Y - (y - 11)) / 4.4 < 1
    flat(grow(gem), INK); flat(gem, col); img[int(y - 12), int(x)] = (255, 255, 255)
big = np.repeat(np.repeat(np.clip(img, 0, 255), P, 0), P, 1).astype("uint8")
before = world[Y0:Y0 + H * P:P, X0:X0 + W * P:P]
touched = np.repeat(np.repeat(np.abs(img - before).sum(2) > 3, P, 0), P, 1)
world[Y0:Y0 + H * P, X0:X0 + W * P] = np.where(touched[..., None], big, world[Y0:Y0 + H * P, X0:X0 + W * P])
Image.fromarray(world).save(out, "WEBP", quality=93)
if len(sys.argv) > 3:
    Image.fromarray(world[700:980, 480:900]).resize((1260, 840), Image.NEAREST).save(sys.argv[3])
