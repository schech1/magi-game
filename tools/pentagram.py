"""Paint the two carved slabs: the black market (public/pentagram.webp) and the rune circle in its hall (public/runes.webp).

Needs Pillow and numpy:  py tools/pentagram.py
"""
from pathlib import Path
import numpy as np
from PIL import Image

PUBLIC = Path(__file__).resolve().parent.parent / "public"
S, SCALE = 144, 4
Y, X = np.mgrid[0:S, 0:S].astype(float)
D = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47, (S // 4, S // 4))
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

def slab_image(STONE, FIRE, spill_light, crystal):
    rng = np.random.default_rng(13)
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
    img = np.clip(img + spill[..., None] * np.array(spill_light), 0, 255)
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
    if crystal:
        glow = np.exp(-(((X - C) / 17) ** 2 + ((Y - C) / 20) ** 2))
        img = np.clip(img + glow[..., None] * np.array([30, 90, 120]), 0, 255)
        gem = np.abs(X - C) / 8.5 + np.abs(Y - C) / 14
        img[gem < 1.2] = STONE[0]
        img[gem < 1] = tone(FIRE, 0.86 - (X - C) / 22 - (Y - C) / 40)[gem < 1]
        img[(gem < 1) & (np.abs(X - C + 1.5) < 0.8)] = FIRE[4]
    else:           # a watching eye
        eye = ((X - C) / 11) ** 2 + ((Y - C) / 5.5) ** 2
        img[(eye < 1.35)] = STONE[0]
        img[eye < 1] = tone(FIRE, 0.9 - 0.7 * eye)[eye < 1]
        img[(np.abs(X - C) / 2 + np.abs(Y - C) / 5.2) < 1] = (10, 4, 14)
    alpha = np.where(slab, 255, 0)
    alpha = np.where((R < rim + 1.4) & ~slab, 255, alpha); img[(R < rim + 1.4) & ~slab] = (6, 5, 12)
    return np.dstack([img, alpha])

def save(pixels, name):
    h, w = pixels.shape[:2]
    Image.fromarray(np.clip(pixels, 0, 255).astype("uint8")).resize((w * SCALE, h * SCALE), Image.NEAREST).save(PUBLIC / name, "WEBP", lossless=True)

BLUE = ramp("0a0e20", "161d38", "26315a", "3a4a7c", "5a6ea4", "8a9ccc")
ARCANE = ramp("06203c", "10548c", "2c9cd4", "7ce0f4", "f0ffff")

def hall():
    """The slab on the floor of the academy's library: shelves, a tall window and candles."""
    W, H = 176, 204
    y, x = np.mgrid[0:H, 0:W].astype(float)
    d = np.tile(D[:4, :4], (H // 4, W // 4))
    r = np.random.default_rng(3)
    pic = np.zeros((H, W, 3))
    def paint(mask, cols, light):
        n = len(cols) - 1
        pic[mask] = cols[np.clip(np.round(np.clip(light, 0, 1) * n + d * 0.8), 0, n).astype(int)][mask]
    WALL, WOOD = ramp("0a0c1c", "141a34", "222c50", "34426e"), ramp("140c14", "2c1a1c", "4a2c24", "6e4630", "946444")
    FLOOR = ramp("0a0e1e", "141c34", "202c4c", "304068", "48608c")
    paint(np.ones((H, W), bool), WALL, 0.45 - y / 300 + 0 * x)
    floor = y > 58
    persp = (x - W / 2) / (y - 30 + 1e-6)
    joints = (np.abs((persp * 9) % 1 - 0.5) > 0.46) | (np.abs((900 / (y - 40 + 1e-6)) % 3 - 1.5) > 1.38)
    paint(floor, FLOOR, np.where(joints, 0.15, 0.42 + 0.12 * np.sin(np.floor(persp * 9 + 0.5) * 7.3)) + (y - 58) / 700)
    books = [ramp(a, b, c) for a, b, c in (("3a1420", "7c2c38", "c05a54"), ("14304a", "2c6494", "6cb0d8"), ("1c3a28", "3c7450", "84bc84"), ("3c2c14", "8a6428", "dcb05c"), ("2c1c44", "5c408c", "a084d0"))]
    for x0, x1 in ((3, 57), (119, 173)):
        paint((x >= x0) & (x <= x1) & (y >= 4) & (y <= 62), WOOD, 0.55 - (x - x0) / 160)
        for top in (8, 26, 44):
            pic[(x > x0 + 2) & (x < x1 - 2) & (y >= top) & (y < top + 15)] = (10, 8, 16)
            at = x0 + 3
            while at < x1 - 5:
                w, h = int(r.integers(3, 6)), int(r.integers(9, 14))
                if r.random() > 0.12:
                    b = (x >= at) & (x < at + w) & (y >= top + 15 - h) & (y < top + 15)
                    paint(b, books[int(r.integers(5))], 0.8 - (x - at) / (w * 1.3))
                    pic[b & (np.abs(y - (top + 18 - h)) < 0.6)] = (236, 200, 120)
                at += w
    # the window: stars and the beam of the tower
    arch = (np.abs(x - 87.5) < 19) & (y < 56) & ((y > 22) | (np.hypot(x - 87.5, y - 22) < 19))
    frame = (np.abs(x - 87.5) < 23) & (y < 59) & ((y > 22) | (np.hypot(x - 87.5, y - 22) < 23))
    paint(frame, BLUE, 0.72 - (x - 64) / 80)
    paint(arch, ramp("0a1438", "142c64", "24589c", "54a0cc", "b8ecf4"), 0.12 + y / 90 + 0.5 * np.exp(-((y - 36 + (x - 87) * 0.4) / 5) ** 2))
    for sx, sy in ((78, 12), (95, 9), (86, 20), (99, 24), (75, 27), (91, 47), (81, 42)):
        pic[sy, sx] = (255, 255, 240)
    pic[arch & ((np.abs(x - 87.5) < 1) | (np.abs(y - 30) < 0.6))] = BLUE[1]
    glow = np.exp(-(((x - 87.5) / 80) ** 2 + ((y - 126) / 70) ** 2))
    pic = np.clip(pic + glow[..., None] * np.array([4, 34, 60]), 0, 255)
    for cx, cy in ((8, 84), (167, 84), (10, 178), (165, 178)):
        g = np.exp(-(((x - cx) / 15) ** 2 + ((y - cy + 8) / 15) ** 2))
        pic = np.clip(pic + g[..., None] * np.array([120, 70, 20]), 0, 255)
        pic[(np.abs(x - cx) < 3) & (y > cy - 4) & (y < cy + 8)] = (226, 214, 190)
        pic[(np.abs(x - cx - 2) < 1) & (y > cy - 4) & (y < cy + 8)] = (150, 136, 140)
        pic[((x - cx) / 1.8) ** 2 + ((y - cy + 8) / 3.6) ** 2 < 1] = (255, 206, 96)
        pic[cy - 7, cx] = (255, 255, 230)
    slab = slab_image(BLUE, ARCANE, [6, 62, 96], True)
    x0, y0 = 16, 58
    shade = ((x - 88) / 76) ** 2 + ((y - 134) / 74) ** 2 < 1
    pic[shade] *= 0.5
    a = slab[..., 3:] > 0
    pic[y0:y0 + S, x0:x0 + S] = np.where(a, slab[..., :3], pic[y0:y0 + S, x0:x0 + S])
    return pic

if __name__ == "__main__":
    save(slab_image(STONE, FIRE, [92, 8, 34], False), "pentagram.webp")
    save(hall(), "runes.webp")
