"""Duels in the arena, played at the table with Rock Lobster, Paper Tiger and Scissors Lizard. One of each kind per journey.

Ordinary duel: both name what they want from the other, a colour, a role, artifacts, or a colour together with one of the others. Fate draws the loser's card among all that fit.
Legendary duel: both put one glittering card of their own on the sand, the winner takes them.
"""
import random
import game
import relics
import tournament
from world import COLORS, ROLES, require, code

THINGS=("Artefakt",)+tuple(ROLES)      # besides the five colours

def fits(card,wish):
    if "|" in wish:         # a colour and a role: "R|Günstige Kreatur"
        return all(fits(card,part) for part in wish.split("|"))
    if wish in COLORS:
        return wish in card["color"]
    return wish in card["tags"] or (wish=="Artefakt" and "Artifact" in card.get("type",""))

def purse(g,p,wish=""):
    """Cards a planeswalker can lose. Lands, glittering cards and open trades are safe."""
    taken=game.busy(g)
    return [i for i in p["cards"] if i not in taken and g["cards"][i]["kind"]=="normal" and not game.special_card(g["cards"][i])
            and "Land" not in g["cards"][i]["tags"] and (not wish or fits(g["cards"][i],wish))]

def wishes(g,p):
    """What the other side may ask of this planeswalker."""
    own=[g["cards"][i] for i in purse(g,p)]
    every=tuple(COLORS)+THINGS+tuple(c+"|"+t for c in COLORS for t in THINGS)
    return [w for w in every if any(fits(c,w) for c in own)]

def treasures(g,p):
    taken=game.busy(g)
    return [i for i in p["cards"] if i not in taken and game.special_card(g["cards"][i])]

FLAG={False:"arena",True:"legende"}       # ordinary, legendary

def free(g,i,legendary):
    p=g["players"][i]
    return p["loc"]=="A" and not p["out"] and FLAG[legendary] not in p["flags"] and not p.get("offer")

def dares(g):
    """Open challenges between two people who are both still here."""
    return [t for t in g.setdefault("dares",[]) if all(free(g,i,t["legendary"]) for i in t["pair"])]

def stake(g,me,other,d,legendary):
    """Checks what one side brings along: a wish, or a glittering card of its own."""
    if legendary:
        require(d.get("card") in treasures(g,g["players"][me]),"Lege eine deiner Glitzerkarten in den Sand.")
        return d["card"]
    require(d.get("wish") in wishes(g,g["players"][other]),"So etwas hat dein Gegenüber nicht.")
    return d["wish"]

def dare(g,me,d):
    other=d["player"]
    legendary=bool(d.get("card"))
    require(other in g["players"] and other!=me and free(g,me,legendary) and free(g,other,legendary),"Beide müssen in der Arena sein und noch kein solches Duell hinter sich haben.")
    require(not legendary or treasures(g,g["players"][other]),"Dein Gegenüber besitzt keine Glitzerkarte.")
    require(legendary or purse(g,g["players"][me]),"Du hast nichts zu verlieren. Sammle erst ein paar Karten.")
    mine=stake(g,me,other,d,legendary)
    g["dares"]=[t for t in dares(g) if me not in t["pair"]]+[dict(id=code(5),pair=[me,other],legendary=legendary,stake=mine)]

def reply(g,me,d):
    t=next((t for t in dares(g) if t["id"]==d["id"] and me in t["pair"]),None)
    require(t,"Diese Forderung gilt nicht mehr.")
    if d.get("no"):
        g["dares"].remove(t)
        return "" if me==t["pair"][0] else "Du lehnst ab. Die Menge murrt."
    a,b=t["pair"]
    require(me==b,"Dein Gegenüber muss antworten.")
    mine=stake(g,b,a,d,t["legendary"])
    stake(g,a,b,dict(card=t["stake"],wish=t["stake"]),t["legendary"])
    g["dares"].remove(t)
    tournament.match(g,a,b,"Arena")
    g["games"][-1].update(legendary=t["legendary"],stakes={a:t["stake"],b:mine})
    for i in (a,b):
        g["players"][i]["flags"].append(FLAG[t["legendary"]])

def locked(g):
    """Glittering cards that lie in the sand right now."""
    return {i for m in g["games"] if m["kind"]=="Arena" and m.get("legendary") and not m["winner"] and not m.get("closed")
            for i in m["stakes"].values()}

def settle(g,m):
    """The winner takes the loser's card. Older duels had no stakes."""
    if m["kind"]!="Arena" or not m["winner"] or "stakes" not in m or "prize" in m:
        return
    win=m["winner"]
    lose=next(i for i in m["pair"] if i!=win)
    p,q=g["players"][win],g["players"][lose]
    if m["legendary"]:
        i=m["stakes"][lose]
        i=i if i in q["cards"] else ""
    else:
        i=random.choice(purse(g,q,m["stakes"][win]) or purse(g,q) or [""])
    m["prize"]=i
    g["victor"]=win          # the Sphinx remembers
    if not i:
        return
    game.discard(g,q,i)
    title="Das legendäre Duell" if m["legendary"] else "Sieg in der Arena"
    if m["legendary"]:
        game.feat(g,win,title,"A")
    game.log(g,p["name"]+" gewinnt „"+(g["cards"][i].get("name_de") or g["cards"][i]["name"])+"“ von "+q["name"]+".")
    if p["offer"]:
        game.gain(g,p,[i])
    else:
        relics.hand_over(p,i,title,"Die Menge tobt. Dein Gegenüber auch, nur leiser.")

def close(g):
    """The journey ends: a reported result counts unless the other side disputed it, everything else is called off."""
    for m in g["games"]:
        if m["kind"]=="Arena" and "stakes" in m and not m["winner"]:
            if m["proposal"] and not m.get("disputed"):
                m.update(winner=m["proposal"][1],proposal=None)
                settle(g,m)
            else:
                m["closed"]=True
    g["dares"]=[]

def rivals(g,me,legendary):
    """Who could be challenged right now."""
    p=g["players"][me]
    if not free(g,me,legendary) or not (treasures(g,p) if legendary else purse(g,p)):
        return []
    return [i for i,t in g["players"].items() if i!=me and free(g,i,legendary) and (treasures(g,t) if legendary else purse(g,t))]

def arena(g,me,p):
    normal,grand=rivals(g,me,False),rivals(g,me,True)
    return dict(used=[FLAG[k] in p["flags"] for k in (False,True)],poor=not purse(g,p),mine=treasures(g,p),
                rivals={i:dict(wishes=wishes(g,g["players"][i]) if i in normal else [],shiny=i in grand) for i in g["players"] if i in normal+grand},
                dares=[t for t in dares(g) if me in t["pair"]])
