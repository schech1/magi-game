"""Paint Tocasia at her dig (public/tocasia.webp).  py tools/tocasia_portrait.py [output]"""
from portrait_kit import *

rng = np.random.default_rng(21)
SKIN = ramp("43241f", "74422e", "a86a44", "d2965e", "eebc84", "ffe0b0")
HAIR = ramp("35323c", "5e5a62", "8e8a8e", "bdb8b6", "e8e2d6")
SAND = ramp("4a3230", "7a5238", "a97a48", "cfa35e", "e8c884", "f8e4b0")
CANVAS = ramp("4a3038", "8a5a48", "c89a68", "ecd09a", "fff0c8")
SHIRT = ramp("2a2a2c", "48483e", "6e6a50", "979068", "c2b888")
SCARF = ramp("3c1420", "701e2a", "a83434", "d85c44", "f49468")
LEATHER = ramp("1a1018", "3a2020", "62382a", "8c5838", "ba8450")
METAL = ramp("16202e", "2e4456", "54788a", "8cb4bc", "d4ecec")
WOOD = ramp("1e1218", "3c2420", "64402a", "8e6038", "b8864e")
STONE = ramp("0c4a52", "1c8c8c", "4cd8cc", "b0fff0", "ffffff")
# dusk over the desert
fill(np.ones((H, W), bool), ramp("1a2250", "34407a", "7a5a8a", "d07c6c", "f8bc78"), Y / 80)
for _ in range(38):
    x, y = int(rng.integers(0, W)), int(rng.integers(0, 40)); img[y, x] = (222, 226, 250) if rng.random() < 0.3 else (140, 146, 196)
for base, amp, k, dark in ((62, 6, 31, .75), (72, 5, 19, .95)):
    m = Y > base - amp * np.sin(X / k + base); fill(m, SAND, dark - (Y - base) / 60 - 0.12 * (np.cos(X / k + base) > 0))
# half buried construct on the right, tent on the left
head = ell(164, 74, 21, 23) & (Y < 88); shape(head, METAL, lit(162, 72, 24, 26, 0.55, 0.55))
for a in (-1, 0, 1):
    flat(head & (np.abs(X - 164 - a * 11 * np.sqrt(np.clip(1 - ((Y - 74) / 23) ** 2, 0, 1))) < 0.7), tuple(METAL[1]))
flat(head & (np.abs(Y - 66) < 0.8), tuple(METAL[1]))
for x in (156, 172):
    glow(x, 76, 9, 7, (10, 80, 80)); flat(ell(x, 76, 4.6, 3.2), INK); flat(ell(x, 76, 3.2, 1.9), (120, 255, 240)); img[75, x - 1] = (255, 255, 255)
diamond(164, 60, 5, STONE)
m = ell(164, 90, 30, 5.5); fill(m, SAND, 0.62 - (X - 140) / 110 + 0.05 * np.sin(X))
tent = poly([(27, 34), (56, 86), (-4, 86)]); flat(grow(tent), INK); shape(tent, CANVAS, 0.72 - (X + 4) / 150 + 0.10 * np.sin((X - 27) * 0.7 - (Y - 86) * 0.2))
door = poly([(27, 52), (38, 86), (16, 86)]); fill(grow(door) & tent, CANVAS, np.full((H, W), 0.2)); fill(door, ramp("8a3c18", "dc842c", "ffc050", "fff0b0"), 0.25 + (Y - 52) / 40)
flat((np.abs(X - 27) < 1) & (Y > 26) & (Y <= 34), tuple(WOOD[3])); shape(poly([(28, 24), (42, 28), (28, 32)]), SCARF, 0.8 - (X - 28) / 26)
glow(27, 78, 32, 20, (60, 32, 8))
ground = Y > 86 + 2 * np.sin(X / 11); fill(ground, SAND, 0.58 - (Y - 86) / 110 + 0.06 * np.sin(Y * 1.2 + 2 * np.sin(X / 9)))
# shirt, vest, scarf
body = poly([(50, 128), (54, 106), (67, 95), (86, 87), (112, 87), (131, 95), (144, 106), (148, 128)])
flat(grow(body), INK); shape(body, SHIRT, 0.68 - (X - 58) / 150 + 0.10 * np.sin((X - 98) / 4.4) * np.clip((Y - 92) / 20, 0, 1))
for pts in ([(63, 128), (66, 95), (85, 87), (90, 104), (90, 128)], [(135, 128), (132, 95), (113, 87), (108, 104), (108, 128)]):
    m = poly(pts); shape(m, LEATHER, 0.74 - (X - 62) / 120 - (Y - 92) / 190); flat(m & ~(np.roll(m, 2, 1) & np.roll(m, -2, 1)) & (Y.astype(int) % 3 > 0), tuple(LEATHER[4]))
for x, y in ((75, 112), (122, 112)):
    m = (np.abs(X - x) < 8) & (np.abs(Y - y) < 7); shape(m, LEATHER, 0.62 - (X - x) / 40); flat(m & (np.abs(Y - y + 3) < 0.7), tuple(LEATHER[1])); shape(ell(x, y - 1, 1.6, 1.6), ramp("74461e", "e0b044", "fff4c0"), lit(x, y - 1, 2, 2, 0.8))
