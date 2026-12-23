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
# long wavy hair behind the shoulders
wave = lambda k=1.0: 0.24 * np.sin((X + 3.2 * np.sin(Y / 6.5)) / 1.9 * k)
back = poly([(78, 36), (67, 52), (61, 68), (57, 84), (60, 100), (110, 100), (126, 80), (131, 68), (126, 52), (115, 36)])
for x, y, r in ((62, 74, 7), (59, 87, 8), (128, 70, 6), (68, 58, 6), (125, 58, 6)):
    back |= ell(x, y, r, r * 1.3)
shape(back, HAIR, 0.40 - (X - 96) / 150 + wave())
# bare shoulders above an evening gown
neck = poly([(89, 62), (104, 62), (105, 76), (111, 80), (126, 84), (135, 92), (137, 104), (56, 104), (58, 92), (67, 84), (82, 80), (88, 76)])
shape(neck, SKIN, 0.80 - (X - 70) / 170 - 0.10 * (Y > 88))
fill(poly([(89, 64), (104, 64), (104, 71), (97, 76), (90, 70)]) & neck, SKIN, 0.42 - (X - 90) / 80)
for pts in ([(75, 84.5), (84, 84), (92, 86)], [(118, 84.5), (109, 84), (101, 86)]):
    fill(stroke(pts, 0.6), SKIN, 0.50 + 0 * X)
gown = poly([(51, 95), (60, 89), (72, 88), (82, 86), (90, 87.5), (96.5, 94), (103, 87.5), (111, 86), (121, 88), (133, 89), (142, 95), (144, 128), (49, 128)])
shape(gown, GOWN, 0.84 - (X - 52) / 130 + 0.14 * np.sin(X / 2.6 + Y / 9)); fill(gown & ~np.roll(gown, 1, 0), GOLD, 0.84 + 0 * X)
flat(stroke([(88, 73), (91, 78), (96.5, 80.5), (102, 78), (105, 73)], 0.6), tuple(GOLD[4])); diamond(96.5, 83, 2.8, BREW)
# face: heart-shaped, large eyes, a knowing smile
face = ell(96.5, 44, 15.4, 18) | poly([(81.4, 46), (111.6, 46), (109.6, 55), (104, 63), (98.5, 67.6), (94.5, 67.6), (89, 63), (83.4, 55)]); shape(face, SKIN, lit(94, 43, 23, 30, 0.74, 0.34), 0.5)
for x in (85.8, 107.2):
    fill(ell(x, 55, 3.4, 1.9) & face, ramp("eca088", "f8bc9c"), 0.55 + 0 * X)
for s in (-1, 1):
    cx = 96.5 + s * 7.7
    flat(ell(cx + s * 0.6, 46.4, 5.8, 3.9) & (Y < 48), (112, 52, 92)); flat(ell(cx + s * 0.6, 47, 5.2, 2.6) & (Y < 48), (74, 32, 70))   # smoky eyes
    e = ell(cx, 48.2, 4.3, 2.9); flat(e, (250, 244, 232))
    flat(ell(cx, 48, 2.5, 2.8) & e, (22, 122, 82)); flat(ell(cx, 48.9, 1.9, 1.7) & e, (76, 220, 148)); flat(ell(cx, 47.8, 1.1, 1.5), INK)
    flat(e & (Y < 47), (74, 32, 70)); flat((np.abs(Y - 47 + 0.10 * s * (X - cx)) < 0.8) & (np.abs(X - cx) < 5), INK)   # heavy lids
    flat(stroke([(cx + s * 4.2, 47.2), (cx + s * 7, 44)], 0.65), INK)           # winged lashes
    img[48, int(cx - 1)] = (255, 255, 255)
    fill(stroke([(cx - s * 4, 41.6), (cx + s * 2, 38.8 - (s > 0) * 1.6), (cx + s * 6.4, 40.8 - (s > 0))], 0.6), HAIR, 0.30 + 0 * X)
flat((np.abs(X - 97.5) < 0.6) & (Y > 49) & (Y < 54), tuple(SKIN[3])); flat((Y == 55) & (np.abs(X - 96.5) < 2), tuple(SKIN[2]))
upper = poly([(91.5, 60), (94.5, 58), (96.5, 58.8), (98.5, 58), (101.5, 60), (99, 61), (94, 61)]); lower = ell(96.5, 61, 4, 2.9) & (Y > 60)
flat(upper, (170, 16, 44)); flat(lower, (214, 34, 62)); flat((Y == 60) & (np.abs(X - 96.5) < 5), (104, 14, 44)); img[62, 95:98] = (255, 158, 164); img[59, 102] = img[58, 103] = (128, 40, 52)
img[57, 104] = (92, 40, 44)                                                         # beauty spot
# locks sweep over the temples and fall in waves outside the shoulders
for s in (-1, 1):
    lock = np.zeros((H, W), bool)
    for (x1, y1, r1), (x2, y2, r2) in zip(pts := [(11, 28, 3), (15.5, 37, 3.6), (17, 48, 3.8), (20, 58, 4.2)] + ([(20, 68, 4.6), (25, 78, 4.8), (24, 88, 4.4), (19, 97, 3)] if s < 0 else [(24, 68, 3.8), (29, 75, 2.6)]), pts[1:]):
        for t in np.linspace(0, 1, 14):
            r = r1 + (r2 - r1) * t; lock |= ell(96.5 + s * (x1 + (x2 - x1) * t), y1 + (y2 - y1) * t, r, r)
    shape(lock, HAIR, 0.64 - s * 0.07 + wave(1.15))
    x = 96.5 + s * 14.6; shape(ell(x, 60, 1, 1), GOLD, 0.9 + 0 * X); shape(ell(x, 64, 1.3, 2.4), BREW, 0.8 + 0 * X)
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
glow(96, 104, 64, 11, (18, 92, 66))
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
# her arms: a flared sleeve, a slender forearm, a hand; one stirs, one lets a spark float
def limb(points):
    m = np.zeros((H, W), bool)
    for (x1, y1, r1), (x2, y2, r2) in zip(points, points[1:]):
        for t in np.linspace(0, 1, 24):
            m |= ell(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r1 + (r2 - r1) * t, r1 + (r2 - r1) * t)
    return m
