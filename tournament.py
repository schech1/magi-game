"""Swiss rounds and deciding games for a table of up to eight people."""
import random
from world import require, code

def standings(g):
    stats={i:dict(points=0,losses=0,byes=0,streak=0,opponents=[]) for i in g["players"]}
    for m in g["games"]:
        if m["kind"]!="Swiss" or not m["winner"]:
            continue
        a,b=m["pair"]
        if not b:
            stats[a]["byes"]+=1
            stats[a]["points"]+=3
            continue
        for i,j in [(a,b),(b,a)]:
            s=stats[i]
            s["opponents"].append(j)
            s["points"]+=3 if i==m["winner"] else int(m["winner"]=="draw")
            lost=m["winner"]==j
            s["losses"]+=int(lost)
            if m["winner"]!="draw":
                s["streak"]=s["streak"]+1 if lost else 0
    for s in stats.values():
        s["buchholz"]=sum(stats[x]["points"] for x in s["opponents"])
    return stats

def pairings(group):
    if not group:
        yield []
    for j in range(1,len(group)):
        for rest in pairings(group[1:j]+group[j+1:]):
            yield [(group[0],group[j])]+rest

def match(g,a,b,kind):
    g["games"].append(dict(id=code(5),pair=[a,b],kind=kind,round=g["round"],
                            winner=None if b else a,proposal=None))

def draw(g,group,kind="Swiss"):
    random.shuffle(group)
    stats=standings(g)
    if len(group)%2:
        bye=min(group,key=lambda i:(stats[i]["byes"],stats[i]["points"])) if kind=="Swiss" else group[0]
        group.remove(bye)
        match(g,bye,None,kind)
    def score(pairs):
        return sum(1000*stats[i]["opponents"].count(j)+abs(stats[i]["points"]-stats[j]["points"]) for i,j in pairs)
    for a,b in (min(pairings(group),key=score) if kind=="Swiss" else next(pairings(group))):
        match(g,a,b,kind)

def advance(g):
    finalists=[m for m in g["games"] if m["kind"]=="Finale" and not m.get("closed")]
    require(all(m["winner"] for m in g["games"] if m["kind"]!="Arena"),"Es fehlen Ergebnisse.")
    if finalists:
        top=[m["winner"] for m in finalists]
        for m in finalists:
            m["closed"]=True
    else:
        stats=standings(g)
        scores={i:(s["points"],s["buchholz"] if g["tie"] else 0) for i,s in stats.items() if not g["players"][i].get("out")}
        require(scores,"Keine aktiven Spieler.")
        top=[i for i in scores if scores[i]==max(scores.values())]
    if len(top)==1:
        g.update(winner=top[0],stage="Ende")
    else:
        g["stage"]="Finale"
        draw(g,top,"Finale")

def result(g,me,admin,d):
    m=next((x for x in g["games"] if x["id"]==d["id"]),None)
    require(m and m["pair"][1] and (admin or me in m["pair"]),"Keine Partie.")
    require(m["round"]==g["round"] and not m.get("closed") and
            ((m["kind"]=="Arena" and g["stage"] in ("Reise","Deckbau")) or g["stage"]==m["kind"]),"Partie abgeschlossen.")
    require("prize" not in m,"Der Einsatz ist schon vergeben.")
    win=d["winner"]
    require(win in m["pair"] or win=="draw" and m["kind"]=="Swiss","Bei Gleichstand erneut spielen.")
    if admin and d.get("override"):
        m.update(winner=win,proposal=None)
    else:
        require(not m["winner"] and me in m["pair"],"Bereits eingetragen.")
        prev=m["proposal"]
        if prev and prev[0]!=me and prev[1]==win:
            m.update(winner=win,proposal=None)
        else:
            if prev and prev[0]!=me:
                m["disputed"]=True
            m["proposal"]=[me,win]
    return m

