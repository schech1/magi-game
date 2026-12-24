"""Fixed quest cards and the figures who guard them: the Trading Post, the cameos, the Brass Herald, Sisay's Ring,
the star compasses, the Sol Grail and the shooting range of Benalia.

These cards are never part of a normal reward. Whatever is not in the binder simply does not appear.
"""
import random
import game
import relics
from world import require, inventory

SPECIAL=("quest","legend")

def find(pool,names):
    """One free copy for every name in the list, a name that occurs twice needs two. "" where none is left."""
    out=[]
    for title in names:
        out.append(next((i for i,v in pool.items() if v["kind"] in SPECIAL and v["name"]==title and i not in out),""))
    return out

def free(g,title):
    return find(inventory(g),[title])[0]

def won(g,p,key,i,title,line,loc=None):
    """A card only one planeswalker can earn. It is handed over like a relic, everybody hears about it."""
    me=next(k for k,t in g["players"].items() if t is p)
    g["honors"][key]=me
    game.feat(g,me,title,loc or p["loc"])
    game.log(g,p["name"]+" erhält „"+sphinx_label(g["cards"][i])+"“.")
    relics.hand_over(p,i,title,line)

def sphinx_label(c):
    return c.get("name_de") or c["name"]

# ── The bazaar: whoever closes three deals first receives the Trading Post.
DEALS=3
def deal(g,p):
    """Counts cards bought in the bazaar, from the stall, the jewellery and the black market. Trades do not count."""
    p["deals"]=p.get("deals",0)+1
    if p["deals"]<DEALS or "post" in g["honors"]:
        return
    i=free(g,"Trading Post")
    if i:
        won(g,p,"post",i,"Der Handelsposten",
            "Drei Geschäfte, dreimal gewonnen. Du hast ein vortreffliches Händchen fürs Geschäft, und ich sage das nicht zu jedem, der noch Geld hat.")

CAMEOS=("Tigereye Cameo","Seashell Cameo","Drake-Skull Cameo","Bloodstone Cameo","Troll-Horn Cameo","Pristine Talisman")
RING="Aladdin's Ring"          # several copies, one for each planeswalker
BOTTLE=("Bottle of Suleiman","Drifting Djinn")     # the djinn is inside
CAMEO_COINS,BOTTLE_COINS=2,3
def cameos(pool):
    """Ali's jewellery stand: five brooches and a talisman, each of them once, for the whole campaign."""
    return [i for i in find(pool,CAMEOS) if i]

def aladdin(p,pool):
    """One of Aladdin's rings, for whoever has not bought one yet."""
    return [] if "ring" in p["done"] else [i for i in find(pool,[RING]) if i]

def bottle(pool):
    """The bottle with the djinn in it. Ali sells them together or not at all."""
    ids=find(pool,BOTTLE)
    return ids if all(ids) else []

def buy_bottle(g,p,pool):
    ids=bottle(pool)
    require(p["loc"]=="H" and ids,"Die Flasche ist schon verkauft.")
    require(p["coins"]>=BOTTLE_COINS,"Nicht genug Treasure.")
    p["coins"]-=BOTTLE_COINS
    game.log(g,p["name"]+" kauft Suleimans Flasche.")
    relics.hand_over(p,ids,"Suleimans Flasche","Kaum ist der Korken gezogen, gleitet ein Dschinn heraus. Er schaut sich um, seufzt und bleibt.")
    deal(g,p)

def buy_cameo(g,p,i,pool):
    require(p["loc"]=="H" and i in cameos(pool)+aladdin(p,pool),"Dieses Stück ist schon verkauft.")
    require(p["coins"]>=CAMEO_COINS,"Nicht genug Treasure.")
    p["coins"]-=CAMEO_COINS
    if g["cards"][i]["name"]==RING:
        p["done"].append("ring")
    game.gain(g,p,[i])
    game.log(g,p["name"]+" kauft Schmuck bei Ali.")
    deal(g,p)

# ── The Brass Herald looks for the first planeswalker with a real tribe.
TRIBE=6
def tribe(g,p):
    """The largest tribe of a planeswalker with at least TRIBE creatures. Humans do not count, old cards never named them."""
    count={}
    for i in p["cards"]:
        kind=g["cards"][i].get("type","")
        if "Creature" in kind and "—" in kind:
            for word in set(kind.split("—",1)[1].split())-{"Human"}:
                count[word]=count.get(word,0)+1
    best=max(count,key=count.get,default="")
    return best if best and count[best]>=TRIBE else ""

def herald(g,p,pool):
    if "herald" in g["honors"] or not find(pool,["Brass Herald"])[0]:
        return None
    kin=tribe(g,p)
    return dict(tribe=kin) if kin else None

def hire(g,p,pool):
    require(herald(g,p,pool),"Der Messingherold dient bereits jemand anderem.")
    won(g,p,"herald",find(pool,["Brass Herald"])[0],"Der Messingherold","Endlich ein Gefolge, das der Rede wert ist. Ich habe schon vor kleineren Völkern größere Worte gemacht.")

