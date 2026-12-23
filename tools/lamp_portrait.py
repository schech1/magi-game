"""Paint the lamp Kookus left behind, with the next djinn already rising from it (public/lamp.webp),
and the same lamp when nobody lives in it any more (public/lamp-empty.webp).  py tools/lamp_portrait.py"""
from portrait_kit import *

SKIN = ramp("081838", "123c74", "1c6cac", "3ca4d8", "8cdcf4", "e0fcff")
SMOKE = ramp("0c1030", "1c2c5c", "2c5490", "4c8cc4", "90ccec")
STONE = ramp("100c18", "2a2230", "4c3e48", "7c6860", "b09880", "dccca8")
GOLD = ramp("4c2410", "905018", "d09030", "ffd05c", "fff4bc")
SILK = ramp("380c28", "7c1c44", "c03c5c", "f08478", "ffd0a0")

# the same cave, but the fires have burned down
fill(np.ones((H, W), bool), ramp("06060e", "0e0e1e", "181c34", "28304c", "48405c"), 0.12 + (Y - 10) / 210 + 0.1 * np.sin(X / 13) + 0.06 * np.sin(X / 4 + Y / 7))
for x, h in ((6, 30), (28, 15), (50, 24), (76, 10), (118, 12), (146, 22), (168, 14), (186, 32)): shape(poly([(x - 9, 0), (x + 9, 0), (x + 1, h)]), STONE, 0.3 - (X - x) / 40 + Y / 110)
def djinn():
    glow(100, 52, 62, 48, (14, 52, 96))

    # smoke winds up from the spout into the djinn
    for k, t in enumerate(np.linspace(0, 1, 40)):
        x = 128 - 30 * t + 30 * np.sin(t * 3.14); y = 83 - 14 * t - 7 * np.sin(t * 3.14); r = 2.5 + 15 * t ** 1.5
        m = ell(x, y, r, 2.6 + 6 * t); fill(m, SMOKE, 0.6 + 0.2 * t - (X - x) / (r * 4) + 0.12 * np.sin(X / 3 + Y / 2 + k))

    # shoulders and chest, crossed arms
    cx = 100
    for s in (-1, 1): shape(ell(cx + s * 25, 47, 11, 10), SKIN, lit(cx + s * 25, 47, 13, 12, 0.5 - 0.08 * s, 0.5))
    torso = poly([(cx - 27, 40), (cx + 27, 40), (cx + 19, 70), (cx + 11, 77), (cx - 11, 77), (cx - 19, 70)]); shape(torso, SKIN, 0.62 - (X - cx) / 80 - (Y - 44) / 110)
    flat(torso & (np.abs(X - cx) < 0.7) & (Y > 46), tuple(SKIN[1]))
    collar = ell(cx, 40, 17, 7) & (Y > 39); shape(collar, GOLD, 0.8 - (X - cx) / 45)
    for x in range(cx - 12, cx + 13, 6): flat(ell(x, 43.5 - abs(x - cx) / 9, 1.2, 1.2), (190, 40, 60))
    def arm(pts, w): shape(stroke(pts, w), SKIN, 0.66 - (X - pts[0][0]) / 130 + (pts[0][1] - Y) / 50)
    arm([(cx + 29, 49), (cx + 30, 60), (cx + 14, 63), (cx - 12, 58)], 5.2)
    arm([(cx - 29, 49), (cx - 30, 61), (cx - 14, 66), (cx + 13, 61)], 5.4)
    for x, y in ((cx + 24, 61), (cx - 24, 63)): shape(ell(x, y, 3.4, 6.6), GOLD, 0.8 - (X - x) / 10)
    for x, y in ((cx - 15, 57), (cx + 17, 60)):
        shape(ell(x, y, 5, 4.4), SKIN, lit(x, y, 6, 6, 0.7))
        for k in (-1.6, 0.8): flat(ell(x, y, 4.4, 3.8) & (np.abs(Y - y - k) < 0.4), tuple(SKIN[1]))

    # head: pointed ears, beard, a silk turban with a jewel
    for s in (-1, 1):
        shape(poly([(cx + s * 9, 20), (cx + s * 20, 13), (cx + s * 10, 28)][::s]), SKIN, np.full((H, W), 0.6 - 0.15 * s))
        shape(ell(cx + s * 12.5, 30, 2.6, 2.8) & ~ell(cx + s * 12.5, 30, 1.2, 1.3), GOLD, np.full((H, W), 0.8))
    face = ell(cx, 22, 11, 12) | ell(cx, 28, 8.5, 8); shape(face, SKIN, lit(cx - 2, 22, 14, 16, 0.55, 0.45))
    shape(poly([(cx - 8, 31), (cx + 8, 31), (cx + 3, 42), (cx, 46), (cx - 3, 42)]), ramp("040818", "0c1838", "1c3460", "34588c"), 0.5 - (X - cx) / 30)
    flat(stroke([(cx - 4, 31.5), (cx, 30.6), (cx + 5, 30.2)], 0.8), (210, 240, 250))
    for s in (-1, 1):
        flat(stroke([(cx + s * 8, 27.5), (cx + s * 4, 28.6), (cx + s * 1, 28)], 0.9), (12, 20, 48))
        flat(ell(cx + s * 4.8, 21.6, 3.3, 2.3), INK); flat(ell(cx + s * 4.8, 21.8, 2.4, 1.5), (255, 236, 130)); flat(ell(cx + s * 4.8, 21.8, 0.8, 1.3), (180, 60, 20))
        flat(stroke([(cx + s * 1.6, 19.6), (cx + s * 8.5, 17 - (s > 0) * 1.4)], 0.9), (8, 14, 38))
    shape(poly([(cx - 1.4, 21), (cx + 1.4, 21), (cx + 2.8, 27.4), (cx - 2.8, 27.4)]), SKIN, 0.78 - (X - cx) / 14)
    turban = ell(cx, 10.5, 14, 7.5) & (Y < 16.5); shape(turban, SILK, lit(cx, 9, 15, 10, 0.55) + 0.16 * np.sin((X - cx) / 2.6 + Y / 1.8))
    diamond(cx, 11, 3.2, ramp("5c3408", "d09030", "ffe07c", "ffffff"))

