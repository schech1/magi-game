"""Grenzo's goblin race: four chariots, once after every journey, for the whole table at the same time.

During the journey Grenzo sits in Shiv. Whoever listens closely learns which of his drivers is the favourite.
After the journey everybody puts one Treasure on a driver and drums for them. The favourite wins two races out of three,
good drumming shifts the odds a little. In the last journey of a longer campaign the race ends with a bang.
"""
import random
import time
import carousel
import game
import treasures
from world import require

BET=40          # seconds to choose a driver
LEAD=4          # seconds between the last bet and the start
CHEER=14        # seconds of drumming
GRACE=2         # seconds for the last drummers to report
HOME=6          # seconds from the decision to the finish
RUN=CHEER+GRACE+HOME
SHOW=11         # seconds the result stays visible
BEAT=0.7        # seconds between two beats of the drum
STAKE=1
PAYOUT=3
FAVOURITE=2/3   # chance of the favourite when everybody drums equally well
SWAY=2          # perfect drumming multiplies the chance by the root of this, none divides it
BLAST=3         # from this journey on the last race of the campaign ends in an accident
PRIZES=(("grenzo","Grenzo, Dungeon Warden"),("drums","Goblin War Drums"))

# Grenzo never says a name. He says what a driver looks like, and the players have to look for themselves.
MARK=("mit der roten Mütze","mit dem Hörnerhelm","mit der Augenklappe","mit dem Federbusch")
FAST=("Der {} hat heute früh die Köchin bestohlen. Sie sucht ihn noch, mit Hunden.",
      "Den {} musste ich dreimal einfangen, bevor er zum Training erschien. Zweimal davon zu Pferd.",
      "Der {} hat seinem Wildschwein erzählt, was es zum Abendessen gibt, wenn sie verlieren. Es ist sehr aufmerksam gewesen.")
SLOW=("Der {} hat Muskelkater, und zwar vom Nachdenken.",
      "Der {} hat heute seine Räder geölt. Mit Honig, er mag den Geruch.",
      "Dem {} habe ich erklärt, wo das Ziel liegt. Er hat genickt und ist in den Brunnen gestiegen.")
VAIN=("Der {} hält sich selbst für den Schnellsten. Er hält auch Suppe für ein Getränk.",
      "Der {} gewinnt immer, sagt er. Gegen wen, das sagt er nicht.",
      "Der {} hat seine Siegesrede fertig. Sie ist länger als die Strecke.")

def last(g):
    """Is this the race that ends with an accident?"""
    return g["round"]>=BLAST and g["round"]==g["total"]

def prepare(g):
    """At the start of a journey: who is in form, and what Grenzo lets slip about it."""
    order=random.sample(range(4),4)
    lines=[text.format(MARK[n]) for text,n in zip([random.choice(x) for x in (FAST,SLOW,VAIN)],order)]
    random.shuffle(lines)
    g["race"]=dict(fav=order[0],tip=lines,go=None,until=0,bets={},paid=[],score={},order=None,settled=0,won=[],champion="",prize=[],
                   wobble=[[random.random() for _ in range(6)] for _ in range(4)],
                   falls=[[n,round(at+random.random()*2,2)] for n,at in zip(random.sample(range(4),2),(3,8))])

def open_prizes(g):
    """What the best drummer takes home. Prizes nobody has won stay in the pot."""
    if last(g):
        return []
    found=[(key,treasures.free(g,title)) for key,title in PRIZES[:g["round"]] if key not in g["honors"]]
    return [(key,i) for key,i in found if i]

def begin(g):
    if not g.get("race"):       # a journey that began before Grenzo came to Shiv
        return carousel.begin(g)
    g["stage"]="Rennen"
    g["race"]["until"]=time.time()+BET
    g["race"]["prize"]=[i for _,i in open_prizes(g)]
    game.log(g,"Grenzo ruft zum Goblinrennen.")

def active(g):
    return [i for i,p in g["players"].items() if not p["out"]]

