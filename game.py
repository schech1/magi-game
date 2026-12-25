"""Authoritative actions for a single campaign. Server commits only on success."""
import random
import time
import json

TRAVEL=10  # seconds a planeswalker walks to a neighbouring place
ROAD=50    # chance in percent that the first walk along a path brings a Treasure
FINDS=3    # at most this many finds on the road per journey
WARE=1     # what any card costs on the merchant's cart, in Treasure
DOUBLE=10  # chance in percent that a find is worth two Treasure
WARP=2     # seconds of a planeswalk to any place, costs one spark
from world import (COLORS, RING, BIOMES, PLACES, PATHS, ROLES, TAGS, NPCS, QUEST_DEFAULTS, BASICS, BASIC_STOCK, basics_left, OPENS, CONDITIONS, CLUE_CAP, require, code,
                   inventory, demo, reward, distinct, in_tier, ley, routes, default_quests, LAMP)
from tournament import standings, match, draw, advance, result
from cards import collection, pockets, themed
import sphinx
import relics
import minigames
import treasures
import carousel
import cycling
import rites
import lamp
import duel
import race
from pathlib import Path

# Figures a player can choose; purely cosmetic. Drawn in public/cast.js.
LOOKS=("hero","knight","mage","elf","goblin","necro","dwarf","leonin")

LAYOUT=3   # version of places and default quests a room was created with

def new(title="",binder=None):
    """A fresh campaign. Uses the card database when there is one, otherwise the demo binder."""
    pool=binder if binder is not None else collection()
    g=dict(players={},stage="Lobby",round=1,total=3,minutes=5,ap=[16,12,16],
                tie=True,places=PLACES.copy(),paths=PATHS.copy(),cards=dict(pool or demo()),demo=not pool,
                quests=default_quests(),taken=[],shop=[],returns={},games=[],log=[],trades=[],
                clock=0,paused=0,deadline=0,rev=0,winner=None,layout=LAYOUT,title=title.strip()[:48] or "Schatten über Dominaria")
    next(q for q in g["quests"] if q["key"]=="sonnenkelch")["loc"]=random.choice(list(g["places"]))
    lamp.steal(g)
    upgrade(g)
    return g

def upgrade(g):
    """Bring rooms saved by older versions up to the current shape."""
    fresh=not g.get("npcs")
    if fresh:
        now=time.time()
        g["npcs"]={"haendler":dict(loc="H",next=now+90),"norin":dict(loc="B",next=now+120),
                   "wetterlicht":dict(loc="V",next=now+150)}
    g.setdefault("title","Schatten über Dominaria")
    g.setdefault("bazaar",[])
    g.setdefault("firsts",{})
    g.setdefault("feats",[])
    g.setdefault("peace",{})     # region: who received Mangara's diamond there
    g.setdefault("dug",{})       # colour: who dug up that diamond
    g.setdefault("carousel",None)
    g.setdefault("honors",{})    # prizes only one planeswalker can earn: who has them
    g.setdefault("race",None)
    g.setdefault("flown","")     # who flew with the Weatherlight last on this journey
    g.setdefault("handing",{})   # card on its way to its player: sides that confirmed
    for i,back in g["returns"].items():
        if isinstance(back,str):    # older rooms only kept the name
            g["returns"][i]=dict(player=next((k for k,t in g["players"].items() if t["name"]==back),""),name=back,ok=[])
    for q in g["quests"]:
        for k,v in QUEST_DEFAULTS.items():
            q.setdefault(k,v)
    if not any(q.get("kind") for q in g["quests"]):
        old=[{**QUEST_DEFAULTS,**q,"kind":"fixed" if q.get("fixed") else "rich","show":3} for q in g["quests"]]
        g["quests"]=default_quests()+old
    g.setdefault("owed",[])
    for p in g["players"].values():
        p.setdefault("home",p["loc"])
        p.setdefault("saved",0)
        p.setdefault("found",list(g["places"]))      # older rooms knew every way from the start
        p.setdefault("spots",[])
        p.setdefault("unlocked",[])
        p.setdefault("rumors",[])
        p.setdefault("sphinx",dict(asked=0,right=0))
        p.setdefault("heard",[])
        p.setdefault("known",list(dict.fromkeys(p.get("visited",[])+[p["loc"]])))
        if "trails" not in p:       # older rooms never noted who walked where
            p["trails"]=[w for w in ways(g) if set(w)<=set(p["known"])]
        if isinstance(p.get("riddle"),list):
            p["riddle"]=None    # question from an older version
        p.setdefault("deeds",list(p["done"]))
        p.setdefault("digs",0)
        p.setdefault("runes",None)
    if "shop" in g["taken"] or (g["stage"]=="Reise" and not g["shop"] and "karren" not in g["taken"]):
        g["taken"]=[x for x in g["taken"] if x!="shop"]+["karren"]     # the merchant used to wait for his first customer
        restock(g)
        fresh=True
    if g.get("layout",0)<LAYOUT:
        modernize(g)
        fresh=True
    if "dig" not in g:
        relics.prepare(g)
        fresh=True
    if not g.get("demo"):       # the printed trays are divided anew when the card pool changes
        now,why=pockets(),themed()
        for c in g["cards"].values():
            here=now.get((c["name"],c.get("set"),c.get("number"),c.get("foil")))
            if here and c["pocket"]!=here:
                c["pocket"]=here
                fresh=True
            if here and c.get("themes")!=why.get(c["name"]):
                c["themes"]=why.get(c["name"])
                fresh=True
    return fresh

def modernize(g):
    """Older rooms get the new places and the current rules of the built-in quests."""
    have={q["key"] for q in g["quests"]}
    for k in "DP":
        if k in g["places"]:
            continue
        g["places"][k]=PLACES[k]
        g["paths"][k]=PATHS[k]
        for other in PATHS[k]:
            if other in g["paths"] and k not in g["paths"][other]:
                g["paths"][other]+=k
        g["quests"]+=[q for q in default_quests() if q["loc"]==k and q["key"] not in have]
    rules={q["key"]:q for q in default_quests()}
    for q in g["quests"]:
        q.pop("lands",None)
        if q["key"] in rules:
            q.update({k:rules[q["key"]][k] for k in ("gift","basics")})
    for p in g["players"].values():
        if p.get("offer") and not p["offer"].pop("paid",True):
            p["offer"]=None     # a preview from the time when quests could be scouted
    if g["stage"]=="Reise":
        g["bazaar"]=[i for i in g["bazaar"] if in_tier(g["cards"][i],"uncommon")]
    g["layout"]=LAYOUT

def wander(g,force=False):
    """NPCs move now and then. Norin avoids planeswalkers, the Weatherlight flies anywhere."""
    now=time.time()
    changed=False
    occupied={p["loc"] for p in g["players"].values() if not p["out"]}
    for key,n in g["npcs"].items():
        if not force and now<n["next"]:
            continue
        if key=="haendler":
            options=routes(g,n["loc"])
        elif key=="norin":
            options=[k for k in g["places"] if k!=n["loc"] and k not in occupied] or [k for k in g["places"] if k!=n["loc"]]
        else:
            options=[k for k in g["places"] if k!=n["loc"]]
        n["loc"]=random.choice(options)
        if key=="haendler" and n["loc"] in occupied:
            restock(g)
        n["next"]=now+random.uniform(70,160)
        changed=True
    return changed

def log(g,message):
    g["log"]=(g["log"]+[message])[-80:]

def feat(g,me,title,loc):
    """A deed everyone may know about. The Observer Mode moves the camera there."""
    g["feats"]=(g.get("feats",[])+[dict(id=code(6),player=me,title=title,loc=loc)])[-6:]

DISCOVER=True       # tests of other things switch the slow start off

def spot(p,loc):
    """A planeswalker discovers a way. The browser shows a picture of the place."""
    if loc not in p["found"]:
        p["found"].append(loc)
        p["spots"].append(dict(id=code(6),loc=loc,known=loc in p["known"]))

def open_routes(g,p):
    """Neighbours a planeswalker may walk to: only the ways already discovered."""
    return [k for k in routes(g,p["loc"]) if k in p["found"]]

BUILTIN={q["key"] for q in default_quests()}
def explored(g,p,loc):
    """A region shows everything it has to offer only after somebody has explored it."""
    k="erkunde"+loc
    return not DISCOVER or loc not in COLORS or k in p["done"] or all(q["key"]!=k for q in g["quests"])

def discover(p,loc):
    """Places somebody has been to stay clear of mist for the whole campaign."""
    if loc not in p.setdefault("known",[]):
        p["known"].append(loc)

def path(a,b):
    return "".join(sorted(a+b))

def ways(g):
    """Every road of the map once, named after its two ends."""
    return sorted({path(a,b) for a in g["places"] for b in routes(g,a)})

def daytime(g):
    """How far the shared day has come, 0 (dawn) to 1 (dusk), in rough steps so nobody's sparks are given away."""
    active=[p for p in g["players"].values() if not p["out"]]
    if g["stage"]!="Reise" or not active:
        return 0
    spent=[1 if p["ready"] else 1-min(1,p["ap"]/max(1,p.get("dawn",0) or p["ap"] or 1)) for p in active]
    return round(sum(spent)/len(spent)*5)/5

