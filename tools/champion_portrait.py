"""Paint the Stoic Champion behind his golden shield in the arena of Estark (public/champion.webp).  py tools/champion_portrait.py [output]"""
from portrait_kit import *

STEEL = ramp("141428", "34344c", "646478", "9c9ca8", "d0d0cc", "fbf8ea")
GOLD = ramp("34180c", "70401a", "b07420", "e4ac38", "ffdc70", "fff6c4")
DARK = ramp("0c0a18", "1a162c", "2c2644", "443c60", "645880")
IRON = ramp("100e1c", "2a2430", "4c4044", "74625a", "a08c74", "d0bc98")
SAND = ramp("6c4c3c", "987050", "c49c68", "e8c890", "fcecbc")
WOOD = ramp("180c14", "3c2018", "6c4024", "9c6a34", "cc9c58")

# the crowd under a pale sky, the wall with its golden signs, the sand
fill(np.ones((H, W), bool), ramp("d8c08c", "f0dca8", "fcf4d0"), Y / 14)
stands = Y > 7 + 5 * np.sin(X / 61 + 0.4); fill(stands, ramp("2c2440", "483c58", "685870"), 0.8 - Y / 90)
rng = np.random.default_rng(4)
for row in range(12):
    for x in range(-2, W, 4):
        cx, cy = x + (row % 2) * 2 + rng.integers(0, 2), 12 + row * 4.4 + 4 * np.sin(x / 61 + 0.4)
        tone = [(212, 172, 124), (168, 116, 92), (120, 84, 92), (232, 208, 164)][rng.integers(0, 4)]
        flat(ell(cx, cy, 1.2, 1.2), tone); flat(ell(cx, cy + 2.2, 1.6, 1.1), [(148, 52, 56), (72, 84, 148), (92, 116, 84), (148, 112, 60), (84, 60, 100)][rng.integers(0, 5)])
for x in (22, 101, 182): shape((np.abs(X - x) < 2) & (Y < 64), SAND, 0.75 - (X - x) / 8 - Y / 160)
for x, c in ((22, "b02c30"), (182, "2c60b4")):
    shape(poly([(x + 2, 6), (x + 16, 9), (x + 2, 17)]), ramp("2c0a18", c, "fcd078"), 0.62 - (X - x) / 50)
wall = Y > 64 + 3 * np.sin(X / 60); shape(wall, DARK, 0.62 - (Y - 64) / 70)
for x0 in (4, 70, 150):
    for k, (dx, dy, w, h) in enumerate(((0, 0, 14, 3), (0, 0, 3, 16), (8, 7, 3, 16), (0, 20, 11, 3), (18, 0, 3, 23), (18, 10, 12, 3), (27, 0, 3, 13), (24, 20, 6, 3))):
        fill((X >= x0 + dx) & (X < x0 + dx + w) & (Y >= 72 + dy) & (Y < 72 + dy + h), GOLD, 0.52 - dy / 80)
sand = Y > 104 + 2 * np.sin(X / 33); shape(sand, SAND, 0.88 - (Y - 104) / 50 + 0.1 * np.sin(X * 0.7 + Y))

# the great hammer, held upright
shape(stroke([(38, 118), (52, 26)], 2.6), WOOD, 0.8 - (X - 34) / 40)
for t in range(6): flat(stroke([(38.4 + t * 1.1, 112 - t * 7), (43.4 + t * 1.1, 109 - t * 7)], 0.6), tuple(GOLD[2]))
head = poly([(20, 20), (44, 14), (47, 40), (25, 48), (14, 54)]); shape(head, IRON, 0.75 - (Y - 14) / 60 + 0.1 * np.sin(Y))
shape(poly([(14, 20), (24, 14), (28, 48), (12, 58)]), DARK, 0.85 - (X - 10) / 34)
shape(poly([(44, 12), (59, 14), (61, 38), (47, 42)]), IRON, 0.62 - (X - 44) / 50); shape(poly([(59, 21), (72, 17), (69, 25), (74, 31), (60, 32)]), STEEL, 0.7 - (Y - 16) / 40)
shape(ell(52, 11, 4, 5), GOLD, lit(52, 11, 4, 5, 0.7)); flat(stroke([(27, 25), (43, 21)], 0.6), tuple(IRON[5]))

