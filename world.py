"""World definitions, binder fixtures and reward selection."""
import json
import random
import secrets
from pathlib import Path

COLORS = "WUBRG"
BIOMES = dict(zip(COLORS, ["Ebene", "Insel", "Sumpf", "Gebirge", "Wald"]))
NAMES = ["Benalia", "Tolarianische Akademie", "Urborg", "Shiv", "Llanowar",
         "Bazaar of Baghdad", "Yavimaya", "Visitarium", "Arena von Estark", "Caves of Koilos", "Tocasia's Dig Site", "Reflecting Pool"]
PLACES = dict(zip(COLORS+"HSVAXDP", NAMES))
ROLES = ["Günstige Kreatur","Spotremoval","Card Draw","Massremoval","Ramp","Counterspell","Große Kreatur","Elf","Farbfixing",
         "Artefakt/Verzauberung entfernen","Bounce","Discard","Friedhof zurückholen","Lebensgewinn"]
SIGNS = ["Azorius","Orzhov","Dimir","Rakdos"]
PATHS = dict(H=COLORS+"SVAXDP", S="HGW", V="HWU", A="HUB", X="HBRD", D="HXR", P="HAXRB")
# The five regions lie on a ring in WUBRG order; walking only reaches the two neighbours.
RING = {c: COLORS[i-1]+COLORS[(i+1)%5] for i, c in enumerate(COLORS)}
CLUE_CAP = 6   # a planeswalker's notebook holds at most this many clues
TAGS = dict(W=[0,1,3,6,0], U=[0,2,5,6,5], B=[0,1,2,3,1], R=[0,1,2,6,0], G=[0,4,6,7,7])
REL = {"W":"Licht","U":"Nebel","B":"Asche","R":"Funken","G":"Dornen"}

BASIC_CHANCE = 40
BASIC_STOCK = 50     # printed basic lands per colour, the game master can change it

# Quest names per biome: exploring, a cheap errand and a richer expedition.
ERRANDS = {
    "W": ("Wache am Tor von Benalia", "Segen der Serra"),
    "U": ("Lehrstunde bei Barrin", "Urzas Vermächtnis"),
    "B": ("Irrlichter im Moor", "Der Pakt der Kabale"),
    "R": ("Die Feuerprobe der Ghitu", "Hort des Shivan-Drachen"),
    "G": ("Elfenpfade", "Rat der Llanowar-Ältesten"),
}
QUEST_DEFAULTS = dict(tag="", need="", count=0, coins=0, hints=0, fixed="", phase=1, limit="repeat",
                      cond="", color="", card="",
                      # Outside the five regions: colours the cards come from, a card everybody finds once,
                      # and rare cards that are certain to be shown.
                      area="", gift="", rare=0,
                      # A second place where the same quest can be taken.
                      also="",
                      # Fixed quest cards by name: a "bundle" hands over all of them, a "choice" one.
                      cards=[],
                      # Chance in percent that one of the cards is a basic land of the region.
                      basics=0,
                      # "common": commons plus one rarer card, "uncommon": rarer cards plus one common, "": any card.
                      rarity="",
                      # Unlocking: clues and treasure are spent once, the quest then stays open for that player.
                      # It shows up as a rumour as soon as at most `near` of the price is missing.
                      price_hints=0, price_coins=0, near=1)
CONDITIONS = ("", "role", "color", "artifacts", "lands", "allcolors", "first", "card", "compass", "hunt", "polish")
NPCS = ["haendler", "norin", "wetterlicht"]

RAMOS = ["Skull of Ramos", "Eye of Ramos", "Heart of Ramos", "Tooth of Ramos", "Horn of Ramos"]

# Lands with cycling, whichever of them are in the binder.
CYCLING_LANDS = ["Secluded Steppe", "Lonely Sandbar", "Barren Moor", "Forgotten Cave", "Tranquil Thicket",
                 "Drifting Meadow", "Remote Isle", "Polluted Mire", "Smoldering Crater", "Slippery Karst"]

# The keepers of Kookus wait for it in Shiv.
LAMP = "Aladdin's Lamp"
DJINN = "Mahamoti Djinn"      # who else lives in it

