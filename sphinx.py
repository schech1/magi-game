"""The Sphinx of the Visitarium: three free questions per journey, then one master question.

Most questions are about what happened at the table. Questions about the cards themselves fill the gaps.
Every question is a dict: key (asked once per journey), q, options [[value,label]], right [values].
"""
import random
from collections import Counter
from tournament import standings
from world import COLORS

ASK=3
ADJECTIVES=dict(W="weißen",U="blauen",B="schwarzen",R="roten",G="grünen")
SINGLE=dict(W="weiß",U="blau",B="schwarz",R="rot",G="grün")
KIN=dict(Goblin="Goblin",Elf="Elf",Zombie="Zombie",Merfolk="Meervolk",Soldier="Soldat",Wizard="Zauberer",Beast="Bestie",
         Bird="Vogel",Insect="Insekt",Knight="Ritter",Cleric="Kleriker",Spirit="Geist",Wall="Mauer",Dragon="Drache",
         Spider="Spinne",Vampire="Vampir",Elemental="Elementarwesen",Illusion="Illusion")

# How the Sphinx asks for cards that have a story of their own.
OWNER={"Sol Grail":"Wer ist im Besitz des Sonnenkelchs?","Sisay's Ring":"An wessen Hand steckt Sisays Ring?",
       "Brass Herald":"Wessen Gefolge rühmt der Messingherold?","Trading Post":"Wer führt den Handelsposten?",
       "Star Compass":"Wer kennt eine Himmelsrichtung?"}
COPIES=4     # quest cards that nearly everybody carries make a poor riddle

def label(c):
    return c.get("name_de") or c["name"]

def riddled(c):
    """Describe a card without naming it, in the words of old cards: "eine Goblin-Beschwörung"."""
    kind=c.get("type","")
    if "Land" in kind:
        return "ein Land"
    if "Creature" in kind:
        tribe=next((KIN[w] for w in kind.split() if w in KIN),"")
        if tribe:
            return f"eine {tribe}-Beschwörung"
    tone=SINGLE.get(c["color"],"mehrfarbig" if c["color"] else "farblos")
    if "Creature" in kind:
        return f"eine {tone}e Beschwörung"
    if "Artifact" in kind:
        return "ein Artefakt"
    if "Instant" in kind:
        return f"ein {tone}er Spontanzauber"
    return f"eine {tone}e "+("Hexerei" if "Sorcery" in kind else "Verzauberung")

def trial(g,p,right):
    """Remember how a planeswalker did. The Sphinx never forgets."""
    me=next(i for i,t in g["players"].items() if t is p)
    g.setdefault("trials",{}).setdefault(str(g["round"]),{})[me]=right