def bet(g,me,p,n):
    r=g["race"]
    require(g["stage"]=="Rennen" and r["go"] is None,"Die Wetten sind geschlossen.")
    require(me not in r["bets"],"Deine Wette steht schon.")
    require(type(n)==int and -1<=n<4,"Diesen Läufer gibt es nicht.")
    r["bets"][me]=n
    if n>=0 and p["coins"]>=STAKE:
        p["coins"]-=STAKE
        r["paid"].append(me)
    tick(g)

def cheer(g,me,score):
    r=g["race"]
    require(g["stage"]=="Rennen" and r["go"] and time.time()>=r["go"] and r["order"] is None,"Die Trommeln schweigen.")
    require(r["bets"].get(me,-1)>=0 and me not in r["score"],"Du trommelst für niemanden.")
    require(type(score) in (int,float) and 0<=score<=1,"So klingt keine Trommel.")
    r["score"][me]=round(score,4)

def odds(r):
    """The chance of every driver. The average of the fans counts, so the biggest group has no advantage."""
    weight=[]
    for n in range(4):
        fans=[r["score"].get(i,0) for i,b in r["bets"].items() if b==n]
        mood=sum(fans)/len(fans) if fans else 0.5
        weight.append((FAVOURITE if n==r["fav"] else (1-FAVOURITE)/3)*SWAY**(mood-0.5))
    return [w/sum(weight) for w in weight]

def decide(g):
    r=g["race"]
    first=random.choices(range(4),odds(r))[0]
    r["order"]=[first]+random.sample([n for n in range(4) if n!=first],3)

def settle(g):
    r=g["race"]
    r["settled"]=time.time()
    if last(g):
        game.log(g,"Das Goblinrennen endet mit einem Knall. Niemand gewinnt.")
        return
    r["won"]=[i for i in r["paid"] if r["bets"][i]==r["order"][0] and not g["players"][i]["out"]]
    for i in r["won"]:
        g["players"][i]["coins"]+=PAYOUT
    if not r["won"]:
        return
    best=max(r["score"].get(i,0) for i in r["won"])
    champion=random.choice([i for i in r["won"] if r["score"].get(i,0)==best])
    prizes=open_prizes(g)
    r.update(champion=champion if prizes else "",prize=[i for _,i in prizes])
    for key,i in prizes:
        g["honors"][key]=champion
        game.gain(g,g["players"][champion],[i])
    if prizes:
        game.feat(g,champion,"Das Goblinrennen","R")
        game.log(g,g["players"][champion]["name"]+" trommelt am besten und gewinnt den Hauptpreis.")

def close(g):
    g["race"]=None
    carousel.begin(g)

def tick(g):
    r,now=g["race"],time.time()
    if r["go"] is None:
        if now<r["until"] and not set(active(g))<=set(r["bets"]):
            return False
        r["go"]=now+LEAD
        return True
    if r["order"] is None and now>=r["go"]+CHEER+GRACE:
        decide(g)
        return True
    if r["order"] and not r["settled"] and now>=r["go"]+RUN+2:
        settle(g)
        return True
    if r["settled"] and now>=r["settled"]+SHOW:
        close(g)
        return True
    return False

def skip(g):
    """The game master moves on. A race that is already decided still pays, before that everybody gets the stake back."""
    r=g["race"]
    if r["order"] and not r["settled"]:
        settle(g)
    elif not r["order"]:
        for i in r["paid"]:
            g["players"][i]["coins"]+=STAKE
    close(g)

def talk(g):
    """What Grenzo says in Shiv, the favourite hidden between the lines."""
    return g["race"]["tip"] if g.get("race") else None

def show(g,me):
    r=g["race"]
    v={k:r[k] for k in ("go","until","paid","settled","won","champion","prize","wobble","falls")}
    # Until the bets are closed nobody sees what the others have chosen, or the tip would be worth nothing.
    v.update(bets=r["bets"] if r["go"] else {i:b for i,b in r["bets"].items() if i==me},placed=list(r["bets"]))
    if not r["go"]:
        v["paid"]=[i for i in r["paid"] if i==me]
    v.update(cheer=CHEER,run=RUN,home=HOME,beat=BEAT,order=r["order"],blast=bool(r["order"]) and last(g),mystery=last(g),
             drummed=me in r["score"],score=r["score"] if r["settled"] else {},fav=r["fav"] if r["settled"] else None)
    return v
