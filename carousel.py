"""Teferi's whirl of time: once per journey everybody remembers a land.

First whirl: all planeswalkers, one card more than there are players, basic and weaker lands mixed.
Whoever owns the fewest lands chooses first, two at a time.
Second whirl: those who still have the fewest lands get a weaker land, the others a better card at the same time.
"""
import random
import time
import game
from world import COLORS, basics_left, inventory, in_tier, require

LOOK=6      # seconds to look at the cards before the first pair chooses
LEAD=4      # seconds until the next pair may choose
TIME=15     # seconds to choose, then chance decides
SHOW=4      # seconds the result stays visible
LOW=[7,9,14]    # fewer lands than this are a problem for the deck of the round

def owned(g,p):
    """All lands of a planeswalker: basics and cards."""
    return sum(p["lands"].values())+sum("Land" in g["cards"][i]["tags"] for i in p["cards"])

def weak_lands(g,n):
    """Free lands reserved for the whirl, as many different ones as possible."""
    def free():
        found=[i for i,v in inventory(g).items() if v["kind"]=="carousel" and "Land" in v["tags"]]
        random.shuffle(found)
        copies={}
        for i in found:
            copies.setdefault(g["cards"][i]["name"],[]).append(i)
        return [stack[k] for k in range(max(map(len,copies.values()),default=0)) for stack in copies.values() if len(stack)>k]
    ids=free()
    if len(ids)<n and all(c.get("placeholder") for c in g["cards"].values() if c["kind"]=="carousel"):
        for card in game.placeholders()["carousel"]:
            for _ in range(2):
                game.mint(g,{**card,"placeholder":True},"ZEIT")
        ids=free()
    return ids[:n]

def basics(g,n):
    """Colours take turns. Once the basic lands run out, ordinary cards fill the whirl."""
    left=basics_left(g)
    ids=[]
    while len(ids)<n and any(left.values()):
        for c in random.sample(COLORS,5):
            if left[c] and len(ids)<n:
                left[c]-=1
                ids.append("land-"+c+"-"+str(len(ids)))
    free=[i for i,v in inventory(g).items() if v["kind"]=="normal"]
    return ids+random.sample(free,min(n-len(ids),len(free)))

def circle(g,kind,ids,items):
    """One round of choosing. `at` says when each pair may start."""
    ids=sorted(random.sample(ids,len(ids)),key=lambda i:owned(g,g["players"][i]))
    waves=[ids[k:k+2] for k in range(0,len(ids),2)]
    random.shuffle(items)
    now=time.time()
    return dict(kind=kind,waves=waves,at=[now+LOOK+LEAD*k for k in range(len(waves))],items=[dict(id=i,by=None) for i in items],done=0)

def begin(g):
    ids=[i for i,p in g["players"].items() if not p["out"]]
    n=len(ids)+1
    weak=weak_lands(g,n//2)
    g.update(stage="Karussell",carousel=dict(step=1,groups=[circle(g,"mixed",ids,weak+basics(g,n-len(weak)))]))
    game.log(g,"Teferi wirkt einen Zeitstrudel.")

def second(g):
    ids=[i for i,p in g["players"].items() if not p["out"]]
    count={i:owned(g,g["players"][i]) for i in ids}
    behind=[i for i in ids if count[i]==min(count.values())]
    ahead=[i for i in ids if i not in behind]
    if not ahead:       # nobody lags behind
        return finish(g)
    g["carousel"]=dict(step=2,groups=[])
    weak=weak_lands(g,len(behind)+1)
    groups=[circle(g,"lands",behind,weak+basics(g,max(0,len(behind)-len(weak))))]
    free=[i for i,v in inventory(g).items() if v["kind"]=="normal" and "Land" not in v["tags"]]
    better=[i for i in free if in_tier(g["cards"][i],"uncommon")]
    if len(better)<=len(ahead):
        better=free
    if better:
        groups.append(circle(g,"cards",ahead,random.sample(better,min(len(ahead)+1,len(better)))))
    g["carousel"]["groups"]=groups

def finish(g):
    g.update(stage="Deckbau",carousel=None)
    game.camp(g)
    game.log(g,"Zeit für die Kartenausgabe.")

def waiting(group):
    done={x["by"] for x in group["items"]}
    return [i for wave in group["waves"] for i in wave if i not in done]

def grant(g,group,me,item):
    now=time.time()
    item["by"]=me
    game.gain(g,g["players"][me],[item["id"]])
    left=waiting(group)
    if not left or all(x["by"] for x in group["items"]):
        group["done"]=now
        return
    # Nobody waits longer than necessary: once a pair is through, the next one starts at once.
    k=next(n for n,wave in enumerate(group["waves"]) if set(wave)&set(left))
    early=group["at"][k]-now
    if early>0 and k:
        group["at"]=[t if n<k else t-early for n,t in enumerate(group["at"])]

def pick(g,me,i):
    require(g["stage"]=="Karussell","Der Zeitstrudel hat sich gelegt.")
    group=next((x for x in g["carousel"]["groups"] if any(me in wave for wave in x["waves"])),None)
    require(group and me in waiting(group),"Du hast dich schon erinnert.")
    wave=next(n for n,w in enumerate(group["waves"]) if me in w)
    require(time.time()>=group["at"][wave],"Gleich bist du an der Reihe.")
    item=next((x for x in group["items"] if x["id"]==i),None)
    require(item and not item["by"],"Diese Erinnerung gehört schon jemand anderem.")
    grant(g,group,me,item)

def leave_to_chance(g,group,everyone=False):
    changed=False
    for me in waiting(group):
        wave=next(n for n,w in enumerate(group["waves"]) if me in w)
        left=[x for x in group["items"] if not x["by"]]
        if left and (everyone or time.time()>=group["at"][wave]+TIME):
            grant(g,group,me,random.choice(left))
            changed=True
    return changed

def tick(g):
    changed=False
    for group in g["carousel"]["groups"]:
        changed=leave_to_chance(g,group) or changed
    if all(x["done"] and time.time()>=x["done"]+SHOW for x in g["carousel"]["groups"]):
        second(g) if g["carousel"]["step"]==1 else finish(g)
        return True
    return changed

def skip(g):
    """The game master moves on: chance decides for everybody who has not chosen yet."""
    while g["stage"]=="Karussell":
        for group in g["carousel"]["groups"]:
            leave_to_chance(g,group,True)
        second(g) if g["carousel"]["step"]==1 else finish(g)

def show(g,me):
    """What somebody may see: a player their own circle, spectators all of them."""
    groups=[x for x in g["carousel"]["groups"] if any(me in wave for wave in x["waves"])] or g["carousel"]["groups"]
    return dict(step=g["carousel"]["step"],time=TIME,groups=[{k:x[k] for k in ("kind","waves","at","items","done")} for x in groups])
