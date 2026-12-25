"""The ten diamonds: five are Mangara's gifts of peace, five lie under the sand of Tocasia's Dig Site."""
import math
import random
import game
from world import COLORS, RING, require, inventory, in_tier

FIELD=25     # tiles of the dig, shared by everybody
DIGS=3       # free digs per planeswalker and journey

def diamond(g,c):
    """A free copy of the diamond of colour c. There are two of each: Mangara's and the buried one."""
    card=game.placeholders()["diamonds"][c]
    for _ in range(2-sum(x["name"]==card["name"] for x in g["cards"].values())):
        game.mint(g,card,"DIAMANT")
    return next((i for i,v in inventory(g).items() if v["name"]==card["name"]),"")

def hand_over(p,i,title,line=""):
    """One card or a list of them, always taken as a whole."""
    ids=i if isinstance(i,list) else [i]
    q=dict(key="relikt",title=title,line=line,kind="relic",cost=0,take=len(ids),show=len(ids))
    p["offer"]=dict(id=game.code(6),ids=ids,q=q,take=len(ids),sub=False,bonus=0)

# Mangara of Corondor comes to a region once somebody has served it in every way.
def services(g,c):
    """The quests of a region that everybody can complete."""
    return {q["key"] for q in g["quests"] if q["loc"]==c and q.get("limit","repeat") in ("player","repeat")
            and q.get("kind") in ("cards","rich","any") and q.get("phase",1)<=g["round"]}

def mangara(g,me,p,c):
    """Is he waiting for this planeswalker in region c? He gives one diamond per region: first come, first served."""
    wanted=services(g,c) if c in COLORS else set()
    return bool(wanted) and c not in g["peace"] and wanted<=set(p["deeds"])

def tokens(g,p,c):
    """Cards that may seal the peace, for each of the two neighbouring regions."""
    taken=game.busy(g)
    mine=[i for i in p["cards"] if i not in taken and g["cards"][i]["kind"] in ("normal","guild")
            and not game.special_card(g["cards"][i]) and "Land" not in g["cards"][i]["tags"]]
    return {k:[i for i in mine if k in g["cards"][i]["color"]] for k in RING[c]}

def sealed(found):
    """Is there one card for each neighbour? A single gold card does not count twice."""
    a,b=found.values()
    return bool(a and b and len(set(a+b))>1)

def peace(g,me,p,ids):
    c=p["loc"]
    require(mangara(g,me,p,c),"Mangara ist nicht hier.")
    found=tokens(g,p,c)
    require(set(ids)==set(RING[c]) and len(set(ids.values()))==2 and all(i in found[k] for k,i in ids.items()),
            "Mangara bittet um je eine Karte aus beiden Nachbarregionen.")
    gem=diamond(g,c)
    require(gem,"Mangara hat diesen Diamanten nicht mehr.")
    for i in ids.values():
        game.discard(g,p,i)
    g["peace"][c]=me
    hand_over(p,gem,"Mangaras Friedensgabe")
    game.feat(g,me,"Frieden mit Mangara",c)
    game.log(g,p["name"]+" erhält einen Diamanten von Mangara.")