def trophies(g,me):
    """The five finest cards of the winner."""
    rank={"mythic":3,"special":2,"rare":2,"uncommon":1}
    own=[i for i in g["players"][me]["cards"] if i in g["cards"] and "Land" not in g["cards"][i]["tags"]]
    return sorted(own,key=lambda i:(g["cards"][i]["kind"]!="legend",-rank.get(g["cards"][i].get("rarity"),0),-g["cards"][i]["mana"]))[:5]

def name(value,limit=28):
    require(isinstance(value,str) and 0<len(value.strip())<=limit,"Ungültiger Name.")
    return value.strip()

def join(g,d):
    require(g["stage"]=="Lobby" and len(g["players"])<8,"Die Runde läuft oder ist voll.")
    n=name(d["name"],18)
    require(not any(p["name"].casefold()==n.casefold() for p in g["players"].values()),"Name schon belegt.")
    require(d["loc"] in list(COLORS),"Wähle ein Startgebiet.")
    look=d.get("look","hero")
    require(look in LOOKS,"Wähle eine Figur.")
    key=code(5)
    g["players"][key]=dict(name=n,look=look,loc=d["loc"],home=d["loc"],known=[d["loc"]],found=list(d["loc"]+RING[d["loc"]] if DISCOVER else g["places"]),spots=[],trails=[],cards=[],sent=[],history=[],lands={k:0 for k in COLORS},
                          coins=1,hints=2,ap=0,done=[],counts={},offer=None,ready=False,visited=[],flags=[],out=False,deck=[],
                          unlocked=[],rumors=[],sphinx=dict(asked=0,right=0),heard=[],deeds=[],digs=0,runes=None)
    return key

def clue(p,n=1):
    """Clues gained, up to the notebook's limit. Returns how many were actually noted."""
    gained=max(0,min(n,CLUE_CAP-p["hints"]))
    p["hints"]+=gained
    return gained

def locked(q):
    """A quest with a price has to be unlocked with clues or Treasure first."""
    return bool(q.get("price_hints") or q.get("price_coins"))

def missing(p,q):
    return max(0,q.get("price_hints",0)-p["hints"])+max(0,q.get("price_coins",0)-p["coins"])

def lost(g,p,q):
    """Rumours nobody needs any more: done, taken by somebody else, or not meant for this planeswalker."""
    k=q["key"]
    return ((q.get("limit")=="player" and k in p["done"]) or (q.get("limit")=="global" and k in g["taken"])
            or (q.get("cond")=="compass" and treasures.found_compass(p))
            or (q.get("kind")=="bundle" and not all(treasures.find(inventory(g),q["cards"]))))

def reveal(g,p,loc):
    """At most one new rumour per visit: the first locked quest here that is almost affordable."""
    if g["stage"]=="Deckbau" or not explored(g,p,loc):
        return ""
    for q in g["quests"]:
        k=q["key"]
        if (q["loc"]==loc and locked(q) and k not in p["unlocked"] and k not in p["rumors"]
                and q.get("phase",1)<=g["round"] and missing(p,q)<=q.get("near",1)
                and not lost(g,p,q)):
            p["rumors"].append(k)
            return "Ein Gerücht macht die Runde: „"+q["title"]+"“"
    return ""

def rumors(g,p):
    """Rumours heard about the current place that are not unlocked yet. They stay once heard."""
    return [q for q in g["quests"] if q["loc"]==p["loc"] and q["key"] in p["rumors"] and q["key"] not in p["unlocked"]
            and q.get("phase",1)<=g["round"] and not lost(g,p,q)]

def unlock(g,p,key,pool):
    q=next((q for q in rumors(g,p) if q["key"]==key),None)
    require(q,"Dieses Gerücht kennst du hier nicht.")
    require(not missing(p,q),"Dir fehlen noch Hinweise oder Treasure.")
    p["hints"]-=q.get("price_hints",0)
    p["coins"]-=q.get("price_coins",0)
    p["unlocked"].append(key)
    if q["kind"]=="bundle" and not q["cost"]:
        explore(g,p,dict(action="take",key=key),pool)     # the clues were the whole price
    return "Der Nebel lichtet sich: „"+q["title"]+"“"

# Black market in the bazaar: a targeted search, paid only with what you found on the way.
MARKET_COINS=1
MARKET_HINTS=1
MARKET_SHOW=2

def market(g,pool):
    """Which colours still have a free card for each role: {role: "WUB..."}."""
    found={}
    for v in pool.values():
        if v["kind"]!="normal":
            continue
        for r in v["tags"]:
            if r in ROLES:
                found.setdefault(r,set()).update(ch for ch in v["color"] if ch in COLORS)
    return {r:"".join(c for c in COLORS if c in found.get(r,())) for r in ROLES if found.get(r)}

def blackmarket(g,p,d,pool):
    role,color=d.get("role"),d.get("color")
    require(p["loc"]=="H","Den Schwarzmarkt findest du nur im Basar.")
    require(p["coins"]>=MARKET_COINS and p["hints"]>=MARKET_HINTS,"Der Händler will Treasure und einen Hinweis sehen.")
    require(role in ROLES and color in COLORS,"Unbekannte Suche.")
    hits=[i for i,v in pool.items() if v["kind"]=="normal" and role in v["tags"] and color in v["color"]]
    require(hits,"So etwas hat der Schwarzmarkt gerade nicht.")
    p["coins"]-=MARKET_COINS
    p["hints"]-=MARKET_HINTS
    ids=distinct(g["cards"],hits,MARKET_SHOW)
    if len({g["cards"][i]["name"] for i in ids})==1:
        ids=ids[:1]     # two copies of the same card are no choice
    q=dict(key="schwarzmarkt",title="Schwarzmarkt",kind="market",cost=0,take=1,show=len(ids))
    p["offer"]=dict(id=code(6),ids=ids,q=q,take=1,sub=False,bonus=0)

# Commodore Guff's adventurers' guild: the safety net for a library that is too small.
DECK_MIN=[30,40,60]
GUILD_SPARE=4

def special_card(c):
    """Quest cards glitter and are never taken away by a quest or a character."""
    return bool(c.get("special")) or c["kind"] in ("legend","quest")

def library(p):
    """All cards a planeswalker owns, basic lands included."""
    return len(p["cards"])+sum(p["lands"].values())

def artifacts(g,p):
    """Artifacts the guild may take. Special cards and cards in open trades are safe."""
    taken=busy(g)
    return [i for i in p["cards"] if g["cards"][i]["kind"] in ("normal","guild") and "Artefakt" in g["cards"][i]["tags"]
            and not special_card(g["cards"][i]) and i not in taken]

def guild(g,p):
    """What Guff would do right now. state: help, sparks (still some left), full or done."""
    goal=DECK_MIN[tier(g)]+GUILD_SPARE
    need=max(0,goal-library(p))
    state="done" if "guild" in p["flags"] else "sparks" if p["ap"] else "help" if need else "full"
    price="donation" if p["coins"] or p["hints"] else "artifact" if artifacts(g,p) else "free"
    return dict(state=state,need=need,goal=goal,price=price)

def placeholders():
    return json.loads(Path(__file__).with_name("placeholders.json").read_text(encoding="utf-8"))

def mint(g,card,prefix):
    """Add a stand-in copy that is not in the binder and return its id."""
    n=1
    while f"{prefix}{n:03d}" in g["cards"]:
        n+=1
    g["cards"][f"{prefix}{n:03d}"]=dict(card)
    return f"{prefix}{n:03d}"

def guild_cards(g,p,pool,n):
    """A random but playable selection: castable colours only, leaning towards the planeswalker's lands."""
    weight={c:p["lands"][c] for c in COLORS}
    for i in p["cards"]:
        if "Land" in g["cards"][i]["tags"]:
            for c in g["cards"][i]["color"]:
                weight[c]+=1
    if not any(weight.values()):
        for i in p["cards"]:
            for c in g["cards"][i]["color"]:
                weight[c]+=1
    if not any(weight.values()):
        weight={c:int(c==p["home"] or p["home"] not in COLORS) for c in COLORS}
    if not any(c["kind"]=="guild" and not c.get("placeholder") for c in g["cards"].values()):
        # Until the guild owns real cards there is one stand-in per colour.
        cards=placeholders()["guild"]
        return [mint(g,{**cards[c],"placeholder":True},"P"+c) for c in random.choices(COLORS,[weight[c] for c in COLORS],k=n)]
    source=[i for i,v in pool.items() if v["kind"]=="guild" and not v.get("placeholder") and "Land" not in v["tags"]
            and all(weight[c] for c in v["color"])]
    def score(i):
        v=g["cards"][i]
        w=sum(weight[c] for c in v["color"])/len(v["color"]) if v["color"] else max(weight.values())/3
        if "Kreatur" in v["tags"]:
            w*=2
        return w/3 if v["mana"]>=6 else w
    ids=[]
    while source and len(ids)<n:
        i=random.choices(source,[score(i) for i in source])[0]
        source.remove(i)
        ids.append(i)
    return ids

