"""The stolen lamp of Kookus. Four goblins in Shiv describe the thief, whoever listened can ask that figure for it."""
import random
import game
import relics
import treasures
from world import LAMP, require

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
