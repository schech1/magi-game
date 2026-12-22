"""Paint Grenzo's goblin race: the track in the canyons of Shiv (public/track.webp), the four chariots (public/chariots.webp)
and the war drum (public/drums.webp).  py tools/race_art.py [folder]

chariots.webp is a sheet of 48 x 32 pixels per cell, one driver per row: gallop, gallop, portrait, ghost.
"""
import portrait_kit as kit
from portrait_kit import *

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "public"
P2 = 2 * np.pi / W          # everything on the track repeats after one picture, so it can scroll for ever
SKIN = ramp("161e1c", "2c4028", "4c6c34", "74984a", "a4c464", "dcec9c")
WOOD = ramp("14101e", "3a2220", "6a4028", "9c6a3c", "cc9c5c", "f0cc8c")
STEEL = ramp("101624", "343e4c", "647078", "98a8a8", "ccd8d0", "f8fcec")
BONE = ramp("4a3a34", "8c7a60", "c8b48c", "f0e4bc", "fffbe4")
BOAR = ramp("240a14", "56181c", "8c3022", "bc5430", "e48850", "ffc080")
CREST = ramp("10202a", "1c4048", "346c68", "60a08c")
TEAMS = [ramp("2c0a18", "6c1424", "b02c30", "e85440", "ff9068"), ramp("0c1434", "1c3470", "2c60b4", "4c9ce8", "98dcff"),
         ramp("0c2418", "1c4c28", "30843c", "5cc050", "b0f47c"), ramp("3c2010", "7c4818", "c8842c", "fcc848", "fff0a0")]
ones = np.ones((H, W))

