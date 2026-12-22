"""Authoritative actions for a single campaign. Server commits only on success."""
import random
import time
import json

TRAVEL=10  # seconds a planeswalker walks to a neighbouring place
WARP=2     # seconds of a planeswalk to any place, costs one spark
from world import (COLORS, BIOMES, PLACES, PATHS, ROLES, TAGS, NPCS, QUEST_DEFAULTS, BASICS, CONDITIONS, CLUE_CAP, require, code,
                   inventory, demo, reward, ley, routes, default_quests)
from tournament import standings, match, draw, advance, result
from cards import collection

def new(title="",binder=None):
    """A fresh campaign. Uses the card database when there is one, otherwise the demo binder."""
    pool=binder if binder is not None else collection()
    g=dict(players={},stage="Lobby",round=1,total=3,minutes=5,ap=[16,12,16],
                tie=True,places=PLACES.copy(),paths=PATHS.copy(),cards=pool or demo(),demo=not pool,
                quests=default_quests(),taken=[],shop=[],returns={},games=[],log=[],trades=[],
                clock=0,paused=0,deadline=0,rev=0,winner=None,title=title.strip()[:48] or "Schatten über Dominaria")
    legends={"keeper":"Keeper of Kookus","handelsposten":"Trading Post"}
    for q in g["quests"]:
        if q["key"] in legends:
            q["fixed"]=next((k for k,v in g["cards"].items() if v["name"]==legends[q["key"]]),"")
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
    for q in g["quests"]:
        for k,v in QUEST_DEFAULTS.items():
            q.setdefault(k,v)
    if not any(q.get("kind") for q in g["quests"]):
        old=[{**QUEST_DEFAULTS,**q,"kind":"fixed" if q.get("fixed") else "rich","show":3} for q in g["quests"]]
        g["quests"]=default_quests()+old
    for p in g["players"].values():
        p.setdefault("home",p["loc"])
        p.setdefault("unlocked",[])
        p.setdefault("rumors",[])
    return fresh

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
        n["next"]=now+random.uniform(70,160)
        changed=True
    return changed

def log(g,message):
    g["log"]=(g["log"]+[message])[-80:]

def name(value,limit=28):
    require(isinstance(value,str) and 0<len(value.strip())<=limit,"Ungültiger Name.")
    return value.strip()

def join(g,d):
    require(g["stage"]=="Lobby" and len(g["players"])<8,"Die Runde läuft oder ist voll.")
    n=name(d["name"],18)
    require(not any(p["name"].casefold()==n.casefold() for p in g["players"].values()),"Name schon belegt.")
    require(d["loc"] in list(COLORS),"Wähle ein Startgebiet.")
    key=code(5)
    g["players"][key]=dict(name=n,loc=d["loc"],home=d["loc"],cards=[],sent=[],history=[],lands={k:0 for k in COLORS},
                          coins=1,hints=2,ap=0,done=[],counts={},offer=None,ready=False,visited=[],flags=[],out=False,deck=[],
                          unlocked=[],rumors=[])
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

def reveal(g,p,loc):
    """At most one new rumour per visit: the first locked quest here that is almost affordable."""
    for q in g["quests"]:
        k=q["key"]
        if (q["loc"]==loc and locked(q) and k not in p["unlocked"] and k not in p["rumors"]
                and q.get("phase",1)<=g["round"] and missing(p,q)<=q.get("near",1)
                and not (q.get("limit")=="player" and k in p["done"]) and not (q.get("limit")=="global" and k in g["taken"])):
            p["rumors"].append(k)
            return "Ein Gerücht macht die Runde: „"+q["title"]+"“"
    return ""

def rumors(g,p):
    """Rumours heard about the current place that are not unlocked yet. They stay once heard."""
    return [q for q in g["quests"] if q["loc"]==p["loc"] and q["key"] in p["rumors"] and q["key"] not in p["unlocked"]
            and q.get("phase",1)<=g["round"]]