def default_quests():
    out = []
    def add(**q):
        out.append({**QUEST_DEFAULTS, **q})
    for c in COLORS:
        cheap, rich = ERRANDS[c]
        add(key="erkunde"+c, loc=c, title="Erkunde "+PLACES[c], kind="cards", cost=1, show=3, take=3, limit="player", coins=1, rarity="common")
        add(key="streif"+c, loc=c, title=cheap, kind="cards", cost=1, show=4, take=2, rarity="common", basics=BASIC_CHANCE)
        add(key="expedition"+c, loc=c, title=rich, kind="rich", cost=2, show=6, take=3, price_hints=2, rarity="uncommon", basics=BASIC_CHANCE)
    # Every place can be explored once, but basic lands only grow in the five regions.
    for c, kind, area in (("X", "cards", "BR"), ("D", "artifacts", ""), ("H", "any", ""), ("P", "any", ""), ("A", "fighters", ""),
                          ("V", "cards", "U"), ("S", "cards", "G")):
        add(key="erkunde"+c, loc=c, title="Erkunde "+PLACES[c], kind=kind, cost=1, show=3, take=3, limit="player", coins=1,
            rarity="common", area=area, gift={"X":"Archaeological Dig","S":"Henge of Ramos"}.get(c,""))
    add(key="schein", loc="U", title="Der Bibliotheksschein", kind="sign", cost=1, show=4, take=1, limit="player")
    add(key="feilschen", loc="H", title="Feilschen im Basar", kind="any", cost=2, show=6, take=3, coins=1, rarity="uncommon")
    add(key="kampf", loc="A", title="Die Kämpfer von Estark", kind="fighters", cost=1, show=4, take=2, rarity="common")
    add(key="koilos", loc="X", title="Tief in den Höhlen von Koilos", kind="artifacts", cost=1, show=4, take=2, rarity="common")
    add(key="relikte", loc="D", title="Relikte der Thran", kind="artifacts", cost=2, show=6, take=3, price_hints=2, rarity="uncommon", rare=1)
    # Quests for fixed quest cards. They only appear when the cards are in the binder.
    def bundle(names, **q):
        add(kind="bundle", cards=names, show=len(names), take=len(names), **q)
    bundle(["Hedron Archive"], key="archiv", loc="V", title="Das Archiv der Sphinx", cost=1, limit="player")
    bundle(["Ash Barrens", "Evolving Wilds", "Mana Prism"], key="licht", loc="P", title="Das gebrochene Licht", cost=2, limit="player")
    bundle(["Well of Lost Dreams"], key="brunnen", loc="P", title="Der Brunnen der verlorenen Träume", cost=0, limit="global",
           cond="role", need="Lebensgewinn", count=4)
    bundle(["Kookus"]+["Keeper of Kookus"]*4, key="kookus", loc="R", title="Kookus und seine Hüter", cost=2, limit="global", phase=2,
           cond="card", card=LAMP)
    bundle([DJINN], key="lampe", loc="R", title="Die verlassene Lampe", cost=1, limit="player", phase=2, cond="polish")
    bundle(["Rhox", "Krosan Warchief", "Contested Cliffs"], key="jagd", loc="G", title="Jagd an den umkämpften Klippen", cost=3,
           limit="global", cond="hunt", also="R")
    add(key="grenzo", loc="R", title="Grenzos Verlies", kind="ruin", cost=1, show=2, take=1, limit="player")
    for loc, title in (("W", "Der hohe Norden"), ("U", "Der ferne Osten"), ("X", "Der tiefe Süden"), ("G", "Der wilde Westen")):
        bundle(["Star Compass"], key="kompass"+loc, loc=loc, title=title, cost=0, limit="global", cond="compass", price_hints=1)
    bundle(["Sol Grail"], key="sonnenkelch", loc="V", title="Der Sonnenkelch", cost=1, limit="global", phase=2)   # game.new() hides it anywhere
    add(key="steinkreis", loc="S", title="Der Steinkreis", kind="choice", cards=RAMOS, cost=1, show=len(RAMOS), take=1, limit="player",
        cond="card", card="Henge of Ramos")
    add(key="spiegelland", loc="P", title="Das Land unter dem Spiegel", kind="choice", cards=CYCLING_LANDS, cost=1, show=len(CYCLING_LANDS),
        take=1, limit="player")
    return out

# Exploring a place shows the way to the next one. The Bazaar and the pool are found by everybody, see game.explore.
# Shiv will lead to Grenzo's racetrack once its picture exists, until then to the pool.
OPENS = {"W":"V", "U":"A", "B":"X", "R":"P", "G":"S", "X":"D"}

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def routes(g, loc):
    if loc in COLORS:
        return [v for v in g["places"] if v != loc and (v in RING[loc] or loc in g["paths"].get(v, []))]
    return list(g["paths"][loc])+[v for v in g["paths"] if loc in g["paths"][v] and v not in g["paths"][loc]]

