"""Paint Agatha at her soul cauldron in the moor (public/agatha.webp).  py tools/agatha_portrait.py [output]"""
from portrait_kit import *

rng = np.random.default_rng(11)
SKY = ramp("0a0818", "1a1030", "30194a", "4c2a66", "704484")
SKIN = ramp("4a2434", "8a4c50", "c4806c", "eab090", "fcd4b4", "fff0dc")
HAIR = ramp("1e0a14", "48121e", "80202a", "b83c32", "e06c44", "ffa868")
FELT = ramp("0c0a18", "1c1632", "30244e", "4c3a70", "705a94")
GOWN = ramp("120c24", "2a1444", "482066", "6e3490", "9c5cb8")
GOLD = ramp("3c2418", "74461e", "b07a2a", "e0b044", "ffdc7c", "fff4c0")
IRON = ramp("08080e", "16161f", "282a38", "42465a", "6c7288", "a4acbe")
BREW = ramp("0c3a30", "14705a", "2cb084", "7ce8b0", "dcffe4")
# moor at night: a pale moon, bare trees, will-o'-the-wisps
fill(np.ones((H, W), bool), SKY, 0.16 + Y / 150 + 0.05 * np.sin(X / 11 + Y / 9))
glow(154, 24, 40, 34, (52, 60, 78)); shape(ell(154, 24, 13, 13), ramp("9a90b0", "cfc8d8", "f4f0e4", "ffffff"), lit(154, 24, 14, 14, 0.7))
flat(ell(150, 21, 2.6, 2) | ell(158, 28, 2, 1.6), (186, 178, 200))
def tree(x, base, s, col):
    m = stroke([(x, base), (x + 2 * s, base - 26), (x - 2 * s, base - 50)], 2.6)
    for a, b, c, d in ((-26, 12, -36, 5), (-34, -13, -48, 5), (-46, 11, -60, 4)):
        m |= stroke([(x, base + a), (x + b * s, base + c), (x + b * s * 1.7, base + c - d)], 1.1)
    flat(m, col)
tree(20, 104, 1, (22, 14, 38)); tree(174, 108, -1, (22, 14, 38)); tree(44, 92, -0.7, (38, 24, 58))
for y0, c in ((84, (54, 34, 82)), (95, (38, 24, 60))):
    flat((Y > y0 + 3 * np.sin(X / 13 + y0)) & (DITHER > (y0 - Y) / 14 - 0.1), c)
for x, y in ((28, 74), (166, 72), (12, 46), (182, 88)):
    glow(x, y, 9, 9, (40, 130, 100)); flat(ell(x, y, 1.6, 1.6), (210, 255, 220))
# long hair behind the shoulders
back = poly([(77, 40), (66, 66), (60, 92), (66, 112), (82, 116), (110, 116), (127, 112), (133, 92), (126, 66), (116, 40)]) | ell(66, 98, 8, 13) | ell(127, 98, 8, 13)
shape(back, HAIR, 0.40 - (X - 96) / 130 + 0.20 * np.sin(X / 2.3 + 2.4 * np.sin(Y / 9)))
# gown and cloak with a standing collar
cloak = poly([(34, 128), (42, 106), (60, 94), (84, 87), (109, 87), (133, 94), (151, 106), (158, 128)])
shape(cloak, GOWN, 0.52 - (X - 60) / 190 + 0.16 * np.sin(X / 4.4 + Y / 16))
shape(poly([(88, 66), (105, 66), (107, 88), (97, 96), (86, 88)]), SKIN, 0.52 - (X - 88) / 60)
for s in (-1, 1):
    c = poly([(96.5 + s * 9, 91), (96.5 + s * 18, 70), (96.5 + s * 30, 78), (96.5 + s * 33, 97), (96.5 + s * 12, 104)])
    shape(c, FELT, 0.62 - s * 0.10 - (Y - 70) / 80); fill(c & ~np.roll(c, 2, 0), GOLD, 0.72 - s * 0.1 + 0 * X)
bodice = poly([(80, 86), (88, 81), (97, 86), (106, 81), (114, 86), (115, 128), (78, 128)])
shape(bodice, GOWN, 0.80 - (X - 78) / 62 + 0.1 * np.sin(X / 2.4)); fill(bodice & ~np.roll(bodice, 1, 0), GOLD, 0.8 + 0 * X)
flat(stroke([(89, 73), (93, 77.5), (97, 79), (101, 77.5), (105, 73)], 0.6), tuple(GOLD[4])); diamond(97, 82.5, 3.4, BREW)
# face: slender, sure of herself
face = ell(96.5, 45, 16, 20) | poly([(81, 46), (112, 46), (107, 61), (97, 70), (86, 61)]); shape(face, SKIN, lit(94, 44, 22, 28, 0.68, 0.42))
glow(97, 70, 14, 6, (0, 16, 10), 0.6)
fill(ell(86.5, 55, 3.8, 2.2) & face, ramp("e89080", "f4a894"), 0.5 + 0 * X); fill(ell(107, 55, 3, 2.2) & face, ramp("d08078", "e89888"), 0.5 + 0 * X)
eyes(47, 89, 104.5, (40, 170, 110), SKIN, (0.4, 0.4))
for a, b in (((83.6, 47), (81.6, 44.8)), ((110, 47), (112, 44.8))):
    flat(stroke([a, b], 0.7), INK)
for pts in ([(83, 41), (88, 38.4), (94, 40.6)], [(100, 40.4), (105.5, 37), (111, 39.6)]):
    fill(stroke(pts, 0.8), HAIR, 0.32 + 0 * X)