def unlock(g,p,key):
    q=next((q for q in rumors(g,p) if q["key"]==key),None)
    require(q,"Dieses Gerücht kennst du hier nicht.")
    require(not missing(p,q),"Dir fehlen noch Hinweise oder Treasure.")
    p["hints"]-=q.get("price_hints",0)
    p["coins"]-=q.get("price_coins",0)
    p["unlocked"].append(key)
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
    ids=random.sample(hits,min(MARKET_SHOW,len(hits)))
    q=dict(key="schwarzmarkt",title="Schwarzmarkt",kind="market",cost=0,take=1,show=len(ids))
    p["offer"]=dict(id=code(6),ids=ids,q=q,paid=True,take=1,expires=0,sub=False,bonus=0)

def tier(g):
    return min(g["round"]-1,2)

def bonus(g,p):
    """Basic lands for any quest in a biome: 3 for the first of a journey, then 2, then 1."""
    return max(0,3-p["counts"].get(p["loc"],0)) if p["loc"] in COLORS else 0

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
    return True

def quests(g,p,pool):
    c=p["loc"]
    options=[]
    for q in g["quests"]:
        k=q["key"]
        if q["loc"]!=c or q.get("phase",1)>g["round"]:
            continue
        limit=q.get("limit","repeat")
        if (limit=="player" and k in p["done"]) or (limit=="phase" and k in p["flags"]) or (limit=="global" and k in g["taken"]):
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
    require(o and o["paid"] and len(chosen)<=o["take"] and len(set(chosen))==len(chosen)
            and all(i in o["ids"] for i in chosen),"Bitte höchstens die angezeigte Anzahl wählen.")
    gain(g,p,chosen)
    left=o["take"]-len(chosen)
    msg=""
    if o["q"].get("kind")=="market":
        pass                # the black market gives nothing back for what you leave
    elif left and o["q"].get("kind")=="artifacts":
        p["coins"]+=left    # artefacts left in Koilos are melted down into Treasure
    elif left and clue(p):  # elsewhere what you leave behind teaches you something: one clue per quest
        msg=reveal(g,p,p["loc"])   # a clue found on a quest can bring up a rumour right here
    p["offer"]=None
    p["last"]=chosen
    return msg

def explore(g,p,d,pool):
    action=d["action"]
    o=p["offer"]
    if action=="pick":
        require(o and o["id"]==d["id"],"Angebot abgelaufen.")
        return finish(g,p,d["ids"])
    if action=="release":
        require(o and not o["paid"],"Wähle zuerst deine Belohnung.")
        p["offer"]=None
        return
    require(not o or not o["paid"],"Nimm zuerst deine Belohnung an.")
    if not o:
        require(not d.get("id"),"Die Vorschau ist abgelaufen.")
        q=next((q for q in quests(g,p,pool) if q["key"]==d["key"]),None)
        require(q,"Diese Quest ist nicht mehr verfügbar.")
        require(p["ap"]>=q["cost"],"Nicht genug Funken.")
        ids,sub=reward(g,p,q,pool)
        require(ids,"Hier gibt es nichts mehr zu holen.")
        if q.get("tag") and sub:
            require(d.get("fallback"),"Die gewünschte Rolle ist vergriffen. Stattdessen andere Karten nehmen?")
        o=dict(id=code(6),ids=ids,q=q,paid=False,take=min(q["take"],len(ids)),expires=time.time()+60,sub=sub,bonus=0)
        p["offer"]=o
    else:
        require(d.get("id")==o["id"],"Vorschau prüfen.")
    q=o["q"]
    if action=="peek":
        require(p["hints"]>0 and not o.get("seen"),"Kein Hinweis übrig.")
        p["hints"]-=1
        o["seen"]=True
        return
    require(p["ap"]>=q["cost"],"Nicht genug Funken.")
    p["ap"]-=q["cost"]
    loc=p["loc"]
    k=q["key"]
    if loc in COLORS and q.get("kind")!="lands":
        extra=bonus(g,p)
        p["lands"][loc]+=extra
        p["counts"][loc]=p["counts"].get(loc,0)+1
        o["bonus"]=extra
    limit=q.get("limit","repeat")
    if limit=="player":
        p["done"].append(k)
    if limit=="phase":
        p["flags"].append(k)
    if limit=="global":
        require(k not in g["taken"],"Ein anderer Planeswalker war schneller.")
        g["taken"].append(k)
        log(g,p["name"]+" hat „"+q["title"]+"“ vollendet.")
    p["coins"]+=q.get("coins",0)
    o.update(paid=True,expires=0)
    if clue(p,q.get("hints",0)):
        return reveal(g,p,loc)