def stand():
    # the lamp on its cushion
    shape(poly([(66, 128), (72, 110), (120, 110), (126, 128)]), STONE, 0.72 - (X - 66) / 90); shape((np.abs(X - 96) < 30) & (np.abs(Y - 111) < 3), STONE, 0.95 - (X - 66) / 110)
    shape(ell(96, 105.5, 24, 5), ramp("300c24", "6c1c40", "b03c58", "ec8078"), lit(92, 103, 27, 8, 0.6))
    for x in (72, 120): shape(ell(x, 107, 2.2, 2.2), GOLD, np.full((H, W), 0.8))
    handle = ell(76, 91, 8, 7) & ~ell(76, 91, 5, 4.2); spout = poly([(104, 88), (116, 87), (124, 82), (130, 85), (122, 95), (104, 98)])
    shape(handle, GOLD, 0.7 - (X - 76) / 24); shape(poly([(90, 96), (102, 96), (107, 104), (85, 104)]), GOLD, 0.6 - (X - 96) / 30)
    shape(spout, GOLD, 0.75 - (Y - 82) / 26); bowl = ell(95, 90, 16, 8.5) & (Y > 86); shape(bowl, GOLD, lit(91, 88, 19, 11, 0.62, 0.55))
    shape(ell(95, 86, 12, 4), GOLD, lit(92, 84, 14, 6, 0.7)); shape(ell(95, 80.5, 2.2, 2.4), GOLD, np.full((H, W), 0.9))
    flat(bowl & (np.abs(Y - 91 - np.sin(X / 1.6)) < 0.6), tuple(GOLD[0]))
    # dust on the gold, except where a sleeve has already wiped it
    r = np.random.default_rng(5); flat(bowl & (r.random((H, W)) < 0.13) & (X > 92), (120, 104, 96))
    glow(90, 88, 16, 8, (50, 34, 4))

cave = img.copy()
djinn(); stand(); glow(128, 84, 12, 9, (40, 110, 150))
for x, y in ((52, 40), (150, 34), (62, 72), (142, 66), (84, 84), (158, 88), (40, 92)): spark(x, y, (150, 226, 255))
save("lamp.webp")
# once every djinn has moved out, only the lamp is left
img[:] = cave
glow(94, 84, 52, 40, (70, 44, 14)); stand()
for x, y in ((112, 78), (74, 80)): spark(x, y)
save("lamp-empty.webp")
