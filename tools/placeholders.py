"""Fetch the stand-in cards of the game from Scryfall into placeholders.json.

One old-frame creature per colour until the guild has its own card pool, the prize of the Sphinx
and the land everybody finds in Koilos.
"""
import json, time, urllib.parse, urllib.request
from pathlib import Path

GUILD = dict(W="Eager Cadet", U="Merfolk of the Pearl Trident", B="Muck Rats", R="Mons's Goblin Raiders", G="Woodland Druid")
PRIZE = "Sphinx's Revelation"
GIFT = "Archaeological Dig"

def search(q):
    url = "https://api.scryfall.com/cards/search?" + urllib.parse.urlencode(dict(q=q, unique="prints", order="released"))
    req = urllib.request.Request(url, headers={"User-Agent": "funkenreise-cardpool/1.0", "Accept": "application/json"})
    time.sleep(0.15)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)["data"]
    except urllib.error.HTTPError:
        return []

def entry(name, extra, kind):
    prints = search(f'!"{name}" lang:en game:paper -set:plst -set:30a {extra}')
    c = next(p for p in prints if p.get("image_uris") and p["collector_number"].isdigit())
    de = next((p["printed_name"] for p in search(f'!"{name}" lang:de') if p.get("printed_name")), name)
    return dict(name=name, name_de=de, color="".join(x for x in "WUBRG" if x in c["color_identity"]), kind=kind, mana=int(c["cmc"]),
                type=c["type_line"], rarity=c["rarity"], foil=False, set=c["set"].upper(), number=c["collector_number"],
                img=c["image_uris"]["normal"], pocket="Platzhalter" if kind == "guild" else "Questkarten",
                special=kind == "quest", tags=["Kreatur", "Günstige Kreatur"] if kind == "guild" else ["Land", "Farbfixing"] if "Land" in c["type_line"] else ["Card Draw", "Lebensgewinn"])

data = dict(guild={c: entry(n, "(frame:1993 or frame:1997)", "guild") for c, n in GUILD.items()}, prize=entry(PRIZE, "set:rvr number:383", "quest"),
            gifts={GIFT: entry(GIFT, "(frame:1993 or frame:1997)", "quest")})
out = Path(__file__).resolve().parent.parent / "placeholders.json"
out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
for c in [*data["guild"].values(), data["prize"], *data["gifts"].values()]:
    print(c["name"], "|", c["name_de"], "|", c["color"], c["set"], c["number"], c["rarity"])
