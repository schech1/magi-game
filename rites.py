"""Two rites that shape a deck: the call of the kin in Yavimaya and the altar in Urborg.

The call brings creatures of one tribe to a planeswalker who already leads a few of them, once per journey.
The altar takes a creature and gives back spells that return the dead. Three of one tribe please the Patriarch.
"""
import game
import treasures
from world import require, distinct

COST=1      # sparks for either rite
SHOW=4
TAKE=2

# ── The call of the kin
NEED=1      # creatures of the tribe before it listens
GOAL=8      # creatures of the tribe for its heirloom, first come, first served
KIN={"Elf":"Priest of Titania","Goblin":"Goblin Marshal","Zombie":"Bad Moon","Soldier":"Crusade","Beast":"Ravenous Baloth"}

def belongs(card,tribe):
    kind=card.get("type","")
    return "Creature" in kind and "—" in kind and tribe in kind.split("—",1)[1].split()

def following(g,p,tribe):
    return sum(belongs(g["cards"][i],tribe) for i in p["cards"])

def callable_kin(pool,tribe):
    return [i for i,v in pool.items() if v["kind"]=="normal" and belongs(v,tribe)]

def kin(g,p,pool):
    """What the player sees in Yavimaya. `card` is the heirloom, `holder` who has it."""
    out=[]
    for tribe,title in KIN.items():
        card=next((i for i,c in g["cards"].items() if c["kind"]=="quest" and c["name"]==title),"")
        out.append(dict(tribe=tribe,n=following(g,p,tribe),card=card,left=bool(callable_kin(pool,tribe)),
                        holder=g["honors"].get("kin"+tribe,""),free=bool(treasures.find(pool,[title])[0])))
    return dict(used="kin" in p["flags"],cost=COST,need=NEED,goal=GOAL,tribes=out)

def offer(g,p,key,title,ids):
    p["offer"]=dict(id=game.code(6),ids=ids,q=dict(key=key,title=title,kind="rite",cost=0,take=TAKE,show=len(ids)),
                    take=min(TAKE,len(ids)),sub=False,bonus=0)

def call(g,p,tribe,pool):
    require(p["loc"]=="S","Nur Yavimaya trägt deinen Ruf weit genug.")
    require("kin" not in p["flags"],"Auf dieser Etappe hast du schon gerufen.")
    require(tribe in KIN and following(g,p,tribe)>=NEED,"Dieses Volk kennt dich noch nicht.")
    ids=distinct(g["cards"],callable_kin(pool,tribe),SHOW)
    require(ids,"Es ist niemand mehr da, der dich hören könnte.")
    require(p["ap"]>=COST,"Nicht genug Funken.")
    p["ap"]-=COST
    p["flags"].append("kin")
    offer(g,p,"sippe","Ruf der Sippe",ids)

def heirloom(g,p,tribe,pool):
    require(p["loc"]=="S" and tribe in KIN,"Die Schätze der Sippen liegen in Yavimaya.")
    require(following(g,p,tribe)>=GOAL,"Dein Gefolge ist noch zu klein.")
    i=treasures.find(pool,[KIN[tribe]])[0]
    require(i and "kin"+tribe not in g["honors"],"Dieser Schatz ist vergeben.")
    treasures.won(g,p,"kin"+tribe,i,"Der Schatz der Sippe","Wer so viele von uns führt, soll auch tragen, was uns gehört.")

# ── The altar in Urborg
OFFERING=3      # creatures of one tribe for the Patriarch, once at the table
SECRET="Patriarch's Bidding"

def raises(card):
    return card["kind"]=="normal" and "B" in card["color"] and bool(card.get("raises"))

def victims(g,p):
    taken=game.busy(g)
    return [i for i in p["cards"] if i not in taken and g["cards"][i]["kind"] in ("normal","guild")
            and not game.special_card(g["cards"][i]) and "Creature" in g["cards"][i].get("type","")]

def hollow(cards,i):
    """Artifact creatures never lived, so the altar has no use for them."""
    return "Artifact" in cards[i].get("type","")

def altar(g,p,pool):
    bidding=treasures.find(pool,[SECRET])[0] if "altar" not in g["honors"] else ""
    if not bidding and not any(raises(v) for v in pool.values()):
        return None
    return dict(cost=COST,cards=victims(g,p),hollow=[i for i in victims(g,p) if hollow(g["cards"],i)],need=OFFERING,secret=bidding)

def kindred(cards):
    """The tribe all these creatures share, or nothing."""
    words=[set(c["type"].split("—",1)[1].split()) if "—" in c["type"] else set() for c in cards]
    return min(set.intersection(*words),default="")

def sacrifice(g,p,ids,pool):
    """One creature teaches two spells. Three of one tribe win the Patriarch's Bidding, and nothing else."""
    require(p["loc"]=="B","Der Altar steht in Urborg.")
    require(type(ids)==list and len(set(ids))==len(ids) and len(ids) in (1,OFFERING) and set(ids)<=set(victims(g,p)),"Der Altar verlangt eine oder drei deiner Kreaturen.")
    require(not any(hollow(g["cards"],i) for i in ids),"Darin hat nie etwas gelebt. Der Altar will etwas mit Puls.")
    require(p["ap"]>=COST,"Nicht genug Funken.")
    if len(ids)==1:
        cards=distinct(g["cards"],[k for k,v in pool.items() if raises(v)],SHOW)
        require(cards,"Der Altar schweigt.")
        offer(g,p,"altar","Der Altar von Urborg",cards)
    else:
        require(kindred([g["cards"][i] for i in ids]),"Der Patriarch nimmt nur drei vom selben Volk.")
        bidding=treasures.find(pool,[SECRET])[0]
        require(bidding and "altar" not in g["honors"],"Der Patriarch hat schon gewählt.")
        treasures.won(g,p,"altar",bidding,"Das Gebot des Patriarchen","Ein ganzes Volk, freiwillig. Nun, beinahe. Sprich seinen Namen, und es steht wieder auf.")
    p["ap"]-=COST
    for i in ids:
        game.discard(g,p,i)
