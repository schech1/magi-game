"""Paint the four keepers of Kookus around the empty place of their lamp (public/keepers.webp).  py tools/keepers_portrait.py [output]"""
from portrait_kit import *

rng = np.random.default_rng(3)
SKIN = ramp("1c1418", "443028", "7c5a40", "b48c60", "dcc08c", "f8ecc4")
HORN = ramp("3c0c14", "8c1c1c", "d04024", "f49438", "ffe07c")
CAP = ramp("14141c", "343440", "646470", "a0a0a0", "e0dcc8")
LEATHER = ramp("180c10", "40201c", "703c24", "a46834", "d49c54")
FIRE = ramp("5c1010", "b02c10", "ec6414", "ffb028", "fff080", "ffffe0")
STONE = ramp("100c18", "2a2230", "4c3e48", "7c6860", "b09880", "dccca8")
GOLD = ramp("4c2410", "905018", "d09030", "ffd05c", "fff4bc")

# a black cave, the glow comes from below
fill(np.ones((H, W), bool), ramp("08060e", "180c18", "341418", "682418", "a84418"), (Y - 10) / 150 + 0.1 * np.sin(X / 13) + 0.06 * np.sin(X / 4 + Y / 7))
for x, h in ((6, 26), (30, 14), (58, 22), (90, 12), (124, 20), (150, 13), (180, 28)): shape(poly([(x - 9, 0), (x + 9, 0), (x + 1, h)]), STONE, 0.34 - (X - x) / 40 + Y / 90)
def flames(base, height, seed, cols):
    r = np.random.default_rng(seed); top = np.full(W, float(base))
    for x in range(-4, W + 6, 7):
        h = height * (0.5 + r.random()); s = 3 + 2.4 * r.random(); lean = r.uniform(-2, 2)
        for k in range(W): top[k] = min(top[k], base - h * max(0, 1 - abs(k - x - lean) / s) ** 0.8)
    m = Y > top[X.astype(int)]; fill(m, cols, 0.25 + (Y - top[X.astype(int)]) / 34); return m
flames(104, 26, 2, ramp("401014", "7c1c14", "b83c18", "e06c20"))

def goblin(cx, cy, s, look, mouth, horn=1.0):
    """Head with the horned cap of the keepers. look: -1 left, 1 right."""
    for side in (-1, 1):       # ears first, then the horns above them
        shape(poly([(cx + side * 9 * s, cy - 1), (cx + side * 23 * s, cy - 7 * s), (cx + side * 9 * s, cy + 6 * s)][::side]), SKIN, np.full((H, W), 0.55 - 0.12 * side))
        pts = [(cx + side * (7 + 15 * t) * s, cy - (10 + 17 * t ** 1.5 * horn) * s) for t in np.linspace(0, 1, 8)]
        m = np.zeros((H, W), bool)
        for t, (a, b) in zip(np.linspace(1, 0.15, 7), zip(pts, pts[1:])): m |= stroke([a, b], 3.4 * s * t)
        shape(m, HORN, 0.2 + (cy - 6 * s - Y) / (26 * s) + 0.12 * np.sin(Y * 1.6))
    face = ell(cx, cy, 11.5 * s, 11 * s) | ell(cx + look * 2 * s, cy + 7 * s, 9 * s, 7 * s); shape(face, SKIN, lit(cx - 2, cy + 1, 14 * s, 16 * s, 0.55, 0.45) + (Y - cy) / 90)
    cap = ell(cx, cy - 7 * s, 11.5 * s, 7 * s) & (Y < cy - 4 * s); shape(cap, CAP, lit(cx, cy - 7 * s, 12 * s, 8 * s, 0.6))
    for k in (0, 1): flat(face & (np.abs(Y - cy + (3 - k * 1.9) * s - 0.6 * np.sin(X / 2)) < 0.5) & (np.abs(X - cx) < 8 * s), tuple(SKIN[2]))
    for side in (-1, 1):
        ex, ey = cx + (side * 4.6 + look * 1.6) * s, cy + 1.4 * s
        flat(ell(ex, ey, 3.5 * s, 2.8 * s), INK); flat(ell(ex, ey, 2.6 * s, 2 * s), (255, 238, 140)); flat(ell(ex + look * 1.1 * s, ey + 0.2, 1.1 * s, 1.4 * s), INK)
        flat(stroke([(ex - side * 3.4 * s, ey - 1.3 * s), (ex + side * 3.6 * s, ey - 3.4 * s)], 0.9), tuple(SKIN[0]))
    if mouth == "grin":
        g = poly([(cx + look * 2 * s - 7 * s, cy + 8 * s), (cx + look * 2 * s + 7 * s, cy + 8 * s), (cx + look * 2 * s + 4 * s, cy + 12 * s), (cx + look * 2 * s - 4 * s, cy + 12 * s)]); flat(grow(g), INK); flat(g, (250, 240, 200)); flat(g & ((X - cx).astype(int) % 3 == 0), (110, 70, 50))
    elif mouth == "o": flat(ell(cx + look * 2 * s, cy + 10 * s, 3 * s, 2.8 * s), INK); flat(ell(cx + look * 2 * s, cy + 11 * s, 1.8 * s, 1.2 * s), (180, 60, 60))
    else: flat(stroke([(cx + look * 2 * s - 5 * s, cy + 11 * s), (cx + look * 2 * s, cy + 9 * s), (cx + look * 2 * s + 5 * s, cy + 11 * s)], 0.8), INK)
    nose = poly([(cx + (look * 2 - 1.6) * s, cy + 1.5 * s), (cx + (look * 2 + 1.6) * s, cy + 1.5 * s), (cx + (look * 5 + 2) * s, cy + 7.6 * s), (cx + (look * 5 - 2) * s, cy + 7.6 * s)]); shape(nose, HORN, 0.62 - (X - cx) / 60)