fill(ell(96.5, 52, 2, 4.4), SKIN, 0.92 - (X - 95) / 12); flat((Y == 56) & (np.abs(X - 96.5) < 2.5), tuple(SKIN[1]))
flat(((np.abs(Y - 60) < 0.6) & (np.abs(X - 96.5) < 4) & (np.abs(X - 96.5) > 0.6)) | ((Y == 61) & (np.abs(X - 96.5) < 6)), (158, 28, 56)); flat((Y == 62) & (np.abs(X - 97) < 5), (92, 14, 40)); flat((Y == 63) & (np.abs(X - 97) < 4), (206, 60, 84)); flat((Y == 64) & (np.abs(X - 97) < 2.6), (228, 110, 120)); img[60, 103] = img[61, 90] = (120, 30, 50)
# locks that frame the face
for pts in ([(83, 31), (79, 42), (80, 54), (76, 67), (79, 82), (73, 98)], [(110, 31), (114, 42), (113, 54), (118, 68), (114, 84), (121, 100)]):
    m = stroke(pts, 3.4); shape(m, HAIR, 0.66 - (X - 96) / 190 + 0.22 * np.sin(X * 1.1 + Y / 5))
shape(ell(80, 61, 1.3, 2.4), GOLD, 0.85 + 0 * X); shape(ell(113.5, 61, 1.3, 2.4), GOLD, 0.7 + 0 * X)
# hat with a bent tip
cone = poly([(78, 30), (84, 14), (93, 3), (108, -3), (122, 5), (126, 13), (117, 8), (110, 11), (115, 30)])
shape(cone, FELT, 0.64 - (X - 80) / 80 + 0.14 * np.sin((X + Y) / 5))
band = cone & (Y > 22 + (X - 96) ** 2 / 200) ; shape(band, GOWN, 0.75 - (X - 78) / 60); shape((np.abs(X - 97) < 5) & (np.abs(Y - 26) < 4), GOLD, 0.8 - (X - 92) / 20); flat((np.abs(X - 97) < 2.4) & (np.abs(Y - 26) < 1.6), tuple(GOWN[1]))
brim = (((X - 96.5) / 37) ** 2 + ((Y - 31 + 5 * np.cos((X - 96.5) / 17)) / 5) ** 2 < 1)
shape(brim, FELT, 0.66 - (X - 60) / 130 - (Y - 26) / 26)
# steam curls up on both sides
for x0, p in ((50, 0), (143, 2), (68, 4)):
    for y in range(52, 102):
        x = x0 + 5 * np.sin(y / 7 + p); fill(ell(x, y, 3.4, 1.2) & (DITHER > 0.42 - (y - 52) / 130), BREW, 0.45 + (y - 52) / 110 + 0 * X)
# the soul cauldron: black iron, a face in its belly, the brew shining
glow(96, 101, 66, 24, (18, 92, 66))
shape(ell(96, 124, 57, 22) & (Y > 104), IRON, lit(82, 114, 60, 24, 0.46, 0.5))
shape(ell(96, 105, 54, 10.5), IRON, 0.72 - (X - 50) / 130 - (Y - 104) / 40)
flat(grow(ell(96, 105, 47, 7.4)), INK)
soup = ell(96, 105, 47, 7.4); fill(soup, BREW, 0.62 + 0.22 * np.sin(X / 5 + np.sin(Y * 1.3) * 2) - np.hypot((X - 96) / 90, (Y - 105) / 14))
for x, y, r in ((70, 106, 2.6), (84, 102, 1.8), (112, 107, 3), (124, 103, 1.8), (98, 104, 2.2)):
    shape(ell(x, y, r, r * 0.8), BREW, 0.95 - (Y - y + r) / 8); img[int(y - 1), int(x - 1)] = (255, 255, 255)
for x in (76, 116):       # hollow eyes of the cauldron
    e = ell(x, 119, 5.4, 3.4); flat(grow(e), INK); fill(e, BREW, 0.62 + 0 * X)
for x in (41, 151):
    r = np.hypot(X - x, Y - 116); shape((r < 6.4) & (r > 3.6), IRON, 0.8 - (Y - 110) / 18)
# her hands: one stirs, one beckons a spark
flat(grow(stroke([(141, 62), (128, 104)], 1.4)), INK); fill(stroke([(141, 62), (128, 104)], 1.4), ramp("2c1a18", "5c3a28", "946444", "c89860"), 0.7 - (X - 130) / 30)
shape(poly([(158, 118), (160, 96), (147, 84), (139, 90), (146, 118)]), GOWN, 0.62 - (X - 140) / 50)
shape(ell(138, 82, 5, 4.6), SKIN, lit(138, 81, 6, 6, 0.7))
for i in range(3):
    shape(stroke([(133.5, 79 + i * 3), (138, 79.6 + i * 3)], 1.2), SKIN, 0.82 - i * 0.08 + 0 * X)
shape(poly([(33, 118), (32, 98), (44, 86), (53, 91), (47, 118)]), GOWN, 0.74 - (X - 32) / 50)
shape(ell(52, 86, 5, 4), SKIN, lit(51, 85, 6, 5, 0.8))
for x1, y1 in ((55, 76), (58.5, 78), (61, 82)):
    shape(stroke([(53, 84), (x1, y1)], 1.1), SKIN, 0.85 + 0 * X)
glow(56, 68, 11, 11, (60, 170, 120)); flat(ell(56, 68, 2.4, 2.4), (224, 255, 232))
for p in ((62, 60), (48, 62), (66, 72), (134, 50), (84, 92), (110, 94), (28, 24), (70, 14), (180, 54)):
    spark(*p, (190, 255, 214))
save("agatha.webp")
