"""The stolen lamp of Kookus. Four goblins in Shiv describe the thief, whoever listened can ask that figure for it.
Once Kookus is out, everybody can polish the lamp once: more djinns live inside."""
import random
import game
import relics
import treasures
from world import DJINN, LAMP, require

THIEVES={"agatha":"B","torsten":"W","ali":"H","guff":"H","champion":"A","tocasia":"D"}     # figure: where it can be found

def steal(g):
    g["thief"]=random.choice(list(THIEVES))
    names={c["name"] for c in g["cards"].values() if c["kind"]=="quest"}
    if "Kookus" in names and LAMP not in names:
        game.mint(g,{**game.placeholders()["gifts"][LAMP],"placeholder":True},"LAMPE")

def keepers(g,p,pool):
    """What the goblins say. They only tell what the thief looks like, not the name."""
    q=next((q for q in g["quests"] if q["key"]=="kookus"),None)
    if not q or "thief" not in g or q["loc"]!=p["loc"] or q["phase"]>g["round"] or "kookus" in g["taken"] or not all(treasures.find(pool,q["cards"])):
        return None
    return dict(cost=q["cost"],lamp=any(g["cards"][i]["name"]==LAMP for i in p["cards"]),found="lamp" in g["honors"],
                thief=g["thief"] if p.get("briefed") else "")

def listen(g,p,pool):
    require(keepers(g,p,pool),"Hier sucht niemand eine Lampe.")
    p["briefed"]=True

def dusty(g,p,pool):
    """The lamp Kookus left behind in Shiv. Everybody may touch it once, whoever summoned Kookus already has.
    Polishing brings a djinn. Without djinns the lamp can be taken along or polished for nothing."""
    q=next((q for q in g["quests"] if q["key"]=="lampe"),None)
    if not q or "kookus" not in g["taken"]:
        return None
    left=sum(c["name"]==DJINN and c["kind"]=="quest" for c in pool.values())
    wiped="lampe" in p["flags"]
    if ("lampe" in p["done"] and not wiped) or not (left or treasures.free(g,LAMP)):
        return None
    return dict(cost=q["cost"] if left else 0,left=left,wiped=wiped)

def touch(g,p,pool,take):
    d=dusty(g,p,pool)
    require(p["loc"]=="R" and d and not d["left"] and not d["wiped"],"Die Lampe ist gerade nichts für dich.")
    p["done"].append("lampe")
    if not take:
        p["flags"].append("lampe")      # the page keeps the answer until the journey ends
        return
    relics.hand_over(p,treasures.free(g,LAMP),"Die leere Lampe","Niemand mehr zu Hause. Dafür ist sie jetzt sehr leise und passt in jede Tasche.")
    game.log(g,p["name"]+" nimmt die leere Lampe mit.")

def suspect(g,p):
    """The place where this planeswalker can ask for the lamp right now, or nothing."""
    if p.get("briefed") and "lamp" not in g["honors"] and treasures.free(g,LAMP):
        return THIEVES[g["thief"]]
    return ""

def fetch(g,me,p):
    require(suspect(g,p)==p["loc"],"Hier hat niemand eine Lampe.")
    i=treasures.free(g,LAMP)
    g["honors"]["lamp"]=me
    relics.hand_over(p,i,"Die gestohlene Lampe","Bringt mich zu meinen Goblins. Oder lasst mich schlafen. Beides wäre recht.")
    game.log(g,p["name"]+" hat die Lampe von Kookus gefunden.")