def body(cx, cy, w):
    """Bare, wiry shoulders in an open leather vest."""
    m = ell(cx, cy + w * 0.62, w, w * 0.72) | (np.abs(X - cx) < w * (0.92 - (Y - cy) / 260)) & (Y > cy + w * 0.6); shape(m, SKIN, lit(cx - 2, cy + w, w * 1.3, w * 1.6, 0.4, 0.45))
    for s in (-1, 1):
        vest = m & ((X - cx) * s > 3 + (Y - cy) * 0.12) & ((X - cx) * s < w * 0.8); flat(grow(vest) & m, INK); fill(vest, LEATHER, 0.5 - s * 0.12 - (X - cx) / (w * 5) + (Y - cy) / 220)
        for y in range(int(cy + w * 0.5), 124, 9): flat(ell(cx + s * (6 + (y - cy) * 0.12), y, 1, 1), tuple(GOLD[3]))
    flat(m & (np.abs(X - cx) < 3) & ((Y - cy - w * 0.6) % 6 < 0.9), tuple(SKIN[1]))
def arm(pts, w=3.2): shape(stroke(pts, w), SKIN, 0.62 + (pts[0][1] - Y) / 160 - (X - pts[0][0]) / 160); shape(ell(*pts[-1], w + 1.4, w + 1.2), SKIN, lit(*pts[-1], w + 2, w + 2, 0.65))

# two at the back
body(64, 62, 14); goblin(64, 48, 0.86, 1, "sad", 0.9)
body(128, 60, 14); goblin(128, 46, 0.86, -1, "o", 1.1)
# the pedestal with a cushion, above it only the memory of a lamp
shape(poly([(76, 128), (80, 98), (112, 98), (116, 128)]), STONE, 0.7 - (X - 76) / 60); shape((np.abs(X - 96) < 21) & (np.abs(Y - 97) < 3.2), STONE, 0.95 - (X - 76) / 80)
shape(ell(96, 91, 17, 4.6), ramp("300c24", "6c1c40", "b03c58", "ec8078"), lit(94, 89, 19, 7, 0.6))
for x in (79, 113): shape(ell(x, 92, 1.8, 1.8), GOLD, np.full((H, W), 0.8))
glow(96, 76, 24, 15, (24, 70, 76))
bowl = ell(95, 74, 11, 5.5) & (Y > 72); spout = poly([(102, 73), (110, 71), (115, 66), (118, 68), (112, 76), (102, 79)]); ring = ell(81, 74, 5.5, 5) & ~ell(81, 74, 3.2, 2.8)
lamp = bowl | spout | ring | poly([(92, 78), (98, 78), (101, 85), (89, 85)]) | ell(95, 72, 8, 3) | ell(95, 67.5, 1.8, 2)
flat(grow(lamp), (90, 200, 210)); flat(lamp, (24, 44, 62)); flat(lamp & ((X + Y).astype(int) % 4 == 0), (52, 116, 134))
# two in front, one of them with the staff
body(30, 86, 21); goblin(31, 66, 1.15, 1, "grin", 1.05)
arm([(44, 98), (56, 104), (68, 94)])
body(163, 86, 21)
shape(stroke([(182, 126), (173, 40)], 1.9), LEATHER, 0.85 - (X - 172) / 16); shape(poly([(168, 40), (173, 24), (179, 39), (174, 45)]), STONE, 0.9 - (X - 168) / 16)
goblin(159, 66, 1.15, -1, "grin", 0.95); arm([(172, 98), (182, 104), (179, 88)]); arm([(146, 98), (134, 105), (124, 95)])
flames(128, 15, 7, FIRE); glow(96, 132, 110, 24, (90, 34, 6))
for x, y in ((14, 104), (52, 84), (143, 88), (186, 98), (108, 58), (84, 60)): spark(x, y, (255, 180, 70))
save("keepers.webp")