def out(name, scale=1, key=None):
    pic = np.clip(kit.img, 0, 255).astype("uint8")
    if key is not None:
        alpha = np.where(np.all(pic == key, axis=2), 0, 255).astype("uint8")
        pic = np.dstack([pic, alpha])
    Image.fromarray(pic).resize((W * scale, H * scale), Image.NEAREST).save(OUT / name, lossless=True, exact=True)
    print(OUT / name, (OUT / name).stat().st_size // 1024, "KB")

# ── the track: rows 0-51 are far away, the four lanes begin at row 52
def track():
    fill(ones > 0, ramp("7c2434", "b43c34", "e4683c", "f8a050", "fcd078", "fff0b0"), Y / 46 + 0.05 * np.sin(P2 * 3 * X + Y / 5))
    glow(128, 34, 26, 16, (90, 50, 10))
    far = Y > 27 + 7 * np.sin(P2 * 2 * X + 1) + 4 * np.sin(P2 * 5 * X) + 2 * np.sign(np.sin(P2 * 9 * X)); fill(far, ramp("6c2440", "94384a", "bc5850"), 0.9 - (Y - 16) / 34)
    # the volcano of Shiv
    cone = (Y > 8 + np.abs(X - 58) * 0.62) & (Y > 11); fill(cone, ramp("3c1430", "5c2038", "843444", "ac4c48"), 0.7 - (X - 30) / 70)
    for dx in (-3, 1, 5): flat(cone & (np.abs(X - 58 - dx - (Y - 11) * dx / 9 - 1.4 * np.sin(Y / 2.3 + dx)) < 1.1) & (Y < 32 + dx), (255, 176, 64))
    glow(58, 9, 16, 9, (150, 60, 0))
    near = Y > 39 + 4 * np.sin(P2 * 3 * X + 2) + 3 * np.sign(np.sin(P2 * 4 * X)) ; shape(near, ramp("381024", "601c2c", "8c3430", "b85038"), 0.85 - (Y - 34) / 24 + 0.12 * np.sin(P2 * 24 * X))
    # crowd behind the fence
    rng = np.random.default_rng(8)
    for n in range(24):
        x, y = 4 + n * 8 + rng.integers(-1, 2), 45 + rng.integers(0, 3)
        tone = 0.42 + rng.random() * 0.3; m = ell(x, y, 2.6, 2.8) | poly([(x - 2, y - 1), (x - 5.4, y - 3), (x - 2, y + 1.4)]) | poly([(x + 2, y - 1), (x + 5.4, y - 3), (x + 2, y + 1.4)])
        flat(grow(m), INK); fill(m, SKIN, tone * ones); flat(ell(x - 1, y, 0.6, 0.6) | ell(x + 1.2, y, 0.6, 0.6), (255, 232, 110))
        if n % 5 == 2: flat(stroke([(x + 4, y + 2), (x + 4, y - 9)], 0.4), INK); shape(poly([(x + 4.5, y - 10), (x + 10, y - 8), (x + 4.5, y - 5)]), TEAMS[n % 4], 0.7 * ones)
    ground = Y >= 52; fill(ground, ramp("6c3024", "98502c", "c07c3c", "dca454", "f0c878"), 0.74 - (Y - 52) / 240 + 0.07 * np.sin(P2 * 11 * X + Y * 1.7) * np.sin(P2 * 3 * X - Y / 3))
    fence = (Y > 48.5) & (Y < 53.5); shape(fence, WOOD, 0.75 - (Y - 48) / 9 + 0.1 * np.sin(P2 * 30 * X)); flat(fence & (X % 16 < 1), INK)
    for k in range(1, 4):
        y = 52 + 19 * k; flat(ground & (np.abs(Y - y) < 0.7) & (X % 12 < 8), (250, 224, 164))
    for _ in range(34):
        x, y, s = rng.integers(3, W - 4), rng.integers(57, 126), rng.random()
        if s < 0.6: flat(ell(x, y, 1.6 + s * 2, 0.7), (140, 78, 42)); flat(ell(x - 0.6, y - 0.7, 0.9, 0.5), (248, 216, 150))
        else: flat(stroke([(x - 3, y), (x + 3, y + 0.6)], 0.4), (150, 84, 46))
    out("track.webp")

# ── the chariots, cell by cell
def driver(cx, cy, s, n, cols):
    """Head and shoulders of driver n, s = scale. The things Grenzo talks about have to be easy to see."""
    body = poly([(cx - 5 * s, cy + 11 * s), (cx - 4 * s, cy + 4 * s), (cx + 3 * s, cy + 4 * s), (cx + 5 * s, cy + 11 * s)]); shape(body, cols, 0.7 - (X - cx) / (13 * s))
    for d, w in ((-1, 9.5), (1, 7)):
        shape(poly([(cx + d * 3 * s, cy - 1.6 * s), (cx + d * w * s, cy - 4.4 * s), (cx + d * 3.4 * s, cy + 2 * s)]), SKIN, (0.6 - 0.1 * d) * ones)
    head = ell(cx, cy, 4.6 * s, 4.4 * s); shape(head, SKIN, lit(cx, cy, 5 * s, 5 * s, 0.6, 0.5))
    shape(poly([(cx + 2.6 * s, cy - 0.8 * s), (cx + 7.4 * s, cy + 1.6 * s), (cx + 3 * s, cy + 2.4 * s)]), SKIN, 0.8 * ones)
    eye = ell(cx + 1.6 * s, cy - 1 * s, 1.35 * s, 1.2 * s); flat(eye, (255, 232, 96)); flat(ell(cx + 2.1 * s, cy - 0.9 * s, 0.55 * s, 0.75 * s), INK)
    if s > 1.4:
        eye = ell(cx - 2 * s, cy - 1 * s, 1.2 * s, 1.1 * s); flat(eye, (255, 232, 96)); flat(ell(cx - 1.6 * s, cy - 0.9 * s, 0.5 * s, 0.7 * s), INK)
        mouth = poly([(cx - 2.6 * s, cy + 2 * s), (cx + 3 * s, cy + 2.2 * s), (cx + 0.6 * s, cy + 3.8 * s)]); flat(mouth, (90, 20, 28)); flat(mouth & (Y < cy + 2.8 * s) & (X % 3 < 1.6), (250, 240, 200))
    else: flat(stroke([(cx + 0.4, cy + 2.6), (cx + 3, cy + 2.4)], 0.5), (90, 20, 28))
    if n == 0:      # red cap
        cap = (ell(cx - 0.4 * s, cy - 2 * s, 5.4 * s, 4.6 * s) & (Y < cy - 2 * s)) | poly([(cx - 5.6 * s, cy - 2.4 * s), (cx - 9.6 * s, cy - 0.6 * s), (cx - 4 * s, cy - 5.6 * s)])
        shape(cap, TEAMS[0], 0.8 - (X - cx) / (15 * s)); flat(ell(cx - 9.4 * s, cy - 0.4 * s, 1.5 * s, 1.5 * s), (255, 244, 220))
    if n == 1:      # horned helmet
        for d in (-1, 1): shape(poly([(cx + d * 3 * s, cy - 3.6 * s), (cx + d * 7.6 * s, cy - 5.4 * s), (cx + d * 7.4 * s, cy - 10 * s), (cx + d * 4.8 * s, cy - 6.6 * s), (cx + d * 2 * s, cy - 6 * s)]), BONE, (0.8 - 0.12 * d) * ones)
        helm = ell(cx, cy - 2 * s, 5.2 * s, 4.8 * s) & (Y < cy - 2 * s); shape(helm, STEEL, lit(cx, cy - 3 * s, 6 * s, 5 * s, 0.6, 0.6)); flat((np.abs(Y - cy + 2.4 * s) < 0.6 * s) & (np.abs(X - cx) < 5 * s), tuple(TEAMS[1][3]))
    if n == 2:      # eye patch
        flat(stroke([(cx - 4.4 * s, cy - 3.4 * s), (cx + 3.8 * s, cy + 0.4 * s)], 0.55 * s), INK); flat(ell(cx + 1.6 * s, cy - 0.9 * s, 2 * s, 1.8 * s), INK); flat(ell(cx + 1 * s, cy - 1.5 * s, 0.5 * s, 0.4 * s), (110, 110, 130))
        for d in (-1.6, 0, 1.6): shape(poly([(cx + (d - 0.7) * s, cy - 4 * s), (cx + (d * 1.6 - 1) * s, cy - 7.4 * s), (cx + (d + 0.7) * s, cy - 4 * s)]), TEAMS[2], 0.75 * ones)
    if n == 3:      # plume
        band = (np.abs(Y - cy + 3 * s) < 0.9 * s) & (np.abs(X - cx) < 4.2 * s); shape(band, TEAMS[3], 0.8 * ones)
        for k, (dx, dy) in enumerate(((-9, -5.4), (-7.4, -8.6), (-3.8, -10.4), (0.4, -10.2))):
            m = stroke([(cx - 0.6 * s, cy - 3.6 * s), (cx + dx * 0.6 * s, cy + dy * 0.85 * s), (cx + dx * s, cy + dy * s)], 1.1 * s); shape(m, TEAMS[3] if k % 2 else TEAMS[0], 0.85 - k * 0.08 - (Y - cy + 10 * s) / (26 * s))

def chariot(ox, oy, n, f):
    cols = TEAMS[n]; b = f       # one frame bobs up, the other down
    # wheel and cart, after the wooden crate on wheels John Howe drew
    flat(stroke([(ox + 17, oy + 21 + b), (ox + 30, oy + 19 - b)], 0.7), INK)
    driver(ox + 11, oy + 10 + b, 1, n, cols)
    cart = poly([(ox + 3, oy + 15 + b), (ox + 20, oy + 15 + b), (ox + 18, oy + 25 + b), (ox + 5, oy + 25 + b)]); shape(cart, WOOD, 0.75 - (Y - oy - 15) / 24); flat(cart & (np.abs((Y - oy - b) % 4 - 2) < 0.5), tuple(WOOD[1]))
    shape(cart & (np.abs(Y - oy - 19 - b) < 2), cols, 0.8 - (X - ox) / 60)
    wheel = ell(ox + 11, oy + 25, 5.4, 5.4); flat(grow(wheel), INK); fill(wheel, WOOD, 0.6 * ones); flat(ell(ox + 11, oy + 25, 3.4, 3.4), (58, 30, 28))
    for a in (0, 90) if f else (45, 135):
        c, s = np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a)); flat(stroke([(ox + 11 - 4 * c, oy + 25 - 4 * s), (ox + 11 + 4 * c, oy + 25 + 4 * s)], 0.6), tuple(WOOD[4]))
    flat(ell(ox + 11, oy + 25, 1.3, 1.3), tuple(STEEL[4]))
    # the red boar in full gallop
    by = oy + 18 - b
    legs = (((27, 4), (22, 9)), ((30, 4), (28, 10)), ((38, 4), (43, 8)), ((35, 4), (38, 10))) if f else (((27, 4), (29, 10)), ((30, 4), (32, 9)), ((38, 4), (35, 10)), ((35, 4), (31, 9)))
    for k, ((x1, y1), (x2, y2)) in enumerate(legs):
        m = stroke([(ox + x1, by + y1), (ox + x2, by + y2)], 1.1); shape(m, BOAR, (0.55 - 0.2 * (k % 2)) * ones); flat(ell(ox + x2 + 0.5, by + y2 + 0.6, 1.2, 0.8), INK)
    body = ell(ox + 31, by + 1, 8.4, 5.4) | ell(ox + 38, by - 0.5, 5, 5); shape(body, BOAR, lit(ox + 32, by, 11, 7, 0.55, 0.5))
    for x in range(25, 40, 3): flat(poly([(ox + x, by - 3), (ox + x - 2, by - 7), (ox + x + 2.4, by - 4)]), tuple(CREST[2 + x % 2]))
    head = ell(ox + 41.5, by + 1.4, 3.8, 3.4) | poly([(ox + 42, by - 0.6), (ox + 46.6, by + 1), (ox + 46.6, by + 4), (ox + 41, by + 4.6)]); shape(head, BOAR, 0.72 - (Y - by + 2) / 14)
    flat(ell(ox + 46, by + 2.4, 0.8, 1.2), (255, 170, 140)); flat(ell(ox + 42.4, by + 0.2, 0.7, 0.7), (255, 240, 120)); flat(stroke([(ox + 43.4, by + 4.6), (ox + 45, by + 3), (ox + 45, by + 1.4)], 0.5), tuple(BONE[4]))
    shape(poly([(ox + 38, by - 3), (ox + 38.5, by - 7), (ox + 41, by - 2.4)]), BOAR, 0.8 * ones)
    flat((np.abs(X - ox - 34.5) < 1) & body, tuple(cols[3])); flat(stroke([(ox + 16, oy + 14 + b), (ox + 35, by - 3), (ox + 41, by + 2)], 0.4), tuple(WOOD[4]))

