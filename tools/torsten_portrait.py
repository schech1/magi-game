"""Paint Torsten von Ursus beside his ballista in Benalia (public/torsten.webp).  py tools/torsten_portrait.py [output]"""
from portrait_kit import *

SKIN = ramp("331a20", "5c3028", "8a4e3a", "bc7a52", "e0a878", "f8d0a0")
STEEL = ramp("101624", "28323e", "4c5a62", "7c8c90", "b4c4bc", "eef6e4")
HELM = ramp("0e1418", "1e2c28", "3a4c40", "62785c", "98ac80", "dce8b4")
RED = ramp("2c0a18", "5c1424", "982430", "cc3a34", "f0644c", "ffa07c")
HAIR = ramp("0c0a14", "1a1620", "2e2630", "4c3e44", "74605c")
WING = ramp("5a5c74", "8c90a4", "bcc0c8", "e2e4e0", "fbfbf0", "ffffff")
WOOD = ramp("14101e", "2e1c22", "54321e", "82542c", "b07c44", "dcae6c")
GOLD = ramp("3c2418", "74461e", "b07a2a", "e0b044", "ffdc7c", "fff4c0")
STONE = ramp("3a3a50", "646478", "9494a0", "c4c4bc", "ece8d4", "fffcec")
TEAL = ramp("141c30", "20304c", "344c6c", "54749c")

# the green and yellow evening of his card
fill(np.ones((H, W), bool), ramp("2c6a54", "4c9058", "88b45c", "c8cc68", "f4e47c", "fff2a4"), Y / 96)
for y, x, w in ((13, 40, 34), (17, 150, 40), (27, 24, 26), (31, 168, 24)):
    flat((np.abs(Y - y) < 1.1) & (np.abs(X - x) < w) & (DITHER > -0.15), (64, 124, 88))
for x, y, s in ((58, 20, 3), (132, 12, 4), (146, 24, 2.4), (44, 34, 2.4)):       # crows
    flat(stroke([(x - 2 * s, y - s * 0.5), (x - s * 0.7, y - s * 0.9), (x, y), (x + s * 0.7, y - s * 0.9), (x + 2 * s, y - s * 0.5)], 0.6), (28, 26, 40))

# white walls of Benalia
def tower(x, w, top, d=0.0):
    m = (np.abs(X - x) < w) & (Y > top); shape(m, STONE, 0.72 - d - (X - x) / (w * 3.2) - (Y - top) / 300)
    for k in range(-1, 2): shape((np.abs(X - x - k * w * 0.86) < w * 0.26) & (Y > top - 5) & (Y < top + 1), STONE, 0.8 - d - k * 0.16)
    flat((np.abs(X - x) < w) & (np.abs(Y - top - 5) < 0.7), tuple(STONE[2])); flat(ell(x, top + 15, 1.6, 4), tuple(TEAL[0]))
def flag(x, top):
    flat(stroke([(x, top), (x, top - 16)], 0.6), INK); shape(poly([(x + 1, top - 16), (x + 13, top - 13), (x + 1, top - 8)]), RED, 0.8 - (X - x) / 26)