# ── Sisay's Ring: whoever was the last to fly with the Weatherlight when the journey ends.
def ring(g):
    me=g.get("flown")
    i=free(g,"Sisay's Ring") if me in g["players"] and not g["players"][me]["out"] and "ring" not in g["honors"] else ""
    if i:
        p=g["players"][me]
        game.gain(g,p,[i])
        g["honors"]["ring"]=me
        game.feat(g,me,"Sisays Ring",p["loc"])
        game.log(g,p["name"]+" flog als Letztes mit der Wetterlicht und erhält Sisays Ring.")
    g["flown"]=""

# ── Four star compasses. Everybody finds at most one, the others have to be traded for.
COMPASS="Star Compass"
def compasses(g,p):
    return sum(g["cards"][i]["name"]==COMPASS for i in p["cards"])

def found_compass(p):
    return any(k.startswith("kompass") for k in p["deeds"])

def guided(g,p):
    """Places a planeswalker reaches without a spark. A star compass points home, all four together point everywhere."""
    n=compasses(g,p)
    return list(g["places"]) if n>=4 else [p["home"]] if n else []

BEASTS=3
def tracks(g,p):
    """What the hunt at the contested cliffs asks for: forests, mountains and three beasts."""
    cards=[g["cards"][i] for i in p["cards"]]
    def owns(c,word):
        return p["lands"][c]>0 or any("Land" in x["tags"] and word in x.get("type","") for x in cards)
    return dict(forest=owns("G","Forest"),mountain=owns("R","Mountain"),need=BEASTS,
                beasts=sum("Creature" in x.get("type","") and "Beast" in x["type"].split() for x in cards))

def hunter(g,p):
    t=tracks(g,p)
    return t["forest"] and t["mountain"] and t["beasts"]>=BEASTS

# ── The shooting range of Benalia: three shots, the target shrinks. The exercise and the trial by fire
#    come once each per campaign, but never both in the same journey.
SHOTS=3
SIZE=(9,7,5)           # half the width of the target, in percent of the lane
CAMP="Daru Encampment"
BALLISTA="Heavy Ballista"
CANNON="Orcish Cannoneers"

def range_exists(g):
    return any(c["name"]==CAMP and c["kind"] in SPECIAL for c in g["cards"].values())

def fiery(g,p):
    """The burn spell by which Torsten recognises a fire mage. The last one drawn is the freshest smoke."""
    return next((i for i in reversed(p["cards"]) if g["cards"][i].get("burns")),"") if free(g,CANNON) else ""

def lane(g,p):
    """What Torsten has for this planeswalker: the exercise ("range"), the trial by fire ("blaze") or nothing."""
    for k in ("range","blaze"):
        if p.get(k) and len(p[k]["hits"])<SHOTS:
            return k
    if "range" in p["flags"]:
        return p.get("lane","range")        # done for this journey
    if not p.get("blaze") and fiery(g,p):
        return "blaze"
    return "" if p.get("range") else "range"

def shooting(g,p):
    """What the player sees: hits so far and where the next target stands."""
    k=lane(g,p)
    if not range_exists(g) or not k:
        return None
    r=p.get(k)
    n=len(r["hits"]) if r else 0
    return dict(hits=r["hits"] if r else [],over=n>=SHOTS,goal=r["goal"] if r and n<SHOTS else None,size=SIZE[min(n,SHOTS-1)],
                grand=bool(free(g,BALLISTA)),fire=k=="blaze" and (r["spell"] if r else fiery(g,p)))

def shoot(g,me,p,at):
    require(p["loc"]=="W" and range_exists(g),"Geschossen wird nur in Benalia.")
    k=lane(g,p)
    require(k,"Torsten hat gerade nichts für dich.")
    fire=k=="blaze"
    r=p.get(k)
    if not r:
        p["lane"]=k
        p[k]=dict(hits=[],goal=random.randint(20,80),spell=fiery(g,p) if fire else "")
        return
    require(len(r["hits"])<SHOTS,"Deine drei Bolzen sind verschossen.")
    require(type(at) in (int,float) and 0<=at<=100,"Der Schuss ging ins Leere.")
    hit=abs(at-r["goal"])<=SIZE[len(r["hits"])]
    r["hits"].append(hit)
    r["goal"]=random.randint(20,80)
    if len(r["hits"])<SHOTS:
        return "Treffer!" if hit else "Daneben."
    p["flags"].append("range")
    n=sum(r["hits"])
    if not n:
        return "Kein Treffer. Torsten blickt höflich zur Seite."
    camp="" if fire else free(g,CAMP)
    prize=free(g,CANNON if fire else BALLISTA) if n==SHOTS else ""
    if not camp:
        p["coins"]+=1       # fire mages do not camp, and some day all camps are taken
    if prize:
        game.feat(g,me,"Feuerprobe in Benalia" if fire else "Meisterschuss in Benalia","W")
        game.log(g,p["name"]+" trifft dreimal und erhält "+("die Ork-Kanoniere." if fire else "eine Schwere Ballista."))
    game.gain(g,p,[i for i in (camp,prize) if i])
    return ("Drei Treffer! " if n==SHOTS else "Zwei Treffer. " if n==2 else "Ein Treffer. ")+(("Die Kanoniere gehören dir." if fire else "Die Ballista gehört dir.") if prize else "Du darfst dein Lager hier aufschlagen." if camp else "+1 Treasure")