def ghost(ox, oy, n):
    c = ramp("0c3c3c", "1c7c68", "50c490", "a8f8bc", "f4fff0")
    m = ell(ox + 24, oy + 13, 7, 8) | poly([(ox + 17, oy + 13), (ox + 31, oy + 13), (ox + 33, oy + 26), (ox + 29, oy + 23), (ox + 26, oy + 29), (ox + 22, oy + 23), (ox + 18, oy + 28), (ox + 14, oy + 22)])
    for d in (-1, 1): m |= poly([(ox + 24 + d * 5, oy + 10), (ox + 24 + d * 15, oy + 5), (ox + 24 + d * 6, oy + 15)])
    shape(m, c, lit(ox + 23, oy + 14, 11, 16, 0.62, 0.5))
    for d in (-1, 1): flat(ell(ox + 24 + d * 2.8, oy + 12, 1.5, 2.1), INK)
    flat(ell(ox + 24, oy + 17.5, 2.2, 1.6), INK)

def chariots():
    key = (255, 0, 255); flat(ones > 0, key)
    for n in range(4):
        for f in range(2): chariot(48 * f, 32 * n, n, f)
        cell = (X >= 97) & (X < 143) & (Y >= 32 * n + 1) & (Y < 32 * n + 31); keep = kit.img.copy(); driver(120, 32 * n + 17, 1.75, n, TEAMS[n]); kit.img[~cell] = keep[~cell]
        ghost(144, 32 * n, n)
    out("chariots.webp", key=key)

