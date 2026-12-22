"""Paint the Brass Herald with his horn below a gathering storm (public/herald.webp).  py tools/herald_portrait.py [output]"""
from portrait_kit import *

BRASS = ramp("2c1420", "5c2e20", "94562a", "cc8a38", "f0c05c", "ffeca4", "fffbe0")
HORN = ramp("2a1418", "5a3020", "8e5630", "c08a50", "e8c488", "fff0cc")
STORM = ramp("1a1c34", "2c3150", "454c6c", "666e8a", "8e96a8", "b8bcc0")
HILL = ramp("121a24", "20342c", "3a5434", "64803e", "98ac54")
CLOTH = ramp("24102c", "4a1c44", "78305c", "ac4c6c", "dc8484")

# storm clouds rolling over green hills
fill(np.ones((H, W), bool), STORM, 0.32 + Y / 240 + 0.15 * np.sin(X / 21 + 2.2 * np.sin(Y / 13)) + 0.09 * np.sin(X / 9 - Y / 6))
for x, y, rx, ry in ((26, 16, 30, 9), (66, 8, 26, 8), (150, 14, 34, 10), (184, 30, 22, 8), (12, 40, 22, 7)):
    m = ell(x, y, rx, ry); fill(m, STORM, 0.85 - (Y - y + ry) / (ry * 2.4) + 0.08 * np.sin(X / 3))
for pts in ([(172, 0), (164, 16), (170, 18), (160, 40), (165, 41), (157, 60)],): flat(stroke(pts, 0.8), (240, 236, 255))
glow(164, 30, 16, 34, (60, 60, 96))
back = Y > 78 - 9 * np.sin(X / 37 + 0.4); fill(back, ramp("1c2438", "303c4c", "4c5c5c"), 0.75 - (Y - 70) / 60)
hill = Y > 96 - 26 * np.exp(-((X - 6) / 52) ** 2) - 8 * np.exp(-((X - 190) / 40) ** 2); fill(hill, HILL, 0.8 - (Y - 72) / 62 + 0.1 * np.sin(X * 1.7 + Y))
for x, y, s, c in ((14, 75, 1, "goblin"), (25, 80, 1.1, ""), (36, 86, 1.25, ""), (181, 92, 1.1, "")):      # his audience arrives
    m = ell(x, y - 6 * s, 2.2 * s, 2.4 * s) | poly([(x - 3 * s, y + 6 * s), (x - 2.4 * s, y - 4 * s), (x + 2.4 * s, y - 4 * s), (x + 3 * s, y + 6 * s)]); flat(m, (24, 22, 36))
    flat(stroke([(x + 4 * s, y + 6 * s), (x + 4.6 * s, y - 12 * s)], 0.5), (24, 22, 36)); flat(poly([(x + 5 * s, y - 13 * s), (x + 11 * s, y - 11 * s), (x + 5 * s, y - 8 * s)]), tuple(CLOTH[3]))

# mighty body of cast brass
torso = poly([(54, 128), (52, 104), (66, 92), (86, 88), (112, 88), (132, 92), (146, 104), (144, 128)])
shape(torso, BRASS, 0.55 - (X - 60) / 230 - (Y - 90) / 210)
for x, s, d in ((84, -1, 0), (114, 1, 0.13)):
    m = ell(x, 109, 17, 13); fill(m & torso, BRASS, lit(x, 107, 18, 14, 0.52 - d, 0.55)); flat(torso & (ell(x, 109, 17.6, 13.6) & ~ell(x, 109, 16.8, 12.8)), tuple(BRASS[0]))
shape(ell(99, 101, 5.4, 5.4), BRASS, lit(99, 101, 6, 6, 0.3)); flat(ell(99, 101, 3, 3), INK); glow(99, 101, 6, 6, (120, 60, 10))
for x, s, d in ((50, -1, 0), (148, 1, 0.16)):
    m = ell(x, 105, 17, 15); shape(m, BRASS, lit(x, 103, 18, 16, 0.5 - d, 0.6))
    flat(m & (np.abs(np.hypot((X - x), (Y - 105) * 1.12) - 12.5) < 0.6), tuple(BRASS[1]))
    for a in (-0.8, 0, 0.8): flat(ell(x + 14.6 * np.sin(a), 105 - 12.4 * np.cos(a), 1.1, 1.1), tuple(BRASS[6]))
sash = poly([(66, 92), (74, 90), (139, 128), (124, 128)]); shape(sash, CLOTH, 0.72 - (X - 66) / 120 + 0.12 * np.sin((X + Y) / 3))