DEMO = json.loads((Path(__file__).parent/"demo_cards.json").read_text(encoding="utf-8"))

BASICS = DEMO["basics"]

def demo():
    """A binder of real Magic cards from Scryfall, copies spread like the fictional one before."""
    cards = {}
    def add(c, role=None, kind="normal"):
        i = len(cards)
        tags = [role] if role else []
        if "Creature" in c["type"]:
            tags.append("Kreatur")
            if role == "Elf" and c["mana"] <= 2:
                tags.append(ROLES[0])
        if "Land" in c["type"]:
            tags.append("Land")
        if "Artifact" in c["type"] and not role:
            tags.append("Artefakt")
        cards[f"D{i+1:04d}"] = dict(name=c["name"], color=c["color"], tags=tags, kind=kind, mana=c["mana"],
                                    img=c["img"], type=c["type"], pocket=f"{i//18+1:02d} · {i%18+1:02d}")
    used = {}
    def pick(key):
        options = DEMO["roles"][key]
        n = used.get(key, 0)
        used[key] = n + 1
        return options[n % len(options)]
    for c in COLORS:
        for i in range(108):
            r = random.choice(TAGS[c]) if i >= 75 else TAGS[c][i%5]
            add(pick(c+":"+ROLES[r]), ROLES[r])
    for pair, options in DEMO["pairs"].items():
        for card in options:
            add(card, "Kreatur" if "Creature" in card["type"] else None)
    special = DEMO["special"]
    for i in range(8):
        add(special[SIGNS[i//2]+" Signet"], ROLES[8], "sign")
        add(special["Ash Barrens" if i%2 else "Evolving Wilds"], ROLES[8], "wild")
        add(special["Prophetic Prism"], ROLES[8], "wild")
    add(special["Keeper of Kookus"], None, "legend")
    add(special["Trading Post"], None, "legend")
    for card in DEMO["artifacts"]:
        add(card, None)
    return cards

def inventory(g):
    taken=set(g["returns"]) | set(g["shop"]) | set(g.get("bazaar",[]))
    for p in g["players"].values():
        taken.update(p["cards"])
        if p.get("offer"):
            taken.update(p["offer"]["ids"])
    for group in (g.get("carousel") or {}).get("groups",[]):
        taken.update(x["id"] for x in group["items"])
    return {i:c for i,c in g["cards"].items() if i not in taken}

def basics_left(g):
    """Basic lands per colour nobody holds. Lands on offer and in the whirl of time count as gone."""
    left={c:g.get("landpool",BASIC_STOCK)-sum(p["lands"].get(c,0) for p in g["players"].values()) for c in COLORS}
    shown=[i for p in g["players"].values() if p.get("offer") for i in p["offer"]["ids"]]
    shown+=[x["id"] for group in (g.get("carousel") or {}).get("groups",[]) for x in group["items"] if not x["by"]]
    for i in shown:
        if i.startswith("land-"):
            left[i[5]]-=1
    return {c:max(0,n) for c,n in left.items()}

def ley(g, pool):
    result={}
    for c in COLORS:
        left=sum(v["kind"]=="normal" and v["color"]==c for v in pool.values())
        pressure=sum(p["loc"]==c for p in g["players"].values())
        result[c] = 1 if left<6 or pressure>=6 else 2 if left<18 or pressure>=4 else 3
    return result

def in_tier(c,tier):
    """Quests deal in two tiers. Cards without a known rarity (demo, browser import) fit both."""
    r=c.get("rarity")
    return not tier or not r or (r=="common")==(tier=="common")

def distinct(cards,ids,n):
    """Up to n random ids with different names. Second copies only fill the gaps."""
    ids=random.sample(ids,len(ids))
    first,rest,names=[],[],set()
    for i in ids:
        (rest if cards[i]["name"] in names else first).append(i)
        names.add(cards[i]["name"])
    return (first+rest)[:n]

def reward(g,p,quest,pool):
    """Sample distinct copies. Only normal inventory is eligible for fallbacks."""
    c=p["loc"]
    kind=quest.get("kind","rich")
    normal={i:v for i,v in pool.items() if v["kind"]=="normal"}
    everything=normal
    normal={i:v for i,v in everything.items() if in_tier(v,quest.get("rarity"))}
    ids=[]
    fallback=False
    def fresh(hits):
        """Leave out second copies of cards that are already shown, if there is anything else."""
        names={everything[i]["name"] for i in ids}
        return [i for i in hits if everything[i]["name"] not in names] or hits
    def take(match,backup=None):
        nonlocal fallback
        hits=[i for i,v in normal.items() if match(v)]
        if not hits:
            fallback=True
            if backup:
                hits=[i for i,v in normal.items() if backup(v)]
        if not hits:      # the theme of a quest matters more than its tier
            hits=[i for i,v in everything.items() if i not in ids and match(v)]
        if not hits:
            hits=list(normal)
        if hits:
            key=random.choice(fresh(hits))
            ids.append(key)
            normal.pop(key,None)
    def fill(match):
        """Fill up from the quest's tier. The last card comes from the other tier, if a fitting one is left."""
        while len(ids)<show-1 and normal:
            take(match)
        if quest.get("rarity") and show>1 and len(ids)<show:
            other=[i for i,v in everything.items() if i not in ids and not in_tier(v,quest["rarity"]) and match(v)]
            if other:
                ids.append(random.choice(fresh(other)))
        if len(ids)<show and len(normal)<show-len(ids):
            normal.update({i:v for i,v in everything.items() if i not in ids})
        while len(ids)<show and normal:
            take(match)
    area=set(quest.get("area",""))
    def local(v):
        if area:
            return bool(v["color"]) and set(v["color"])<=area
        return c not in COLORS or v["color"]==c
    tag=quest.get("tag")
    show=max(1,quest.get("show",3))
    if kind=="lands":
        land=c if c in COLORS else random.choice(COLORS)
        ids=[f"land-{k}-{n}" for n,k in enumerate(land*min(show,basics_left(g)[land]))]
    elif kind=="wild":
        for land in [True,False]:
            options=[i for i,v in pool.items() if v["kind"]=="wild" and ("Land" in v["tags"])==land]
            require(options,"Yavimaya hat nichts mehr zu geben.")
            ids.append(random.choice(options))
    elif kind=="sign":
        seen={}
        for i,v in pool.items():
            if v["kind"]=="sign":
                seen.setdefault(v["name"],i)
        require(seen,"Alle Petschafte sind vergeben.")
        ids=list(seen.values())
    elif kind in ("bundle","choice"):
        import treasures
        ids=[i for i in treasures.find(pool,quest["cards"]) if i]
        require(ids and (kind=="choice" or len(ids)==len(quest["cards"])),"Diese Belohnung ist bereits vergeben.")
    elif kind=="ruin":      # Grenzo's own collection: damage and destruction, red or black
        ids=distinct(everything,[i for i,v in everything.items() if v["color"] in ("R","B") and "Spotremoval" in v["tags"]],show)
        require(ids,"Grenzo hat gerade nichts Zerstörerisches übrig.")
    elif kind=="fixed":
        require(quest.get("fixed") in pool,"Diese Belohnung ist bereits vergeben.")
        ids=[quest["fixed"]]
    elif kind=="fighters":  # whatever can stand in the sand, lions included
        fill(lambda v:"Creature" in v.get("type",""))
    elif kind in ("any","artifacts"):
        def fits(v):
            return kind=="any" or "Artefakt" in v["tags"] or "Artifact" in v.get("type","")
        if quest.get("rare"):
            finds=[i for i,v in normal.items() if fits(v) and v.get("rarity") in ("rare","mythic")]
            for i in random.sample(finds,min(quest["rare"],len(finds))):
                ids.append(i)
                del normal[i]
        fill(fits)
    else:
        if tag:
            take(lambda v: tag in v["tags"] and local(v),lambda v: tag in v["tags"])
            fallback=not ids or tag not in pool[ids[0]]["tags"]
        else:
            take(local)
        if kind=="rich" and c in COLORS:
            role=random.choices([7,4,6],[50,35,15] if g["round"]<3 else [25,25,50])[0] if c=="G" else random.choice(TAGS[c])
            take(lambda v:local(v) and ROLES[role] in v["tags"],local)
            if random.random()<.5:
                other=random.choice(COLORS.replace(c,""))
                target=random.choice((other,c+other))
                take(lambda v:set(v["color"])==set(target),lambda v: other in v["color"] and set(v["color"])<=set(c+other))
        fill(local)
    return ids,fallback

def code(size=12):
    return secrets.token_urlsafe(size)