def join_guild(g,p,pool):
    deal=guild(g,p)
    require(p["loc"]=="H","Commodore Guff sitzt im Basar.")
    require(deal["state"]=="help",{"done":"Die Gilde hilft nur einmal pro Etappe.","sparks":"Du hast noch Funken übrig.",
                                   "full":"Deine Bibliothek ist groß genug."}.get(deal["state"],""))
    lost=random.choice(artifacts(g,p)) if deal["price"]=="artifact" else ""
    ids=guild_cards(g,p,pool,deal["need"]+int(bool(lost)))
    require(ids,"Die Gilde hat keine passenden Karten mehr.")
    if deal["price"]=="donation":
        p["coins"]=p["hints"]=0
        msg="Commodore Guff nimmt deine Spende dankend entgegen."
    elif lost:
        discard(g,p,lost)
        msg="Commodore Guff behält „"+(g["cards"][lost].get("name_de") or g["cards"][lost]["name"])+"“ für seine Sammlung."
    else:
        msg="Commodore Guff seufzt und schiebt dir einen Stapel Karten hin."
    p["flags"].append("guild")
    q=dict(key="gilde",title="Abenteurergilde",kind="guild",cost=0,take=len(ids),show=len(ids))
    p["offer"]=dict(id=code(6),ids=ids,q=q,take=len(ids),sub=False,bonus=0)
    return msg

def barter(g,p):
    """What the merchant would take from this planeswalker."""
    return [i for i in loose(g,p) if fine(g["cards"][i])]

def dealing(g,p):
    """Can the merchant and this planeswalker still do business?"""
    return bool(g["shop"]) and ("tausch" not in p["flags"] and bool(barter(g,p)) or p["coins"]>=WARE)

def advisers(g,p):
    """Characters here who have nothing else for a planeswalker without clues. Each helps once per journey."""
    if p["hints"]:
        return []
    here=[]
    if p["loc"]=="H" and guild(g,p)["state"]!="help":
        here.append("guff")
    if p["loc"]==g["npcs"]["haendler"]["loc"] and not dealing(g,p):
        here.append("haendler")
    if p["loc"]==g["npcs"]["wetterlicht"]["loc"] and "wetterlicht" in p["flags"]:
        here.append("wetterlicht")
    return [n for n in here if "rat-"+n not in p["flags"]]

def counsel(g,p,npc):
    require(npc in advisers(g,p),"Hier weiß gerade niemand Rat für dich.")
    p["flags"].append("rat-"+npc)
    clue(p)
    news=reveal(g,p,p["loc"])
    return "+1 Hinweis"+(" · "+news if news else "")

def colours(g,p):
    """Colours a planeswalker has lands or cards for."""
    return {c for c in COLORS if p["lands"][c]} | {c for i in p["cards"] for c in g["cards"][i]["color"]}

def gift(g,p,pool,n,rarities):
    """Up to n cards of the wanted rarities, in the planeswalker's colours where possible."""
    normal=[i for i,v in pool.items() if v["kind"]=="normal"]
    wanted=[i for i in normal if g["cards"][i].get("rarity") in rarities] or normal
    mine=colours(g,p)
    fit=[i for i in wanted if set(g["cards"][i]["color"])<=mine]
    source=fit if len(fit)>=n else wanted
    return distinct(g["cards"],source,n)

def present(p,ids,title):
    q=dict(key="sphinx",title=title,kind="sphinx",cost=0,take=1,show=len(ids))
    p["offer"]=dict(id=code(6),ids=ids,q=q,take=1,sub=False,bonus=0)

PRIZE="Sphinx's Revelation"
PRIZES=2
def prize(g,p):
    """One of the two copies of Sphinx's Revelation, at most one per planeswalker."""
    if not any(c["name"]==PRIZE for c in g["cards"].values()):
        card=placeholders()["prize"]
        for _ in range(PRIZES):
            mint(g,card,"SPHINX")
    if any(g["cards"].get(i,{}).get("name")==PRIZE for i in p["history"]):
        return ""
    return next((i for i,v in inventory(g).items() if v["name"]==PRIZE),"")

def master_open(p):
    return p["sphinx"]["asked"]>=sphinx.ASK and p["sphinx"]["right"]==sphinx.ASK and "master" not in p["flags"]

def riddle(g,me,p):
    require(p["loc"]=="V","Die Enigmasphinx wacht im Visitarium.")
    require(not p.get("riddle"),"Beantworte erst die offene Frage.")
    master=p["sphinx"]["asked"]>=sphinx.ASK
    require(not master or master_open(p),"Die Sphinx schweigt bis zur nächsten Etappe.")
    require(not master or p["ap"]>=1,"Die Meisterfrage kostet einen Funken.")
    q=sphinx.ask(g,me,p["heard"])
    require(q,"Die Sphinx hat gerade keine Frage für dich.")
    if master:
        p["ap"]-=1
        p["flags"].append("master")
    p["heard"].append(q["key"])
    p["riddle"]=dict(q,master=master)

def answer(g,p,value,pool):
    require(p["loc"]=="V" and p.get("riddle"),"Kein Rätsel.")
    r=p["riddle"]
    require(any(value==o[0] for o in r["options"]),"Diese Antwort steht nicht zur Wahl.")
    ok=value in r["right"]
    p["riddle"]=None
    if r["master"]:
        if not ok:
            return "Falsch. „Selbst Meister irren.“"
        i=prize(g,p)
        ids=[i] if i else gift(g,p,pool,1,("rare","mythic","special"))
        if ids:
            present(p,ids,"Die Offenbarung der Sphinx" if i else "Ein seltenes Geschenk der Sphinx")
        return "Richtig! Die Sphinx verneigt sich vor dir."
    s=p["sphinx"]
    s["asked"]+=1
    s["right"]+=int(ok)
    msg="Richtig!" if ok else "Falsch."
    if s["asked"]<sphinx.ASK:
        return msg
    sphinx.trial(g,p,s["right"])
    if s["right"]==0:
        return msg+" Die Sphinx wendet den Blick ab."
    if s["right"]==sphinx.ASK:
        ids=gift(g,p,pool,3,("uncommon","rare","mythic","special"))
        if ids:
            present(p,ids,"Die Gunst der Sphinx")
        return msg+" Alle drei Rätsel gelöst!"
    p["coins"]+=int(s["right"]==2)
    news=reveal(g,p,p["loc"]) if clue(p) else ""
    return msg+(" Lohn: 1 Treasure und 1 Hinweis" if s["right"]==2 else " Lohn: 1 Hinweis")+(" · "+news if news else "")

GIFTS=8
def find_gift(g,p,title):
    """The card everybody finds once at a place, e.g. Archaeological Dig at the dig site."""
    if any(g["cards"].get(i,{}).get("name")==title for i in p["history"]):
        return ""
    if not any(c["name"]==title for c in g["cards"].values()):
        card=placeholders().get("gifts",{}).get(title)
        for _ in range(GIFTS if card else 0):
            mint(g,card,"FUND")
    return next((i for i,v in inventory(g).items() if v["name"]==title),"")

# The stall in the bazaar: better cards for Treasure, new ones every journey.
STALL=8
def stall_price(c):
    return 2 if c.get("rarity") in ("rare","mythic") else 1

def stock_stall(g):
    free=[i for i,v in inventory(g).items() if v["kind"]=="normal"]
    return distinct(g["cards"],[i for i in free if in_tier(g["cards"][i],"uncommon")],STALL)

def restock(g):
    """Free places on the merchant's cart are filled whenever somebody meets him. What was swapped stays for all to see."""
    size=max(4,len(g["players"])+1)
    ware=[i for i,v in inventory(g).items() if fine(v)]
    g["shop"]+=distinct(g["cards"],ware,max(0,min(size-len(g["shop"]),len(ware))))

def fine(c):
    """The merchant only deals in good ware: ordinary cards, but no commons and no lands."""
    return c["kind"]=="normal" and not special_card(c) and "Land" not in c["tags"] and in_tier(c,"uncommon")

def tier(g):
    return min(g["round"]-1,2)

def bonus(g,p,q):
    """Basic lands on top of a quest in one of the five regions: 3 for exploring it, 1 for the first other quest of a journey."""
    loc=p["loc"]
    if loc not in COLORS or q.get("kind")=="lands" or not q["cost"]:
        return 0
    return 3 if q["key"]=="erkunde"+loc else int(not p["counts"].get(loc))

