"""Paint Teferi in his whirl of time (public/teferi.webp).  py tools/teferi_portrait.py [output]"""
from portrait_kit import *

rng = np.random.default_rng(4)
SKIN = ramp("1c1020", "382024", "5c362c", "84503a", "ae744c", "d8a06c")
HAIR = ramp("0c0a14", "1a1622", "2e2834", "4a424e")
ROBE = ramp("0a1236", "142256", "20408a", "3470b8", "64acdc", "b8e8f8")
WHITE = ramp("565c84", "8c96b8", "c4cce0", "eef2f8", "ffffff")
GOLD = ramp("3c2418", "74461e", "b07a2a", "e0b044", "ffdc7c", "fff4c0")
TIME = ramp("0a0e30", "12245a", "1c4e94", "2c94c4", "74e0ec", "e8fffc")
# the whirl: spiral arms of light with drifting clock marks
r = np.hypot((X - 97) * 0.86, (Y - 52) * 1.12); a = np.arctan2((Y - 52) * 1.12, (X - 97) * 0.86)
fill(np.ones((H, W), bool), TIME, 0.40 + 0.30 * np.sin(3 * a - r / 7.5) + 0.12 * np.sin(5 * a + r / 5) + 0.35 * np.exp(-r / 30) - r / 330)
for rad, n in ((52, 12), (80, 24)):
    ring = np.abs(r - rad) < 0.7; flat(ring & (DITHER > -0.25), (150, 236, 244))
    for i in range(n):
        t = 2 * np.pi * i / n + 0.1; big = i % (n // 4) == 0
        x1, y1 = 97 + (rad - (5 if big else 2.5)) * np.cos(t) / 0.86, 52 + (rad - (5 if big else 2.5)) * np.sin(t) / 1.12
        x2, y2 = 97 + (rad + 2.5) * np.cos(t) / 0.86, 52 + (rad + 2.5) * np.sin(t) / 1.12
        flat(stroke([(x1, y1), (x2, y2)], 1.2 if big else 0.6), (255, 236, 170) if big else (178, 240, 244))
# memories of journeys: little landscapes adrift in the whirl
def memory(cx, cy, rot, sky, land, kind):
    t = np.deg2rad(rot); u = (X - cx) * np.cos(t) + (Y - cy) * np.sin(t); v = -(X - cx) * np.sin(t) + (Y - cy) * np.cos(t)
    m = (np.abs(u) < 10.5) & (np.abs(v) < 13.5); glow(cx, cy, 17, 19, (20, 60, 70)); flat(grow(m), INK); flat(m, (28, 24, 32))
    p = (np.abs(u) < 8.8) & (np.abs(v) < 11.8); fill(p, sky, 0.2 + (v + 11) / 26); fill(p & (v > 3 - 2 * np.sin(u / 2.3 + cx)), land, 0.8 - v / 20)
    if kind == "castle":
        flat(p & (((np.abs(u) < 4) & (v > -2) & (v < 5)) | ((np.abs(np.abs(u) - 4) < 1.4) & (v > -6) & (v < 5))), (44, 34, 52)); flat(p & (np.abs(u) < 1) & (np.abs(v - 2) < 1.6), (255, 200, 90))
    if kind == "tree":
        flat(p & (np.abs(u) < 1) & (v > -2) & (v < 5), (54, 32, 28)); fill(p & ((u / 5.4) ** 2 + ((v + 4) / 4.4) ** 2 < 1), land, 0.9 - (u + v + 8) / 16)
    if kind == "peak":
        fill(p & (v > -7 + np.abs(u) * 1.5) & (v < 5), ramp("2a2038", "58485e", "a08c98", "f0e8e8"), 0.7 - (v + 6) / 14 - u / 16)
    flat(p & (np.abs(u + v + 8) < 0.7), (220, 250, 255))
DUSK = ramp("2a1c50", "8a4070", "f09a60"); DAY = ramp("2a6ab0", "74bce4", "e4f8f4"); GREEN = ramp("0e2c20", "246038", "6cb04c"); BOG = ramp("160e22", "38264a", "6a4c7a"); RED = ramp("3a1414", "843024", "d8643a")
memory(24, 32, -14, DUSK, BOG, "castle"); memory(170, 34, 13, DAY, GREEN, "tree"); memory(20, 80, 10, ramp("3a1430", "b04040", "ffb060"), RED, "peak"); memory(174, 82, -11, DAY, ramp("1c4a7a", "3a8cb8", "a0e0e0"), "peak")
# robe with a high collar
body = poly([(40, 128), (46, 106), (62, 95), (84, 87), (112, 87), (134, 95), (150, 106), (156, 128)])
flat(grow(body), INK); shape(body, ROBE, 0.60 - (X - 58) / 170 - (Y - 92) / 170 + 0.14 * np.sin((X - 98) / 4.6) * np.clip((Y - 92) / 20, 0, 1))
shape(poly([(87, 70), (110, 70), (113, 92), (98, 101), (84, 92)]), SKIN, 0.42 - (X - 88) / 70)
for pts, d in (([(70, 98), (76, 76), (86, 86), (95, 128), (74, 128)], 0), ([(127, 98), (121, 76), (111, 86), (102, 128), (124, 128)], .16)):
    m = poly(pts); shape(m, WHITE, 0.72 - d - (Y - 80) / 130); rim = m & ~(np.roll(m, 2, 1) & np.roll(m, -2, 1)); fill(rim, GOLD, 0.8 - d - (Y - 80) / 130)
    for y in range(96, 126, 9):
        cx = (80 if d == 0 else 117) + (y - 96) * (0.12 if d == 0 else -0.12); flat(m & (np.abs(X - cx) + np.abs(Y - y) < 3.2), tuple(ROBE[2])); flat(m & (np.abs(X - cx) + np.abs(Y - y) < 1.4), tuple(GOLD[4]))
diamond(98.5, 104, 5, TIME)
# head
for x, d in ((78, 0), (120, .15)):
    shape(ell(x, 52, 3.4, 5.6), SKIN, lit(x, 52, 4, 6, 0.55 - d))
shape(ell(78, 59.5, 1.6, 2.4), GOLD, lit(78, 59.5, 2, 2, 0.85))
face = ell(99, 44, 20.5, 27) | poly([(80, 44), (118, 44), (114, 68), (99, 80), (84, 68)]); shape(face, SKIN, lit(96, 44, 25, 34, 0.56, 0.55))
stub = ell(99, 27, 19.5, 12.5) & (Y < 34 - 5 * np.cos((X - 99) / 10)) ; fill(stub & (DITHER > 0.05), HAIR, np.full((H, W), 0.75))
beard = poly([(81, 56), (85, 66), (92, 69), (99, 67), (106, 69), (113, 66), (117, 56), (115, 71), (107, 81), (99, 85), (91, 81), (83, 71)]); shape(beard, HAIR, 0.55 - (X - 82) / 60 + 0.16 * np.sin(X * 1.8 + Y))
flat(stroke([(91, 71), (97, 73.2), (103, 73), (109, 69.5)], 1.5), (134, 62, 56)); flat(stroke([(92, 70.8), (98, 72.2), (104, 72), (109, 69)], 0.6), (250, 240, 226))
fill(stroke([(99, 66.5), (92, 67), (87, 70)], 1.2) | stroke([(99, 66.5), (106, 67), (111, 69)], 1.2), HAIR, np.full((H, W), 0.4))
eyes(48, 90, 108, (40, 160, 200), SKIN, (0, 0))
for x in (90, 108):
    glow(x, 48, 7, 5, (10, 46, 60))
for pts in ([(82.5, 42.5), (89, 39), (96, 41.5)], [(102, 41), (109, 37.5), (116, 41)]):
    fill(stroke(pts, 1.5), HAIR, np.full((H, W), 0.45))
nose = poly([(96, 44), (102, 44), (106.5, 59), (103, 63), (94, 63), (92, 59)]); fill(nose, SKIN, lit(96, 55, 9, 12, 0.7, 0.5)); flat(ell(105, 60, 1.3, 2), tuple(SKIN[1])); flat((Y == 63) & (np.abs(X - 99) < 5), tuple(SKIN[1]))
fill(ell(91, 27, 5, 3, -25), SKIN, np.full((H, W), 0.96)); fill(ell(95.5, 57.5, 1.6, 1.8), SKIN, np.ones((H, W)))
# hands weaving the spell
for s in (-1, 1):
    cx = 98 + s * 45; d = 0 if s < 0 else .12
    shape(poly([(cx - 12, 128), (cx - 9, 108), (cx + 9, 108), (cx + 12, 128)]), ROBE, 0.7 - d - (X - cx) / 50); shape((np.abs(X - cx) < 9.5) & (np.abs(Y - 108) < 2.3), GOLD, 0.8 - d - (X - cx) / 40)
    shape(ell(cx, 101, 7, 5.6), SKIN, lit(cx, 100, 8, 7, 0.66 - d))
    for i in range(4):
        shape(stroke([(cx - s * (5 - i * 3.2), 99), (cx - s * (8 - i * 4.4), 90 + abs(i - 1.4) * 1.4)], 1.7), SKIN, 0.75 - d - (Y - 88) / 40)
    shape(stroke([(cx - s * 6, 102), (cx - s * 11, 98)], 1.8), SKIN, np.full((H, W), 0.68 - d))
    glow(cx - s * 2, 83, 17, 13, (40, 130, 140)); o = ell(cx - s * 2, 82, 4.6, 4.6); fill(o, TIME, lit(cx - s * 2, 82, 5, 5, 0.95, 0.4)); flat(ell(cx - s * 2, 82, 2.2, 2.2), (255, 255, 255))
for p in ((44, 70), (62, 76), (150, 70), (134, 76), (52, 22), (142, 18), (66, 100), (130, 102), (40, 52), (156, 56)):
    spark(*p, (190, 255, 250))
save("teferi.webp")