def start(g):
    stats=standings(g)
    # A journey has no clock until the game master announces the end of the year.
    g.update(stage="Reise",deadline=0,paused=0,shop=[],trades=[],bazaar=[])
    free=[i for i,v in inventory(g).items() if v["kind"]=="normal"]
    g["bazaar"]=random.sample(free,min(6,len(free)))
    for i,p in g["players"].items():
        reveal(g,p,p["loc"])   # the place a journey starts from counts as a visit
        p.update(counts={},flags=[],visited=[p["loc"]],ready=False,last=[],riddle=None,
                 ap=g["ap"][tier(g)]+min(2,stats[i]["streak"])+int(p.get("rested",False)),rested=False)
    log(g,"Die Reise beginnt · Runde "+str(g["round"]))

def close_travel(g):
    for p in g["players"].values():
        o=p["offer"]
        if o and o["paid"]:
            finish(g,p,o["ids"][:o["take"]])
        p.update(offer=None,riddle=None)
    g.update(stage="Deckbau",shop=[],trades=[],bazaar=[],deadline=0,paused=0)
    log(g,"Zeit für die Kartenausgabe.")

def tick(g):
    now=time.time()
    if g["paused"] or g["stage"]!="Reise":
        return False
    moved=wander(g)
    if g["deadline"] and now>=g["deadline"]:
        close_travel(g)
        return True
    changed=False
    for p in g["players"].values():
        o=p["offer"]
        if o and not o["paid"] and o["expires"]<=now:
            p["offer"]=None
            changed=True
    return changed or moved


def busy(g):
    return {i for t in g["trades"] for i in t["ids"]}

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
    if i in p["sent"]:
        p["sent"].remove(i)
        g["returns"][i]=p["name"]

def wander_one(g,key):
    n=g["npcs"][key]
    n["next"]=0
    keep={k:v["next"] for k,v in g["npcs"].items() if k!=key}
    for k in keep:
        g["npcs"][k]["next"]=float("inf")
    wander(g)
    for k,v in keep.items():
        g["npcs"][k]["next"]=v