def fulfilled(g,me,p,q):
    """Entry conditions the game master set for a quest."""
    cards=[g["cards"][i] for i in p["cards"]]
    n=q.get("count",0)
    cond=q.get("cond") or ("role" if q.get("need") else "")
    if cond=="role":
        return sum(q["need"] in c["tags"] for c in cards)>=n
    if cond=="color":
        return sum(q.get("color","") in c["color"] for c in cards if q.get("color"))>=n
    if cond=="artifacts":
        return sum("Artefakt" in c["tags"] or "Artifact" in c.get("type","") for c in cards)>=n
    if cond=="lands":
        return sum(p["lands"].values())+sum("Land" in c["tags"] for c in cards)>=n
    if cond=="allcolors":
        return set(COLORS)<=set("".join(c["color"] for c in cards))
    if cond=="first":
        return g.get("firsts",{}).get(q["loc"])==me
    if cond=="card":
        return any(c["name"].casefold()==q.get("card","").strip().casefold() for c in cards)
    if cond=="compass":
        return not treasures.found_compass(p)
    if cond=="hunt":
        return treasures.hunter(g,p)
    if cond=="polish":      # the lamp stands in Shiv once Kookus has left it
        return "kookus" in g["taken"]
    return True

def quests(g,p,pool):
    c=p["loc"]
    options=[]
    for q in g["quests"]:
        k=q["key"]
        if c not in (q["loc"],q.get("also")) or q.get("phase",1)>g["round"]:
            continue
        limit=q.get("limit","repeat")
        if (limit=="player" and k in p["done"]) or (limit=="phase" and k in p["flags"]) or (limit=="global" and k in g["taken"]):
            continue
        if not explored(g,p,c) and k in BUILTIN and k not in ("erkunde"+c,"streif"+c):
            continue
        if g["stage"]=="Deckbau" and q["cost"]:     # while decks are built, only what costs no sparks stays open
            continue
        if locked(q) and k not in p.get("unlocked",[]):
            continue
        me=next((i for i,t in g["players"].items() if t is p),None)
        if not fulfilled(g,me,p,q):
            continue
        kind=q.get("kind","rich")
        if kind=="fixed" and q.get("fixed") not in pool:
            continue
        if kind in ("sign","wild") and not any(v["kind"]==kind for v in pool.values()):
            continue
        if kind in ("bundle","choice"):
            left=treasures.find(pool,q["cards"])
            if not (all if kind=="bundle" else any)(left):
                continue
        if kind=="lands" and c not in COLORS:
            continue
        options.append(q.copy())
    strength=ley(g,pool).get(c,3)
    for q in options:
        if q.get("kind") in ("cards","rich","any","artifacts") and q.get("limit","repeat")=="repeat":
            q["take"]=max(1,q["take"]-(3-strength))
    return options

def gain(g,p,ids):
    for i in ids:
        if i.startswith("land-"):
            p["lands"][i[5]]+=1
        else:
            p["cards"].append(i)
            p["history"].append(i)

def finish(g,p,chosen):
    o=p["offer"]
    require(o and len(chosen)<=o["take"] and len(set(chosen))==len(chosen)
            and (o["q"].get("kind") not in ("relic","choice") or chosen) and (o["q"].get("kind")!="bundle" or len(chosen)==o["take"])
            and all(i in o["ids"] for i in chosen),"Bitte höchstens die angezeigte Anzahl wählen.")
    gain(g,p,chosen)        # what stays behind brings nothing
    p["offer"]=None
    p["last"]=chosen
    if o["q"]["key"]=="schwarzmarkt" and chosen:
        treasures.deal(g,p)
    return ""

def explore(g,p,d,pool):
    action=d["action"]
    o=p["offer"]
    if action=="pick":
        require(o and o["id"]==d["id"],"Angebot abgelaufen.")
        return finish(g,p,d["ids"])
    require(not o,"Nimm zuerst deine Belohnung an.")
    q=next((q for q in quests(g,p,pool) if q["key"]==d["key"]),None)
    require(q,"Diese Quest ist nicht mehr verfügbar.")
    require(p["ap"]>=q["cost"],"Nicht genug Funken.")
    ids,sub=reward(g,p,q,pool)
    require(ids,"Hier gibt es nichts mehr zu holen.")
    if q.get("tag") and sub:
        require(d.get("fallback"),"Die gewünschte Rolle ist vergriffen. Stattdessen andere Karten nehmen?")
    loc=p["loc"]
    k=q["key"]
    if loc in COLORS and len(ids)>2 and random.randrange(100)<q.get("basics",0) and basics_left(g)[loc]:
        ids[random.randrange(1,len(ids)-1)]="land-"+loc+"-0"
    p["ap"]-=q["cost"]
    o=p["offer"]=dict(id=code(6),ids=ids,q=q,take=min(q["take"],len(ids)),sub=sub,bonus=0)
    extra=bonus(g,p,q)
    if extra:
        got=min(extra,basics_left(g)[loc])
        p["lands"][loc]+=got
        o.update(bonus=got,lands={loc:got} if got else {})
        if got<extra:
            o["scarce"]=dict(loc=loc,n=extra-got)
            owe(g,p,loc,extra-got)
    if k!="erkunde"+loc and q["cost"]:
        p["counts"][loc]=p["counts"].get(loc,0)+1
    if q.get("gift"):
        extra=find_gift(g,p,q["gift"])
        if extra:
            gain(g,p,[extra])
            o["gift"]=extra
    limit=q.get("limit","repeat")
    if limit=="player":
        p["done"].append(k)
    if limit=="phase":
        p["flags"].append(k)
    if limit=="global":
        require(k not in g["taken"],"Ein anderer Planeswalker war schneller.")
        g["taken"].append(k)
        if k=="kookus":     # the lamp stays in Shiv, its finder has had a djinn
            p["done"].append("lampe")
            for i in [i for i in p["cards"] if g["cards"][i]["name"]==LAMP][:1]:
                discard(g,p,i)
        log(g,p["name"]+" hat „"+q["title"]+"“ vollendet.")
        feat(g,next(i for i,t in g["players"].items() if t is p),q["title"],loc)
    if k not in p["deeds"]:
        p["deeds"].append(k)
    p["coins"]+=q.get("coins",0)
    if DISCOVER:
        if k.startswith("streif"):
            spot(p,"H")
        if k=="erkunde"+loc:
            if loc in OPENS and OPENS[loc] in g["places"]:
                spot(p,OPENS[loc])
            if sum("erkunde"+c in p["done"] for c in COLORS)>1:
                spot(p,"P")
            clue(p,q.get("hints",0))
            return reveal(g,p,loc)
    if clue(p,q.get("hints",0)):
        return reveal(g,p,loc)

# The supply of basic lands is limited. Whoever comes too late is remembered, and the Reflecting Pool calls for lands.
CALLED={"W":"Ebenen","U":"Inseln","B":"Sümpfen","R":"Gebirgen","G":"Wäldern"}
ONE={"W":"Eine Ebene","U":"Eine Insel","B":"Ein Sumpf","R":"Ein Gebirge","G":"Ein Wald"}

def tell(p,text):
    p["news"]=dict(id=code(6),text=text)

def owe(g,p,c,n):
    me=next(i for i,t in g["players"].items() if t is p)
    if all(x["color"]!=c for x in g["owed"]):
        for t in g["players"].values():
            if t is not p and not t["out"]:
                tell(t,"Der Reflecting Pool ruft nach "+CALLED[c]+".")
    g["owed"]+=[dict(player=me,color=c)]*n

def bring(g,x):
    """A land finds the one who has waited for it."""
    g["owed"].remove(x)
    p=g["players"][x["player"]]
    p["lands"][x["color"]]+=1
    tell(p,"Der Pool hat dich nicht vergessen. "+ONE[x["color"]]+" gehört jetzt dir.")

def repay(g):
    """Lands that became free go to those who wait, the longest wait first."""
    owed=[x for x in g["owed"] if not g["players"][x["player"]]["out"]]
    changed=len(owed)<len(g["owed"])
    g["owed"]=owed
    for c in COLORS:
        waiting=[x for x in owed if x["color"]==c]
        for x in waiting[:basics_left(g)[c]] if waiting else []:
            bring(g,x)
            changed=True
    return changed

def calls(g,me):
    """Colours somebody else is waiting for."""
    return [c for c in COLORS if any(x["color"]==c and x["player"]!=me for x in g["owed"])]

def release(g,me,p,c):
    require(p["loc"]=="P","Länder gibst du am Reflecting Pool zurück.")
    x=next((x for x in g["owed"] if x["color"]==c and x["player"]!=me),None)
    require(x and p["lands"].get(c,0)>0,"Der Pool ruft gerade nicht danach.")
    p["lands"][c]-=1
    bring(g,x)
    if clue(p):
        return "Der Pool dankt dir mit einem Hinweis."
    p["coins"]+=1
    return "Der Pool dankt dir mit einem Treasure."

SAVE=2      # sparks that may be kept for the next journey

def roaming(g):
    """The world is open during a journey and while decks are built."""
    return g["stage"] in ("Reise","Deckbau")

def camp(g):
    """Decks are built, but the world stays open for everything that costs no sparks."""
    for p in g["players"].values():
        p.update(saved=min(SAVE,p["ap"]) if g["round"]<g["total"] else 0,ap=0,ready=False)
        p["flags"]=[f for f in p["flags"] if f not in duel.FLAG.values()]      # time for another round in the sand
        for k in "HP":      # trading and swapping lands must be possible for everybody
            spot(p,k)

