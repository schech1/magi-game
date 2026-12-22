"""Paint the shooting range of Benalia, seen from behind the ballista (public/range.webp).  py tools/range_scene.py [output]
The wooden wall in the middle is where the game places its target; the sight above the bolt wanders along it."""
from portrait_kit import *

rng = np.random.default_rng(4)
WOOD = ramp("14101e", "2e1c22", "54321e", "82542c", "b07c44", "dcae6c")
STEEL = ramp("101624", "28323e", "4c5a62", "7c8c90", "b4c4bc", "eef6e4")
STONE = ramp("3a3a50", "646478", "9494a0", "c4c4bc", "ece8d4", "fffcec")
RED = ramp("2c0a18", "5c1424", "982430", "cc3a34", "f0644c", "ffa07c")
GOLD = ramp("3c2418", "74461e", "b07a2a", "e0b044", "ffdc7c", "fff4c0")
GRASS = ramp("142c2c", "24482c", "3c6c30", "649440", "98bc54")

fill(np.ones((H, W), bool), ramp("2c6a54", "4c9058", "88b45c", "c8cc68", "f4e47c", "fff2a4"), Y / 42)
for x, y, s in ((52, 6, 2.4), (140, 9, 3), (152, 4, 2)):
    flat(stroke([(x - 2 * s, y - s * 0.5), (x - s * 0.7, y - s * 0.9), (x, y), (x + s * 0.7, y - s * 0.9), (x + 2 * s, y - s * 0.5)], 0.5), (28, 26, 40))
wall = Y > 19; shape(wall, STONE, 0.74 - (Y - 19) / 90); flat(wall & ((Y - 19) % 6 == 5), tuple(STONE[2])); flat(wall & ((X + ((Y - 19) // 6 % 2) * 7) % 14 < 1), tuple(STONE[2]))
for x in range(4, W, 12): shape((np.abs(X - x) < 3.4) & (Y > 13) & (Y < 20), STONE, np.full((H, W), 0.78))
for x, d in ((9, 0), (182, 0.14)):
    m = (np.abs(X - x) < 13) & (Y > 6); shape(m, STONE, 0.8 - d - (X - x) / 50 - Y / 300)
    for k in range(-1, 2): shape((np.abs(X - x - k * 10) < 3.2) & (Y > 1) & (Y < 7), STONE, 0.82 - d - k * 0.1 + 0 * X)
for x in (34, 158):      # banners
    shape(poly([(x - 6, 21), (x + 6, 21), (x + 6, 40), (x, 34.5), (x - 6, 40)]), RED, 0.8 - (X - x + 6) / 24); flat(ell(x, 28, 2.6, 2.6), tuple(GOLD[4])); flat(stroke([(x - 8, 20.5), (x + 8, 20.5)], 0.7), INK)

# field with a mown lane running to the butts
field = Y > 66; fill(field, GRASS, 0.66 - (Y - 66) / 110 + 0.1 * np.sin(X * 1.9 + Y * 2.3))
side = np.abs(X - 96) / (26 + (Y - 66) * 1.15); lane = field & (side < 1)
fill(lane, GRASS, 0.9 - (Y - 66) / 130 + 0.1 * ((np.maximum(Y - 66, 0) ** 0.72 % 4) < 2)); flat(field & (np.abs(side - 1) < 0.022), tuple(GRASS[1]))

# hay bales and the long wooden wall
planks = (Y > 34) & (Y < 68) & (X > 2) & (X < W - 3)
shape(planks, WOOD, 0.62 + rng.uniform(-0.1, 0.1, W)[(X // 9).astype(int)] - (Y - 34) / 110 + 0.07 * np.sin(X * 1.1 + 2 * np.sin(Y * 0.35)))
flat(planks & (X % 9 == 2), tuple(WOOD[1]))
for y in (38, 63): b = planks & (np.abs(Y - y) < 2); shape(b, WOOD, 0.85 - (Y - y) / 8); flat(b & (X % 18 == 6) & (Y == y), tuple(STEEL[5]))
for x, y in ((17, 47), (61, 58), (88, 43), (126, 56), (171, 49), (147, 44), (40, 53)):          # old bolt holes
    flat(ell(x, y, 1.1, 1.1), INK)
for x, y in ((29, 57), (176, 42)):
    flat(stroke([(x, y), (x + 1.5, y - 6)], 0.6), tuple(WOOD[4])); flat(ell(x + 1.6, y - 7, 1.4, 1.6), tuple(RED[3]))
for x in (10, 25, 167, 183):
    m = (np.abs(X - x) < 8) & (Y > 65) & (Y < 77); shape(m, ramp("4a3018", "8a6424", "c49a3c", "ecca64", "fcec9c"), 0.74 - (Y - 65) / 40 + 0.16 * np.sin(X * 2.2 + Y * 0.9)); flat(m & (np.abs(X - x) < 0.8), (110, 50, 40))

# the ballista from behind: bow, string, trestle, stock with a loaded bolt
def beam(pts, w, cols=WOOD, d=0.0): shape(stroke(pts, w), cols, 0.78 - d - (X - 40) / 300 + 0.09 * np.sin(X * 0.5 + Y * 1.3))
beam([(82, 116), (62, 130)], 4, d=0.1); beam([(110, 116), (130, 130)], 4, d=0.24)
for s in (-1, 1):
    flat(stroke([(96 + s * 47, 105), (96, 120)], 0.7), (240, 230, 196))
    beam([(96 + s * 47, 106), (96 + s * 42, 97), (96 + s * 26, 91), (96, 90)], 2.7, STEEL, 0 if s < 0 else 0.16)
    shape(ell(96 + s * 47, 105, 2.4, 2.4), GOLD, lit(96 + s * 47, 105, 3, 3, 0.7))
stock = poly([(91, 82), (101, 82), (109, 128), (83, 128)]); shape(stock, WOOD, 0.8 - (X - 84) / 36 - (Y - 82) / 220 + 0.07 * np.sin(Y * 1.4))
groove = poly([(94.5, 82), (97.5, 82), (100, 128), (92, 128)]); flat(groove, tuple(WOOD[1]))
bolt = poly([(95, 80), (97, 80), (98.4, 116), (93.6, 116)]); shape(bolt, WOOD, 1.05 - (X - 93) / 7)
shape(poly([(96, 68), (100.5, 81), (96, 79), (91.5, 81)]), STEEL, 1.05 - (X - 91) / 10)
for s in (-1, 1): shape(poly([(96 + s * 1.5, 107), (96 + s * 6, 112), (96 + s * 6, 119), (96 + s * 1.5, 115)]), RED, 0.72 - s * 0.14 + 0 * X)
band = stock & (Y > 91) & (Y < 95); shape(band, GOLD, 0.8 - (X - 88) / 26)
save("range.webp")
