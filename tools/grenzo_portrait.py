"""Paint Grenzo, Dungeon Warden, in front of the cells where his racers wait (public/grenzo.webp).  py tools/grenzo_portrait.py [output]"""
from portrait_kit import *

rng = np.random.default_rng(5)
SKIN = ramp("161e1c", "2c3c2a", "4c6236", "748a48", "a2b464", "d4dc94")
GOBLIN = ramp("201418", "4a2a1e", "7a4a28", "a87238", "d8a858")
MANE = ramp("3c3a4c", "6e6c7c", "a4a0a4", "d4cec4", "f6f0e0", "ffffff")
HIDE = ramp("3a2a2c", "6a4e44", "9c7c62", "c8a884", "e8d0a8", "fff0cc")
PLUM = ramp("120c1e", "281a38", "443056", "6a4e7c", "9a7ca4", "ccb0cc")
IRON = ramp("0c0c18", "1c1e2e", "363a4c", "5c6274", "8e96a4", "ccd4d8")
GOLD = ramp("3c2418", "74461e", "b07a2a", "e0b044", "ffdc7c", "fff4c0")
WOOD = ramp("14101e", "2e1c22", "50302a", "7a4e34", "a8764a")
RED = ramp("240c18", "4a1420", "7c2028", "b03a30", "e06a48")

