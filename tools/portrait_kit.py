"""Shared drawing helpers for the pixel portraits: 192 x 128 pixels, dithered ramps, light from the upper left.

Needs Pillow and numpy.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

W, H, SCALE = 192, 128, 4
Y, X = np.mgrid[0:H, 0:W].astype(float)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47
DITHER = np.tile(BAYER, (H // 4, W // 4))
img = np.zeros((H, W, 3))
INK = (14, 12, 26)

def ramp(*cols):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in cols], float)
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
def shape(mask, cols, light, soft=0.7):
    """A filled shape with a dark outline."""
    flat(grow(mask), INK)
    fill(mask, cols, light, soft)
def glow(cx, cy, rx, ry, col, power=1.0):
    h = np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)) * power
    img[:] = np.clip(img + h[..., None] * np.array(col, float), 0, 255)
def spark(x, y, col=(255, 226, 130)):
    img[y, x] = col
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= x + dx < W and 0 <= y + dy < H:
            img[y + dy, x + dx] = np.clip(img[y + dy, x + dx] * 0.5 + np.array(col) * 0.45, 0, 255)
def diamond(cx, cy, r, cols):
    m = np.abs(X - cx) / r + np.abs(Y - cy) / (r * 1.25) < 1
    shape(m, cols, 0.72 - (X - cx) / (r * 3) - (Y - cy) / (r * 4))
    flat(m & (np.abs(Y - cy + r * 0.35) < 0.6), tuple(cols[1])); img[int(cy - r * 0.6), int(cx - 1)] = (255, 255, 255)
def eyes(cy, left, right, iris, skin, lids=(0, 0)):
    for cx, lid in ((left, lids[0]), (right, lids[1])):
        flat(ell(cx, cy, 5.8, 4.2), tuple(skin[1]))
        e = ell(cx, cy + 0.8, 4.6, 2.9); flat(e, (240, 232, 216))
        flat(ell(cx, cy + 0.6, 2.2, 2.5) & e, iris); flat(ell(cx, cy + 0.6, 1.1, 1.4), INK)
        flat(e & (Y < cy - 1 + lid), tuple(skin[2])); flat(ell(cx, cy + 0.8, 5.2, 3.4) & (np.abs(Y - cy + 1.6 - lid) < 0.8), INK)
        img[int(cy), int(cx - 1)] = (255, 255, 255)
def save(name):
    v = 1 - 0.42 * np.clip(np.hypot((X - 96) / 120, (Y - 62) / 84) - 0.55, 0, 1)
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "public" / name
    pic = np.clip(img * v[..., None], 0, 255).astype("uint8")
    Image.fromarray(pic).resize((W * SCALE, H * SCALE), Image.NEAREST).save(out, lossless=True)
    print(out, out.stat().st_size // 1024, "KB")