# armour: legs, body, shoulder, the arm with the hammer
shape(poly([(56, 128), (62, 104), (84, 100), (90, 128)]), STEEL, 0.75 - (X - 56) / 60 + 0.14 * ((Y - X * 0.2) % 11 < 2))
body = poly([(62, 128), (64, 88), (76, 72), (112, 72), (124, 90), (126, 128)]); shape(body, STEEL, 0.72 - (X - 62) / 100 - (Y - 72) / 170)
for y in (96, 106, 116): flat(body & (np.abs(Y - y - (X - 92) ** 2 / 190) < 0.9), tuple(GOLD[3])); flat(body & (np.abs(Y - y - 1.6 - (X - 92) ** 2 / 190) < 0.6), INK)
shape(poly([(86, 78), (98, 78), (100, 128), (84, 128)]), GOLD, 0.55 - (X - 84) / 40 - (Y - 78) / 160); flat(ell(92, 92, 3, 3), tuple(STEEL[5]))
arm = stroke([(70, 86), (56, 96), (45, 78)], 7); shape(arm, STEEL, 0.75 - (Y - 70) / 60 + 0.12 * np.sin((X + Y) / 2.6))
for x, y in ((56, 96), (50, 87)): shape(ell(x, y, 8, 4.4), GOLD, lit(x, y, 8, 5, 0.6))
fist = ell(43.5, 73, 8, 7); shape(fist, GOLD, lit(42, 71, 9, 8, 0.6, 0.5))
for k in range(4): shape(stroke([(38, 68.5 + k * 3.4), (48, 67.6 + k * 3.4)], 1.6), GOLD, 0.8 - k * 0.1 - (X - 36) / 40)
for k in (2, 1, 0):
    m = ell(70 - k * 3.4, 75 + k * 6, 16 - k, 11); shape(m, STEEL, lit(68 - k * 3, 73 + k * 6, 17, 12, 0.55, 0.6)); flat(m & ~ell(70 - k * 3.4, 74 + k * 6, 14.6 - k, 9.6), tuple(GOLD[3]))

# the helmet: smooth white steel, a T of darkness, calm eyes
neck = poly([(82, 62), (104, 62), (108, 76), (78, 76)]); shape(neck, DARK, 0.5 - (X - 78) / 80)
helm = ell(93, 44, 19, 24) | poly([(74.5, 46), (111.5, 46), (108, 68), (98, 76), (88, 76), (78, 68)]); shape(helm, STEEL, lit(88, 40, 23, 34, 0.6, 0.55))
slit = poly([(77.5, 46), (108.5, 46), (107, 54), (97, 55.5), (95.5, 74), (90.5, 74), (89, 55.5), (79, 54)]); flat(grow(slit), tuple(GOLD[3])); flat(slit, INK)
for x in (84.5, 101.5):
    flat(ell(x, 50.4, 4.4, 2.5), (150, 104, 82)); flat(ell(x, 50.8, 3.2, 1.7), (250, 244, 226)); flat(ell(x + 0.6, 50.8, 1.4, 1.7), (70, 116, 156)); flat(ell(x + 0.7, 50.8, 0.6, 0.9), INK)
    flat(stroke([(x - 4.2, 48.4), (x + 4.2, 48.4)], 0.8), (96, 62, 54))
ridge = poly([(90.5, 45), (91, 18), (95, 18), (95.5, 45)]); shape(ridge, GOLD, 0.85 - (X - 90) / 12)
for s in (-1, 1):
    shape(poly([(93 + s * 16, 38), (93 + s * 27, 24), (93 + s * 25, 40), (93 + s * 19, 48)]), GOLD, (0.72 - 0.1 * s) * np.ones((H, W)))
    for y in (60, 65, 70): flat(stroke([(93 + s * 8, y), (93 + s * 11.5, y - 1.4)], 0.6), INK)

# the shield: a golden frame around polished dark steel. The game puts the player's own figure into the mirror (.mirror in style.css)
def spike(pts): shape(poly(pts), GOLD, 0.75 - (X - 118) / 130 - (Y - 20) / 260)
spike([(140, 34), (147, 6), (153, 34)]); spike([(118, 46), (112, 22), (132, 36)]); spike([(162, 36), (182, 22), (176, 46)])
frame = ell(147, 74, 35, 45); shape(frame, GOLD, lit(138, 60, 40, 52, 0.52, 0.55))
glass = ell(147, 74, 26, 36); flat(grow(glass), INK); fill(glass, ramp("1a162c", "2c2a4c", "484a74", "6c74a0"), 0.85 - (Y - 40) / 90 - (X - 120) / 160)
flat(glass & (Y > 92), tuple(SAND[1])); fill(glass & (Y > 92), SAND, 0.42 - (Y - 92) / 60)
for x, y in ((147, 33), (147, 115), (117, 74), (177, 74)): shape(ell(x, y, 5, 5), GOLD, lit(x, y, 5, 5, 0.7)); flat(ell(x, y, 1.8, 1.8), (176, 44, 48))
for a in np.arange(0.35, 6.2, 0.52): flat(ell(147 + 30.6 * np.sin(a), 74 - 40.6 * np.cos(a), 0.9, 0.9), tuple(GOLD[5]))
spark(130, 42); spark(166, 92, (255, 255, 240)); spark(54, 12)
save("champion.webp")