# brick vault, lit by the torch
row = (Y // 8).astype(int); col = (X + (row % 2) * 8) % 16
tone = rng.uniform(-0.12, 0.12, (20, 16))[row, ((X + (row % 2) * 8) // 16).astype(int)]
fill(np.ones((H, W), bool), ramp("1a1222", "38222a", "5e3a30", "8a5a3a", "b8824a"), 0.42 + tone + 0.1 * (Y % 8 < 2) - Y / 500)
flat((Y % 8 == 7) | (col == 15), (30, 18, 28))

# two cells, blue night behind the bars, a racer in each
def cell(x1, x2, top):
    m = (X >= x1) & (X < x2) & (Y >= top) & (Y < 122)
    flat(grow(grow(grow(m))), tuple(IRON[1])); flat(grow(m), INK)
    fill(m, ramp("0a1030", "142250", "24407c", "4070ac", "78a8d4"), 0.72 - (Y - top) / 130 - np.abs(X - (x1 + x2) / 2) / 90)
    return m
def racer(cx, cy, number, cap, grin):
    body = poly([(cx - 13, 122), (cx - 10, cy + 13), (cx + 10, cy + 13), (cx + 13, 122)]); shape(body, cap, 0.6 - (X - cx) / 40)
    shirt = (np.abs(X - cx) < 10) & (Y > cy + 17) & (Y < cy + 28); shape(shirt, HIDE, 0.85 - (X - cx) / 40)
    for dx, dy in NUMBER[number]: img[int(cy + 19 + dy), int(cx - 6 + dx)] = INK; img[int(cy + 19 + dy), int(cx - 5 + dx)] = INK
    for s in (-1, 1):
        shape(poly([(cx + s * 8, cy - 4), (cx + s * 21, cy - 9), (cx + s * 9, cy + 5)] if s > 0 else [(cx - 21, cy - 9), (cx - 8, cy - 4), (cx - 9, cy + 5)]), GOBLIN, np.full((H, W), 0.6 - s * 0.1))
    shape(ell(cx, cy, 11, 11), GOBLIN, lit(cx, cy, 12, 12, 0.55))
    shape(ell(cx, cy - 7, 10.5, 6) & (Y < cy - 3), cap, lit(cx, cy - 7, 11, 7, 0.6))
    for dx in (-4.5, 4.5):
        flat(ell(cx + dx, cy, 2.9, 2.9), (255, 240, 150)); flat(ell(cx + dx + 0.5, cy + 0.3, 1.1, 1.4), INK)
    shape(ell(cx, cy + 4, 2, 2.4), GOBLIN, np.full((H, W), 0.85))
    if grin: flat(stroke([(cx - 5, cy + 7), (cx, cy + 8.5), (cx + 5, cy + 7)], 0.7), (60, 16, 24))
    else: flat(ell(cx, cy + 8, 2.4, 1.6), (60, 16, 24))
NUMBER = {1: [(1, 0), (0, 1), (1, 1), (1, 2), (1, 3), (1, 4), (0, 5), (1, 5), (2, 5)],
          3: [(0, 0), (1, 0), (2, 0), (2, 1), (1, 2), (2, 3), (2, 4), (0, 5), (1, 5), (2, 5)]}
def bars(x1, x2, top, m):
    for x in range(x1 + 5, x2, 9):
        b = m & (np.abs(X - x) < 1.6); flat(m & (np.abs(X - x) < 2.6), INK); fill(b, IRON, 0.75 - (X - x + 1) / 4)
    for y in (top + 13, 104):
        b = (X >= x1 - 2) & (X < x2 + 2) & (np.abs(Y - y) < 2.6); shape(b, IRON, 0.7 - (Y - y + 2) / 8)
        for x in range(x1 + 5, x2, 9): img[y - 1, x] = IRON[5]
left, right = cell(5, 51, 30), cell(143, 188, 36)
racer(28, 68, 3, RED, False); racer(166, 72, 1, ramp("0c2030", "14405a", "20688a", "48a0b0"), True)
bars(5, 51, 30, left); bars(143, 188, 36, right)
for cx, s in ((10, 1), (46, 1), (148, 1), (184, 1)):      # fingers around the bars
    cy = 88
    for i in range(3): shape(ell(cx, cy + i * 3, 3.2, 1.3), GOBLIN, np.full((H, W), 0.7))

# shackles from the ceiling
def chain(x, y1, y2):
    for k, y in enumerate(range(y1, y2, 5)):
        r = ell(x, y, 2.4, 3.2) & ~ell(x, y, 1, 1.7) if k % 2 == 0 else ell(x, y, 1.1, 3.2)
        shape(r, IRON, 0.75 - (X - x) / 8)
for x, y in ((139, 16), (178, 20)):
    chain(x, 0, y); r = ell(x, y + 6, 7, 6.5) & ~ell(x, y + 6, 4.4, 4); shape(r, IRON, 0.75 - (X - x) / 18)

# torch on the left wall
glow(66, 17, 46, 40, (120, 62, 14)); glow(66, 14, 12, 14, (120, 80, 20))
shape(poly([(62, 22), (71, 22), (68, 42), (65, 42)]), WOOD, 0.8 - (X - 62) / 14); shape((np.abs(X - 66.5) < 6) & (np.abs(Y - 22) < 2), IRON, 0.7 - (X - 62) / 20)
flame = ell(66.5, 14, 5.5, 7) | poly([(62, 12), (68, 0), (71, 13)]); fill(flame, ramp("c04018", "f08024", "ffc040", "fff0a0", "ffffff"), 1.1 - np.hypot(X - 66.5, Y - 16) / 13)

# hunched back in a stitched hide jerkin
back = ell(108, 62, 41, 40) | poly([(66, 70), (58, 98), (56, 128), (148, 128), (148, 88), (140, 60)])
flat(grow(back), INK); shape(back, HIDE, lit(98, 58, 48, 52, 0.42, 0.5) + 0.06 * np.sin(X / 4 + Y / 9))
seam = stroke([(114, 24), (122, 34), (126, 46)], 0.6); flat(seam, tuple(HIDE[0]))
for x, y in ((115, 26), (118.5, 30), (122, 35), (124.5, 41)): flat(stroke([(x - 2.5, y + 1.5), (x + 2.5, y - 1)], 0.5), tuple(HIDE[0]))
# riveted leather pauldron on his left shoulder
for k, (cx, cy, rx, ry) in enumerate(((136, 82, 14, 12), (134, 73, 15, 12), (130, 63, 15, 11))):
    m = ell(cx, cy, rx, ry, 22); shape(m, PLUM, lit(cx - 2, cy - 2, rx, ry, 0.5, 0.5))
    for a in (-0.5, 0.5, 1.4): 
        x, y = cx + rx * 0.72 * np.cos(a), cy + ry * 0.66 * np.sin(a); fill(ell(x, y, 1.5, 1.5), IRON, lit(x, y, 2, 2, 0.95))
belt = poly([(58, 116), (148, 114), (148, 121), (57, 123)]); shape(belt, PLUM, 0.6 - (X - 58) / 200)
shape((np.abs(X - 101) < 6) & (np.abs(Y - 118.5) < 5) & ~((np.abs(X - 101) < 3) & (np.abs(Y - 118.5) < 2)), GOLD, 0.85 - (X - 95) / 24)

# shaggy white mane
mane = np.zeros((H, W), bool)
for a in np.linspace(-0.35, np.pi + 0.35, 23):
    r = 33 + 5 * rng.random(); cx, cy = 93 + 20 * np.cos(a), 66 + 14 * np.sin(a)
    tip = (93 + r * np.cos(a), 67 + (r + 3) * np.sin(a)); d = np.array((-np.sin(a), np.cos(a))) * 4.6
    mane |= poly([(cx + d[0], cy + d[1]), tip, (cx - d[0], cy - d[1])])
mane |= ell(93, 74, 26, 21)
for x, h in ((78, 13), (84, 9), (91, 7), (98, 8), (104, 11), (110, 14)): mane |= poly([(x - 4, 44), (x - 2 + (x - 93) / 8, 27 + h / 2), (x + 5, 44)])
flat(grow(mane), INK); fill(mane, MANE, 0.72 - (X - 66) / 120 - (Y - 50) / 170 + 0.16 * np.sin(np.arctan2(Y - 62, X - 93) * 30 + np.hypot(X - 93, Y - 62) / 5))

# long tattered ears
for pts, d in (([(73, 52), (38, 33), (45, 46), (54, 56), (72, 66)], 0.0), ([(113, 52), (145, 29), (141, 45), (131, 57), (114, 66)], 0.16)):
    m = poly(pts); shape(m, SKIN, 0.66 - d - (Y - 44) / 60)
    cx, cy = (59, 50.5) if d == 0 else (128, 49.5); s = 1 if d == 0 else -1
    inner = poly([(cx + s * 10, cy + 3), (cx - s * 11, cy - 8), (cx + s * 6, cy + 9)] ) & m; fill(inner, RED, 0.62 - d - (Y - 44) / 60)
shape(ell(50, 55, 2.4, 3) & ~ell(50, 55, 1, 1.5), GOLD, np.full((H, W), 0.75))

# face
face = ell(93, 56, 22, 19) | poly([(73, 56), (113, 56), (110, 76), (93, 86), (76, 76)])
shape(face, SKIN, lit(90, 55, 27, 30, 0.55, 0.55))
for y in (42.5, 46): flat(stroke([(84, y + 1), (93, y - 1), (102, y + 1)], 0.5), tuple(SKIN[2]))
for x, y in ((81, 44), (105, 48), (78, 69)): fill(ell(x, y, 1.5, 1.3), SKIN, np.full((H, W), 0.95))
for cx, s in ((83, 1), (103, -1)):      # small sly eyes under a heavy brow
    flat(ell(cx, 55, 6.6, 4.6), tuple(SKIN[0])); e = ell(cx, 55.8, 4.8, 2.7); flat(e, (255, 224, 96)); flat(e & (Y > 56), (240, 160, 48))
    flat(ell(cx + 0.8, 55.6, 1.2, 2.3), INK); img[54, int(cx - 1)] = (255, 255, 240)
    brow = stroke([(cx - s * 8, 48), (cx, 50), (cx + s * 7, 54)], 2.1); shape(brow, MANE, 0.75 - (X - 76) / 70)
for s in (-1, 1): flat(stroke([(93 + s * 9, 62), (93 + s * 14, 67)], 0.6), tuple(SKIN[1]))
# broad crooked grin full of teeth
grin = poly([(76, 68), (84, 72), (93, 73.5), (102, 72), (111, 66), (107, 78), (97, 83), (88, 83), (79, 78)])
shape(grin, ramp("1c0a14", "3c1420", "601c28"), 0.8 - (Y - 68) / 18)
for x in range(80, 109, 5):
    up = 71.5 + 1.6 * (1 - ((x - 93) / 16) ** 2); down = 82.5 - 3.6 * ((x - 93) / 16) ** 2
    flat(poly([(x - 2, up - 1), (x + 2.4, up - 1), (x + 0.3, up + 5)]) & grin, (246, 232, 180)); flat(poly([(x + 0.6, down), (x + 2.6, down - 5), (x + 4.8, down)]) & grin, (208, 186, 132))
# red bulbous nose
nose = ell(93, 63, 6.2, 5.6) | poly([(90, 52), (96, 52), (98, 64), (88, 64)]); shape(nose, ramp("5c2024", "8c3a30", "bc5c40", "e08a5c", "f8bc8c"), lit(92, 62, 7, 9, 0.62, 0.5))
flat(ell(90, 66, 1.4, 1), (60, 20, 26)); flat(ell(96.5, 66, 1.4, 1), (60, 20, 26)); fill(ell(91, 60.5, 1.4, 1.2), MANE, np.ones((H, W)))
# goatee over the collar
goat = poly([(81, 85), (87, 84), (93, 87), (100, 84), (106, 84), (101, 98), (96, 96), (93, 107), (89, 97), (85, 99)])
shape(goat, MANE, 0.82 - (X - 80) / 70 - (Y - 84) / 90 + 0.14 * np.sin(X * 1.7))

# staff with his ring of keys
staff = stroke([(60, 128), (57, 80), (55, 40)], 2.1); shape(staff, WOOD, 0.85 - (X - 53) / 14 + 0.12 * np.sin(Y / 2))
ring = ell(55, 31, 9, 8.5) & ~ell(55, 31, 6.6, 6.1); shape(ring, GOLD, 0.85 - (X - 46) / 28)
def key(x, y, h, cols):
    m = ell(x, y, 3, 3) & ~ell(x, y, 1.1, 1.1) | (np.abs(X - x) < 1.1) & (Y > y + 2) & (Y < y + h) | (X >= x) & (X < x + 4) & ((np.abs(Y - y - h + 1.5) < 1) | (np.abs(Y - y - h + 5) < 1))
    shape(m, cols, 0.85 - (X - x + 3) / 14)
key(45, 41, 15, GOLD); key(65, 40, 13, IRON); key(51, 45, 14, IRON)
arm = poly([(46, 128), (47, 106), (65, 100), (76, 112), (76, 128)]); shape(arm, HIDE, 0.6 - (X - 46) / 70); shape(poly([(47, 111), (49, 102), (67, 98), (70, 108)]), PLUM, 0.8 - (X - 46) / 40)
shape(ell(58, 95, 9, 8.5), SKIN, lit(57, 94, 10, 10, 0.6))
for i in range(4): shape(ell(55, 89.5 + i * 3.7, 7.4, 2, 8), SKIN, lit(53, 89 + i * 3.7, 9, 3, 0.72)); fill(ell(48.5, 89 + i * 3.7, 1.5, 1.1), MANE, np.full((H, W), 0.55))

# in the other hand: green life for fallen racers
shape(poly([(122, 128), (125, 106), (143, 102), (150, 128)]), PLUM, 0.7 - (X - 122) / 60)
glow(127, 88, 20, 20, (24, 104, 60))
palm = ell(126, 103, 10, 5, 6); shape(palm, SKIN, lit(125, 101, 12, 7, 0.72))
for x, y in ((116, 96), (121, 93.5), (131, 94), (136, 97)): shape(stroke([(x + (126 - x) * 0.35, 102), (x, y)], 1.6), SKIN, lit(125, 97, 14, 9, 0.75))
soul = ell(126.5, 87, 5.4, 5) | poly([(122, 85), (129, 70), (131, 86)]); fill(soul, ramp("1c7c50", "40c880", "a0f8b0", "f0fff0"), 1.1 - np.hypot(X - 126, Y - 88) / 12)
for dx in (-2, 2): flat(ell(126.5 + dx, 87, 1, 1.3), (12, 60, 48))
for p in ((116, 80), (139, 84), (134, 71), (120, 68)): spark(*p, col=(150, 255, 180))
for p in ((78, 8), (57, 9), (82, 22), (120, 12), (99, 15)): spark(*p)
save("grenzo.webp")