def special(g,me,p,d,pool):
    action=d["action"]
    loc=p["loc"]
    players=g["players"]
    if action=="move":
        dest=d["dest"]
        warp=bool(d.get("warp"))
        require(dest in g["places"] and dest!=loc,"Unbekanntes Ziel.")
        if warp:
            require(p["ap"]>=1,"Für das Weltenwandeln fehlt dir ein Funke.")
            p["ap"]-=1
        else:
            require(dest in routes(g,loc),"Kein direkter Weg. Wandle zwischen den Welten.")
        p["loc"]=dest
        trip=WARP if warp else TRAVEL
        p.update(src=loc,arrive=time.time()+trip,trip=trip,warp=warp)
        msg=""
        if dest not in p["visited"]:
            msg="Neuer Ort entdeckt"+(" · +1 Hinweis" if clue(p) else " · dein Notizbuch ist voll")
        p["visited"].append(dest)
        p["riddle"]=None
        g.setdefault("firsts",{}).setdefault(dest,me)
        news=reveal(g,p,dest)
        if news:
            msg=(msg+" · " if msg else "")+news
        norin=g["npcs"]["norin"]
        if norin["loc"]==dest:
            wander_one(g,"norin")
            if "norin" not in p["flags"]:
                p["flags"].append("norin")
                clue(p)
                return "Norin der Vorsichtige erschrickt und flieht. Er hat etwas verloren: +1 Hinweis"
            return "Norin der Vorsichtige ergreift die Flucht."
        return msg
    elif action=="board":
        ship=g["npcs"]["wetterlicht"]
        dest=d["dest"]
        require(ship["loc"]==loc and "wetterlicht" not in p["flags"] and dest in g["places"] and dest!=loc,"Die Wetterlicht nimmt dich nicht mit.")
        p["flags"].append("wetterlicht")
        p["loc"]=ship["loc"]=dest
        ship["next"]=time.time()+90
        p.update(src=loc,arrive=time.time()+WARP,trip=WARP,warp=False)
        p["visited"].append(dest)
        p["riddle"]=None
        news=reveal(g,p,dest)
        return "Die Wetterlicht setzt dich in "+g["places"][dest]+" ab."+(" · "+news if news else "")
    elif action=="market":
        return blackmarket(g,p,d,pool)
    elif action=="unlock":
        return unlock(g,p,d["key"])
    elif action=="scout":
        require(p["ap"]>=1 and p["hints"]<CLUE_CAP,"Kein Funke übrig oder dein Notizbuch ist voll.")
        p["ap"]-=1
        clue(p)
    elif action=="shrine":
        require(loc in COLORS and p["lands"][d["from"]]>0,"Kein passendes Land.")
        p["lands"][d["from"]]-=1
        p["lands"][loc]+=1
    elif action=="bazaar":
        i=d["card"]
        require(loc=="H" and i in g["bazaar"],"Diese Karte ist schon verkauft.")
        require(p["coins"]>=2,"Nicht genug Treasure.")
        p["coins"]-=2
        g["bazaar"].remove(i)
        gain(g,p,[i])
        log(g,p["name"]+" kauft im Basar.")
    elif action=="shop":
        require(loc==g["npcs"]["haendler"]["loc"] and not g["shop"] and "shop" not in g["taken"],"Der Händler hat seine Waren schon ausgelegt.")
        free=[i for i,v in pool.items() if v["kind"]=="normal"]
        g["shop"]=random.sample(free,min(4,len(free)))
        g["slots"]={i:code() for i in g["shop"]}
        g["taken"].append("shop")
    elif action in ("buy","inspect"):
        i=next((x for x in g["shop"] if g.get("slots",{}).get(x,x)==d["card"]),None)
        require(loc==g["npcs"]["haendler"]["loc"] and i in g["shop"],"Schon verkauft.")
        if action=="buy":
            require(p["coins"]>=2,"Nicht genug Treasure.")
            p["coins"]-=2
            g["shop"].remove(i)
            gain(g,p,[i])
            p["last"]=[i]
        else:
            require(p["hints"] and i not in p["flags"],"Kein Hinweis übrig.")
            p["flags"].append(i)
            p["hints"]-=1
    elif action=="scrap":
        key=d["resource"]
        ids=d["ids"]
        require(loc=="X" and key in ["ap","hints","coins"] and len(set(ids))==len(ids)==(2 if key=="ap" else 1),"Falsche Anzahl.")
        if key=="ap":
            require("scrap" not in p["flags"],"Funken schon erhalten.")
            p["flags"].append("scrap")
        require(key!="hints" or p["hints"]<CLUE_CAP,"Dein Notizbuch ist voll.")
        for i in ids:
            require(g["cards"][i]["kind"]=="normal" and "Land" not in g["cards"][i]["tags"],"Geschützte Karte.")
            discard(g,p,i)
        p[key]+=1
    elif action=="riddle":
        require(loc=="V" and "riddle" not in p["flags"] and not p.get("riddle"),"Rätsel bereits gestellt.")
        questions=[]
        stats=standings(g)
        for c in COLORS+"!":
            vals={i:(stats[i]["losses"] if c=="!" else sum(c in g["cards"][x]["color"] for x in t["cards"])) for i,t in players.items()}
            top=max(vals.values())
            if top and list(vals.values()).count(top)==1:
                questions.append(["Wer hat die meisten "+("Niederlagen" if c=="!" else ["weißen","blauen","schwarzen","roten","grünen"][COLORS.index(c)]+" Karten")+"?",max(vals,key=vals.get)])
        for i,t in players.items():
            if any(g["cards"][x]["name"]=="Keeper of Kookus" for x in t["cards"]):
                questions.append(["Wer besitzt Keeper of Kookus?",i])
        require(questions and len(players)>1,"Noch kein eindeutiges Rätsel. Sammle erst Karten mit deiner Gruppe.")
        p["riddle"]=random.choice(questions)
    elif action=="answer":
        require(loc=="V" and p["riddle"],"Kein Rätsel.")
        ok=p["riddle"][1]==d["player"]
        p["coins"]+=int(ok)
        p["flags"].append("riddle")
        p["riddle"]=None
        return "Richtig! +1 Treasure" if ok else "Falsch. Die Sphinx schweigt."
    elif action=="arena":
        other=d["player"]
        require(me!=other and loc==players[other]["loc"]=="A" and "arena" not in p["flags"]+players[other]["flags"],"Beide müssen in der Arena sein und noch kein Duell haben.")
        match(g,me,other,"Arena")
        for i in (me,other):
            players[i]["flags"].append("arena")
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
        if d.get("title"):
            g["title"]=name(d["title"],48)
    elif d["action"]=="place":
        require(len(g["places"])<15,"Auf dieser Karte ist kein Platz mehr.")
        key=code(4)
        g["places"][key]=name(d["title"])
        require(d["loc"] in g["places"] and d["loc"]!=key,"Unbekannter Ort.")
        g["paths"][key]=[d["loc"]]
    elif d["action"]=="quest":
        kinds=("lands","cards","rich","any","artifacts","wild","sign","fixed")
        for k,v in (("price_hints",0),("price_coins",0),("near",1)):
            d.setdefault(k,v)
        require(d["loc"] in g["places"] and d["kind"] in kinds and d["limit"] in ("repeat","player","phase","global"),"Quest prüfen.")
        require(all(type(d[k])==int and 0<=d[k]<=100 for k in ("show","take","cost","phase","count","coins","hints","price_hints","price_coins","near")),"Ganze Zahlen von 0 bis 100 verwenden.")
        require(1<=d["take"]<=d["show"]<=8 and d["cost"]>=1,"Gezeigte und wählbare Karten prüfen (1 bis 8).")
        require(1<=d["phase"]<=12,"Startrunde prüfen.")
        require(d["kind"]!="lands" or d["loc"] in COLORS,"Standardländer gibt es nur in den fünf Farbregionen.")
        cond=d.get("cond","")
        require(cond in CONDITIONS and d.get("color","") in ("",)+tuple(COLORS),"Bedingung prüfen.")
        require(cond!="role" or d["need"] in ROLES,"Rolle für die Bedingung wählen.")
        require(cond!="color" or d.get("color"),"Farbe für die Bedingung wählen.")
        require(cond!="card" or 0<len(str(d.get("card","")).strip())<=100,"Kartenname für die Bedingung eintragen.")
        q={k:d[k] for k in ("loc","kind","cost","tag","show","take","fixed","limit","need","count","phase","hints","coins","price_hints","price_coins","near")}
        q.update(cond=cond,color=d.get("color",""),card=str(d.get("card","")).strip()[:100])
        if cond!="role":
            q["need"]=""
        if q["kind"]=="fixed":
            require(q["fixed"] in g["cards"] and g["cards"][q["fixed"]]["kind"] in ("legend","quest"),"Wähle eine Legende oder Questkarte.")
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
        require(admin and g["stage"]=="Reise" and not g["deadline"],"Der Endspurt läuft schon oder es ist keine Reise.")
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
            for t in g["players"].values():
                if t["offer"]:
                    t["offer"]["expires"]+=delta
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
        elif stage=="Deckbau":
            g["stage"]="Swiss"
            draw(g,[i for i,t in g["players"].items() if not t["out"]])
        elif stage in ("Swiss","Finale"):
            require(all(m["winner"] for m in g["games"] if m["kind"]!="Arena"),"Es fehlen Ergebnisse.")
            if g["round"]==g["total"]:
                advance(g)
            else:
                g["round"]+=1
                g["taken"]=[x for x in g["taken"] if x!="shop"]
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
        return result(g,me,admin,d)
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
    if p and a not in ("give","remove","returned","send","correct","extend"):
        require(p.get("arrive",0)<=time.time(),"Du bist noch unterwegs.")
    if a in ("give","remove","returned","send","correct","extend"):
        require(admin,"Nur Spielleitung.")
        if a=="extend":
            require(g["deadline"],"Kein Timer.")
            g["deadline"]+=300
            return
        i=d.get("card")
        if a=="returned":
            del g["returns"][i]
            log(g,"Rückgabe · "+i)
            return
        t=g["players"][d["player"]]
        if a=="give":
            require(i in inventory(g) and g["cards"][i]["kind"]=="normal","Exemplar nicht frei.")
            gain(g,t,[i])
        if a=="remove":
            discard(g,t,i)
        if a=="send":
            require(i in t["cards"] and i not in t["sent"],"Ausgabe prüfen.")
            t["sent"].append(i)
        if a=="correct":
            k=d["key"]
            require(k in ("ap","coins","hints") and d["delta"] in [-1,1] and t[k]+d["delta"]>=0,"Wert prüfen.")
            t[k]+=d["delta"]
            i=k+" "+str(d["delta"])
        log(g,"Spielleitung · "+t["name"]+" · "+a+" "+str(i))
        return
    require(p and g["stage"]=="Reise" and not p["out"],"Keine laufende Reise.")
    if a in ("take","peek","pick","release"):
        p["ready"]=False
        return explore(g,p,d,inventory(g))
    require(not p["offer"],"Bitte erst das offene Angebot abschließen.")
    if a=="ready":
        p["ready"]=not p["ready"]
        # Camping with AP left: +1 AP next journey and one extra card in the first duel.
        p["rested"]=p["ready"] and p["ap"]>0
        return
    p["ready"]=False
    return special(g,me,p,d,inventory(g))