wall = Y > 74; shape(wall, STONE, 0.62 - (Y - 74) / 130); flat(wall & ((Y - 74) % 8 == 7), tuple(STONE[2])); flat(wall & ((X + ((Y - 74) // 8 % 2) * 9) % 18 < 1), tuple(STONE[2]))
for x in range(4, W, 14): shape((np.abs(X - x) < 4) & (Y > 68) & (Y < 75), STONE, np.full((H, W), 0.72))
tower(19, 13, 44); tower(174, 12, 38, 0.12); flag(19, 39); flag(174, 33)
grass = Y > 112 + 2 * np.sin(X * 1.3); fill(grass, ramp("142c2c", "28502e", "4c7c34", "7ca444"), 0.8 - (Y - 110) / 26 + 0.12 * np.sin(X * 2.1))

# the ballista on the right, loaded and pointing at the sky
def beam(pts, w, cols=WOOD, d=0.0): shape(stroke(pts, w), cols, 0.75 - d - (Y - 60) / 160 + 0.1 * np.sin(X * 0.9 + Y * 0.7))
beam([(150, 128), (158, 101)], 3, d=0.12); beam([(178, 128), (164, 101)], 3, d=0.22)
bow = [(133, 91), (137, 76), (149, 66), (164, 66), (178, 74), (184, 88)]
flat(stroke([(133, 91), (164, 103), (184, 88)], 0.6), (236, 226, 190))
beam(bow, 2.4, STEEL)
beam([(170, 113), (151, 57)], 4.2); flat(stroke([(169, 111), (151, 58)], 0.8), tuple(WOOD[1]))
beam([(165, 100), (147, 45)], 1.1, STEEL)
shape(poly([(143, 34), (152.5, 45), (149, 47), (146, 49), (143, 50)]), STEEL, 0.95 - (X - 142) / 16)
shape(ell(158, 80, 4, 4), GOLD, lit(158, 80, 4, 4, 0.7)); wheel = ell(168, 106, 6.5, 6.5) & ~ell(168, 106, 3.6, 3.6); shape(wheel, GOLD, lit(168, 106, 7, 7, 0.62))
for a in range(0, 180, 45):
    c, s = np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a)); flat(stroke([(168 - 8 * c, 106 - 8 * s), (168 + 8 * c, 106 + 8 * s)], 0.6), tuple(GOLD[4]))

# the wings of the helmet
for s in (-1, 1):
    d = 0 if s < 0 else 0.13
    for k in range(7, -1, -1):
        a = 0.10 + k * 0.155; r = 45 - k * 4.2
        x0, y0 = 88 + s * 19, 45 + k * 1.3
        x1, y1 = x0 + s * r * np.sin(a) * 1.02, y0 - r * np.cos(a)
        n = np.array((y1 - y0, x0 - x1)) / np.hypot(x1 - x0, y1 - y0) * 3.6; mx, my = x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.62
        m = poly([(x0, y0 + 3), (mx + n[0], my + n[1]), (x1, y1), (mx - n[0], my - n[1])])
        shape(m, WING, 0.78 - d - k * 0.045 - (Y - y1) / 190 + 0.16 * ((X - x0) * n[0] + (Y - y0) * n[1]) * (-s) / 22)
        flat(stroke([(x0, y0), (x0 + (x1 - x0) * 0.8, y0 + (y1 - y0) * 0.8)], 0.35), tuple(WING[2 if s < 0 else 1]))

# red tunic, grey collar, steel shoulders
body = poly([(40, 128), (46, 106), (62, 97), (80, 92), (98, 92), (116, 97), (130, 106), (136, 128)])
shape(body, RED, 0.66 - (X - 50) / 170 - (Y - 92) / 170 + 0.11 * np.sin((X - 88) / 4.4) * np.clip((Y - 98) / 16, 0, 1))
belt = body & (Y > 121); fill(belt, HAIR, 0.5 - (X - 60) / 200)
for x in range(56, 126, 7): flat(ell(x, 124.5, 1.3, 1.3), tuple(STEEL[4]))
neck = poly([(76, 76), (100, 76), (104, 94), (88, 100), (72, 94)]); shape(neck, SKIN, 0.38 - (X - 76) / 90)
scarf = ell(88, 92, 21, 9.5) & ~ell(88, 84, 13, 8); shape(scarf, TEAL, 0.7 - (X - 68) / 70 + 0.2 * np.sin(X / 2.2 + Y))
for x, s, d in ((45, -1, 0), (131, 1, 0.16)):
    for k in (2, 1, 0):
        m = ell(x + s * k * 3.2, 107 + k * 8.5, 14.5 - k, 11.5); shape(m, STEEL, lit(x + s * k * 3.2, 106 + k * 8.5, 15, 12, 0.5 - d, 0.6))
    for a in (-0.7, 0, 0.7): flat(ell(x + 9.5 * np.sin(a), 106 - 7 * np.cos(a), 1, 1), tuple(STEEL[5]))

# head: jaw, face, helmet with crest and nose guard
shape(poly([(69, 46), (107, 46), (107, 68), (99, 83), (88, 87), (77, 83), (69, 68)]), SKIN, lit(85, 58, 25, 32, 0.6, 0.55))
flat(ell(74, 69, 3, 5) & (DITHER > 0), tuple(SKIN[2])); flat(ell(102, 69, 4, 6) & (DITHER > -0.1), tuple(SKIN[1]))
stub = poly([(71, 68), (105, 68), (99, 83), (88, 87), (77, 83)]) & (DITHER > 0.05); flat(stub, tuple(SKIN[1]))
flat(ell(88, 76, 8.5, 3.4), INK); teeth = ell(88, 75.6, 7.2, 2.1); fill(teeth, WING, 0.95 - (X - 80) / 40); flat(teeth & ((X - 80) % 4 < 0.9), tuple(WING[1]))
flat(ell(88, 81.6, 5, 0.9), tuple(SKIN[1]))
stache = poly([(88, 69), (80, 69.5), (72, 75), (69, 82), (76, 78.5), (83, 75), (88, 73.6), (93, 75), (100, 78.5), (107, 82), (104, 75), (96, 69.5)])
shape(stache, HAIR, 0.75 - (X - 70) / 70 + 0.2 * np.sin(X * 1.6 + Y))
eyes(57, 79, 97, (62, 96, 60), SKIN, (0.6, 0.6))
nose = poly([(85.5, 52), (90.5, 52), (94.5, 66), (91, 69), (84.5, 69), (81.5, 66)]); fill(nose, SKIN, lit(85.5, 60, 9, 13, 0.75, 0.5)); flat((Y >= 68.4) & (Y < 69.4) & (np.abs(X - 88) < 5), tuple(SKIN[1]))
for pts in ([(72, 53.5), (78, 51), (84.5, 54)], [(91.5, 54), (98, 51), (104, 53.5)]): flat(stroke(pts, 1.5), tuple(HAIR[1]))
dome = (ell(88, 45, 23.5, 27) & (Y < 48.5)) | poly([(64.5, 46), (71, 46), (72, 71), (67, 66)]) | poly([(105, 46), (111.5, 46), (109, 66), (104, 71)])
shape(dome, HELM, lit(82, 38, 30, 34, 0.55, 0.62))
rim = dome & (Y > 44); fill(rim, HELM, 0.85 - (X - 64) / 70); flat(dome & (np.abs(Y - 44) < 0.7), INK)
for x in range(68, 110, 6): flat(ell(x, 46.6, 0.9, 0.9), tuple(HELM[5]))
crest = poly([(84.5, 48), (85.5, 20), (88, 8), (90.5, 20), (91.5, 48), (88, 55)]); shape(crest, RED, 0.85 - (X - 84) / 11)
flat(stroke([(87, 22), (86.6, 44)], 0.4), tuple(RED[5]))
for s in (-1, 1): x = 88 + s * 21; shape(ell(x, 47, 4, 4), GOLD, lit(x, 47, 4, 4, 0.68)); flat(ell(x, 47, 1.2, 1.2), tuple(GOLD[1]))

# a gauntlet pats the war machine
arm = stroke([(134, 128), (141, 112)], 7); shape(arm, STEEL, 0.62 - (X - 132) / 34 - 0.16 * ((X * 0.45 - Y) % 7 < 1.2))
hand = ell(147, 105, 7.6, 6.6); shape(hand, STEEL, lit(146, 104, 8, 7, 0.62, 0.5))
for k in range(4): f = stroke([(149 + k * 1.5, 100.5 + k * 3.6), (157.5 + k * 1.2, 100 + k * 3.6)], 1.7); shape(f, STEEL, 0.85 - k * 0.09 - (X - 148) / 40)
spark(146, 36); spark(74, 30, (255, 255, 240)); spark(38, 99, (255, 255, 240))
save("torsten.webp")