# ── the war drum, after Dan Frazier's drummers of Fallen Empires
def drums():
    fill(ones > 0, ramp("d8482c", "f07038", "f89c44", "fcc850", "fcec78"), 0.92 - Y / 130 + 0.12 * np.sin(X / 17 + Y / 11) - 0.35 * np.clip((X - 120) / 90, 0, 1))
    SK = ramp("18242c", "2c4440", "48685c", "74947c", "a8c4a0", "e0f0cc"); CLOTH = ramp("1c0c14", "442018", "7c4424", "b47034", "e0a858"); DARK = ramp("0c0a14", "1c1822", "343038", "585458")
    HIDE = ramp("5c2820", "984c30", "d08850", "f4c488", "fff0c8")
    def arm(pts, w=4.4): m = stroke(pts, w); shape(m, SK, 0.78 - (Y - pts[1][1]) / 60 + 0.12 * np.sin((X + Y) / 3))
    def face(cx, cy, w, h, angry):
        for d in (-1, 1): shape(poly([(cx + d * w * 0.8, cy - 2), (cx + d * (w + 15), cy - 13), (cx + d * w * 0.9, cy + 8)]), SK, (0.6 - 0.1 * d) * ones)
        head = ell(cx, cy, w, h) | poly([(cx - w * 0.9, cy), (cx + w * 0.9, cy), (cx + w * 0.5, cy + h * 1.15), (cx - w * 0.5, cy + h * 1.15)]); shape(head, SK, lit(cx - 2, cy, w * 1.2, h * 1.3, 0.58, 0.5))
        for d in (-1, 1):
            flat(ell(cx + d * w * 0.42, cy - 1, 4.4, 3.2), tuple(SK[0])); e = ell(cx + d * w * 0.42, cy - 0.4, 3.2, 1.9); flat(e, (255, 228, 96)); flat(ell(cx + d * w * 0.42, cy, 1, 1.6), INK)
            shape(stroke([(cx + d * w * 0.85, cy - 7), (cx + d * w * 0.15, cy - 3)], 1.4), SK, 0.85 * ones)
        nose = ell(cx, cy + 5, 4.4, 3.6) | poly([(cx - 2, cy - 3), (cx + 2, cy - 3), (cx + 3.4, cy + 6), (cx - 3.4, cy + 6)]); shape(nose, SK, lit(cx - 1, cy + 3, 5, 6, 0.75))
        if angry: m = ell(cx, cy + 13, 7, 4.6); shape(m, ramp("200810", "5c1820"), 0.5 * ones); flat(m & (Y < cy + 11.6) & (X % 4 < 2.6), tuple(BONE[3])); flat(m & (Y > cy + 14.8) & (X % 5 < 2.4), tuple(BONE[2]))
        else: flat(stroke([(cx - 7, cy + 14), (cx, cy + 12), (cx + 7, cy + 14)], 1), INK); flat(poly([(cx - 5, cy + 13), (cx - 3.6, cy + 8.6), (cx - 2.4, cy + 12.4)]) | poly([(cx + 5, cy + 13), (cx + 3.6, cy + 8.6), (cx + 2.4, cy + 12.4)]), tuple(BONE[3]))
    def mallet(x1, y1, x2, y2): shape(stroke([(x1, y1), (x2, y2)], 1.4), WOOD, 0.8 * ones); shape(ell(x2, y2, 5.4, 4.6), DARK, lit(x2, y2, 6, 5, 0.55, 0.6))
    # left drummer, both mallets high
    shape(poly([(26, 128), (30, 76), (44, 66), (70, 66), (80, 78), (78, 128)]), DARK, 0.75 - (X - 26) / 110)
    mallet(30, 22, 48, 13); mallet(88, 20, 104, 32)
    arm([(38, 76), (20, 50), (31, 23)]); arm([(72, 76), (92, 52), (87, 20)])
    face(55, 48, 14, 15, True)
    for x, y in ((31, 22), (88, 19)): shape(ell(x, y, 5, 4.6), SK, lit(x, y, 5, 5, 0.65, 0.5))
    # right drummer with the topknot
    shape(poly([(102, 128), (106, 80), (124, 70), (154, 70), (170, 82), (174, 128)]), CLOTH, 0.75 - (X - 104) / 130 + 0.1 * np.sin(X / 3)); flat((np.abs(X - 138) < 2.4) & (Y > 84) & (Y % 8 < 4), tuple(CLOTH[4]))
    for a in range(-4, 5): flat(stroke([(139, 26), (139 + a * 3.4, 10 + abs(a) * 1.6)], 0.8), INK)
    shape(ell(139, 27, 4, 4), RED := TEAMS[0], 0.7 * ones)
    face(139, 50, 16, 17, False)
    shape(ell(139, 34, 12, 4) & (Y < 36), DARK, 0.55 * ones)
    # the great drum
    side = poly([(46, 88), (148, 88), (136, 128), (58, 128)]); shape(side, WOOD, 0.75 - (X - 46) / 170 + 0.1 * np.sin(X * 0.9))
    for k in range(9):
        x = 52 + k * 11.2; flat(stroke([(x, 92), (97 + (x - 97) * 0.86, 128)], 0.8), tuple(BONE[2])); flap = poly([(x - 5, 92), (x + 6, 92), (x + 0.5, 105)]); shape(flap, HIDE, 0.6 - (X - 46) / 260)
    rim = ell(97, 88, 53, 13); shape(rim, HIDE, 0.5 - (X - 46) / 300); skin = ell(97, 86, 48, 10); fill(skin, HIDE, 0.95 - ((X - 90) / 60) ** 2 * 0.5 - (Y - 78) / 60); flat((ell(97, 86, 49.4, 11) & ~ell(97, 86, 48, 10)), tuple(HIDE[1]))
    mark = ell(97, 86, 14, 3.4) & ~ell(97, 86, 10, 2); fill(mark, TEAMS[0], 0.6 * ones)
    arm([(162, 86), (172, 100), (146, 84)], 4); arm([(110, 88), (103, 98), (118, 85)], 4)
    for x, y in ((143, 83), (120, 84)): shape(ell(x, y, 6, 3.4), SK, lit(x, y, 6, 4, 0.7, 0.4))
    v = 1 - 0.36 * np.clip(np.hypot((X - 96) / 120, (Y - 62) / 84) - 0.55, 0, 1); kit.img[:] = kit.img * v[..., None]
    out("drums.webp", 4)

for part in (track, chariots, drums):
    kit.img[:] = 0; part()
