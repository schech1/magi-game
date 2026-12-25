"""The Stoic Champion in the arena: once per journey he trades one card for the start of a cycling deck.

Cards that reward cycling are useless on their own, so they are never part of a normal reward.
A pack always brings cards with cycling along, in the colours the player already owns.
"""
import game
import minigames
from world import COLORS, require, distinct

COST=1      # sparks
SIZE=4      # cards in a pack
PACKS={"Stoic Champion":2,"Lightning Rift":2,"Warped Researcher":2,"Invigorating Boon":2,"Astral Slide":1}

def packs(pool):
    """For every pack that is still complete the copies of its main card."""
    out={}
    for name,n in PACKS.items():
        ids=[i for i,v in pool.items() if v["kind"]=="quest" and v["name"]==name]
        if len(ids)>=n:
            out[name]=ids[:n]
    return out

def champion(g,p,pool):
    found=packs(pool)
    if not found:
        return None
    return dict(used="cycling" in p["flags"],cost=COST,cards=minigames.offered(g,p),
                packs=[dict(name=name,card=ids[0],n=len(ids),extra=SIZE-len(ids)) for name,ids in found.items()])

def favourite(g,p,colour):
    """The colour a player owns most of, apart from the one of the pack."""
    count={c:p["lands"][c]+sum(c in g["cards"][i]["color"] for i in p["cards"]) for c in COLORS if c!=colour}
    best=max(count,key=count.get)
    return best if count[best] else ""

def companions(g,p,colour,n,pool):
    """Cards with cycling: of the pack's colour and the player's own first, any other colour only fills the gaps."""
    ids=[i for i,v in pool.items() if v["kind"]=="normal" and v.get("cycles")]
    near=[i for i in ids if g["cards"][i]["color"] and set(g["cards"][i]["color"])<={colour,favourite(g,p,colour)}]
    out=distinct(g["cards"],near,n)
    return out+distinct(g["cards"],[i for i in ids if i not in out],n-len(out))

def trade(g,p,name,gift,pool):
    require(p["loc"]=="A","Der Stoische Champion steht in der Arena.")
    require("cycling" not in p["flags"],"Der Champion hat dir auf dieser Etappe schon geholfen.")
    ids=packs(pool).get(name)
    require(ids,"Dieses Paket ist vergeben.")
    require(gift in minigames.offered(g,p),"Gib dem Champion eine deiner Karten.")
    require(p["ap"]>=COST,"Nicht genug Funken.")
    more=companions(g,p,g["cards"][ids[0]]["color"],SIZE-len(ids),pool)
    p["ap"]-=COST
    p["flags"].append("cycling")
    game.discard(g,p,gift)
    game.gain(g,p,ids+more)
    game.log(g,p["name"]+" lernt vom Stoischen Champion.")