def close_world(g):
    """Everything still open is settled before the next stage."""
    settle(g,force=True)
    duel.close(g)
    for p in g["players"].values():
        while p["offer"]:       # a deal closed right now can bring a prize of its own
            finish(g,p,p["offer"]["ids"][:p["offer"]["take"]])
        p.update(offer=None,riddle=None)
    g.update(trades=[],deadline=0,paused=0)

def start(g):
    stats=standings(g)
    # A journey has no clock until the game master announces the end of the year.
    g.update(stage="Reise",carousel=None,deadline=0,paused=0,trades=[],bazaar=[])
    g["bazaar"]=stock_stall(g)
    restock(g)
    for i,p in g["players"].items():
        reveal(g,p,p["loc"])   # the place a journey starts from counts as a visit
        p.update(counts={},flags=[],visited=[p["loc"]],ready=False,last=[],riddle=None,runes=None,sphinx=dict(asked=0,right=0),heard=[],
                 ap=g["ap"][tier(g)]+min(2,stats[i]["streak"])+p.get("saved",0),rested=False,saved=0)
        p["dawn"]=p["ap"]
    relics.prepare(g)
    race.prepare(g)
    log(g,"Etappe "+str(g["round"])+" beginnt.")

def close_travel(g):
    close_world(g)
    treasures.ring(g)
    race.begin(g)

def tick(g):
    now=time.time()
    if g["stage"]=="Karussell":
        return carousel.tick(g)
    if g["stage"]=="Rennen":
        return race.tick(g)
    if not roaming(g):
        return False
    landed=settle(g)
    landed=repay(g) or landed
    if g["paused"]:
        return landed
    moved=wander(g) or landed
    if g["deadline"] and now>=g["deadline"]:
        close_travel(g)
        return True
    return moved


def loose(g,p):
    """Ordinary cards a planeswalker may give away: no lands, nothing special, nothing on offer elsewhere."""
    taken=busy(g)
    return [i for i in p["cards"] if i not in taken and g["cards"][i]["kind"]=="normal"
            and not special_card(g["cards"][i]) and "Land" not in g["cards"][i]["tags"]]

def busy(g):
    return {i for t in g["trades"] for i in t["ids"]}|duel.locked(g)

def tint(g,p):
    """The colour a planeswalker owns most cards of, for their glow on the map."""
    counts={c:0 for c in COLORS}
    for i in p["cards"]:
        for c in g["cards"][i]["color"]:
            if c in counts:
                counts[c]+=1
    best=max(counts,key=counts.get)
    return best if counts[best] else ""

def sealed(g,p):
    return any(g["cards"][i]["kind"]=="sign" for i in p["cards"])

def tradeable(g,a,b):
    """Face to face in the Bazaar of Baghdad, or from afar when both carry a signet."""
    return a is not b and not (a["out"] or b["out"]) and (a["loc"]==b["loc"]=="H" or (sealed(g,a) and sealed(g,b)))

def discard(g,p,i):
    require(i in p["cards"] and i not in busy(g),"Karte nicht verfügbar.")
    p["cards"].remove(i)
    # A half confirmed card may already lie in front of the player, so it has to come back as well.
    if i in p["sent"] or g["handing"].pop(i,None):
        if i in p["sent"]:
            p["sent"].remove(i)
        g["returns"][i]=dict(player=next(k for k,t in g["players"].items() if t is p),name=p["name"],ok=[])

def hand(g,me,admin,d):
    """Handing a real card over counts once the game master and the player have both confirmed it."""
    player,ids,out=d["player"],d["cards"],d["way"]=="out"
    side=d["side"]
    t=g["players"].get(player)
    require(side in ("host","guest") and (admin if side=="host" else me==player),"Das bestätigt die andere Seite.")
    require(isinstance(ids,list) and ids and len(set(ids))==len(ids),"Karten prüfen.")
    # The game master's own cards need no second person; an unreachable player can be skipped.
    sides=["host","guest"] if admin and (me==player or d.get("force")) else [side]
    done=[]
    for i in ids:
        if d.get("ok",True) and (t and i in t["sent"] if out else i not in g["returns"]):
            continue    # the other side finished this one a moment ago
        if out:
            require(t and i in t["cards"] and i not in t["sent"],"Diese Karte ist schon ausgegeben oder nicht mehr zugeteilt.")
            require(i not in g["returns"],"Diese Karte muss erst zurückgegeben werden.")
            ok=g["handing"].setdefault(i,[])
        else:
            require(i in g["returns"] and g["returns"][i]["player"]==player,"Diese Rückgabe ist nicht mehr offen.")
            ok=g["returns"][i]["ok"]
        for s in sides:
            if d.get("ok",True) and s not in ok:
                ok.append(s)
            if not d.get("ok",True) and s in ok:
                ok.remove(s)
        if len(ok)==2:
            done.append(i)
            if out:
                t["sent"].append(i)
            else:
                del g["returns"][i]
        if out and len(ok)!=1:
            del g["handing"][i]
    if done:
        name=t["name"] if t else "Unbekannt"
        log(g,("Ausgabe" if out else "Rückgabe")+(" ohne Bestätigung des Spielers" if d.get("force") else "")+" · "+name+" · "+", ".join(done))

def wander_one(g,key):
    n=g["npcs"][key]
    n["next"]=0
    keep={k:v["next"] for k,v in g["npcs"].items() if k!=key}
    for k in keep:
        g["npcs"][k]["next"]=float("inf")
    wander(g)
    for k,v in keep.items():
        g["npcs"][k]["next"]=v

def roadside(p,a,b,wait=0):
    """The first walk along a path lifts its fog for good and can bring a Treasure, a few steps down the road."""
    if path(a,b) in p["trails"]:
        return
    p["trails"].append(path(a,b))
    if p["flags"].count("fund")<FINDS and random.randrange(100)<ROAD:
        p["flags"].append("fund")
        gold=2 if random.randrange(100)<DOUBLE else 1
        p["ahead"]=dict(at=time.time()+wait,met=dict(id=code(6),gold=gold,tale=random.randrange(1000)))   # the browser picks the story
        if not wait:
            find(p)

def find(p):
    p["met"]=p.pop("ahead")["met"]
    p["coins"]+=p["met"]["gold"]

def depart(g,me,p,dest,trip,warp=False,ship=False):
    """Sets out for a place. Whatever waits there is only handed over on arrival, see settle."""
    now=time.time()
    p["due"]=dict(new=dest not in p.get("known",[]),ship=ship)      # clues are rare: a place gives one only once in the whole adventure
    p.update(src=p["loc"],loc=dest,arrive=now+trip,trip=trip,warp=warp)
    p["visited"].append(dest)
    discover(p,dest)
    g.setdefault("firsts",{}).setdefault(dest,me)
    norin=g["npcs"]["norin"]
    if norin["loc"]==dest:
        norin["next"]=max(norin["next"],p["arrive"]+30)     # he only notices when it is too late
    settle(g)

def settle(g,force=False):
    """Hands over what the road and the destination hold, at the moment a planeswalker gets there."""
    now=time.time()
    changed=False
    for p in g["players"].values():
        if p.get("ahead") and (force or now>=p["ahead"]["at"]):
            find(p)
            changed=True
        if p.get("due") and (force or now>=p.get("arrive",0)):
            land(g,p,p.pop("due"))
            changed=True
    return changed

def land(g,p,due):
    loc=p["loc"]
    news=["Die Wetterlicht setzt dich in "+g["places"][loc]+" ab."] if due["ship"] else []
    if due["new"]:
        news.append("Neuer Ort entdeckt · "+("+1 Hinweis" if clue(p) else "dein Notizbuch ist voll"))
    if g["npcs"]["haendler"]["loc"]==loc:
        restock(g)
    if g["npcs"]["norin"]["loc"]==loc:
        wander_one(g,"norin")
        first="norin" not in p["flags"]
        if first:
            p["flags"].append("norin")
        p["spook"]=dict(id=code(6),hint=bool(first and clue(p)))
    news.append(reveal(g,p,loc))
    fresh=[k for k in (RING[loc] if loc in COLORS else "") if k not in p["found"]]      # a region shows the way to its neighbours
    if not fresh and not open_routes(g,p):      # nobody gets stuck where a portal has dropped them
        fresh=[k for k in routes(g,loc) if k in COLORS][:1]
    p["found"]+=fresh
    if fresh:
        news.append("Du siehst einen Weg nach "+" und ".join(g["places"][k] for k in fresh))
    if any(news):
        p["news"]=dict(id=code(6),text=" · ".join(n for n in news if n))