flat(stroke([(70, 105), (70, 98)], 1), tuple(WOOD[4])); shape(stroke([(78, 105), (79, 97)], 1.2), METAL, 0.8 - (X - 76) / 10)
shape(poly([(88, 74), (110, 74), (113, 92), (98, 98), (84, 92)]), SKIN, 0.40 - (X - 88) / 80)
sc = ell(98, 91, 23, 7.5) | poly([(86, 92), (103, 92), (100, 114), (90, 118)]); shape(sc, SCARF, 0.68 - (X - 76) / 90 + 0.18 * np.sin((X + Y * 1.6) * 0.8))
# head: grey bun, weathered face, goggles on the forehead
shape(ell(99, 14, 10, 8.5), HAIR, lit(97, 13, 11, 10, 0.55) + 0.14 * np.sin(np.hypot(X - 99, Y - 14) * 2)); shape(stroke([(88, 11), (110, 18)], 1), WOOD, np.full((H, W), 0.8))
hair = ell(99, 39, 23.5, 23) | ell(78.5, 53, 4.5, 11) | ell(119.5, 53, 4.5, 11); shape(hair, HAIR, lit(95, 36, 27, 27, 0.5, 0.45) + 0.13 * np.sin((X - 99) * 1.1 + (Y - 14) * 0.25 * np.sign(X - 99)))
face = ell(99, 54, 18.5, 24.5) | poly([(82, 48), (116, 48), (111, 72), (99, 82), (87, 72)]); face &= ~(ell(94, 28, 24, 10, -8)); fill(face, SKIN, lit(97, 54, 24, 30, 0.58, 0.52))
for cx, v in ((86, .32), (112, .2)):
    m = ell(cx, 61, 4.4, 3); img[m] = img[m] * (1 - v) + np.array((222, 108, 84)) * v
eyes(52, 90, 108, (56, 112, 92), SKIN, (0, 0))
for pts in ([(82.5, 57.5), (86, 59)], [(116, 57.5), (112.5, 59)], [(87, 67), (85.5, 72)], [(111, 67), (112.5, 72)], [(82, 50), (79.5, 48.5)], [(118, 50), (120, 48.5)]):
    flat(stroke(pts, 0.5), tuple(SKIN[2]))
for pts in ([(83.5, 46.5), (89, 44), (96, 46)], [(103, 46), (109, 44), (115, 46.5)]):
    fill(stroke(pts, 1.2), HAIR, 0.55 - (X - 82) / 90)
nose = poly([(97, 48), (101.5, 48), (104.5, 60), (101, 63.5), (95, 63.5), (93.5, 60)]); fill(nose, SKIN, lit(96.5, 57, 8, 11, 0.72, 0.5)); flat(ell(103.6, 60.5, 1.1, 2), tuple(SKIN[2])); flat((Y == 64) & (np.abs(X - 99) < 3.5), tuple(SKIN[1]))
flat(stroke([(91, 69.5), (96, 71.8), (102, 71.8), (108, 69)], 1.5), (164, 74, 66)); flat(stroke([(91, 69.5), (96, 71.3), (102, 71.3), (108.5, 68.5)], 0.55), (88, 34, 38))
strap = stroke([(77, 39), (88, 33), (99, 31.5), (110, 33), (121, 39)], 2.2); shape(strap, LEATHER, 0.7 - (X - 76) / 90)
for cx in (89, 109):
    shape(ell(cx, 32.5, 8.6, 7), ramp("5a3a1c", "a8742c", "e0b044", "fff0b4"), lit(cx, 32.5, 9, 7, 0.66)); shape(ell(cx, 32.5, 6, 4.6), STONE, 0.35 - (X - cx) / 26 - (Y - 32) / 20)
    flat(ell(cx, 32.5, 6, 4.6) & (np.abs((X - cx) + (Y - 32.5) + 3) < 1), (236, 255, 252))
for pts in ([(81, 44), (79, 58), (82, 68)], [(118, 45), (121, 56), (119, 66)]):
    flat(stroke(pts, 0.7), tuple(HAIR[4]))
# pickaxe over the shoulder, power stone in the other hand
shape(stroke([(133, 128), (151, 40)], 2.3), WOOD, 0.85 - (X - 130) / 40 + 0.10 * np.sin(Y / 2))
shape(poly([(122, 46), (134, 34), (150, 30), (168, 36), (180, 50), (166, 44), (152, 41), (136, 42)]), METAL, 0.85 - (Y - 28) / 30 - (X - 122) / 200); shape((np.abs(X - 151) < 4.5) & (np.abs(Y - 37) < 6.5), LEATHER, 0.7 - (X - 146) / 18)
shape(poly([(128, 128), (126, 108), (143, 102), (152, 114), (152, 128)]), SHIRT, 0.55 - (X - 126) / 60)
for i in range(4):
    shape(ell(140 - i * 0.8, 95 + i * 3.7, 6, 2.1, 8), SKIN, lit(138, 95 + i * 3.7, 8, 3, 0.62))
glow(52, 98, 30, 26, (10, 86, 84))
shape(poly([(46, 128), (44, 116), (62, 110), (72, 128)]), SHIRT, 0.72 - (X - 44) / 60); shape(ell(51, 111, 10, 5.4, -10), SKIN, lit(49, 109, 12, 8, 0.74, 0.55))
for i, x in enumerate((43, 47.5, 52.5, 57.5)):
    shape(ell(x, 106 + abs(i - 1.5), 2.1, 4.8, -12 + i * 8), SKIN, lit(x, 105, 4, 6, 0.72))
diamond(50, 94, 8.4, STONE); flat(stroke([(46, 90), (50, 100)], 0.5), (30, 150, 146)); flat(stroke([(54, 90), (50, 100)], 0.5), (30, 150, 146))
for p in ((38, 82), (62, 84), (50, 78), (34, 98), (68, 96)):
    spark(*p, (160, 255, 244))
for p in ((8, 98), (130, 66), (76, 78), (186, 96)):
    spark(*p)
save("tocasia.webp")