def about_players(g,me):
    players={i:t for i,t in g["players"].items() if not t["out"]}
    cards={i:[g["cards"][x] for x in t["cards"] if x in g["cards"]] for i,t in players.items()}
    found=[]
    def who(key,q,right):
        right=[i for i in players if i in right]
        # A question everybody could answer with any name is no question.
        if right and len(right)<len(players):
            found.append(dict(key=key,q=q,options=[[i,t["name"]] for i,t in players.items()],right=right))
    def most(key,q,count):
        top=max(count.values(),default=0)
        if top>0:
            who(key,q,[i for i,n in count.items() if n==top])
    spells={i:[c for c in own if "Land" not in c["tags"]] for i,own in cards.items()}
    for c in COLORS:
        most("farbe"+c,f"Wer besitzt die meisten {ADJECTIVES[c]} Zauber?",{i:sum(c in x["color"] for x in own) for i,own in spells.items()})
    most("kreaturen","Wem folgt die größte Schar an Kreaturen?",{i:sum("Kreatur" in x["tags"] for x in own) for i,own in spells.items()})
    most("artefakte","In wessen Taschen klirren die meisten Artefakte?",{i:sum("Artefakt" in x["tags"] for x in own) for i,own in cards.items()})
    most("bibliothek","Wer hütet die größte Bibliothek?",{i:len(t["cards"])+sum(t["lands"].values()) for i,t in players.items()})
    most("koloss","Wer führt den teuersten Zauber mit sich?",{i:max((x["mana"] for x in own),default=0) for i,own in spells.items()})
    for loc,first in g.get("firsts",{}).items():
        if loc in g["places"]:
            who("erster"+loc,f"Wer setzte als Erster einen Fuß nach {g['places'][loc]}?",[first])
    who("gilde","Wer musste Commodore Guff um Hilfe bitten?",[i for i,t in players.items() if "guild" in t["flags"]])
    copies=Counter(c["name"] for c in g["cards"].values())
    told=set()
    for i,own in cards.items():
        for c in own:
            holders=[j for j,o in cards.items() if any(x["name"]==c["name"] for x in o)]
            if (c.get("special") or c["kind"] in ("legend","quest")) and "besitz"+c["name"] not in told and copies[c["name"]]<=COPIES:
                told.add("besitz"+c["name"])
                who("besitz"+c["name"],OWNER.get(c["name"]) or f"Wer besitzt „{label(c)}“?",holders)
    # Lands taken from the carousel, even if they have been traded away since.
    seen={}
    for i,t in players.items():
        for x in t["history"]:
            c=g["cards"].get(x)
            if c and c["kind"]=="carousel" and "Land" in c["tags"]:
                seen.setdefault(c["name"],(label(c),set()))[1].add(i)
    for name,(title,travellers) in seen.items():
        who("reise"+name,f"Wer hat „{title}“ bereist?",travellers)
    if g.get("victor"):
        who("arenasieger","Wer verließ die Arena zuletzt als Sieger?",[g["victor"]])
        most("duellant","Wer ist der größte Duellant der Arena?",{i:sum(m["winner"]==i and "prize" in m for m in g["games"]) for i in players})
    if g["round"]>1:
        stats=standings(g)
        wins={i:sum(m["kind"]=="Swiss" and m["winner"]==i and bool(m["pair"][1]) for m in g["games"]) for i in players}
        most("siege","Wer hat im Turnier die meisten Partien gewonnen?",wins)
        most("niederlagen","Wer hat im Turnier die meisten Partien verloren?",{i:stats[i]["losses"] for i in players})
        # Foils count once they have been handed out, so everyone had a chance to see them.
        foils={}
        for i,t in players.items():
            for x in t["cards"]:
                if x in t["sent"] and g["cards"].get(x,{}).get("foil"):
                    foils.setdefault(riddled(g["cards"][x]),set()).add(i)
        for text,owners in foils.items():
            who("foil "+text,f"In wessen Bibliothek glitzert {text} wie Sternenstaub?",owners)
    results=[(i,n) for r in g.get("trials",{}).values() for i,n in r.items()]
    masters={i for i,n in results if n==ASK}
    lost={i for i,n in results if n==0}
    if masters-{me}:
        who("meister","Wer ist der Rätselmeister?",masters)
    if lost-{me}:
        who("ahnungslos","Wessen Schweigen wäre weiser gewesen als jede seiner Antworten?",lost)
    return found

def about_cards(g):
    names={}
    for c in g["cards"].values():
        if c["kind"]=="normal" and "Land" not in c["tags"]:
            names.setdefault(c["name"],c)
    pool=list(names.values())
    found=[]
    def pick(key,q,right,wrong):
        if right and len(wrong)>=3:
            hit=random.choice(right)
            options=[hit]+random.sample(wrong,3)
            random.shuffle(options)
            found.append(dict(key=key,q=q,options=[[c["name"],label(c)] for c in options],right=[hit["name"]]))
    for c in COLORS:
        pick("karte"+c,f"Welcher dieser Zauber ist {SINGLE[c]}?",[x for x in pool if x["color"]==c],[x for x in pool if x["color"] and c not in x["color"]])
    for cost in (4,5,6):
        pick("mana","Welcher dieser Zauber verlangt das meiste Mana?",[x for x in pool if x["mana"]==cost],[x for x in pool if x["mana"]<cost])
    kin={k:[x for x in pool if k in x.get("type","").split()] for k in KIN}
    ready=[k for k in KIN if len(kin[k])>=2]
    for k in random.sample(ready,min(5,len(ready))):
        pick("volk"+k,f"Welche dieser Kreaturen gehört zum Typ „{KIN[k]}“?",kin[k],[x for x in pool if "Kreatur" in x["tags"] and x not in kin[k]])
    return found

def ask(g,me,asked):
    """A question this planeswalker has not heard on this journey, mostly about the table."""
    table=[q for q in about_players(g,me) if q["key"] not in asked]
    # The Sol Grail is on her mind as soon as somebody holds it.
    grail=[q for q in table if q["key"]=="besitzSol Grail"]
    if grail and random.random()<0.4:
        return grail[0]
    lore=[q for q in about_cards(g) if q["key"] not in asked]
    source=table if table and (not lore or random.random()<0.75) else lore
    return random.choice(source) if source else None