# Tocasia's dig: tap a tile until it breaks open. The finds are fixed for the whole table.
def prepare(g):
    """A fresh field for a journey. The diamonds turn up gradually over the campaign."""
    active=[i for i,p in g["players"].items() if not p["out"]]
    n=max(1,min(FIELD,DIGS*len(active)))
    due=min(len(COLORS),math.ceil(len(COLORS)*g["round"]/g["total"]))-len(g["dug"])
    eligible=len(set(active)-set(g["dug"].values()))
    bag=["diamond"]*max(0,min(due,eligible,math.ceil(n/6)))
    bag+=["coin"]*max(1,n//4)+["hint"]*max(1,n//4)+["card"]*max(1,n//6)
    bag+=["empty"]*(n-len(bag))
    random.shuffle(bag)
    g["dig"]=dict(bag=bag,field=[None]*FIELD)
    for p in g["players"].values():
        p["digs"]=0

def dig(g,me,p,tile):
    site=g["dig"]
    require(p["loc"]=="D","Gegraben wird nur an Tocasias Ausgrabungsstätte.")
    require(type(tile)==int and 0<=tile<FIELD,"Unbekanntes Feld.")
    require(not site["field"][tile],"Hier hat schon jemand gegraben.")
    require(p["digs"]<DIGS,"Deine Arme sind müde. Auf der nächsten Etappe geht es weiter.")
    bag=site["bag"]
    find=bag.pop() if bag else "empty"
    if find=="diamond" and me in g["dug"].values():
        # One buried diamond per planeswalker; this one stays for somebody else.
        other=next((n for n,x in enumerate(bag) if x!="diamond"),None)
        find,other=("empty",None) if other is None else (bag[other],other)
        if other is None:
            bag.append("diamond")
        else:
            bag[other]="diamond"
    p["digs"]+=1
    msg="Nur Sand und Scherben."
    if find=="diamond":
        c=random.choice([c for c in COLORS if c not in g["dug"]])
        gem=diamond(g,c)
        if gem:
            g["dug"][c]=me
            hand_over(p,gem,"Tocasias größter Fund")
            game.feat(g,me,"Ein Diamant im Sand",p["loc"])
            game.log(g,p["name"]+" gräbt einen Diamanten aus.")
            msg="Unter deiner Spitzhacke funkelt es!"
        else:
            find="coin"
    if find=="card":
        pool=[i for i,v in inventory(g).items() if v["kind"]=="normal" and not game.special_card(v) and "Land" not in v["tags"]
              and ("Artefakt" in v["tags"] or "Artifact" in v.get("type",""))]
        plain=[i for i in pool if in_tier(g["cards"][i],"common")] or pool
        if plain:
            hand_over(p,random.choice(plain),"Ein Fund aus der Zeit der Thran")
            msg="Ein Artefakt!"
        else:
            find="coin"
    if find=="hint":
        if game.clue(p):
            news=game.reveal(g,p,p["loc"])
            msg="Eine alte Inschrift · +1 Hinweis"+(" · "+news if news else "")
        else:
            find="coin"
    if find=="coin":
        p["coins"]+=1
        msg="Eine Münze der Thran · +1 Treasure"
    site["field"][tile]=[me,find]
    return msg

def alive(g,me,p):
    """Places where this planeswalker can still do something without a spark."""
    import sphinx, minigames, treasures, rites, lamp, duel
    loose=game.loose(g,p)
    stock=game.dealing(g,p)
    rivals=any(duel.FLAG[k] not in p["flags"] and (duel.treasures(g,p) if k else duel.purse(g,p))
               and any(i!=me and not t["out"] and duel.FLAG[k] not in t["flags"] and (duel.treasures(g,t) if k else duel.purse(g,t))
                       for i,t in g["players"].items()) for k in (False,True))
    found={"H"}
    if p.get("riddle") or p["sphinx"]["asked"]<sphinx.ASK:
        found.add("V")
    if p["digs"]<DIGS and not all(g["dig"]["field"]):
        found.add("D")
    if not (p.get("runes") or {}).get("over"):
        found.add("U")
    if minigames.brewable(g,p,inventory(g)):
        found.add("B")
    if any("Artefakt" in g["cards"][i]["tags"] for i in loose) or (len(loose)>1 and "scrap" not in p["flags"] and g["stage"]=="Reise"):
        found.add("X")
    if lamp.suspect(g,p):
        found.add(lamp.suspect(g,p))
    if any(rites.following(g,p,t)>=rites.GOAL and "kin"+t not in g["honors"] and treasures.free(g,x) for t,x in rites.KIN.items()):
        found.add("S")
    d=lamp.dusty(g,p,inventory(g))
    if d and not d["left"] and not d["wiped"]:
        found.add("R")
    if rivals:
        found.add("A")
    if stock:
        found.add(g["npcs"]["haendler"]["loc"])
    for c in COLORS:
        if mangara(g,me,p,c) and sealed(tokens(g,p,c)):
            found.add(c)
    if any(p["lands"].values()):
        found.add("P")
    if not (treasures.shooting(g,p) or dict(over=True))["over"]:
        found.add("W")
    if stock:
        cart=g["npcs"]["haendler"]["loc"]
    else:
        cart=""
    return [k for k in g["places"] if k in found and (game.explored(g,p,k) or k==cart)]
