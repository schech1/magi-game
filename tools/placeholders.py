"""Fetch the stand-in cards of the game from Scryfall into placeholders.json.

One old-frame creature per colour until the guild has its own card pool, the prize of the Sphinx,
the land everybody finds at Tocasia's Dig Site, the lamp of Kookus, the five diamonds and the weaker lands of Teferi's whirl of time.
"""
import json, time, urllib.parse, urllib.request
from pathlib import Path

GUILD = dict(W="Eager Cadet", U="Merfolk of the Pearl Trident", B="Muck Rats", R="Mons's Goblin Raiders", G="Woodland Druid")
PRIZE = "Sphinx's Revelation"
GIFT = "Archaeological Dig"
LAMP = "Aladdin's Lamp"
DIAMONDS = dict(W="Marble Diamond", U="Sky Diamond", B="Charcoal Diamond", R="Fire Diamond", G="Moss Diamond")
LANDS = ["An-Havva Township", "Aysen Abbey", "Castle Sengir", "Koskun Keep", "Wizards' School", "Cinder Marsh", "Mogg Hollows",
         "Rootwater Depths", "Thalakos Lowlands", "Vec Townships", "School of the Unseen"]
OLD = "(frame:1993 or frame:1997)"

def search(q):
    url = "https://api.scryfall.com/cards/search?" + urllib.parse.urlencode(dict(q=q, unique="prints", order="released"))
    req = urllib.request.Request(url, headers={"User-Agent": "funkenreise-cardpool/1.0", "Accept": "application/json"})
    time.sleep(0.15)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)["data"]
    except urllib.error.HTTPError:
        return []

def tags(line, kind):
    if kind == "guild":
        return ["Kreatur", "Günstige Kreatur"]
    return ["Land", "Farbfixing"] if "Land" in line else ["Artefakt", "Ramp"] if "Artifact" in line else ["Card Draw", "Lebensgewinn"]

def entry(name, extra, kind):
    prints = search(f'!"{name}" lang:en game:paper -set:plst -set:30a {extra}')
    c = next(p for p in prints if p.get("image_uris") and p["collector_number"].isdigit())
    de = next((p["printed_name"] for p in search(f'!"{name}" lang:de') if p.get("printed_name")), name)
    return dict(name=name, name_de=de, color="".join(x for x in "WUBRG" if x in c["color_identity"]), kind=kind, mana=int(c["cmc"]),
                type=c["type_line"], rarity=c["rarity"], foil=False, set=c["set"].upper(), number=c["collector_number"],
                img=c["image_uris"]["normal"], pocket="Questkarten" if kind == "quest" else "Platzhalter",
                special=kind == "quest", tags=tags(c["type_line"], kind))

data = dict(guild={c: entry(n, OLD, "guild") for c, n in GUILD.items()}, prize=entry(PRIZE, "set:rvr number:383", "quest"),
            gifts={GIFT: entry(GIFT, OLD, "quest"), LAMP: entry(LAMP, "set:4ed", "quest")},
            diamonds={c: entry(n, "set:mir", "quest") for c, n in DIAMONDS.items()}, carousel=[entry(n, OLD, "carousel") for n in LANDS])
out = Path(__file__).resolve().parent.parent / "placeholders.json"
out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
for c in [*data["guild"].values(), data["prize"], *data["gifts"].values(), *data["diamonds"].values(), *data["carousel"]]:
    print(c["name"], "|", c["name_de"], "|", c["color"], c["set"], c["number"], c["rarity"])
