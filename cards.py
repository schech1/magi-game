"""Card database: your collection with Scryfall data, colour identity, types and roles.

    py cards.py import "cardpool.csv"          ManaBox export -> stock of kind "normal"
    py cards.py import quest.csv --kind quest  separate pool, e.g. cards only for special quests
    py cards.py images                          download missing card scans into data/images
    py cards.py show "Hate Weaver"              everything stored about a card
    py cards.py identity "Hate Weaver" UBR      colour identity override ("-" removes it)
    py cards.py role "Hate Weaver" +Discard -Spotremoval
    py cards.py rarity "Serrated Arrows" common  own rarity for quests ("-" removes it)
    py cards.py special "Sphinx's Revelation"   mark as special: it glitters and cannot be lost ("-" at the end removes it)
    py cards.py special                         list special cards
    py cards.py roles                           role list with counts
    py cards.py slots                           what to print and where each card goes in the card trays

Card-level data (identity, roles, rarity, special) is stored per oracle card, so all printings share it.
Re-importing refreshes Scryfall data and auto roles, but keeps manual roles, overrides and special marks.
"""
import csv
import json
import math
import os
import re
import sqlite3
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from world import COLORS, ROLES

ROOT = Path(__file__).parent
CYCLING = re.compile(r"^\w*cycling(?: \{|—)", re.I | re.M)   # also Forestcycling and its kin
# Spells and creatures that bring creatures back from the graveyard, for the altar in Urborg.
RAISES = re.compile(r"return [^.]*creature cards?[^.]*from (your|a) graveyard|return this card from your graveyard to the battlefield", re.I)
BURNS = re.compile(r"deals (\d+|X) damage (to (any target|target creature)|divided as you choose)")   # aimed damage, for the trial by fire
def themes(name, text):
    """Why a card is worth collecting on purpose: it fetches its own copies, or it has to do with cycling."""
    return [t for t, hit in (("copies", re.search(r"\bnamed "+re.escape(name)+r"\b", text)), ("cycling", re.search("cycl(e|ing)", text, re.I))) if hit]

