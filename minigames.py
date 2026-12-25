"""Small games without sparks, once per journey: Agatha's cauldron in Urborg and the runes of the Tolarian Academy."""
import random
import re
import game
from world import COLORS, require, inventory, distinct, in_tier

# ── The cauldron: two cards of different colours go in, one card of both colours comes out.
def offered(g,p):
    """Everything a planeswalker may hold out to Agatha. She turns some of it down with a remark."""
    taken=game.busy(g)
    return [i for i in p["cards"] if i not in taken and g["cards"][i]["kind"] in ("normal","guild")
            and not game.special_card(g["cards"][i]) and "Land" not in g["cards"][i]["tags"]]

def ingredients(g,p):
    return [i for i in offered(g,p) if len(g["cards"][i]["color"])==1 and "Artefakt" not in g["cards"][i]["tags"]]

def pair(a,b):
    return "".join(c for c in COLORS if c in a+b)

def recipes(pool):
    """Colour pairs the cauldron can still brew."""
    found={pair(v["color"],"") for v in pool.values() if v["kind"]=="normal" and len(set(v["color"]))==2}
    return sorted(found)

def brewable(g,p,pool):
    """Does this planeswalker carry two cards that make a brew?"""
    own={g["cards"][i]["color"] for i in ingredients(g,p)}
    return "brew" not in p["flags"] and len(own)>1 and any(set(r)<=own for r in recipes(pool))

def cauldron(g,p,pool):
    return dict(used="brew" in p["flags"],cards=offered(g,p),recipes=recipes(pool))

def brew(g,p,ids,pool):
    require(p["loc"]=="B","Agathas Kessel steht in Urborg.")
    require("brew" not in p["flags"],"Der Kessel braucht Ruhe bis zur nächsten Etappe.")
    require(isinstance(ids,list) and len(set(ids))==2 and len(ids)==2 and set(ids)<=set(ingredients(g,p)),"Wirf zwei einfarbige Karten hinein.")
    a,b=(g["cards"][i]["color"] for i in ids)
    require(a!=b,"Die beiden Karten müssen verschiedene Farben haben.")
    hits=[i for i,v in pool.items() if v["kind"]=="normal" and pair(v["color"],"")==pair(a,b)]
    require(hits,"Diesen Trank hat Agatha schon zu oft gebraut. Versuche es mit anderen Zutaten.")
    # Two rarer cards make a rarer one, everything else a common. If that tier is used up, the other one steps in.
    fine=all(in_tier(g["cards"][i],"uncommon") for i in ids)
    same=[i for i in hits if in_tier(g["cards"][i],"uncommon")==fine]
    out=distinct(g["cards"],same or hits,1)
    for i in ids:
        game.discard(g,p,i)
    p["flags"].append("brew")
    game.gain(g,p,out)
    if not same:
        return "Agatha: Die edlen Seelen sind mir ausgegangen. Dieser Sud fällt bescheidener aus." if fine else "Agatha: Welch glücklicher Sud! Er ist edler als seine Zutaten."

# ── The runes: repeat what the stones show. Every round adds one, a mistake ends the game.
FIRST,LAST=3,10
# What a finished round adds. In total: 4 one card, 6 two, 8 two and a book, 10 three and a book.
PRIZE={3:"clue",4:"spell",6:"spell",8:"book",10:"spell"}
NUMBER={3:"Drei",4:"Vier",6:"Sechs",8:"Acht",10:"Zehn"}
BOOK=re.compile(r"\b(Tome|Book|Codex|Grimoire|Scroll|Library|Archive|Almanac|Encyclopedia|Tablet)s?\b")

def lesson(g,pool,want,known):
    """What the academy teaches: a counterspell, a spell that draws cards, or a book from its shelves. Never the same card twice."""
    normal={i:v for i,v in pool.items() if v["kind"]=="normal" and v["name"] not in known}
    spells=[i for i,v in normal.items() if "U" in v["color"] and {"Counterspell","Card Draw"}&set(v["tags"])]
    # Cards of kind "book" are kept for this shelf, the tomes of the normal pool stand next to them.
    books=[i for i,v in pool.items() if v["name"] not in known and (v["kind"]=="book"
           or v["kind"]=="normal" and "Artefakt" in v["tags"] and BOOK.search(v["name"]))]
    return distinct(g["cards"],(books or spells) if want=="book" else (spells or books),1)

def sequence(seq=""):
    while len(seq)<LAST:
        seq+=random.choice([c for c in COLORS if c!=seq[-1:]])
    return seq

def circle(p):
    """What the player may see: only the part of the sequence that is due now."""
    r=p.get("runes")
    return dict(first=FIRST,last=LAST,**(dict(n=r["n"],over=r["over"],seq="" if r["over"] else r["seq"][:r["n"]]) if r else dict(n=0,over=False,seq="")))

def runes(g,me,p,guess,pool):
    require(p["loc"]=="U","Der Runenkreis liegt in der Tolarianischen Akademie.")
    r=p.get("runes")
    if not r:
        p["runes"]=dict(seq=sequence(),n=FIRST,over=False,got=[])
        return
    require(not r["over"],"Die Runen schweigen bis zur nächsten Etappe.")
    require(isinstance(guess,str) and 0<len(guess)<=r["n"],"Die Runen haben dich nicht verstanden.")
    n=r["n"]
    if guess!=r["seq"][:n]:
        r["over"]=True
        return "Die Runen erlöschen."
    r["seq"]=sequence(r["seq"])     # journeys begun with a shorter game
    msg="Richtig!"
    prize=PRIZE.get(n)
    if prize=="clue":
        msg=NUMBER[n]+" Runen · "+("+1 Hinweis" if game.clue(p) else "dein Notizbuch ist voll")
    elif prize:
        got=r.setdefault("got",[])
        out=lesson(g,pool,prize,got)
        got+=[g["cards"][i]["name"] for i in out]
        game.gain(g,p,out)
        msg=NUMBER[n]+" Runen · "+(("ein Buch" if prize=="book" else "eine Karte")+" der Akademie" if out else "die Regale sind leer")
    if n==LAST:
        r["over"]=True
        game.feat(g,me,"Die Runen der Akademie",p["loc"])
    else:
        r["n"]+=1
    return msg
