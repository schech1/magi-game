"""Paint Mangara of Corondor with the five diamonds (public/mangara.webp).  py tools/mangara_portrait.py [output]"""
from portrait_kit import *

rng = np.random.default_rng(12)
SKIN = ramp("1e1018", "3a2020", "5e3628", "855036", "ac7248", "d29a64")
HAIR = ramp("3a3844", "66646e", "96949c", "c4c2c6", "eceaea")
ROBE = ramp("4a4258", "7c7288", "b0a4a8", "dcd0c0", "f4ecd8", "fffdf0")
BLUE = ramp("0e1438", "1c2a62", "2e4a92", "4a78bc", "88b4dc")
GOLD = ramp("3c2418", "74461e", "b07a2a", "e0b044", "ffdc7c", "fff4c0")
AMBER = ramp("7a2c10", "c05a14", "f0962a", "ffce60", "fff4b8")
WOOD = ramp("14101e", "2e1c22", "50302a", "7a4e34", "a8764a")
# sunset over the savannah of Jamuraa
fill(np.ones((H, W), bool), ramp("2a1a4a", "5a2a62", "a03c5c", "dc6a48", "f8a850", "ffe08a"), Y / 92)
sun = ell(42, 70, 19, 19); fill(sun, ramp("ffb050", "ffd878", "fff4c0"), 0.9 - (Y - 55) / 50)
for y, w in ((60, 30), (66, 44), (73, 36)):
    flat((np.abs(Y - y) < 0.9) & (np.abs(X - 44) < w) & (DITHER > -0.2), (214, 92, 84))
hills = Y > 80 - 7 * np.sin(X / 23) - 3 * np.sin(X / 7 + 1); fill(hills, ramp("24142e", "3e2034", "60303a"), 0.8 - (Y - 70) / 40)
def acacia(x, base, s):
    for dx in (-0.5, 0.3, 0.9):
        flat(stroke([(x, base), (x + dx * 3 * s, base - 11 * s), (x + dx * 11 * s, base - 17 * s)], 0.8 * s), (24, 14, 28))
    for dx, dy, r in ((-8, -18, 9), (5, -20, 11), (15, -17, 8)):
        m = ell(x + dx * s, base + dy * s, r * s, 2.9 * s); fill(m, ramp("180f20", "34202c", "583036"), 0.75 - (Y - base - dy * s) / (4 * s))
acacia(24, 100, 1.25); acacia(166, 92, 1.0); acacia(145, 86, 0.55)
grass = Y > 104 + 3 * np.sin(X * 1.7) + 2 * np.sin(X * 0.6); fill(grass, ramp("120c1c", "2c1826", "4c2a2c"), 0.6 - (Y - 104) / 30)
for x, y in ((92, 14), (100, 11), (108, 15), (120, 20)):   # birds
    flat(stroke([(x - 3, y - 1), (x, y), (x + 3, y - 1)], 0.6), (60, 26, 60))
# staff with the amber that once held him
staff = stroke([(150, 128), (147, 78), (146, 36)], 2.1); shape(staff, WOOD, 0.8 - (X - 143) / 12 + 0.12 * np.sin(Y / 2))
glow(146, 26, 24, 24, (120, 70, 14))
hook = stroke([(146, 38), (137, 32), (136, 20), (146, 12), (156, 19), (155, 30)], 1.9); shape(hook, GOLD, 0.8 - (X - 134) / 34)
m = ell(146, 25, 6.4, 7.6); shape(m, AMBER, lit(146, 25, 7, 8, 0.7, 0.6)); img[21, 143] = (255, 255, 240)
# robe
body = poly([(42, 128), (47, 106), (62, 94), (84, 86), (112, 86), (134, 94), (149, 106), (154, 128)])
flat(grow(body), INK); shape(body, ROBE, 0.66 - (X - 58) / 180 - (Y - 90) / 190 + 0.13 * np.sin((X - 98) / 5) * np.clip((Y - 92) / 20, 0, 1))
neck = poly([(88, 72), (110, 72), (113, 90), (98, 99), (84, 90)]); shape(neck, SKIN, 0.42 - (X - 88) / 70)
collar = (ell(98, 90, 34, 15) & ~ell(98, 82, 18, 14)) & (Y > 84); shape(collar, BLUE, 0.75 - (X - 66) / 100)
for i in range(13):
    a = np.pi * (0.06 + 0.88 * i / 12); x, y = 98 + 27 * np.cos(a), 88 + 12 * np.sin(a)
    if y > 88: fill(ell(x, y, 1.8, 1.8), GOLD, lit(x, y, 2, 2, 0.85))
edge = collar & ~(ell(98, 90, 32, 13.2)); fill(edge, GOLD, 0.75 - (X - 66) / 130)
sash = poly([(88, 128), (91, 103), (105, 103), (108, 128)]); shape(sash, BLUE, 0.7 - (X - 88) / 40)
for y in range(108, 128, 7):
    flat((np.abs(X - 98) + np.abs(Y - y) * 1.2 < 4) & sash, tuple(GOLD[3])); flat((np.abs(X - 98) + np.abs(Y - y) * 1.2 < 1.8) & sash, tuple(BLUE[1]))