DB = Path(os.environ.get("CARD_DB", ROOT/"cards.sqlite3"))
IMAGES = Path(os.environ.get("GAME_DATA", ROOT/"data"))/"images"
KINDS = ("normal", "legend", "sign", "wild", "quest", "guild", "carousel", "book")
AGENT = {"User-Agent": "funkenreise-cardpool/1.0", "Accept": "application/json"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS cards(
    oracle_id TEXT PRIMARY KEY, name TEXT NOT NULL, name_de TEXT, mana_cost TEXT, cmc REAL,
    type_line TEXT, types TEXT, subtypes TEXT, oracle_text TEXT,
    colors TEXT, color_identity TEXT, identity_override TEXT, note TEXT,
    special INTEGER NOT NULL DEFAULT 0,
    rarity_override TEXT);
CREATE TABLE IF NOT EXISTS printings(
    scryfall_id TEXT PRIMARY KEY, oracle_id TEXT NOT NULL REFERENCES cards(oracle_id),
    set_code TEXT, set_name TEXT, collector_number TEXT, rarity TEXT, lang TEXT, image_url TEXT);
CREATE TABLE IF NOT EXISTS stock(
    id INTEGER PRIMARY KEY, scryfall_id TEXT NOT NULL REFERENCES printings(scryfall_id),
    foil INTEGER NOT NULL DEFAULT 0, quantity INTEGER NOT NULL, kind TEXT NOT NULL DEFAULT 'normal',
    UNIQUE(scryfall_id, foil, kind));
CREATE TABLE IF NOT EXISTS roles(name TEXT PRIMARY KEY, description TEXT, position INTEGER);
CREATE TABLE IF NOT EXISTS card_roles(
    oracle_id TEXT NOT NULL REFERENCES cards(oracle_id), role TEXT NOT NULL REFERENCES roles(name),
    source TEXT NOT NULL CHECK(source IN ('auto','manual','removed')), PRIMARY KEY(oracle_id, role));
"""
DESCRIPTIONS = {
    "Günstige Kreatur": "Kreatur mit Manawert 2 oder weniger",
    "Spotremoval": "Entfernt oder schädigt eine einzelne Kreatur",
    "Card Draw": "Zieht Karten",
    "Massremoval": "Trifft alle oder viele Kreaturen",
    "Ramp": "Erzeugt zusätzliches Mana oder holt Länder",
    "Counterspell": "Neutralisiert Zaubersprüche",
    "Große Kreatur": "Kreatur mit Manawert 5 oder mehr",
    "Elf": "Kreaturentyp Elf",
    "Farbfixing": "Mana beliebiger Farbe oder Standardländer suchen",
    "Artefakt/Verzauberung entfernen": "Zerstört oder verbannt Artefakte oder Verzauberungen",
    "Bounce": "Schickt bleibende Karten auf die Hand zurück",
    "Discard": "Ein Gegner muss Karten abwerfen",
    "Friedhof zurückholen": "Holt Karten aus dem eigenen Friedhof zurück",
    "Lebensgewinn": "Bringt Lebenspunkte",
}
RULES = {
    "Spotremoval": r"(destroy|exile) target ([\w-]+,? (or )?){0,3}(creature|attacking|blocking|permanent)|deals? (\d+|x) damage to (any target|target (\w+ )?creature|target attacking)|target creature gets -\d+/-\d+|target creature's controller sacrifices",
    "Massremoval": r"(destroy|exile) all (\w+ )?creatures|deals? (\d+|x) damage to each (\w+ )?creature|(all|each) (\w+ )?creatures? gets? -\d+/-\d+|each player sacrifices",
    "Card Draw": r"\bdraws? (a|an|two|three|four|x|that many) (additional )?cards?",
    "Counterspell": r"counter target",
    "Ramp": r"add \{|add (one|two|three|x) mana|search your library for (a|up to \w+) (basic )?lands?|put (a|up to \w+) (basic )?land cards? .*onto the battlefield",
    "Farbfixing": r"mana of any (one )?color|search your library for (a|up to \w+) basic land",
    "Artefakt/Verzauberung entfernen": r"(destroy|exile) (target|all|each) (\w+ )?(artifacts?|enchantments?)|(destroy|exile) target (artifact|enchantment) or (artifact|enchantment)",
    "Bounce": r"return (up to )?(target|all|each|\w+ target) [^.]*to (its|their) owners?'?s?'? hands?",
    "Discard": r"(target|each) (player|opponent) discards|that player discards|each opponent discards|opponent reveals .* hand .* discard",
    "Friedhof zurückholen": r"return [^.]*from your graveyard to (your hand|the battlefield)|return target [^.]*card from your graveyard",
    "Lebensgewinn": r"\bgains? (\d+|x|that much) life",
}

def connect(path=DB):
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript(SCHEMA)
    known = [r[1] for r in con.execute("PRAGMA table_info(cards)")]
    for column, kind in (("special", "INTEGER NOT NULL DEFAULT 0"), ("rarity_override", "TEXT")):
        if column not in known:
            con.execute(f"ALTER TABLE cards ADD COLUMN {column} {kind}")
    con.execute("INSERT OR REPLACE INTO meta VALUES('schema','1')")
    for n, role in enumerate(ROLES):
        con.execute("INSERT INTO roles VALUES(?,?,?) ON CONFLICT(name) DO UPDATE SET position=excluded.position",
                    (role, DESCRIPTIONS.get(role, ""), n))
    return con

def ordered(colors):
    return "".join(c for c in COLORS if c in colors)

def auto_roles(c):
    """Roles derived from type, mana value and oracle text (reminder text ignored)."""
    text = re.sub(r"\([^)]*\)", "", (c["oracle_text"] or "").lower())
    found = set()
    if "Creature" in c["types"]:
        if c["cmc"] <= 2:
            found.add("Günstige Kreatur")
        if c["cmc"] >= 5:
            found.add("Große Kreatur")
    if "Elf" in c["subtypes"].split():
        found.add("Elf")
    if "Land" in c["types"].split():
        text = re.sub(r"\{t\}: add [^.]*\.", "", text)   # a land tapping for mana is neither ramp nor fixing
    for role, rule in RULES.items():
        if re.search(rule, text):
            found.add(role)
    return found

def scryfall(ids):
    out = {}
    for i in range(0, len(ids), 75):
        body = json.dumps({"identifiers": [{"id": x} for x in ids[i:i+75]]}).encode()
        req = urllib.request.Request("https://api.scryfall.com/cards/collection", data=body,
                                     headers={**AGENT, "Content-Type": "application/json"})
        data = json.load(urllib.request.urlopen(req, timeout=60))
        for c in data["data"]:
            out[c["id"]] = c
        if data.get("not_found"):
            print("Bei Scryfall nicht gefunden:", data["not_found"])
        time.sleep(0.12)
    return out

def original_rarity(oracle_id):
    """Rarity of the first regular printing, for reprints Scryfall lists as "special" (Time Spiral bonus sheets)."""
    url = "https://api.scryfall.com/cards/search?" + urllib.parse.urlencode(
        dict(q=f"oracleid:{oracle_id} -rarity:special game:paper", unique="prints", order="released", dir="asc"))
    time.sleep(0.12)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r:
            return json.load(r)["data"][0]["rarity"]
    except urllib.error.HTTPError:
        return "special"

def card_row(c, name_de):
    faces = c.get("card_faces") or [c]
    join = lambda k: " // ".join(f.get(k, "") for f in faces if f.get(k)) if "card_faces" in c and not c.get(k) else c.get(k, "")
    type_line = c["type_line"]
    left = " ".join(part.split("—")[0] for part in type_line.split("//"))
    right = " ".join(part.split("—")[1] for part in type_line.split("//") if "—" in part)
    image = (c.get("image_uris") or faces[0].get("image_uris") or {}).get("normal", "")
    card = dict(oracle_id=c.get("oracle_id") or faces[0]["oracle_id"], name=c["name"], name_de=name_de,
                mana_cost=join("mana_cost"), cmc=c.get("cmc", 0), type_line=type_line,
                types=" ".join(left.split()), subtypes=" ".join(right.split()), oracle_text=join("oracle_text"),
                colors=ordered(c.get("colors") or [x for f in faces for x in f.get("colors", [])]),
                color_identity=ordered(c["color_identity"]))
    printing = dict(scryfall_id=c["id"], oracle_id=card["oracle_id"], set_code=c["set"], set_name=c["set_name"],
                    collector_number=c["collector_number"], rarity=c["rarity"], lang=c["lang"], image_url=image)
    return card, printing

def import_csv(path, kind="normal", con=None, fetch=scryfall, original=original_rarity):
    """Replace the stock of one kind with a ManaBox export. Same printing twice counts once."""
    if kind not in KINDS:
        raise SystemExit("Unbekannte Art: " + kind)
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    stock, names, warnings = {}, {}, []
    for r in rows:
        key = (r["Scryfall ID"], int(r["Foil"].strip().lower() == "foil"))
        qty = int(r["Quantity"])
        if key in stock:
            warnings.append(f"{r['Name']} ({r['Set code']} #{r['Collector number']}{' foil' if key[1] else ''}): "
                            f"doppelt mit {stock[key]} und {qty}, behalte {stock[key]}")
            continue
        stock[key] = qty
        names[r["Scryfall ID"]] = r["Name"]
    data = fetch(sorted(names))
    con = con or connect()
    with con:
        for sid, c in data.items():
            card, printing = card_row(c, names[sid])
            if printing["rarity"] == "special":
                printing["rarity"] = original(card["oracle_id"])
            cols = [k for k in card if k != "oracle_id"]
            con.execute(f"INSERT INTO cards(oracle_id,{','.join(cols)}) VALUES(?{',?'*len(cols)}) "
                        f"ON CONFLICT(oracle_id) DO UPDATE SET {','.join(k+'=excluded.'+k for k in cols)}",
                        [card["oracle_id"]]+[card[k] for k in cols])
            con.execute("INSERT OR REPLACE INTO printings VALUES(:scryfall_id,:oracle_id,:set_code,:set_name,"
                        ":collector_number,:rarity,:lang,:image_url)", printing)
            con.execute("DELETE FROM card_roles WHERE oracle_id=? AND source='auto'", (card["oracle_id"],))
            for role in auto_roles(card):
                con.execute("INSERT OR IGNORE INTO card_roles VALUES(?,?,'auto')", (card["oracle_id"], role))
        con.execute("DELETE FROM stock WHERE kind=?", (kind,))
        for (sid, foil), qty in stock.items():
            if sid in data and qty > 0:
                con.execute("INSERT INTO stock(scryfall_id,foil,quantity,kind) VALUES(?,?,?,?)", (sid, foil, qty, kind))
    for w in warnings:
        print("Achtung, doppelter Eintrag:", w)
    print(f"{sum(stock.values())} Exemplare in {len(stock)} Einträgen als '{kind}' importiert.")
    return warnings

def identity(card):
    return card["identity_override"] if card["identity_override"] is not None else card["color_identity"]

TRAYS = dict(W="Weiß", U="Blau", B="Schwarz", R="Rot", G="Grün")

def slot(colors, types, mana):
    """Compartment in the printed trays, readable from the card itself: tray by colour, divider by mana value.
    Lands and colourless cards share the grey tray, divider 1 also holds mana value 0, divider 6 everything above."""
    if "Land" in types.split():
        return "Grau L"
    tray = "Gold" if len(colors) > 1 else TRAYS.get(colors, "Grau")
    return f"{tray} {min(max(int(mana or 0), 1), 6)}"

# The printed trays are modules: every colour has as many as its cards need, all with the same loose dividers.
LETTERS = "DGNQST"  # letter dividers, one print plate is one set; "G" starts the cards from G on
NOTCHES = 30        # usable notches in a tray, 7 mm apart
CARD_MM = 0.35      # an unsleeved card (0.305 mm) with some slack
WISH, MOST = 30, 45 # cards behind one divider: split above WISH if there is room, add a tray above MOST

def notches(count):
    """Notches that a divider and the cards behind it take up, leaning at 12 degrees."""
    return max(1, math.ceil((count*CARD_MM+1.6)/math.cos(math.radians(12))/7))

def initial(name):
    c = unicodedata.normalize("NFD", name.replace("Æ", "A"))[:1].upper()
    return c if "A" <= c <= "Z" else "A"

def pack(sections):
    """Fill trays from front to back. Only a section larger than a whole tray runs on into the next."""
    full = next(n for n in range(1000, 0, -1) if notches(n) <= NOTCHES)
    trays, free = [[]], NOTCHES
    for s in sections:
        rest = s["count"]
        while notches(rest) > free:
            if trays[-1]:
                trays.append([])
                free = NOTCHES
            else:
                trays[-1].append(dict(s, count=full))
                rest -= full
                free = 0
        trays[-1].append(dict(s, count=rest))
        free -= notches(rest)
    return trays

def split(s):
    """The section cut in two at the letter divider that halves it best, or None."""
    cuts = [(abs(2*sum(n for c, n in s["letters"].items() if c < x)-s["count"]), x) for x in LETTERS
            if any(c < x for c in s["letters"]) and any(c >= x for c in s["letters"])]
    if not cuts:
        return None
    x = min(cuts)[1]
    parts = []
    for first, last, keep in ((s["first"], chr(ord(x)-1), lambda c: c < x), (x, s["last"], lambda c: c >= x)):
        letters = {c: n for c, n in s["letters"].items() if keep(c)}
        parts.append(dict(slot=s["slot"], first=first, last=last, letters=letters, count=sum(letters.values())))
    return parts

def plan(copies):
    """Trays for a card pool of any size. Takes (slot, name) for every copy, returns {colour: [tray, ...]},
    each tray a list of sections with slot, first and last letter and count."""
    slots = {}
    for key, name in copies:
        letters = slots.setdefault(key, {})
        letters[initial(name)] = letters.get(initial(name), 0)+1
    result = {}
    for colour in [*TRAYS.values(), "Gold", "Grau"]:
        start = [dict(slot=k, first="A", last="Z", letters=slots[k], count=sum(slots[k].values()))
                 for k in sorted(slots, key=lambda k: (k[-1] != "L", k)) if k.split()[0] == colour]
        if not start:
            continue
        limit = len(pack(start))
        while True:
            sections, blocked = start, []
            while True:
                big = max((s for s in sections if s["count"] > WISH and s not in blocked), key=lambda s: s["count"], default=None)
                if not big:
                    break
                i = sections.index(big)
                parts = split(big)
                wider = parts and sections[:i]+parts+sections[i+1:]
                if wider and len(pack(wider)) <= limit:
                    sections = wider
                else:
                    blocked.append(big)
            if not any(s["count"] > MOST and split(s) for s in blocked):
                break
            limit += 1
        result[colour] = pack(sections)
    return result

def label(section):
    """What the game master reads: "Rot 3", or "Rot 2 G–M" when letter dividers split the compartment."""
    whole = section["first"] == "A" and section["last"] == "Z"
    return section["slot"]+("" if whole else f" {section['first']}–{section['last']}")

def labels(copies):
    """Label for every (slot, initial letter) of the pool."""
    return {(s["slot"], chr(c)): label(s) for trays in plan(copies).values() for t in trays for s in t
            for c in range(ord(s["first"]), ord(s["last"])+1)}

def printing(trays):
    """Shopping list for the printer: trays by colour, number dividers and letter dividers."""
    dividers = {}
    for t in trays.values():
        seen = set()
        for s in (s for x in t for s in x):
            key = s["slot"].split()[1] if s["first"] == "A" else s["first"]
            if (s["slot"], key) not in seen:
                seen.add((s["slot"], key))
                dividers[key] = dividers.get(key, 0)+1
    return {c: len(t) for c, t in trays.items()}, dividers

def roles_of(con, oracle_id):
    return [r for (r,) in con.execute(
        "SELECT cr.role FROM card_roles cr JOIN roles r ON r.name=cr.role WHERE cr.oracle_id=? AND cr.source!='removed' "
        "ORDER BY r.position", (oracle_id,))]

def collection(path=DB):
    """Every copy in stock as a game card, or None when there is no database yet."""
    if not Path(path).is_file():
        return None
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    try:
        rows = con.execute("""SELECT s.*, p.set_code, p.set_name, p.collector_number, p.rarity, c.* FROM stock s
            JOIN printings p USING(scryfall_id) JOIN cards c USING(oracle_id)
            ORDER BY s.kind, p.set_code, CAST(p.collector_number AS INTEGER), p.collector_number, s.foil""").fetchall()
        cards = {}
        prizes = {r["name"] for r in rows if r["kind"] == "quest"}     # a prize must not turn up in an ordinary reward
        place = labels([(slot(r["colors"], r["types"], r["cmc"]), r["name"]) for r in rows for _ in range(r["quantity"])])
        for r in rows:
            kind = "quest" if r["kind"] == "normal" and r["name"] in prizes else r["kind"]
            tags = roles_of(con, r["oracle_id"])
            for english, german in (("Creature", "Kreatur"), ("Land", "Land"), ("Artifact", "Artefakt")):
                if english in r["types"].split():
                    tags.append(german)
            base = dict(name=r["name"], name_de=r["name_de"], color=identity(r), tags=tags, kind=kind,
                        special=bool("special" in r.keys() and r["special"]) or kind in ("legend", "quest"),
                        mana=int(r["cmc"] or 0), type=r["type_line"], rarity=("rarity_override" in r.keys() and r["rarity_override"]) or r["rarity"], foil=bool(r["foil"]),
                        set=r["set_code"].upper(), number=r["collector_number"], img="/img/"+r["scryfall_id"]+".jpg",
                        pocket=f"{place[slot(r['colors'], r['types'], r['cmc']), initial(r['name'])]} · {r['set_code'].upper()} #{r['collector_number']}{' · Foil' if r['foil'] else ''}")
            if CYCLING.search(r["oracle_text"] or ""):
                base["cycles"] = True
            if themes(r["name"], r["oracle_text"] or ""):
                base["themes"] = themes(r["name"], r["oracle_text"] or "")
            if RAISES.search(r["oracle_text"] or ""):
                base["raises"] = True
            if "R" in base["color"] and {"Instant", "Sorcery"} & set(r["types"].split()) and BURNS.search(r["oracle_text"] or ""):
                base["burns"] = True
            for _ in range(r["quantity"]):
                cards[f"K{len(cards)+1:04d}"] = dict(base, tags=list(tags))
        return cards or None
    finally:
        con.close()

_pockets = {}
def pockets(path=DB):
    """Current compartment of every printing in stock. Follows the database, so a running game keeps up with the pool."""
    stamp = (str(path), Path(path).stat().st_mtime_ns) if Path(path).is_file() else None
    if _pockets.get("stamp") != stamp or not stamp:
        cards = (collection(path) or {}).values() if stamp else ()
        _pockets.update(stamp=stamp, map={(c["name"], c["set"], c["number"], c["foil"]): c["pocket"] for c in cards},
                        themes={c["name"]: c["themes"] for c in cards if "themes" in c})
    return _pockets["map"]

def themed(path=DB):
    """Themes by card name, for rooms that started before a card had any."""
    pockets(path)
    return _pockets["themes"]

def image_url(scryfall_id, path=DB):
    if not Path(path).is_file():
        return ""
    con = sqlite3.connect(path)
    try:
        row = con.execute("SELECT image_url FROM printings WHERE scryfall_id=?", (scryfall_id,)).fetchone()
        return row[0] if row else ""
    finally:
        con.close()

def download_images(con=None):
    con = con or connect()
    IMAGES.mkdir(parents=True, exist_ok=True)
    todo = [(sid, url) for sid, url in con.execute(
        "SELECT DISTINCT p.scryfall_id, p.image_url FROM printings p JOIN stock s USING(scryfall_id)")
        if url and not (IMAGES/(sid+".jpg")).is_file()]
    for n, (sid, url) in enumerate(todo, 1):
        data = urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60).read()
        (IMAGES/(sid+".jpg")).write_bytes(data)
        print(f"\r{n}/{len(todo)} Bilder", end="", flush=True)
        time.sleep(0.1)
    print(f"\n{len(todo)} neue Bilder in {IMAGES}" if todo else "Alle Bilder sind schon da.")

def find(con, name):
    rows = con.execute("SELECT * FROM cards WHERE lower(name)=lower(?) OR lower(name_de)=lower(?)", (name, name)).fetchall()
    if len(rows) != 1:
        raise SystemExit(f"Karte '{name}' nicht eindeutig gefunden ({len(rows)} Treffer).")
    return rows[0]

def main(args):
    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, rest = args[0], args[1:]
    con = connect()
    con.row_factory = sqlite3.Row
    if cmd == "import":
        kind = rest[rest.index("--kind")+1] if "--kind" in rest else "normal"
        import_csv(rest[0], kind, con)
    elif cmd == "images":
        download_images(con)
    elif cmd == "identity":
        c = find(con, rest[0])
        value = None if rest[1] == "-" else ordered(rest[1].upper())
        if value is not None and set(rest[1].upper()) - set(COLORS):
            raise SystemExit("Farben nur aus WUBRG angeben.")
        with con:
            con.execute("UPDATE cards SET identity_override=? WHERE oracle_id=?", (value, c["oracle_id"]))
        print(c["name"], "→", value if value is not None else c["color_identity"] or "farblos")
    elif cmd == "rarity":
        c = find(con, rest[0])
        if rest[1] not in ("-", "common", "uncommon", "rare", "mythic"):
            raise SystemExit("Rarität: common, uncommon, rare, mythic oder - angeben.")
        with con:
            con.execute("UPDATE cards SET rarity_override=? WHERE oracle_id=?", (None if rest[1] == "-" else rest[1], c["oracle_id"]))
        print(c["name"], "→", rest[1])
    elif cmd == "special":
        if rest:
            c = find(con, rest[0])
            with con:
                con.execute("UPDATE cards SET special=? WHERE oracle_id=?", (int(rest[1:] != ["-"]), c["oracle_id"]))
        for c in con.execute("SELECT * FROM cards WHERE special ORDER BY name"):
            print("Besonders:", c["name"], "/", c["name_de"])
    elif cmd == "role":
        c = find(con, rest[0])
        with con:
            for change in rest[1:]:
                role = change[1:]
                if role not in ROLES:
                    raise SystemExit("Unbekannte Rolle: " + role + ". Bekannt: " + ", ".join(ROLES))
                source = "manual" if change[0] == "+" else "removed"
                con.execute("INSERT OR REPLACE INTO card_roles VALUES(?,?,?)", (c["oracle_id"], role, source))
        print(c["name"], "·", ", ".join(roles_of(con, c["oracle_id"])) or "keine Rollen")
    elif cmd == "show":
        c = find(con, rest[0])
        print(f"{c['name']} / {c['name_de']}  {c['mana_cost']}  {c['type_line']}")
        print("Farbidentität:", identity(c) or "farblos", "(Scryfall: "+(c["color_identity"] or "farblos")+")")
        if c["rarity_override"]:
            print("Eigene Rarität:", c["rarity_override"])
        if c["special"]:
            print("Besondere Karte: glitzert und kann nicht verloren gehen")
        print("Rollen:", ", ".join(roles_of(con, c["oracle_id"])) or "keine")
        print(c["oracle_text"])
        for p in con.execute("SELECT p.*, s.foil, s.quantity, s.kind FROM printings p JOIN stock s USING(scryfall_id) "
                             "WHERE oracle_id=?", (c["oracle_id"],)):
            print(f"  {p['set_name']} ({p['set_code']} #{p['collector_number']}, {p['rarity']}){' foil' if p['foil'] else ''}"
                  f" · {p['quantity']}x · {p['kind']}")
    elif cmd == "roles":
        for (role, n, copies) in con.execute("""SELECT r.name, COUNT(DISTINCT cr.oracle_id), COALESCE(SUM(s.quantity),0)
                FROM roles r LEFT JOIN card_roles cr ON cr.role=r.name AND cr.source!='removed'
                LEFT JOIN printings p ON p.oracle_id=cr.oracle_id LEFT JOIN stock s ON s.scryfall_id=p.scryfall_id
                GROUP BY r.name ORDER BY r.position"""):
            print(f"{role}: {n} Karten, {copies} Exemplare")
    elif cmd == "slots":
        rows = con.execute("""SELECT s.quantity, c.name, c.colors, c.types, c.cmc FROM stock s
            JOIN printings p USING(scryfall_id) JOIN cards c USING(oracle_id)""").fetchall()
        copies = [(slot(r["colors"], r["types"], r["cmc"]), r["name"]) for r in rows for _ in range(r["quantity"])]
        trays, place = plan(copies), labels(copies)
        count, dividers = printing(trays)
        names = {}
        for key, name in copies:
            behind = names.setdefault(place[key, initial(name)], {})
            behind[name] = behind.get(name, 0)+1
        print(f"{len(copies)} Karten. Das brauchst du:")
        print("  Laden: "+", ".join(f"{n}x {c}" for c, n in count.items())+", 1x Ausgabe")
        print("  Zahlen-Trenner: "+", ".join(f"{dividers[d]}x {d}" for d in "L123456" if d in dividers)+", dazu 1 bis 8 für die Ausgabe")
        print("  Buchstaben-Trenner: "+(", ".join(f"{dividers[d]}x {d}" for d in LETTERS if d in dividers) or "keine"))
        for colour, parts in trays.items():
            for n, tray in enumerate(parts, 1):
                used = sum(notches(s["count"]) for s in tray)
                print(f"\n=== Lade {colour}{f' {n} von {len(parts)}' if len(parts) > 1 else ''} · {sum(s['count'] for s in tray)} Karten · {used} von {NOTCHES} Kerben belegt")
                at = 1
                for s in tray:
                    divider = s["slot"].split()[1] if s["first"] == "A" else s["first"]
                    print(f"\n{label(s)} · {s['count']} {'Karte' if s['count'] == 1 else 'Karten'} · Trenner {divider} in Kerbe {at}")
                    at += notches(s["count"])
                    for name, k in sorted(names[label(s)].items()):
                        print(f"  {k}x {name}")
    else:
        raise SystemExit("Unbekannter Befehl. py cards.py help")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
