"""Paint the altar in the cellars of Urborg (public/altar.webp).  py tools/altar_scene.py [output]"""
from portrait_kit import *

rng = np.random.default_rng(8)
STONE = ramp("0c0a1c", "1c1834", "302a50", "4c466c", "706a8c", "a09cb4")
WOOD = ramp("24101a", "54281e", "8c4c2c", "c08448", "e8bc74", "fce8ac")
CLOTH = ramp("2c0c24", "5c1c3c", "983c58", "cc7084", "f0aeb0", "fce0d8")
RED = ramp("1c0814", "4c1018", "8c2424", "c44838", "ec8860")
IRON = ramp("0a0a16", "1e2030", "3c4254", "6c7688", "a8b4c0", "e4f0f0")
GLASS = ramp("103028", "1c5c44", "38a060", "88e078", "e4ffb8")

# masonry
row = (Y // 11).astype(int); shift = (row % 2) * 11
tone = rng.uniform(-0.1, 0.1, (14, 12))[row, ((X + shift) // 22).astype(int)]
fill(np.ones((H, W), bool), STONE, 0.5 + tone - Y / 330 - np.abs(X - 100) / 420)
flat((Y % 11 == 10) | ((X + shift) % 22 == 21), tuple(STONE[0]))
floor = Y > 100; shape(floor, STONE, 0.62 - (Y - 100) / 60 + 0.08 * np.sin(X / 9))
for x in range(-60, 260, 26): flat(floor & (np.abs(X - (x + (x - 96) * (Y - 100) / 40)) < 0.8), tuple(STONE[0]))

# the arched window: a drowned moon over the swamp
def arch(cx, w, top, base): return (np.abs(X - cx) < w) & (Y >= top + w) & (Y < base) | ell(cx, top + w, w, w) & (Y < top + w + 1)
shape(arch(96, 25, 5, 76), STONE, 0.95 - (X - 70) / 90 - Y / 300)
night = arch(96, 20, 10, 71); flat(grow(night), INK); fill(night, ramp("101c40", "1c3c68", "347890", "78c0b0", "d8f4d0"), 0.95 - np.hypot(X - 103, Y - 28) / 48)
shape(ell(103, 28, 7.5, 7.5) & night, ramp("90c8a8", "d0f0c0", "fcffe8"), lit(103, 28, 8, 8, 0.7))
for x, h, b in ((82, 30, 5), (88, 40, -4), (111, 34, 4)):
    flat(night & stroke([(x, 71), (x + 1, 71 - h * 0.6), (x + b, 71 - h)], 1.1), (14, 26, 44)); flat(night & stroke([(x + 1, 71 - h * 0.6), (x - b, 71 - h * 0.85)], 0.7), (14, 26, 44))
flat(night & (Y > 64 + 1.5 * np.sin(X / 4)), (14, 30, 44))
for x in (89.5, 103): flat(night & (np.abs(X - x) < 1), INK)

# a lamp with a green flame on a chain
for k, y in enumerate(range(0, 20, 5)): shape(ell(150, y, 2.2, 3) & ~ell(150, y, 0.9, 1.5) if k % 2 == 0 else ell(150, y, 1, 3), IRON, 0.8 - (X - 150) / 8)
glow(150, 32, 42, 34, (30, 110, 50)); shape(poly([(143, 22), (157, 22), (161, 28), (139, 28)]), IRON, 0.8 - (X - 140) / 30)
shape(ell(150, 35, 9, 9), GLASS, 1.05 - np.hypot(X - 150, Y - 37) / 12); shape((np.abs(X - 150) < 8) & (np.abs(Y - 44) < 1.8), IRON, 0.7 - (X - 142) / 26)
for x in (145, 155): flat((np.abs(X - x) < 0.8) & (Y > 28) & (Y < 43), INK)

# shelf with jars
shape((X > 126) & (X < 188) & (np.abs(Y - 66) < 2.2), WOOD, 0.6 - (Y - 64) / 9)
for x, h, c in ((132, 9, GLASS), (142, 12, RED), (170, 10, CLOTH), (180, 13, GLASS)):
    shape(ell(x, 63 - h / 2, 4, h / 2), c, lit(x, 63 - h / 2, 5, h / 2, 0.55)); shape((np.abs(X - x) < 1.6) & (np.abs(Y - 62 + h) < 1.8), WOOD, 0.8 * np.ones((H, W)))

# somebody waits under a cloth
veil = poly([(8, 128), (13, 66), (19, 41), (30, 34), (41, 38), (47, 58), (53, 128)]); shape(veil, CLOTH, 0.72 - (X - 10) / 66 - (Y - 34) / 340 + 0.15 * np.sin(X / 2.7 + np.sin(Y / 17)))
for x1, x2 in ((20, 14), (29, 28), (38, 44)): flat(veil & stroke([(x1 + 4, 56), (x2, 126)], 0.6), tuple(CLOTH[1]))
fill(ell(28, 42, 8, 5), CLOTH, lit(27, 41, 9, 7, 0.75))
for x in (25, 33): glow(x, 50, 2.6, 1.8, (120, 230, 130), 0.9)

# the altar: a heavy slab running towards us, a groove all the way down
shape(poly([(70, 98), (80, 98), (78, 128), (62, 128)]), WOOD, 0.45 - (X - 62) / 60); shape(poly([(126, 94), (138, 92), (146, 128), (132, 128)]), WOOD, 0.4 - (X - 126) / 60)
shape(poly([(56, 114), (138, 104), (138, 113), (56, 124)]), WOOD, 0.34 - (Y - 104) / 90 + 0.05 * np.sin(X / 3))
top = poly([(84, 82), (134, 78), (139, 104), (55, 114)]); shape(top, WOOD, 0.9 - (Y - 78) / 80 + 0.07 * np.sin((X - 96) * 14 / np.maximum(Y - 40, 1) + 1) + 0.05 * np.sin(Y / 1.5))
for a in (-0.42, 0.42): flat(top & (np.abs(X - 98 - a * (Y - 56) * 1.0) < 0.7), tuple(WOOD[1]))
bowl = ell(106, 91, 13, 5); shape(bowl, WOOD, 0.32 + (Y - 86) / 26); fill(ell(106, 92, 10.5, 3.4), GLASS, 0.9 - np.hypot((X - 104) / 11, (Y - 91) / 4) * 0.7)
groove = stroke([(102, 95), (98, 104), (95, 111)], 1.4); flat(grow(groove), tuple(WOOD[0])); fill(groove, GLASS, 0.85 - (Y - 94) / 40)
glow(106, 88, 26, 14, (24, 90, 44))
for x, y, r in ((100, 78, 2.2), (109, 71, 3), (104, 62, 1.8), (112, 56, 1.2)): fill(ell(x, y, r, r), GLASS, lit(x, y, r + 1, r + 1, 0.75))
for x, y in ((78, 88), (128, 85)):                 # two stubs of candles
    shape((np.abs(X - x) < 2.4) & (Y > y - 7) & (Y < y + 2), ramp("8c7058", "d0b48c", "fcf0cc"), 0.8 - (X - x) / 8); fill(ell(x, y - 11, 1.8, 3.4), ramp("e06020", "ffc848", "fffce0"), 1 - np.hypot(X - x, Y - y + 10) / 5); glow(x, y - 10, 11, 10, (90, 56, 16))

# barrel and flask
barrel = ell(168, 104, 20, 10) | (np.abs(X - 168) < 20 - (Y - 104) ** 2 / 400) & (Y >= 104); shape(barrel, RED, 0.72 - (X - 148) / 48 + 0.12 * ((X - 148) % 8 < 1.4) * -1)
for y in (110, 122): flat(barrel & (np.abs(Y - y - 4 * np.sqrt(np.clip(1 - ((X - 168) / 21) ** 2, 0, 1))) < 1.6), tuple(IRON[2])); flat(barrel & (np.abs(Y - y + 1 - 4 * np.sqrt(np.clip(1 - ((X - 168) / 21) ** 2, 0, 1))) < 0.6), tuple(IRON[4]))
shape(ell(168, 101, 18, 6.5), WOOD, 0.62 - (Y - 96) / 26 - (X - 160) / 90)
flask = ell(168, 93, 9, 8) | (np.abs(X - 168) < 2.8) & (Y > 77) & (Y < 88); shape(flask, IRON, lit(166, 90, 11, 14, 0.7)); fill(ell(168, 95, 7.4, 5.2) & (Y > 92), ramp("a06018", "e0a030", "ffe47c"), lit(167, 94, 9, 7, 0.65)); shape((np.abs(X - 168) < 4) & (np.abs(Y - 77) < 1.4), IRON, 0.9 * np.ones((H, W)))
flat(stroke([(163, 89), (162, 93)], 0.8), (255, 255, 255))
spark(106, 71, (220, 255, 190)); spark(128, 73); spark(163, 88, (255, 255, 255))
save("altar.webp")
