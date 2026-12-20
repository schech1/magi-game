"""Build demo_cards.json from Scryfall: real commons and uncommons per colour and role.

Run once with internet access: python3 tools/scryfall_demo.py
The game itself never calls Scryfall. Browsers load the card images from the Scryfall CDN.
"""
import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import HTTPError
from urllib.request import Request, urlopen

OUT = Path(__file__).resolve().parent.parent / "demo_cards.json"
BASE = "game:paper -is:digital -is:funny (r:common or r:uncommon) -t:legendary legal:legacy"
ROLES = {
    "Günstige Kreatur": "t:creature mv<=2",
    "Spotremoval": "otag:removal -otag:sweeper mv<=4",
    "Card Draw": "otag:draw -t:creature",
    "Massremoval": "otag:sweeper",
    "Ramp": "otag:ramp -t:land",
    "Counterspell": "otag:counterspell",
    "Große Kreatur": "t:creature mv>=5",
    "Elf": "t:creature t:elf",
}
NEEDS = {
    "W": ["Günstige Kreatur", "Spotremoval", "Massremoval", "Große Kreatur"],
    "U": ["Günstige Kreatur", "Card Draw", "Counterspell", "Große Kreatur"],
    "B": ["Günstige Kreatur", "Spotremoval", "Card Draw", "Massremoval"],
    "R": ["Günstige Kreatur", "Spotremoval", "Card Draw", "Große Kreatur"],
    "G": ["Günstige Kreatur", "Ramp", "Große Kreatur", "Elf"],
}
SPECIAL = ["Azorius Signet", "Orzhov Signet", "Dimir Signet", "Rakdos Signet",
           "Evolving Wilds", "Ash Barrens", "Prophetic Prism", "Keeper of Kookus", "Trading Post"]


def get(url):
    req = Request(url, headers={"User-Agent": "FunkenreiseDemo/1.0", "Accept": "application/json"})
    for attempt in range(5):
        time.sleep(0.25 + attempt * 5)  # Scryfall asks for pauses and answers 429 when rushed.
        try:
            with urlopen(req, timeout=30) as r:
                return json.load(r)
        except HTTPError as err:
            if err.code != 429:
                raise
    raise RuntimeError("Scryfall drosselt weiterhin: " + url)


def image(card):
    uris = card.get("image_uris") or card["card_faces"][0]["image_uris"]
    return uris["normal"]


def slim(card):
    own = card.get("colors") or (card.get("card_faces") or [{}])[0].get("colors", [])
    return dict(name=card["name"], color="".join(c for c in "WUBRG" if c in own),
                mana=int(card["cmc"]), type=card["type_line"], img=image(card))


def search(query, n):
    q = urlencode(dict(q=query + " " + BASE, order="edhrec", unique="cards"))
    return [slim(c) for c in get("https://api.scryfall.com/cards/search?" + q)["data"][:n]]


def main():
    data = {"roles": {}, "pairs": {}, "special": {}}
    for color, roles in NEEDS.items():
        for role in roles:
            data["roles"][color + ":" + role] = search(f"color={color} {ROLES[role]}", 24)
            print(color, role, len(data["roles"][color + ":" + role]))
    colors = "WUBRG"
    for i, a in enumerate(colors):
        for b in colors[i + 1:]:
            data["pairs"][a + b] = search(f"color={a}{b}", 10)
            print(a + b, len(data["pairs"][a + b]))
    data["artifacts"] = search("t:artifact c:c -t:land -t:creature", 18) + search("t:artifact t:creature c:c", 12)
    print("artifacts", len(data["artifacts"]))
    for name in SPECIAL:
        card = get("https://api.scryfall.com/cards/named?" + urlencode(dict(exact=name)))
        data["special"][name] = slim(card)
    data["basics"] = {}
    for color, land in zip("WUBRG", ["Plains", "Island", "Swamp", "Mountain", "Forest"]):
        card = get("https://api.scryfall.com/cards/named?" + urlencode(dict(exact=land, set="dom")))
        data["basics"][color] = image(card)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    print("written", OUT)


if __name__ == "__main__":
    main()