def view(g,me,admin):
    pool=inventory(g)
    v={k:g[k] for k in ("rev","stage","total","round","places","deadline","paused","winner","games","ap","minutes","tie","demo","title")}
    v.update(me=me,admin=admin,players={},stats=standings(g),ley=ley(g,pool),log=g["log"] if admin else [],cards={},now=time.time(),
             npcs={k:n["loc"] for k,n in g["npcs"].items()},basics=BASICS,cap=CLUE_CAP)
    def expose(i):
        if i in g["cards"]:
            c=g["cards"][i]
            v["cards"][i]=c if admin else {k:x for k,x in c.items() if k!="pocket"}
    for i,t in g["players"].items():
        v["players"][i]={k:t[k] for k in ("name","loc","ready","out","home")}
        v["players"][i]["rested"]=t.get("rested",False)
        v["players"][i].update(src=t.get("src",t["loc"]),eta=round(max(0,t.get("arrive",0)-time.time()),2),tint=tint(g,t),
                               trip=t.get("trip",TRAVEL),warp=t.get("warp",False))
        if admin:
            v["players"][i].update({k:t[k] for k in ("ap","coins","hints","sent","lands","cards")})
            for x in t["cards"]:
                expose(x)
    if admin:
        v.update(returns=g["returns"],custom=g["quests"],free=len(pool),paths=g["paths"])
        for i in g["returns"]:
            expose(i)
        if g["stage"]=="Lobby":
            v["legends"]={i:c["name"] for i,c in pool.items() if c["kind"] in ("legend","quest")}
    if me:
        p=g["players"][me]
        v["p"]={k:value for k,value in p.items() if k not in ["riddle","history"]}
        v.update(bonus=bonus(g,p),routes=routes(g,p["loc"]),riddle=p["riddle"][0] if p.get("riddle") else "",
                 quests=[{k:x for k,x in q.items() if k not in ("fixed","need")} for q in quests(g,p,pool)],
                 rumors=[dict(key=q["key"],title=q["title"],price_hints=q["price_hints"],price_coins=q["price_coins"],
                              ready=not missing(p,q)) for q in rumors(g,p)],
                 trades=[t for t in g["trades"] if me in t["pair"]],
                 partners=[i for i,t in g["players"].items() if tradeable(g,p,t)],sealed=sealed(g,p),
                 sealers=[i for i,t in g["players"].items() if t is not p and not t["out"] and sealed(g,t)],
                 aboard="wetterlicht" not in p["flags"])
        for i in p["cards"]+p.get("last",[]):
            expose(i)
        for t in v["trades"]:
            for i in t["ids"]:
                expose(i)
        if p["offer"]:
            for i in p["offer"]["ids"]:
                expose(i)
        if p["loc"]=="H":
            if p["coins"]>=MARKET_COINS and p["hints"]>=MARKET_HINTS:
                v["market"]=market(g,inventory(g))
            v["bazaar"]=list(g.get("bazaar",[]))
            for i in v["bazaar"]:
                expose(i)
        if p["loc"]==g["npcs"]["haendler"]["loc"]:
            v["shop"]=[g.get("slots",{}).get(i,i) for i in g["shop"]]
            v["opened"]="shop" in g["taken"]
            for i in g["shop"]:
                if i in p["flags"]:
                    v["cards"][g.get("slots",{}).get(i,i)]={k:x for k,x in g["cards"][i].items() if k!="pocket"}
    return v