def special(g,me,p,d,pool):
    action=d["action"]
    loc=p["loc"]
    players=g["players"]
    if action=="move":
        dest=d["dest"]
        warp=bool(d.get("warp"))
        require(dest in g["places"] and dest!=loc,"Unbekanntes Ziel.")
        if warp:
            require(g["stage"]=="Reise" or dest in p["found"]+p["known"],"Ins Ungewisse wandelst du erst wieder auf der nächsten Etappe.")
            cost=int(g["stage"]=="Reise" and dest not in treasures.guided(g,p))
            require(p["ap"]>=cost,"Für das Weltenwandeln fehlt dir ein Funke.")
            p["ap"]-=cost
        else:
            require(dest in open_routes(g,p),"Kein direkter Weg. Wandle zwischen den Welten.")
            roadside(p,loc,dest,TRAVEL/4)
        depart(g,me,p,dest,WARP if warp else TRAVEL,warp)
    elif action=="board":
        ship=g["npcs"]["wetterlicht"]
        dest=d["dest"]
        require(ship["loc"]==loc and "wetterlicht" not in p["flags"] and dest in g["places"] and dest!=loc,"Die Wetterlicht nimmt dich nicht mit.")
        p["flags"].append("wetterlicht")
        g["flown"]=me
        ship.update(loc=dest,next=time.time()+90)
        depart(g,me,p,dest,WARP,ship=True)
    elif action=="market":
        return blackmarket(g,p,d,pool)
    elif action=="unlock":
        return unlock(g,p,d["key"],pool)
    elif action=="guild":
        return join_guild(g,p,pool)
    elif action=="counsel":
        return counsel(g,p,d["npc"])
    elif action=="peace":
        return relics.peace(g,me,p,d["cards"])
    elif action=="dig":
        return relics.dig(g,me,p,d["tile"])
    elif action=="brew":
        return minigames.brew(g,p,d["cards"],pool)
    elif action=="kin":
        return rites.call(g,p,d["tribe"],pool)
    elif action=="heirloom":
        return rites.heirloom(g,p,d["tribe"],pool)
    elif action=="altar":
        return rites.sacrifice(g,p,d["cards"],pool)
    elif action=="listen":
        return lamp.listen(g,p,pool)
    elif action=="lamp":
        return lamp.fetch(g,me,p)
    elif action=="touch":
        return lamp.touch(g,p,pool,bool(d.get("take")))
    elif action=="champion":
        return cycling.trade(g,p,d["pack"],d["card"],pool)
    elif action=="runes":
        return minigames.runes(g,me,p,d.get("guess"),pool)
    elif action=="shrine":
        wanted=d["lands"]
        require(loc=="P","Länder tauschst du am Reflecting Pool.")
        require(set(wanted)==set(COLORS) and all(type(n)==int and n>=0 for n in wanted.values())
                and sum(wanted.values())==sum(p["lands"].values()),"Die Zahl der Länder muss gleich bleiben.")
        left=basics_left(g)
        short=next((c for c in COLORS if wanted[c]-p["lands"][c]>left[c]),None)
        require(not short,"So viele Länder dieser Farbe spiegeln sich nicht mehr im Becken.")
        p["lands"]={c:wanted[c] for c in COLORS}
        repay(g)
        return "Das Wasser glättet sich. Deine Länder haben sich verwandelt."
    elif action=="release":
        return release(g,me,p,d["color"])
    elif action=="bazaar":
        i=d["card"]
        require(loc=="H" and i in g["bazaar"],"Diese Karte ist schon verkauft.")
        cost=stall_price(g["cards"][i])
        require(p["coins"]>=cost,"Nicht genug Treasure.")
        p["coins"]-=cost
        g["bazaar"].remove(i)
        gain(g,p,[i])
        log(g,p["name"]+" kauft im Basar.")
        treasures.deal(g,p)
    elif action=="cameo":
        treasures.buy_cameo(g,p,d["card"],pool)
    elif action=="bottle":
        treasures.buy_bottle(g,p,pool)
    elif action=="herald":
        treasures.hire(g,p,pool)
    elif action=="shoot":
        return treasures.shoot(g,me,p,d.get("at"))
    elif action=="swap":        # one card for one card, once per journey, no money involved
        i=d["card"]
        require(loc==g["npcs"]["haendler"]["loc"] and i in g["shop"],"Diese Karte liegt nicht mehr auf dem Karren.")
        require("tausch" not in p["flags"],"Auf dieser Etappe hast du schon mit ihm getauscht.")
        require(d["give"] in barter(g,p),"Diese Karte nimmt er nicht.")
        discard(g,p,d["give"])
        p["flags"].append("tausch")
        g["shop"][g["shop"].index(i)]=d["give"]     # from now on everybody finds it on the cart
        gain(g,p,[i])
        p["last"]=[i]
    elif action=="buy":
        i=d["card"]
        require(loc==g["npcs"]["haendler"]["loc"] and i in g["shop"],"Diese Karte liegt nicht mehr auf dem Karren.")
        require(p["coins"]>=WARE,"Nicht genug Treasure.")
        p["coins"]-=WARE
        g["shop"].remove(i)
        gain(g,p,[i])
        p["last"]=[i]
    elif action=="scrap":
        key=d["resource"]
        ids=d["ids"]
        require(loc=="X" and key in ["ap","coins"] and len(set(ids))==len(ids)==(2 if key=="ap" else 1),"Falsche Anzahl.")
        if key=="ap":
            require(g["stage"]=="Reise","Funken gibt es erst auf der nächsten Etappe wieder.")
            require("scrap" not in p["flags"],"Funken schon erhalten.")
            p["flags"].append("scrap")
        for i in ids:
            require(key=="ap" or "Artefakt" in g["cards"][i]["tags"],"Joven und Chandler zahlen nur für Artefakte.")
            require(g["cards"][i]["kind"]=="normal" and not special_card(g["cards"][i]) and "Land" not in g["cards"][i]["tags"],"Geschützte Karte.")
            discard(g,p,i)
        p[key]+=1
    elif action=="riddle":
        riddle(g,me,p)
    elif action=="answer":
        return answer(g,p,d["answer"],pool)
    elif action=="arena":
        return duel.dare(g,me,d)
    elif action=="reply":
        return duel.reply(g,me,d)
    elif action=="trade":
        other=d["player"]
        b=players[other]
        i=d["card"]
        require(tradeable(g,p,b),"Tauschen geht nur gemeinsam im Bazaar of Baghdad oder wenn ihr beide ein Petschaft tragt.")
        require(i in p["cards"] and i not in busy(g) and 0<=d["price"]<=10,"Diese Karte kannst du gerade nicht anbieten.")
        g["trades"].append(dict(id=code(5),pair=[me,other],ids=[i],price=d["price"]))
    elif action in ("accept","cancel","counter"):
        t=next(t for t in g["trades"] if t["id"]==d["id"])
        require(me in t["pair"],"Fremdes Angebot.")
        g["trades"].remove(t)
        if action=="counter":
            i=d["card"]
            require(me==t["pair"][1] and len(t["ids"])==1 and i in p["cards"] and i not in busy(g),"Tauschangebot prüfen.")
            require(tradeable(g,p,players[t["pair"][0]]),"Handel nicht mehr möglich.")
            g["trades"].append(dict(id=code(5),pair=t["pair"][::-1],ids=[i,t["ids"][0]],price=0))
        if action=="accept":
            a,b=[players[x] for x in t["pair"]]
            price=t["price"]
            i=t["ids"][0]
            require(me==t["pair"][1] and tradeable(g,a,b) and b["coins"]>=price,"Handel nicht mehr möglich.")
            b["coins"]-=price
            a["coins"]+=price
            discard(g,a,i)
            gain(g,b,[i])
            if len(t["ids"])==2:
                j=t["ids"][1]
                discard(g,b,j)
                gain(g,a,[j])
    else:
        raise ValueError("Unbekannte Aktion.")