def sleeve(pts, hem, light):
    m = poly(pts); shape(m, GOWN, light + 0.16 * np.sin(X / 2.2 - Y / 7)); fill(stroke(hem, 0.9), GOLD, 0.82 + 0 * X)
NAIL = (206, 34, 62)
# left: open palm, fingers gently fanned
arm = limb([(39, 112, 5), (43, 100, 4.2), (46.5, 90, 2.9)])
palm = limb([(46.5, 89, 3), (48.5, 85, 3.7), (52, 82.6, 3.1)])
fingers = [[(52, 80, 1.5), (56.5, 76, 1.3), (59.5, 71.5, 1)], [(53.5, 81.6, 1.5), (60, 78.6, 1.3), (65, 74.6, 1)], [(54, 84, 1.5), (61, 82.8, 1.3), (67, 80.2, 1)], [(52, 86, 1.5), (58.5, 87, 1.3), (64, 86, 1)]]
thumb = [(47, 83.5, 1.7), (46.4, 79, 1.4), (48, 74.6, 0.9)]
whole = arm | palm | limb(thumb)
for f in fingers: whole |= limb(f)
flat(grow(whole), INK); fill(arm | palm, SKIN, 0.78 - (X - 42) / 40, 0.5)
for k, f in enumerate(fingers):
    m = limb(f); flat(grow(m) & whole, tuple(SKIN[1])); fill(m, SKIN, 0.80 - k * 0.07 + 0 * X, 0.2); flat(ell(f[-1][0], f[-1][1], 0.9, 0.9), NAIL)
fill(limb(thumb), SKIN, 0.84 + 0 * X, 0.4); flat(ell(48, 74.4, 0.9, 0.9), NAIL)
sleeve([(55, 93), (47, 98), (36.5, 97), (30, 110), (27, 128), (54, 128), (52, 114)], [(36.5, 97.5), (41, 100), (47.5, 98.5)], 0.72 - (X - 28) / 60)
# right: a loose fist around the spoon
flat(grow(stroke([(142, 58), (128, 104)], 1.4)), INK); fill(stroke([(142, 58), (128, 104)], 1.4), ramp("2c1a18", "5c3a28", "946444", "c89860"), 0.7 - (X - 130) / 30)
arm = limb([(154, 112, 5), (150, 100, 4.2), (146, 89, 2.9)])
back_hand = limb([(145.5, 88, 3), (142.5, 82, 3.8), (141, 77, 3.2)])
fingers = [[(141.5, 74.6 + k * 3.3, 1.5), (137, 74.2 + k * 3.3, 1.6), (133.6 - k * 0.5, 75.4 + k * 3.3, 1.2)] for k in range(4)]
thumb = [(142, 76, 1.7), (141, 71.6, 1.5), (138.6, 68.6, 1)]
whole = arm | back_hand | limb(thumb)
for f in fingers: whole |= limb(f)
flat(grow(whole), INK); fill(arm | back_hand, SKIN, 0.72 - (X - 142) / 34, 0.5)
fill(limb(thumb), SKIN, 0.80 + 0 * X, 0.4); flat(ell(138.6, 68.8, 0.9, 0.9), NAIL)
for k, f in enumerate(fingers):
    m = limb(f); flat(grow(m) & whole, tuple(SKIN[1])); fill(m, SKIN, 0.84 - k * 0.06 - (X - 134) / 60, 0.4)
    flat(ell(f[-1][0], f[-1][1], 0.8, 0.8), NAIL)
sleeve([(138, 93), (146, 98), (156.5, 97), (163, 110), (166, 128), (139, 128), (141, 114)], [(145.5, 98.5), (151, 100), (156.5, 97.5)], 0.60 - (X - 140) / 60)
glow(54, 62, 9, 9, (60, 170, 120)); flat(ell(54, 62, 2.4, 2.4), (224, 255, 232))
for p in ((62, 57), (46, 57), (70, 70), (134, 50), (84, 92), (110, 94), (28, 24), (70, 14), (180, 54)):
    spark(*p, (190, 255, 214))
save("agatha.webp")