# neck of tubes, long smooth head with a crest of swept back fins
for x in (88, 94, 100, 106, 111):
    t = stroke([(x, 78), (x + (x - 99) * 0.5, 94)], 2.4); shape(t, BRASS, 0.5 - (X - 88) / 60 + 0.14 * np.cos(Y * 1.6))
for k, (x, tip) in enumerate(((76, (56, 22)), (82, (72, 10)), (90, (90, 4)), (108, (108, 4)), (116, (126, 10)), (122, (142, 22)))):
    s = -1 if x < 99 else 1; m = poly([(x - 5, 40), tip, (x + 5, 36)] if s < 0 else [(x - 5, 36), tip, (x + 5, 40)]); shape(m, BRASS, 0.66 - (0 if s < 0 else 0.2) - (Y - 4) / 120 - s * (X - x) / 30)
head = ell(99, 44, 23, 27) | poly([(77, 46), (121, 46), (115, 73), (106, 83), (92, 83), (83, 73)])
shape(head, BRASS, lit(95, 44, 28, 36, 0.55, 0.62))
flat(head & (np.abs(X - 99) < 0.6) & (Y < 34), tuple(BRASS[1]))
for s in (-1, 1): flat(stroke([(99 + s * 4, 19), (99 + s * 12, 34), (99 + s * 21, 41)], 0.55), tuple(BRASS[1])); flat(stroke([(99 + s * 20, 56), (99 + s * 12, 66), (99 + s * 9, 80)], 0.55), tuple(BRASS[1]))
for cx, s in ((89, 1), (109, -1)):          # glowing eyes in deep sockets
    flat(poly([(cx - 8, 47 + (s < 0) * 1), (cx + 8, 47 + (s > 0) * 1), (cx + 6, 55), (cx - 6, 55)]), tuple(BRASS[0])); e = ell(cx, 51, 4.4, 2.4); flat(e, (120, 255, 224)); flat(ell(cx, 51, 2, 1.4), (244, 255, 250)); glow(cx, 51, 8, 6, (0, 56, 48))
    shape(stroke([(cx - s * 9, 43.5), (cx, 44.5), (cx + s * 7, 48.5)], 1.7), BRASS, 0.86 - (X - 78) / 80)
nose = poly([(97, 47), (101, 47), (104.5, 64), (93.5, 64)]); fill(nose, BRASS, 0.95 - (X - 94) / 13); flat((np.abs(Y - 64.6) < 0.7) & (np.abs(X - 99) < 5), tuple(BRASS[1]))
flat(stroke([(90, 72), (99, 70.5), (108, 72)], 1.1), tuple(BRASS[0])); flat(stroke([(93, 75.5), (99, 76.2), (105, 75.5)], 0.7), tuple(BRASS[5]))
for x, d in ((75.5, 0), (122.5, 0.2)): m = ell(x, 52, 4.6, 6.4); shape(m, BRASS, lit(x, 52, 5, 7, 0.5 - d)); flat(ell(x, 52, 1.6, 2.4), tuple(BRASS[1]))

# the curled horn, lifted in one hand
path = [(151, 82), (160, 86), (170, 80), (171, 69), (162, 63), (152, 60), (149, 49), (153, 38)]
horn = np.zeros((H, W), bool)
for k, (a, b) in enumerate(zip(path, path[1:])): horn |= stroke([a, b], 2.0 + k * 0.85)
bell = poly([(146, 42), (138, 20), (173, 16), (161, 42)]); shape(horn | bell, HORN, 0.74 - (X - 144) / 60 + 0.12 * np.sin(Y * 0.9 + X * 0.6))
mouth = ell(155.5, 18, 18, 5.2, -6); shape(mouth, HORN, 0.95 - (X - 138) / 60); flat(ell(155.5, 18.4, 14.6, 3.2, -6), tuple(HORN[0]))
for y in (44, 58): b = horn & (np.abs(Y - y) < 1.8); fill(b, BRASS, 0.9 - (X - 144) / 24)
arm = stroke([(153, 118), (168, 98)], 7); shape(arm, BRASS, 0.56 - (X - 150) / 60 + 0.1 * np.cos((X - Y) * 0.6))
fist = ell(169, 84, 8, 7.4); shape(fist, BRASS, lit(168, 82, 9, 8, 0.5, 0.55))
for k in range(4): f = stroke([(162.5, 79 + k * 3.7), (171, 78 + k * 3.7)], 1.8); shape(f, BRASS, 0.88 - k * 0.09 - (X - 162) / 26)
for x, y in ((90, 26), (46, 96), (144, 16)): spark(x, y, (255, 250, 210))
save("herald.webp")