def configure(g,d):
    require(g["stage"]=="Lobby","Nur in der Lobby änderbar.")
    if d["action"]=="settings":
        require(1<=d["total"]<=12 and 1<=d["minutes"]<=90 and len(d["ap"])==3 and all(1<=x<=100 for x in d["ap"]),"Einstellungen prüfen.")
        for k in ["total","minutes","ap","tie"]:
            g[k]=d[k]
        stock=d.get("landpool",g.get("landpool",BASIC_STOCK))
        require(type(stock)==int and 0<=stock<=500,"Zahl der Standardländer prüfen.")
        g["landpool"]=stock
        if d.get("title"):
            g["title"]=name(d["title"],48)
    elif d["action"]=="place":
        require(len(g["places"])<16,"Auf dieser Karte ist kein Platz mehr.")
        key=code(4)
        g["places"][key]=name(d["title"])
        require(d["loc"] in g["places"] and d["loc"]!=key,"Unbekannter Ort.")
        g["paths"][key]=[d["loc"]]
    elif d["action"]=="quest":
        kinds=("lands","cards","rich","any","artifacts","wild","sign","fixed","bundle","choice","ruin","fighters")
        for k,v in (("price_hints",0),("price_coins",0),("near",1),("rarity","")):
            d.setdefault(k,v)
        require(d["rarity"] in ("","common","uncommon"),"Rarität prüfen.")
        require(d["loc"] in g["places"] and d["kind"] in kinds and d["limit"] in ("repeat","player","phase","global"),"Quest prüfen.")
        require(all(type(d[k])==int and 0<=d[k]<=100 for k in ("show","take","cost","phase","count","coins","hints","price_hints","price_coins","near")),"Ganze Zahlen von 0 bis 100 verwenden.")
        require(1<=d["take"]<=d["show"]<=8 and (d["cost"]>=1 or d["kind"]=="bundle"),"Gezeigte und wählbare Karten prüfen (1 bis 8).")
        require(1<=d["phase"]<=12,"Startrunde prüfen.")
        require(d["kind"]!="lands" or d["loc"] in COLORS,"Standardländer gibt es nur in den fünf Farbregionen.")
        cond=d.get("cond","")
        require(cond in CONDITIONS and d.get("color","") in ("",)+tuple(COLORS),"Bedingung prüfen.")
        require(cond!="role" or d["need"] in ROLES,"Rolle für die Bedingung wählen.")
        require(cond!="color" or d.get("color"),"Farbe für die Bedingung wählen.")
        require(cond!="card" or 0<len(str(d.get("card","")).strip())<=100,"Kartenname für die Bedingung eintragen.")
        q={k:d[k] for k in ("loc","kind","cost","tag","show","take","fixed","limit","need","count","phase","hints","coins","price_hints","price_coins","near","rarity")}
        q.update(cond=cond,color=d.get("color",""),card=str(d.get("card","")).strip()[:100])
        if cond!="role":
            q["need"]=""
        before=next((x for x in g["quests"] if x["key"]==d["key"]),{})
        q.update({k:before.get(k,QUEST_DEFAULTS[k]) for k in ("area","gift","rare","basics")} if before.get("loc")==d["loc"] else {})
        q["cards"]=before.get("cards",[])
        require(q["cards"] or q["kind"] not in ("bundle","choice"),"Diese Belohnung gibt es nur bei den eingebauten Quests.")
        if q["kind"]=="bundle":
            q.update(show=len(q["cards"]),take=len(q["cards"]))
        if q["kind"]=="fixed":
            require(q["fixed"] in g["cards"] and special_card(g["cards"][q["fixed"]]),"Wähle eine Legende oder Questkarte.")
            require(not any(x.get("fixed")==q["fixed"] for x in g["quests"] if x["key"]!=d["key"]),"Diese Legende ist schon an eine Quest gebunden.")
            q.update(limit="global",take=1,show=1)
        else:
            q["fixed"]=""
        q.update(key=d["key"] if any(x["key"]==d["key"] for x in g["quests"]) else code(),title=name(d["title"],55))
        g["quests"]=[x if x["key"]!=q["key"] else q for x in g["quests"]]
        if q not in g["quests"]:
            g["quests"].append(q)
    elif d["action"]=="unquest":
        g["quests"]=[x for x in g["quests"] if x["key"]!=d["key"]]
    elif d["action"]=="title":
        g["title"]=name(d["title"],48)
    elif d["action"]=="import":
        rows=d["rows"]
        require(1<=len(rows)<=4000,"Bitte 1–4000 Exemplare importieren.")
        cards={}
        for r in rows:
            key=name(r["id"])
            require(key.isascii() and key.isalnum() and key not in cards and key not in ["constructor","prototype"],"Ungültige oder doppelte ID "+key)
            c=r["color"]
            require(all(x in COLORS for x in c) and r["kind"] in ["normal","legend","sign","wild"],"Farbe oder Pool prüfen bei "+key)
            img=r.get("img") or ""
            require(img=="" or (isinstance(img,str) and img.startswith("https://cards.scryfall.io/") and len(img)<300),"Bildadresse prüfen bei "+key)
            cards[key]=dict(name=name(r["name"],100),color=c,kind=r["kind"],pocket=name(r["pocket"]),mana=int(r["mana"]),
                            tags=[name(t,50) for t in r["tags"] if t],img=img,type=str(r.get("type",""))[:100])
        g.update(cards=cards,demo=False)
        for q in g["quests"]:
            if q.get("fixed") and q["fixed"] not in cards:
                q["fixed"]=""

def act(g,me,admin,d):
    a=d["action"]
    p=g["players"].get(me)
    if a in ("settings","quest","unquest","title","place","import"):
        require(admin,"Nur Spielleitung.")
        configure(g,d)
        return
    if a=="omen":
        require(admin and g["stage"]=="Reise" and not g["deadline"],"Der Endspurt läuft schon oder ihr seid nicht auf einer Etappe.")
        minutes=d.get("minutes",g["minutes"])
        require(type(minutes)==int and 1<=minutes<=90,"Minuten prüfen (1 bis 90).")
        g["deadline"]=(g["paused"] or time.time())+60*minutes
        log(g,"Das Jahr neigt sich dem Ende zu · noch "+str(minutes)+" Minuten")
        return
    if a=="pause":
        require(admin and g["stage"]=="Reise","Keine Questphase.")
        if not g["paused"]:
            g["paused"]=time.time()
        else:
            delta=time.time()-g["paused"]
            if g["deadline"]:
                g["deadline"]+=delta
            g["paused"]=0
        return
    require(not g["paused"],"Die Partie pausiert.")
    if a=="next":
        require(admin and g["players"] and g["stage"]==d["stage"],"Phase prüfen und Spieler hinzufügen.")
        stage=g["stage"]
        if stage=="Lobby":
            start(g)
        elif stage=="Reise":
            close_travel(g)
        elif stage=="Rennen":
            race.skip(g)
        elif stage=="Karussell":
            carousel.skip(g)
        elif stage=="Deckbau":
            close_world(g)
            g.update(stage="Swiss",bazaar=[])
            draw(g,[i for i,t in g["players"].items() if not t["out"]])
        elif stage in ("Swiss","Finale"):
            require(all(m["winner"] for m in g["games"] if m["kind"]!="Arena"),"Es fehlen Ergebnisse.")
            if g["round"]==g["total"]:
                advance(g)
                if g["winner"]:
                    g["trophies"]=trophies(g,g["winner"])
            else:
                g["round"]+=1
                start(g)
        return
    if a=="resign":
        require(admin and g["stage"] in ("Reise","Deckbau"),"Ausstieg nur vor Auslosung.")
        i=d["player"]
        t=g["players"][i]
        require(not t["out"] and sum(not x["out"] for x in g["players"].values())>1,"Ein Spieler muss bleiben.")
        t.update(out=True,offer=None,ready=True)
        g["trades"]=[trade for trade in g["trades"] if i not in trade["pair"]]
        log(g,t["name"]+" ist ausgestiegen.")
        return
    if a=="result":
        m=result(g,me,admin,d)
        duel.settle(g,m)
        return ""
    if a=="aid":
        require(admin and g["stage"]=="Deckbau","Nur im Deckbau durch die Spielleitung möglich.")
        t=g["players"][d["player"]]
        color=d["color"]
        require(color in list(COLORS),"Farbe prüfen.")
        target=[18,23,36][tier(g)]
        need=target-sum("Land" not in g["cards"][i]["tags"] for i in t["cards"])
        available=[i for i,v in inventory(g).items() if v["kind"]=="normal" and v["color"]==color and v["mana"]<=3 and "Kreatur" in v["tags"]]
        require(need>0 and available,"Ziel erreicht oder keine günstigen Kreaturen in dieser Farbe mehr verfügbar.")
        amount=min(need,len(available),4)
        gain(g,t,random.sample(available,amount))
        log(g,"Abenteurergilde · "+t["name"]+" erhält "+str(amount)+" Karten.")
        return
    if a in ("bet","cheer"):
        require(p and not p["out"],"Du bist kein Teil dieses Rennens.")
        return race.bet(g,me,p,d["runner"]) if a=="bet" else race.cheer(g,me,d["score"])
    if a=="recall":
        require(p and not p["out"],"Du bist nicht Teil dieser Erinnerung.")
        return carousel.pick(g,me,d["card"])
    if a=="hand":
        return hand(g,me,admin,d)
    if p and a not in ("give","remove","correct","extend"):
        require(p.get("arrive",0)<=time.time(),"Du bist noch unterwegs.")
        settle(g)
    if a in ("give","remove","correct","extend"):
        require(admin,"Nur Spielleitung.")
        if a=="extend":
            require(g["deadline"],"Kein Timer.")
            g["deadline"]+=300
            return
        i=d.get("card")
        t=g["players"][d["player"]]
        if a=="give":
            require(i in inventory(g) and g["cards"][i]["kind"]=="normal","Exemplar nicht frei.")
            gain(g,t,[i])
        if a=="remove":
            ids=d.get("cards") or [i]
            for i in ids:
                discard(g,t,i)
            i=", ".join(ids)
        if a=="correct":
            k=d["key"]
            require(k in ("ap","coins","hints") and d["delta"] in [-1,1] and t[k]+d["delta"]>=0,"Wert prüfen.")
            t[k]+=d["delta"]
            i=k+" "+str(d["delta"])
        log(g,"Spielleitung · "+t["name"]+" · "+a+" "+str(i))
        return
    require(p and roaming(g) and not p["out"],"Die Welt ist gerade verschlossen.")
    if a in ("take","pick"):
        p["ready"]=False
        return explore(g,p,d,inventory(g))
    require(not p["offer"],"Bitte erst das offene Angebot abschließen.")
    if a=="ready":
        p["ready"]=not p["ready"]
        if g["stage"]=="Reise":     # camping with sparks left: one extra card in the first duel
            p["rested"]=p["ready"] and p["ap"]>0
        return
    if g["stage"]=="Reise":     # a finished deck stays finished, wherever its owner strolls
        p["ready"]=False
    return special(g,me,p,d,inventory(g))