# head
for x, d in ((77.5, 0), (120, .16)):
    shape(ell(x, 53, 3.4, 5.6), SKIN, lit(x, 53, 4, 6, 0.55 - d)); shape(ell(x, 60, 1.7, 2.2), GOLD, lit(x, 60, 2, 2, 0.8))
hair = ell(99, 36, 22.5, 21) | ell(80.5, 42, 4.5, 9) | ell(117.5, 42, 4.5, 9)
shape(hair, HAIR, lit(96, 34, 25, 24, 0.48, 0.45) + 0.22 * np.sin(X * 1.9 + 3 * np.sin(Y * 1.1)) * np.cos(Y * 1.7))
face = ell(99, 52, 19, 25) | poly([(81, 46), (117, 46), (113, 70), (99, 80), (85, 70)])
face &= ~(ell(99, 27, 19, 7.5)); fill(face, SKIN, lit(97, 52, 24, 31, 0.58, 0.55))
for y in (33.5, 37):
    flat(stroke([(91, y), (99, y - 1), (107, y)], 0.55), tuple(SKIN[2]))
beard = poly([(80, 56), (84, 65), (92, 68), (99, 66.5), (106, 68), (114, 65), (118, 56), (117, 72), (109, 83), (99, 89), (89, 83), (81, 72)])
shape(beard, HAIR, 0.62 - (X - 80) / 90 - (Y - 60) / 90 + 0.2 * np.sin(X * 1.5 + 2 * np.sin(Y * 0.9)))
flat(stroke([(92, 71.5), (99, 73), (106, 71.5)], 1.5), (96, 44, 44)); flat(stroke([(93, 71), (99, 72.2), (105, 71)], 0.5), (40, 16, 22))
st = stroke([(99, 65.5), (91, 66.5), (86, 70)], 1.5) | stroke([(99, 65.5), (107, 66.5), (112, 70)], 1.5); fill(st, HAIR, 0.85 - (X - 84) / 60)
eyes(49, 90, 108, (92, 56, 28), SKIN, (0.4, 0.4))
for pts in ([(83, 43.5), (89, 41), (96, 43.5)], [(102, 43.5), (109, 41), (115, 43.5)]):
    fill(stroke(pts, 1.5), HAIR, 0.8 - (X - 82) / 80)
nose = poly([(96, 45), (102, 45), (107, 59), (103, 63), (94, 63), (92, 59)]); fill(nose, SKIN, lit(96, 55, 9, 12, 0.7, 0.5)); flat(ell(105.5, 60, 1.3, 2), tuple(SKIN[1])); flat((Y == 63) & (np.abs(X - 99) < 5), tuple(SKIN[1]))
fill(ell(95.5, 58, 1.6, 1.8), SKIN, np.ones((H, W)))
band = stroke([(80, 33), (90, 29), (99, 28), (108, 29), (118, 33)], 1.7); shape(band, GOLD, 0.85 - (X - 80) / 70); diamond(99, 28, 3.6, AMBER)
# left hand open, the five diamonds rise from it
hand = ell(50, 113, 12, 5.5, -8) | stroke([(41, 112), (36, 107)], 2.4)
shape(poly([(56, 128), (54, 112), (66, 108), (74, 128)]), ROBE, 0.62 - (X - 54) / 60); shape(poly([(53, 119), (55, 107), (60, 106), (60, 121)]), GOLD, 0.75 - (X - 53) / 16)
shape(hand, SKIN, lit(48, 111, 14, 8, 0.72, 0.6))
for i in range(4):
    shape(ell(38 + i * 1.2, 110.5 + i * 2.6, 5.6, 1.6, 10), SKIN, lit(36, 110 + i * 2.6, 8, 3, 0.72))
glow(42, 90, 30, 26, (70, 62, 84))
GEMS = [ramp("8a8478", "cfc6a8", "f6f0d4", "ffffff"), ramp("102c6a", "2a66b8", "62b0f0", "d4f4ff"), ramp("140e1e", "32283e", "62546e", "b0a4bc"),
        ramp("5a1010", "b02820", "f0583a", "ffc090"), ramp("0e3a20", "20783c", "5cc060", "ccf8a0")]
for (x, y), g in zip(((17, 88), (26, 70), (43, 61), (60, 70), (68, 88)), GEMS):
    diamond(x, y, 5.6, g)
hand2 = ell(148, 92, 6.5, 6); shape(poly([(140, 118), (141, 98), (155, 98), (158, 118)]), ROBE, 0.55 - (X - 140) / 50); shape((np.abs(X - 148) < 9) & (np.abs(Y - 99) < 2), GOLD, 0.75 - (X - 139) / 26); shape(hand2, SKIN, lit(147, 91, 7, 7, 0.55))
for i in range(4):
    shape(ell(145.5, 87 + i * 3, 5, 1.6, 6), SKIN, lit(145, 87 + i * 3, 6, 2.4, 0.6))
for p in ((8, 60), (43, 48), (78, 70), (30, 100), (126, 40), (180, 50), (160, 60)):
    spark(*p)
save("mangara.webp")