def view(g,me,admin):
    pool=inventory(g)
    v={k:g[k] for k in ("rev","stage","total","round","places","deadline","paused","winner","games","ap","minutes","tie","demo","title")}
    v["landpool"]=g.get("landpool",BASIC_STOCK)
    v.update(me=me,admin=admin,players={},stats=standings(g),ley=ley(g,pool),log=g["log"] if admin else [],cards={},now=time.time(),
             npcs={k:n["loc"] for k,n in g["npcs"].items()},basics=BASICS,cap=CLUE_CAP)
    def expose(i):
        if i in g["cards"]:
            c=g["cards"][i]
            v["cards"][i]=c if admin else {k:x for k,x in c.items() if k!="pocket"}
    for i,t in g["players"].items():
        v["players"][i]={k:t[k] for k in ("name","loc","ready","out","home")}
        v["players"][i]["look"]=t.get("look","hero")
        v["players"][i]["rested"]=t.get("rested",False)
        v["players"][i]["stock"]=library(t)     # deck progress for the TV board
        v["players"][i].update(src=t.get("src",t["loc"]),eta=round(max(0,t.get("arrive",0)-time.time()),2),tint=tint(g,t),
                               trip=t.get("trip",TRAVEL),warp=t.get("warp",False))
        if admin:
            v["players"][i].update({k:t[k] for k in ("ap","coins","hints","sent","lands","cards")})
            for x in t["cards"]:
                expose(x)
    v.update(day=daytime(g),feats=g.get("feats",[]),trophies=g.get("trophies",[]) if g["winner"] else [],
             ways=ways(g),trails=g["players"][me]["trails"] if me else sorted({w for t in g["players"].values() for w in t["trails"]}),
             found=g["players"][me]["found"] if me else sorted({k for t in g["players"].values() for k in t["found"]}),
             known=g["players"][me].get("known",[]) if me else sorted({k for t in g["players"].values() for k in t.get("known",[])}))
    for i in v["trophies"]:
        expose(i)
    if g["stage"]=="Rennen":
        v["race"]=race.show(g,me)
        for i in v["race"]["prize"]:
            expose(i)
    if g["stage"]=="Karussell":
        v["carousel"]=carousel.show(g,me)
        for group in v["carousel"]["groups"]:
            for x in group["items"]:
                expose(x["id"])
    v["calls"]=calls(g,me)
    if admin:
        v.update(returns=g["returns"],handing=g["handing"],custom=g["quests"],free=len(pool),paths=g["paths"])
        for i in g["returns"]:
            expose(i)
        if g["stage"]=="Lobby":
            v["legends"]={i:c["name"] for i,c in pool.items() if special_card(c)}
    if me:
        p=g["players"][me]
        v["p"]={k:value for k,value in p.items() if k not in ["riddle","history","heard","runes","due","ahead"]}
        soon=[t for t in ((p.get("ahead") or {}).get("at"),p["arrive"] if p.get("due") else None) if t]
        v["wake"]=round(max(0,min(soon)-time.time()),2) if soon else None     # when the browser should ask again
        v.update(routes=open_routes(g,p),riddle={k:p["riddle"][k] for k in ("q","options","master")} if p.get("riddle") and p["loc"]=="V" else None,
                 master=master_open(p),
                 quests=[{k:x for k,x in q.items() if k not in ("fixed","need","cards")} for q in quests(g,p,pool)],
                 rumors=[dict(key=q["key"],title=q["title"],price_hints=q["price_hints"],price_coins=q["price_coins"],
                              ready=not missing(p,q),cost=q["cost"],limit=q.get("limit","repeat")) for q in rumors(g,p)],
                 trades=[t for t in g["trades"] if me in t["pair"]],
                 partners=[i for i,t in g["players"].items() if tradeable(g,p,t)],sealed=sealed(g,p),
                 sealers=[i for i,t in g["players"].items() if t is not p and not t["out"] and sealed(g,t)],
                 aboard="wetterlicht" not in p["flags"],guild=guild(g,p),advisers=advisers(g,p))
        for i in p["cards"]+p.get("last",[]):
            expose(i)
        if not admin:
            v["returns"]={i:b for i,b in g["returns"].items() if b["player"]==me}
            v["handing"]={i:ok for i,ok in g["handing"].items() if i in p["cards"]}
            for i in v["returns"]:
                expose(i)
        v["held"]=[i for i in p["cards"] if i in g["returns"]]     # still with its former owner
        for t in v["trades"]:
            for i in t["ids"]:
                expose(i)
        if p["offer"]:
            for i in p["offer"]["ids"]:
                expose(i)
        lands=carousel.owned(g,p)
        v["landstock"]=dict(n=lands,low=lands<carousel.LOW[tier(g)],need=carousel.LOW[tier(g)],free=basics_left(g))
        v["ring"]=g["honors"].get("ring")
        v["owed"]={c:n for c in COLORS if (n:=sum(x["player"]==me and x["color"]==c for x in g["owed"]))}
        if roaming(g):
            v["guided"]=treasures.guided(g,p) if g["stage"]=="Reise" else [k for k in g["places"] if k in p["found"]+p["known"]]
            v["herald"]=treasures.herald(g,p,pool)
            if p["loc"]=="R":
                v["grenzo"]=race.talk(g)
                v["keepers"]=lamp.keepers(g,p,pool)
                v["polish"]=lamp.dusty(g,p,pool) if p["loc"]=="R" else None
            if p["loc"] in ("G","R") and any(q["key"]=="jagd" and q["key"] not in g["taken"] and all(treasures.find(pool,q["cards"])) for q in g["quests"]):
                v["cliffs"]=treasures.tracks(g,p)
            if p["loc"]=="S":
                v["kin"]=rites.kin(g,p,pool)
                for x in v["kin"]["tribes"]:
                    expose(x["card"])
            if p["loc"]=="A":
                v["arena"]=duel.arena(g,me,p)
                for i in v["arena"]["mine"]+[t["stake"] for t in v["arena"]["dares"] if t["legendary"]]:
                    expose(i)
                for m in g["games"]:
                    if m["kind"]=="Arena" and me in m["pair"] and m["round"]==g["round"]:
                        for i in list(m.get("stakes",{}).values())+[m.get("prize","")]:
                            expose(i)
                v["champion"]=cycling.champion(g,p,pool)
                for x in (v["champion"] or dict(packs=[]))["packs"]:
                    expose(x["card"])
            if p["loc"]=="W":
                v["range"]=treasures.shooting(g,p)
                expose((v["range"] or {}).get("fire"))
            if lamp.suspect(g,p)==p["loc"]:
                v["thief"]=g["thief"]
            v["alive"]=relics.alive(g,me,p)
            v["veiled"]=not explored(g,p,p["loc"])
            if g["stage"]=="Deckbau":       # these all cost sparks
                for k in ("grenzo","keepers","cliffs","champion"):
                    v.pop(k,None)
                if not any(x["free"] and x["n"]>=v["kin"]["goal"] for x in v.get("kin",dict(tribes=[]))["tribes"]):
                    v.pop("kin",None)
                if (v.get("polish") or dict(cost=1))["cost"]:
                    v.pop("polish",None)
                v["rumors"]=[]
            if relics.mangara(g,me,p,p["loc"]):
                found=relics.tokens(g,p,p["loc"])
                v["mangara"]=dict(wants=RING[p["loc"]],cards=found,ready=relics.sealed(found))
            if p["loc"]=="B":
                v["cauldron"]=minigames.cauldron(g,p,pool)
                if g["stage"]=="Reise":
                    v["altar"]=rites.altar(g,p,pool)
                    expose((v["altar"] or {}).get("secret",""))
            if p["loc"]=="U":
                v["circle"]=minigames.circle(p)
            if p["loc"]=="D":
                v["dig"]=dict(field=g["dig"]["field"],left=max(0,relics.DIGS-p["digs"]))
            if v["veiled"]:
                for k in ("grenzo","keepers","polish","cliffs","range","thief","mangara","cauldron","altar","circle"):
                    v.pop(k,None)
        if p["loc"]=="H":
            if p["coins"]>=MARKET_COINS and p["hints"]>=MARKET_HINTS:
                v["market"]=market(g,inventory(g))
            v["bazaar"]=list(g.get("bazaar",[]))
            v["prices"]={i:stall_price(g["cards"][i]) for i in v["bazaar"]}
            v["cameos"]=treasures.cameos(pool)+treasures.aladdin(p,pool)
            v["bottle"]=treasures.bottle(pool)[:1]      # what is inside stays Ali's hint
            for i in v["bazaar"]+v["cameos"]+v["bottle"]:
                expose(i)
        if p["loc"]==g["npcs"]["haendler"]["loc"]:
            v["shop"]=g["shop"]
            v["swap"]=dict(used="tausch" in p["flags"],cards=barter(g,p),price=WARE)
            for i in g["shop"]:
                expose(i)
    return v

