import random
import re
import unittest
import unittest.mock
import sqlite3
import time
from game import *
import cards
import game
import race
import relics
import lamp
import rites
import server

def random_cards(g,p,n):
    """Hands over a few ordinary coloured cards."""
    ids=[i for i,c in game.inventory(g).items() if c["kind"]=="normal" and c["color"] and c["color"][0] in "WUBRG" and not game.special_card(c) and "Land" not in c["tags"]][:n]
    p["cards"]+=ids
    return ids

game.DISCOVER=False      # most tests need the whole world from the start, see Discovery

class Discovery(unittest.TestCase):
    """The world grows with every place somebody explores."""
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(3)
        game.DISCOVER=True
        self.addCleanup(setattr,game,"DISCOVER",False)
        self.g=g=new()
        self.ids=[join(g,dict(name=n,loc="G")) for n in "AB"]
        start(g)
        self.p,self.q=[g["players"][i] for i in self.ids]

    def do(self,action,n=0,**data):
        return act(self.g,self.ids[n],n==0,dict(action=action,**data))

    def quest(self,key):
        self.do("take",key=key)
        self.do("pick",id=self.p["offer"]["id"],ids=self.p["offer"]["ids"][:self.p["offer"]["take"]])

    def view(self,n=0):
        return view(self.g,self.ids[n],False)

    def test_starts_small(self):
        v=self.view()
        self.assertEqual((sorted(v["found"]),sorted(v["routes"])),(["G","R","W"],["R","W"]))
        self.assertEqual({q["key"] for q in v["quests"]},{"erkundeG","streifG"})
        self.assertEqual(v["rumors"],[])
        with self.assertRaises(ValueError):
            self.do("move",dest="H")
        self.do("move",dest="R")                    # every region shows the way to the next one
        self.assertIn("B",self.p["found"])
        self.assertNotIn("grenzo",self.view())
        self.quest("erkundeR")
        self.assertIn("grenzo",self.view())

    def test_exploring_opens_places(self):
        self.quest("streifG")
        self.assertEqual([s["loc"] for s in self.p["spots"]],["H"])
        self.quest("erkundeG")
        self.assertEqual([s["loc"] for s in self.p["spots"]],["H","S"])
        self.assertTrue(self.view()["rumors"])      # the larger errand can be heard of now
        self.assertEqual(self.q["spots"],[])        # everybody discovers alone
        self.p["loc"]="R"
        self.quest("erkundeR")
        self.assertEqual([s["loc"] for s in self.p["spots"]],["H","S","P"])
        self.p["loc"]="W"
        self.quest("erkundeW")
        self.assertEqual(self.p["spots"][-1]["loc"],"V")
        self.p.update(loc="B")
        self.quest("erkundeB")
        self.do("move",dest="X")
        self.quest("erkundeX")
        self.assertEqual(self.p["spots"][-1]["loc"],"D")
        self.assertIn("Archaeological Dig",[self.g["cards"][i]["name"] for i in self.p["cards"]])

    def test_portal_into_the_unknown(self):
        for home in "WUBRG":
            for dest in "HSVAXDP":
                self.p.update(loc=home,home=home,known=[home],found=list(home+game.RING[home]),spots=[],ap=1,arrive=0)
                self.do("move",dest=dest,warp=True)
                v=self.view()
                self.assertTrue(v["routes"],(home,dest))        # there is always a way back
                self.assertIn(dest,v["known"])
                self.assertNotIn(dest,v["found"])
                self.do("move",dest=v["routes"][0])
                self.assertNotIn(dest,self.view()["routes"])    # but not on foot to the place again

    def test_bazaar_and_pool_for_everybody(self):
        self.g["stage"]="Deckbau"
        game.camp(self.g)
        self.assertEqual([s["loc"] for s in self.q["spots"]],["H","P"])
        self.do("move",dest="H",warp=True)
        with self.assertRaises(ValueError):
            self.do("move",dest="V",warp=True)      # free portals only lead to places you know

class Campaign(unittest.TestCase):
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(41)
        self.g=g=new(binder=demo())
        for q in g["quests"]:
            q["price_hints"]=0    # unlocking is tested in Rumors
        self.ids=[join(g,dict(name=str(i),loc="G")) for i in range(8)]
        start(g)
        self.p=g["players"][self.ids[0]]

    def do(self,action,n=0,**data):
        return act(self.g,self.ids[n],n==0,dict(action=action,**data))

    def test_secrecy(self):
        self.assertEqual(view(self.g,self.ids[0],False)["cards"],{})
        self.do("take",key="expeditionG")
        view2=view(self.g,self.ids[1],False)
        self.assertEqual(view2["cards"],{})
        self.assertNotIn("offer",view2["players"][self.ids[0]])
        self.assertNotIn("p",view(self.g,None,False))
        o=self.p["offer"]
        self.assertTrue(all(i not in inventory(self.g) for i in o["ids"]))
        self.assertEqual(self.p["cards"],[])
        chosen=[i for i in o["ids"] if not i.startswith("land")][:o["take"]]
        self.do("pick",id=o["id"],ids=chosen)
        self.assertEqual(self.p["cards"],chosen)
        self.assertEqual(self.p["hints"],2)
        self.assertNotIn("pocket",next(iter(view(self.g,self.ids[0],False)["cards"].values())))

    def test_observer_sees_progress_but_no_cards(self):
        self.do("take",key="expeditionG")
        self.claim()
        v=view(self.g,None,False)
        self.assertEqual(v["players"][self.ids[0]]["stock"],library(self.p))
        self.assertGreater(library(self.p),0)
        self.assertEqual(v["cards"],{})
        self.assertNotIn("cards",v["players"][self.ids[0]])

    def test_figure_is_checked_and_public(self):
        g=new(binder=demo())
        with self.assertRaises(Exception):
            join(g,dict(name="Eva",loc="G",look="drache"))
        i=join(g,dict(name="Eva",loc="G",look="elf"))
        self.assertEqual(view(g,None,False)["players"][i]["look"],"elf")
        del g["players"][i]["look"]     # rooms from before the figures
        self.assertEqual(view(g,None,False)["players"][i]["look"],"hero")

    def test_day_passes_with_the_sparks(self):
        self.assertEqual(view(self.g,None,False)["day"],0)
        for p in self.g["players"].values():
            p["ap"]=0
        self.assertEqual(view(self.g,None,False)["day"],1)

    def test_known_places_survive_the_journey(self):
        self.do("move",dest="H",warp=True)
        self.assertIn("H",view(self.g,self.ids[0],False)["known"])
        self.assertNotIn("H",view(self.g,self.ids[1],False)["known"])
        self.assertIn("H",view(self.g,None,False)["known"])
        start(self.g)
        self.assertIn("H",view(self.g,self.ids[0],False)["known"])

    def test_legendary_deed_becomes_public(self):
        q=next(q for q in self.g["quests"] if q["loc"]=="G" and q["key"]=="expeditionG")
        q["limit"]="global"
        self.do("take",key="expeditionG")
        deed=view(self.g,None,False)["feats"][-1]
        self.assertEqual((deed["player"],deed["title"],deed["loc"]),(self.ids[0],q["title"],"G"))

    def test_winner_shows_trophies_only_at_the_end(self):
        self.do("take",key="expeditionG")
        self.claim()
        self.g["trophies"]=trophies(self.g,self.ids[0])
        self.assertEqual(view(self.g,None,False)["cards"],{})
        self.g.update(stage="Ende",winner=self.ids[0])
        v=view(self.g,None,False)
        self.assertEqual(set(v["cards"]),set(v["trophies"]))
        self.assertTrue(all("pocket" not in c for c in v["cards"].values()))

    def claim(self,n=0):
        o=self.g["players"][self.ids[n]]["offer"]
        self.do("pick",n,id=o["id"],ids=o["ids"][:o["take"]])
        return o

    def test_scale(self):
        for i in range(8):
            self.do("take",i,key="expeditionG")
            self.claim(i)
        ids=[i for p in self.g["players"].values() for i in p["cards"]]
        self.assertEqual(len(set(ids)),len(ids))
        self.assertEqual(len(ids),8)
        for i in range(8):
            self.do("move",i,dest="R")
        keeper=next(i for i,c in self.g["cards"].items() if c["name"]=="Keeper of Kookus")
        self.g["quests"].append({**QUEST_DEFAULTS,"key":"keeper","loc":"R","title":"Der Hüter","kind":"fixed","fixed":keeper,
                                 "cost":4,"show":1,"take":1,"limit":"global","phase":2})
        self.assertNotIn("keeper",[q["key"] for q in quests(self.g,self.p,inventory(self.g))])
        self.g["round"]=2
        self.do("take",key="keeper")
        with self.assertRaises(ValueError):
            self.do("take",1,key="keeper")
        self.assertEqual(self.g["players"][self.ids[1]]["ap"],14)   # walking is free

    def test_explore_lands_once(self):
        self.do("take",key="erkundeG")
        self.claim()
        self.assertEqual(self.p["lands"]["G"],3)
        self.assertEqual(len(self.p["cards"]),3)
        self.assertTrue(all(self.g["cards"][i]["color"]=="G" for i in self.p["cards"]))
        self.assertEqual(self.p["ap"],15)
        self.do("take",key="streifG")
        self.claim()
        self.assertGreaterEqual(self.p["lands"]["G"],4)       # one with the quest, perhaps one among the cards
        with self.assertRaises(ValueError):
            self.do("take",key="erkundeG")
        keys=[q["key"] for q in quests(self.g,self.p,inventory(self.g))]
        self.assertEqual(keys,["streifG","expeditionG"])

    def test_cards_left_behind_bring_nothing(self):
        self.do("take",key="streifG")
        o=self.p["offer"]
        coins,hints=self.p["coins"],self.p["hints"]
        self.do("pick",id=o["id"],ids=[])
        self.assertEqual((self.p["coins"],self.p["hints"]),(coins,hints))
        self.assertEqual(self.p["cards"],[])

    def test_koilos_pays_nothing_for_what_stays(self):
        self.p["loc"]="X"
        self.do("take",key="koilos")
        o=self.p["offer"]
        coins,hints=self.p["coins"],self.p["hints"]
        self.do("pick",id=o["id"],ids=o["ids"][:o["take"]-1])
        self.assertEqual((self.p["coins"],self.p["hints"]),(coins,hints))

    def test_joven_and_chandler_buy_artifacts(self):
        pool={i:c for i,c in inventory(self.g).items() if c["kind"]=="normal" and "Land" not in c["tags"] and not c.get("special")}
        art=next(i for i,c in pool.items() if "Artefakt" in c["tags"])
        plain=[i for i,c in pool.items() if "Artefakt" not in c["tags"]][:2]
        self.p.update(loc="X",cards=[art]+plain)
        coins,ap=self.p["coins"],self.p["ap"]
        for wrong in (dict(resource="coins",ids=plain[:1]),dict(resource="hints",ids=[art])):
            with self.assertRaises(ValueError):
                self.do("scrap",**wrong)
        self.do("scrap",resource="coins",ids=[art])
        self.assertEqual((self.p["coins"],self.p["cards"]),(coins+1,plain))
        self.do("scrap",resource="ap",ids=plain)
        self.assertEqual((self.p["ap"],self.p["cards"]),(ap+1,[]))

    def test_finds_on_the_road(self):
        p=self.p
        coins=p["coins"]
        with unittest.mock.patch("game.random.randrange",return_value=game.DOUBLE):
            game.roadside(p,"G","R")
            self.assertEqual(p["coins"],coins+1)
            first=p["met"]["id"]
            self.assertEqual(p["trails"],["GR"])
            game.roadside(p,"R","G")                     # the way back is the same path
            self.assertEqual((p["coins"],p["met"]["id"]),(coins+1,first))
            for a,b in ("RB","BU","UW","WG"):
                game.roadside(p,a,b)
            self.assertEqual(p["coins"],coins+game.FINDS)
        p["flags"]=[]                                    # a new journey: known paths stay empty
        with unittest.mock.patch("game.random.randrange",return_value=0):
            game.roadside(p,"G","R")
        with unittest.mock.patch("game.random.randrange",return_value=99):
            game.roadside(p,"G","W")
        self.assertEqual(p["coins"],coins+game.FINDS)
        with unittest.mock.patch("game.random.randrange",return_value=game.DOUBLE-1):
            game.roadside(p,"H","X")
        self.assertEqual((p["coins"],p["met"]["gold"]),(coins+game.FINDS+2,2))

    def test_only_walking_clears_a_path(self):
        p=self.p
        dest=routes(self.g,p["loc"])[0]
        way=game.path(p["loc"],dest)
        self.assertIn(way,view(self.g,self.ids[0],False)["ways"])
        home=p["loc"]
        self.do("move",dest=dest,warp=True)
        self.assertEqual((p["trails"],dest in p["known"]),([],True))
        self.do("move",dest=home)
        self.assertEqual(view(self.g,self.ids[0],False)["trails"],[way])
        del p["trails"]
        upgrade(self.g)
        self.assertEqual(p["trails"],[way])

    def test_a_place_gives_one_clue_per_adventure(self):
        p=self.p
        p.update(hints=0,visited=[p["loc"]])
        dest=next(k for k in routes(self.g,p["loc"]) if k not in p.get("known",[]))
        self.g["npcs"]["norin"]["loc"]=next(k for k in self.g["places"] if k not in (dest,p["loc"]))
        home=p["loc"]
        self.do("move",dest=dest)
        self.assertEqual(p["hints"],1)
        p.update(loc=home,visited=[home],arrive=0)       # the next journey
        self.g["npcs"]["norin"]["loc"]=next(k for k in self.g["places"] if k not in (dest,home))
        self.do("move",dest=dest)
        self.assertEqual(p["hints"],1)

    def test_walk_and_planeswalk(self):
        p=self.p
        ap=p["ap"]
        self.do("move",dest="R")          # neighbour on the ring: free
        self.assertEqual(p["ap"],ap)
        with self.assertRaises(ValueError):
            self.do("move",dest="U")      # not a neighbour of R
        self.do("move",dest="U",warp=True)
        self.assertEqual((p["loc"],p["ap"]),("U",ap-1))
        p["ap"]=0
        with self.assertRaises(ValueError):
            self.do("move",dest="G",warp=True)
        self.do("move",dest="B")          # still free without sparks
        self.do("move",dest="H")
        self.assertEqual(p["loc"],"H")
        self.assertIn("P",routes(self.g,"H"))
        self.assertEqual(sorted(routes(self.g,"W")),["G","H","S","U","V"])

    def test_clue_cap(self):
        p=self.p
        p["hints"]=CLUE_CAP-1
        self.do("move",dest="R")
        self.do("move",dest="B")
        self.assertEqual(p["hints"],CLUE_CAP)

    def test_omen(self):
        g=self.g
        self.assertEqual(g["deadline"],0)
        with self.assertRaises(ValueError):
            self.do("omen",1,minutes=5)   # only the game master
        self.do("omen",minutes=5)
        self.assertAlmostEqual(g["deadline"]-time.time(),300,delta=2)
        with self.assertRaises(ValueError):
            self.do("omen",minutes=5)

    def test_early_camp(self):
        g=self.g
        ap=self.p["ap"]
        self.do("ready")
        self.assertTrue(self.p["rested"])
        self.do("ready")
        self.assertFalse(self.p["rested"])
        self.do("ready")
        other=g["players"][self.ids[1]]
        other["ap"]=0
        self.do("ready",1)
        self.assertFalse(other["rested"])
        self.assertTrue(view(g,self.ids[1],False)["players"][self.ids[0]]["rested"])
        g["stage"]="Swiss"; g["round"]=2
        start(g)
        self.assertEqual(self.p["ap"],other["ap"])      # the reward is the extra card, sparks are saved on their own
        self.assertFalse(self.p["rested"])

    def test_world_stays_open_while_decks_are_built(self):
        g,p,other=self.g,self.p,self.g["players"][self.ids[1]]
        g["round"]=1; g["total"]=3
        p.update(ap=5,flags=["arena"]); other["ap"]=1
        g["stage"]="Deckbau"
        game.camp(g)
        self.assertEqual([(t["ap"],t["saved"]) for t in (p,other)],[(0,2),(0,1)])
        p["loc"]="R"
        self.do("move",dest="A",warp=True)          # planeswalking is free now
        p["arrive"]=0; other["loc"]="A"
        mine=random_cards(g,p,3)
        theirs=random_cards(g,other,3)
        self.assertFalse(any(q["cost"] for q in view(g,self.ids[0],False)["quests"]))
        with self.assertRaises(ValueError):
            self.do("take",key="erkundeA")
        wish=lambda ids: g["cards"][ids[0]]["color"][0]
        self.do("arena",player=self.ids[1],wish=wish(theirs))
        self.do("reply",1,id=g["dares"][0]["id"],wish=wish(mine))
        m=g["games"][-1]
        self.do("result",id=m["id"],winner=self.ids[0])
        self.do("result",1,id=m["id"],winner=self.ids[0])
        self.assertEqual(m["winner"],self.ids[0])
        self.do("pick",id=p["offer"]["id"],ids=p["offer"]["ids"])
        p["loc"]="X"
        gear=next(i for i,c in game.inventory(g).items() if c["kind"]=="normal" and "Artefakt" in c["tags"] and not game.special_card(c) and "Land" not in c["tags"])
        p["cards"].append(gear); p["coins"]=0
        self.do("scrap",resource="coins",ids=[gear])
        self.assertEqual(p["coins"],1)
        with self.assertRaises(ValueError):
            self.do("scrap",resource="ap",ids=p["cards"][:2])
        self.do("ready")
        self.do("move",dest="H",warp=True)
        self.assertTrue(p["ready"])                 # the deck stays finished
        self.do("next",stage="Deckbau")
        self.assertEqual((g["stage"],g["trades"],p["offer"]),("Swiss",[],None))
        with self.assertRaises(ValueError):
            self.do("move",dest="A",warp=True)
        g["round"]=2
        start(g)
        self.assertEqual((p["ap"]-other["ap"],p["saved"]),(1,0))

    def test_travel_takes_time(self):
        game.TRAVEL=3
        self.do("move",dest="H")
        seen=view(self.g,self.ids[1],False)["players"][self.ids[0]]
        self.assertEqual((seen["src"],seen["loc"]),("G","H"))
        self.assertGreater(seen["eta"],2)
        with self.assertRaises(ValueError):
            self.do("take",key="feilschen")
        self.p["arrive"]=time.time()-0.1
        self.do("take",key="feilschen")

    def test_bazaar_shop(self):
        g=self.g
        self.assertEqual(len(g["bazaar"]),8)
        self.do("move",dest="H")
        self.do("move",1,dest="H")
        card=g["bazaar"][0]
        self.p["coins"]=2
        self.assertIn(card,view(g,self.ids[1],False)["bazaar"])
        self.do("bazaar",card=card)
        self.assertIn(card,self.p["cards"])
        self.assertNotIn(card,view(g,self.ids[1],False)["bazaar"])
        with self.assertRaises(ValueError):
            self.do("bazaar",1,card=card)
        keys=[q["key"] for q in quests(g,self.p,inventory(g))]
        self.assertEqual(keys,["erkundeH","feilschen"])
        g["stage"]="Swiss"; g["round"]=2
        start(g)
        self.assertEqual(len(g["bazaar"]),8)
        self.assertTrue(all(game.in_tier(g["cards"][i],"uncommon") for i in g["bazaar"]))
        self.assertFalse(set(g["bazaar"]) & set(inventory(g)))

    def test_conditions(self):
        g=self.g
        base=dict(action="quest",key="",title="Probe",loc="G",kind="cards",cost=1,show=1,take=1,limit="player",
                  phase=1,tag="",need="",fixed="",coins=0,hints=0,color="",card="")
        g["stage"]="Lobby"
        for cond,extra in [("color",dict(color="G",count=1)),("first",dict(count=0)),("card",dict(card="Llanowar Elves",count=0)),
                           ("allcolors",dict(count=0)),("artifacts",dict(count=1)),("lands",dict(count=3))]:
            act(g,self.ids[0],True,{**base,"title":"Probe "+cond,"cond":cond,**extra})
        g["stage"]="Reise"
        shown=lambda: {q["title"] for q in quests(g,self.p,inventory(g))}
        self.assertFalse({"Probe color","Probe card","Probe allcolors","Probe artifacts","Probe lands","Probe first"} & shown())
        self.do("take",key="erkundeG")
        self.claim()
        self.assertTrue({"Probe color","Probe lands"} <= shown())
        self.do("move",1,dest="H")
        self.do("move",1,dest="G",warp=True)
        self.do("move",dest="H")
        self.do("move",dest="G")
        self.assertNotIn("Probe first",shown())
        self.do("move",dest="W")
        self.assertEqual(g["firsts"]["W"],self.ids[0])
        g["firsts"]["G"]=self.ids[0]
        self.do("move",dest="G")
        self.assertIn("Probe first",shown())
        elf=next(i for i,v in inventory(g).items() if v["name"]=="Llanowar Elves")
        self.p["cards"].append(elf)
        self.assertIn("Probe card",shown())

    def test_npcs_move(self):
        before=dict(self.g["npcs"])
        self.assertTrue(wander(self.g,force=True))
        self.assertTrue(all(n["loc"] in self.g["places"] for n in self.g["npcs"].values()))
        ship=self.g["npcs"]["wetterlicht"]
        ship["loc"]="G"
        self.g["npcs"]["norin"]["loc"]="S"
        self.do("board",dest="V")
        self.assertEqual(self.p["loc"],"V")
        self.assertEqual(ship["loc"],"V")
        with self.assertRaises(ValueError):
            self.do("board",dest="G")
        norin=self.g["npcs"]["norin"]
        norin["loc"]="X"
        hints=self.p["hints"]=0
        self.do("move",dest="H")
        self.do("move",dest="X")
        self.assertNotEqual(norin["loc"],"X")
        self.assertEqual(self.p["hints"],hints+3)   # two new places and Norin's lost note
        self.assertTrue(self.p["spook"]["hint"])
        norin["loc"]="H"
        self.do("move",dest="H")
        self.assertFalse(self.p["spook"]["hint"])   # one note per journey, but he always runs

    def test_finds_wait_for_the_arrival(self):
        g,p=self.g,self.p
        norin=g["npcs"]["norin"]
        dest=routes(g,p["loc"])[0]
        norin.update(loc=dest,next=0)
        purse=(p["coins"],p["hints"])
        with unittest.mock.patch("game.TRAVEL",10),unittest.mock.patch("game.random.randrange",return_value=game.DOUBLE):
            self.do("move",dest=dest)
        start_=p["arrive"]-10
        v=view(g,self.ids[0],False)
        self.assertEqual((p["coins"],p["hints"],norin["loc"]),purse+(dest,))
        self.assertTrue(0<v["wake"]<=2.5 and "due" not in v["p"] and "ahead" not in v["p"])
        with self.assertRaises(ValueError):
            self.do("take",key="streifG")
        with unittest.mock.patch("game.time.time",return_value=start_+3):
            self.assertTrue(game.tick(g))
            self.assertEqual((p["coins"],p["hints"],norin["loc"]),(purse[0]+1,purse[1],dest))
        with unittest.mock.patch("game.time.time",return_value=start_+11):
            self.assertTrue(game.tick(g))
        self.assertEqual((p["coins"],p["hints"]),(purse[0]+1,purse[1]+2))
        self.assertNotEqual(norin["loc"],dest)
        self.assertIn("Neuer Ort",p["news"]["text"])
        self.assertIsNone(view(g,self.ids[0],False)["wake"])
        p.update(arrive=0,hints=0)
        with unittest.mock.patch("game.WARP",10):
            self.do("move",dest="A" if dest!="A" else "V",warp=True)
        hints=p["hints"]
        close_travel(g)                             # the year ends while somebody is on the road
        self.assertEqual((p["hints"],p.get("due")),(hints+1,None))

    def test_lands(self):
        p=self.p
        for journey in (1,2):
            for key,expected in (("streifG",1),("erkundeG",3),("streifG",0),("expeditionG",0)):
                if journey==2 and key=="erkundeG":
                    continue
                self.do("take",key=key)
                self.assertEqual(p["offer"]["bonus"],expected,(journey,key))
                cards=[i for i in p["offer"]["ids"] if not i.startswith("land")]
                self.do("pick",id=p["offer"]["id"],ids=cards[:p["offer"]["take"]])
            self.assertEqual(p["lands"]["G"],4 if journey==1 else 5)
            start(self.g)

    def test_basic_land_among_the_rewards(self):
        found=0
        for _ in range(200):
            self.p.update(ap=9)
            self.do("take",key="streifG")
            o=self.p["offer"]
            lands=[i for i in o["ids"] if i.startswith("land")]
            self.assertEqual(len(o["ids"]),4)
            self.assertIn(lands,([],["land-G-0"]))
            found+=bool(lands)
            self.p["offer"]=None
        self.assertTrue(50<found<110)
        self.p.update(loc="G",ap=9)
        self.do("take",key="erkundeG")
        self.assertFalse(any(i.startswith("land") for i in self.p["offer"]["ids"]))

    def test_reflecting_pool(self):
        p=self.p
        p["lands"].update(G=5,W=1)
        want=dict(W=0,U=2,B=4,R=0,G=0)
        with self.assertRaises(ValueError):
            self.do("shrine",lands=want)                    # not at the pool
        self.do("move",dest="H")
        self.do("move",dest="P")
        for bad in (dict(want,U=3),dict(want,U=-1,B=7),dict(U=6),dict(want,U=2.0)):
            with self.assertRaises(ValueError):
                self.do("shrine",lands=bad)
        self.do("shrine",lands=want)
        self.assertEqual(p["lands"],want)

    def test_signs_and_trade(self):
        self.do("take",key="streifG")
        self.claim()
        i=self.p["cards"][0]
        self.do("move",dest="W")
        with self.assertRaises(ValueError):
            self.do("trade",player=self.ids[1],card=i,price=1)
        for n in range(2):
            self.do("move",n,dest="U",warp=True)
            self.do("take",n,key="schein")
            o=self.g["players"][self.ids[n]]["offer"]
            self.assertEqual(o["take"],1)
            self.assertEqual(len(o["ids"]),4)
            self.claim(n)
            with self.assertRaises(ValueError):
                self.do("take",n,key="schein")
        self.do("move",1,dest="G",warp=True)
        self.do("hand",player=self.ids[0],cards=[i],way="out",side="host")
        self.do("trade",player=self.ids[1],card=i,price=1)
        self.do("accept",1,id=self.g["trades"][0]["id"])
        self.assertNotIn(i,inventory(self.g))
        self.assertIn(i,self.g["players"][self.ids[1]]["cards"])

    def test_reserve_and_return(self):
        self.do("take",key="streifG")
        self.claim()
        key=self.p["cards"][0]
        self.do("hand",player=self.ids[0],cards=[key],way="out",side="host")
        self.do("remove",player=self.ids[0],card=key)
        self.assertNotIn(key,inventory(self.g))
        self.do("hand",player=self.ids[0],cards=[key],way="in",side="host")
        self.assertIn(key,inventory(self.g))

    def test_both_sides_confirm_every_handover(self):
        g,other=self.g,self.ids[1]
        p=g["players"][other]
        a,b=[i for i,c in inventory(g).items() if c["kind"]=="normal"][:2]
        gain(g,p,[a,b])
        step=lambda n,way,side,cards=(a,),**d: self.do("hand",n,player=other,cards=list(cards),way=way,side=side,**d)
        for n,side in ((2,"guest"),(1,"host"),(0,"guest")):     # nobody confirms for someone else
            with self.assertRaises(ValueError):
                step(n,"out",side)
        with self.assertRaises(ValueError):
            step(1,"out","guest",force=True,cards=(a,a))
        step(1,"out","guest",force=True)        # a player cannot skip the game master
        self.assertEqual((p["sent"],g["handing"]),([],{a:["guest"]}))
        step(1,"out","guest",ok=False)
        self.assertEqual(g["handing"],{})
        step(0,"out","host",(a,b))
        self.assertEqual(p["sent"],[])
        self.assertEqual(set(view(g,other,False)["handing"]),{a,b})
        self.assertEqual(view(g,self.ids[2],False)["handing"],{})
        step(1,"out","guest",(a,b))
        self.assertEqual((p["sent"],g["handing"]),([a,b],{}))
        step(1,"out","guest",(a,b))     # a late tap on finished cards changes nothing
        self.assertEqual((p["sent"],g["handing"]),([a,b],{}))
        with self.assertRaises(ValueError):
            step(1,"out","guest",ok=False)
        self.do("remove",player=other,cards=[a,b])
        self.assertEqual(p["cards"],[])
        self.assertIn(a,view(g,other,False)["cards"])       # the player sees what to give back
        self.assertNotIn(a,view(g,self.ids[2],False)["cards"])
        step(1,"in","guest",(a,b))
        self.assertIn(a,g["returns"])
        step(0,"in","host")
        self.assertIn(a,inventory(g))
        self.assertNotIn(b,inventory(g))
        step(0,"in","host",(b,),force=True)
        self.assertEqual(g["returns"],{})

    def test_traded_card_comes_back_first(self):
        g=self.g
        a,b=[g["players"][i] for i in self.ids[1:3]]
        card=next(i for i,c in inventory(g).items() if c["kind"]=="normal")
        gain(g,a,[card])
        self.do("hand",player=self.ids[1],cards=[card],way="out",side="host")     # half confirmed counts as handed out
        discard(g,a,card)
        gain(g,b,[card])
        self.assertEqual(view(g,self.ids[2],False)["held"],[card])
        out=dict(player=self.ids[2],cards=[card],way="out",side="host")
        with self.assertRaises(ValueError):
            self.do("hand",**out)
        self.do("hand",player=self.ids[1],cards=[card],way="in",side="host",force=True)
        self.do("hand",**out)
        self.do("hand",2,**{**out,"side":"guest"})
        self.assertEqual(b["sent"],[card])

    def test_old_returns_find_their_player(self):
        self.g["returns"]={"x":"3"}
        del self.g["handing"]
        upgrade(self.g)
        self.assertEqual(self.g["returns"]["x"],dict(player=self.ids[3],name="3",ok=[]))

    def test_distribution(self):
        g=self.g
        pool=inventory(g)
        n=2000
        hits=[]
        for _ in range(n):
            ids,_=reward(g,self.p,dict(key="x",kind="rich",show=3),pool)
            self.assertTrue(all(pool[i]["kind"]=="normal" for i in ids))
            colors=[pool[i]["color"] for i in ids]
            self.assertEqual(colors[:2],["G","G"])
            if colors[2]!="G":hits.append(colors[2])
        self.assertTrue(.45<len(hits)/n<.55)
        self.assertTrue(all(x in hits and any(set(h)==set("G"+x) for h in hits) for x in "WUBR"))
        print(len(hits),"foreign out of",n)

    def test_swiss(self):
        for count in (2,4,7,8):
            g=new()
            ids=[join(g,dict(name=str(i),loc="R")) for i in range(count)]
            for r in range(1,4):
                g["round"]=r
                draw(g,ids.copy())
                for m in g["games"]:
                    if not m["winner"]:m["winner"]="draw"
            s=standings(g)
            if count==7:self.assertEqual(max(t["byes"] for t in s.values()),1)
            advance(g)
            for _ in range(4):
                if g["winner"]:break
                for m in g["games"]:
                    if not m["winner"]:m["winner"]=m["pair"][0]
                advance(g)
            self.assertIn(g["winner"],ids)

    def test_persistence(self):
        con=sqlite3.connect(":memory:")
        con.executescript("create table rooms(code text primary key,body text); create table commands(room text,id text,primary key(room,id));")
        data=dict(token=code(24),nonce=code(),action="create")
        with con:
            g=server.request(con,data)
            data.update(room=g["room"],action="join",nonce=code(),name="Ich",loc="G")
            server.request(con,data)
            data.update(action="next",stage="Lobby",nonce=code())
            server.request(con,data)
            data.update(action="take",key="streifG",nonce=code())
            server.request(con,data)
            v=server.request(con,data)
            o=v["p"]["offer"]
            data.update(action="pick",id=o["id"],ids=o["ids"][:o["take"]],nonce=code())
            v=server.request(con,data)
            self.assertEqual(sorted(v["p"]["cards"]),sorted(i for i in o["ids"][:o["take"]] if not i.startswith("land-")))
            self.assertEqual(v["p"]["ap"],15)

class Collection(unittest.TestCase):
    """Games built from the card database (cards.sqlite3)."""
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(7)
        self.g=g=new()
        self.assertFalse(g["demo"],"cards.sqlite3 fehlt oder ist leer")
        self.ids=[join(g,dict(name=str(i),loc="B")) for i in range(3)]
        start(g)

    def test_cards(self):
        cards=self.g["cards"].values()
        weaver=next(c for c in cards if c["name"]=="Hate Weaver")
        self.assertEqual(weaver["color"],"UBR")
        woodland=next(c for c in cards if c["name"]=="Blighted Woodland")
        self.assertEqual(woodland["color"],"G")
        self.assertIn("Land",woodland["tags"])
        self.assertTrue(any(c["foil"] for c in cards))
        self.assertTrue(all((c["img"].startswith("/img/") or c.get("placeholder")) and c["rarity"] and c["set"] for c in cards))
        self.assertTrue(all(t in ROLES+["Kreatur","Land","Artefakt"] for c in cards for t in c["tags"]))
        research=next(c for c in cards if c["name"]=="Compulsive Research")
        self.assertNotIn("Discard",research["tags"])

    def test_reserved_kinds_stay_out_of_normal_rewards(self):
        g=self.g
        p=g["players"][self.ids[0]]
        pool=inventory(g)
        self.assertTrue(any(c["kind"]=="book" for c in pool.values()))
        for q in g["quests"]:
            if q["kind"] in ("cards","rich","any","artifacts"):
                p["loc"]=q["loc"]
                for _ in range(15):
                    self.assertEqual({g["cards"][i]["kind"] for i in reward(g,p,q,pool)[0]},{"normal"},q["key"])
        found=set()
        for _ in range(300):
            found|={g["cards"][i]["kind"] for i in minigames.lesson(g,pool,"book",[])}
        self.assertEqual(found,{"normal","book"})

    def test_offer_is_reserved(self):
        g=self.g
        a,b=[g["players"][i] for i in self.ids[:2]]
        a["unlocked"].append("expeditionB")
        act(g,self.ids[0],False,dict(action="take",key="expeditionB"))
        offered=a["offer"]["ids"]
        pool=inventory(g)
        self.assertTrue(offered and not set(offered)&set(pool))
        self.assertFalse(set(offered)&set(view(g,self.ids[1],False)["cards"]))
        for _ in range(30):
            ids,_=reward(g,b,dict(key="x",kind="rich",show=6),inventory(g))
            self.assertFalse(set(ids)&set(offered))
        start_offer=a["offer"]["id"]
        act(g,self.ids[0],False,dict(action="pick",id=start_offer,ids=offered[:1]))
        self.assertIn(offered[0],a["cards"])
        self.assertTrue({i for i in offered[1:] if not i.startswith("land")}<=set(inventory(g)))

    def test_special_quests_hidden_without_cards(self):
        p=self.g["players"][self.ids[0]]
        p["loc"]="S"

class Slots(unittest.TestCase):
    """Compartments of the printed card trays follow from what is printed on the card."""
    def test_slot(self):
        for args,want in ((("R","Creature",3),"Rot 3"),(("W","Instant",0),"Weiß 1"),(("BG","Creature",2),"Gold 2"),
                          (("","Artifact",9),"Grau 6"),(("","Land",0),"Grau L"),(("G","Creature",6.0),"Grün 6")):
            self.assertEqual(cards.slot(*args),want)

    def test_every_card_has_a_slot(self):
        for c in game.collection().values():
            self.assertRegex(c["pocket"],r"^((Weiß|Blau|Schwarz|Rot|Grün|Gold|Grau) [1-6]|Grau L)( [A-Z]–[A-Z])? · \w+ #")

    def pool(self,size,seed=1):
        """Copies as in the real binder, thinned out or multiplied."""
        real=[(re.sub(r" [A-Z]–[A-Z]$","",c["pocket"].split(" · ")[0]),c["name"]) for c in game.collection().values()]
        rng=random.Random(seed)
        return [rng.choice(real) for _ in range(size)]

    def test_a_pool_of_any_size_fits(self):
        for size in (0,1,50,400,1212,1500,2500,6000,20000):
            pool=self.pool(size)
            trays=cards.plan(pool)
            places=cards.labels(pool)
            with self.subTest(size=size):
                self.assertEqual(sum(s["count"] for t in trays.values() for x in t for s in x),size)
                for colour,parts in trays.items():
                    for tray in parts:
                        self.assertTrue(tray)
                        self.assertLessEqual(sum(cards.notches(s["count"]) for s in tray),cards.NOTCHES)
                for key,name in pool:      # the label names a section that really holds the letter
                    text=places[key,cards.initial(name)]
                    self.assertTrue(text.startswith(key))
                    if text!=key:
                        self.assertTrue(text[-3]<=cards.initial(name)<=text[-1])

    def test_one_huge_letter_fills_several_trays(self):
        trays=cards.plan([("Rot 1","Shock")]*1800)["Rot"]
        self.assertGreater(len(trays),2)
        self.assertEqual(sum(s["count"] for t in trays for s in t),1800)

    def test_letters_only_where_the_compartment_is_full(self):
        self.assertEqual(cards.labels([("Rot 1","Shock"),("Rot 1","Ember")])["Rot 1","S"],"Rot 1")
        many=[("Rot 1",n) for n in ("Ember","Shock") for _ in range(25)]
        self.assertEqual({cards.labels(many)["Rot 1",x] for x in "ES"},{"Rot 1 A–F","Rot 1 G–Z"})

    def test_initials(self):
        self.assertEqual([cards.initial(n) for n in ("Éowyn","Ætherling","+2 Mace","shock")],["E","A","A","S"])

    def test_themes_tell_what_is_worth_collecting(self):
        have={c["name"]:c.get("themes",[]) for c in game.collection().values()}
        self.assertEqual({n for n,t in have.items() if "copies" in t},{"Avarax","Daru Cavalier","Llanowar Sentinel"})
        for name in ("Krosan Tusker","Twisted Abomination","Astral Slide","Ash Barrens"):
            self.assertEqual(have[name],["cycling"])
        self.assertEqual((have["Kookus"],have["Shock"]),([],[]))
        g=game.new()
        i=next(i for i,c in g["cards"].items() if c["name"]=="Avarax")
        del g["cards"][i]["themes"]
        self.assertTrue(game.upgrade(g))
        self.assertEqual(g["cards"][i]["themes"],["copies"])
        self.assertFalse(game.upgrade(g))

    def test_a_running_game_follows_the_pool(self):
        g=game.new()
        i=next(iter(g["cards"]))
        want=g["cards"][i]["pocket"]
        g["cards"][i]["pocket"]="Rot 9"
        self.assertTrue(game.upgrade(g))
        self.assertEqual(g["cards"][i]["pocket"],want)
        self.assertFalse(game.upgrade(g))

class Treasures(unittest.TestCase):
    """Fixed quest cards from the real binder: they appear, they are given once, they run out."""
    @classmethod
    def setUpClass(cls):
        cls.pool=game.collection()

    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(5)
        self.g=g=new(binder={i:dict(c) for i,c in self.pool.items()})
        self.ids=[join(g,dict(name=str(i),loc="G")) for i in range(3)]
        start(g)
        self.p,self.q=[g["players"][i] for i in self.ids[:2]]

    def do(self,action,n=0,**data):
        return act(self.g,self.ids[n],n==0,dict(action=action,**data))

    def keys(self,p):
        return [q["key"] for q in quests(self.g,p,inventory(self.g))]

    def names(self,p):
        return sorted(self.g["cards"][i]["name"] for i in p["cards"])

    def claim(self,n=0,ids=None):
        o=self.g["players"][self.ids[n]]["offer"]
        self.do("pick",n,id=o["id"],ids=ids or o["ids"][:o["take"]])
        return o

    def give(self,p,match,n):
        gain(self.g,p,[i for i,c in inventory(self.g).items() if match(c)][:n])

    def test_every_built_in_card_exists(self):
        for q in self.g["quests"]:
            if q["kind"]=="bundle":
                self.assertTrue(all(treasures.find(inventory(self.g),q["cards"])),q["title"])
            if q["kind"]=="choice" and q["key"]!="spiegelland":     # those lands are still to be bought
                self.assertTrue(all(treasures.find(inventory(self.g),q["cards"])))
        self.assertEqual(len(treasures.cameos(inventory(self.g))),6)

    def test_bundles(self):
        self.p["loc"]=self.q["loc"]="V"
        ap=self.p["ap"]
        for n in (0,1):
            self.do("take",n,key="archiv")
            self.claim(n)
        self.assertEqual(self.names(self.p),["Hedron Archive"])
        self.assertEqual(self.p["ap"],ap-1)
        self.assertNotIn("archiv",self.keys(self.p))
        self.p["loc"]="P"
        self.do("take",key="licht")
        o=self.p["offer"]
        with self.assertRaises(ValueError):       # a bundle is taken as a whole
            self.do("pick",id=o["id"],ids=o["ids"][:1])
        self.claim()
        self.assertEqual(self.names(self.p),["Ash Barrens","Evolving Wilds","Hedron Archive","Mana Prism"])

    def test_archives_run_out_before_the_book(self):
        used=[i for i,c in self.g["cards"].items() if c["name"]=="Hedron Archive" and c["kind"]=="quest"]
        gain(self.g,self.q,used)
        self.p["loc"]="V"
        self.assertNotIn("archiv",self.keys(self.p))
        self.assertTrue(any(c["name"]=="Hedron Archive" for c in inventory(self.g).values()))

    def test_kookus_comes_with_all_keepers(self):
        self.p["loc"]=self.q["loc"]="R"
        self.assertNotIn("kookus",self.keys(self.p))
        self.assertIsNone(view(self.g,self.ids[0],False)["keepers"])
        self.g["round"]=2
        self.assertNotIn("kookus",self.keys(self.p))
        see=lambda n=0:view(self.g,self.ids[n],False)
        self.assertEqual((see()["keepers"]["lamp"],see()["keepers"]["thief"]),(False,""))
        home=lamp.THIEVES[self.g["thief"]]
        self.p["loc"]=self.q["loc"]=home
        self.assertNotIn("thief",see())
        with self.assertRaises(ValueError):
            self.do("lamp")
        self.p["loc"]="R"
        self.do("listen")
        self.assertEqual(see()["keepers"]["thief"],self.g["thief"])
        self.assertIn(home,see()["alive"])
        self.p["loc"]=home
        self.assertEqual(see()["thief"],self.g["thief"])
        self.assertNotIn("thief",see(1))        # who has not talked to the goblins knows nothing
        ap=self.p["ap"]
        self.do("lamp")
        self.claim()
        self.assertEqual((self.names(self.p),self.p["ap"]),(["Aladdin's Lamp"],ap))
        self.assertNotIn("thief",see())
        self.p["loc"]="R"
        self.assertTrue(view(self.g,self.ids[0],False)["keepers"]["lamp"])
        self.do("take",key="kookus")
        self.claim()
        self.assertEqual(self.names(self.p),["Keeper of Kookus"]*4+["Kookus"])
        self.assertNotIn("kookus",self.keys(self.q))
        self.assertIsNone(view(self.g,self.ids[0],False)["keepers"])
        self.assertNotIn("lampe",self.keys(self.p))         # one djinn is enough
        self.assertIsNone(view(self.g,self.ids[0],False)["polish"])
        self.q["loc"]="R"
        self.assertIn("lampe",self.keys(self.q))

    def test_the_binder_stays_untouched(self):
        lamps=lambda cards:sum(c["name"]=="Aladdin's Lamp" for c in cards.values())
        self.assertEqual((lamps(self.pool),lamps(new(binder=self.pool)["cards"])),(1,1))
        binder={i:c for i,c in self.pool.items() if c["name"]!="Aladdin's Lamp"}     # without the card there is a stand-in
        self.assertEqual(lamps(new(binder=binder)["cards"]),1)
        self.assertEqual(lamps(binder),0)

    def test_polishing_the_lamp(self):
        g=self.g
        for p in (self.p,self.q):
            p["loc"]="R"
        g["round"]=2
        self.assertNotIn("lampe",self.keys(self.p))
        self.assertFalse(any(c["name"]=="Mahamoti Djinn" and c["kind"]=="normal" for c in g["cards"].values()))
        g["taken"].append("kookus")
        ap=self.p["ap"]
        for n,p in enumerate((self.p,self.q)):
            self.assertEqual(view(g,self.ids[n],False)["polish"],dict(cost=1,left=3-n,wiped=False))
            self.do("take",n,key="lampe")
            self.claim(n)
            self.assertEqual(self.names(p),["Mahamoti Djinn"])
            self.assertIsNone(view(g,self.ids[n],False)["polish"])
        self.assertEqual(self.p["ap"],ap-1)

    def test_the_empty_lamp(self):
        g=self.g
        for t in g["players"].values():
            t.update(loc="R",ap=0)
        g["round"]=2
        used=[i for i,c in g["cards"].items() if c["name"]=="Mahamoti Djinn"]
        gain(g,self.p,used)
        g["taken"].append("kookus")
        see=lambda n:view(g,self.ids[n],False)
        self.assertEqual(see(0)["polish"],dict(cost=0,left=0,wiped=False))
        self.assertIn("R",see(0)["alive"])
        self.do("touch",0,take=False)
        self.assertTrue(see(0)["polish"]["wiped"])
        with self.assertRaises(ValueError):
            self.do("touch",0,take=True)            # only once
        self.do("touch",1,take=True)
        self.claim(1)
        self.assertEqual(self.names(self.q),["Aladdin's Lamp"])
        self.assertIsNone(see(0)["polish"])
        with self.assertRaises(ValueError):
            self.do("touch",2,take=True)            # it is gone

    def test_bottle_and_ring(self):
        g,p,q=self.g,self.p,self.q
        p.update(loc="H",coins=3)
        q.update(loc="H",coins=6)
        see=lambda n:view(g,self.ids[n],False)
        rings=lambda n:[i for i in see(n)["cameos"] if g["cards"][i]["name"]=="Aladdin's Ring"]
        self.assertEqual([g["cards"][i]["name"] for i in see(0)["bottle"]],["Bottle of Suleiman"])
        self.assertFalse(any(c["name"]=="Drifting Djinn" for c in see(0)["cards"].values()))     # only a hint
        self.do("bottle")
        self.claim()
        self.assertEqual((self.names(p),p["coins"]),(["Bottle of Suleiman","Drifting Djinn"],0))
        self.assertEqual(see(1)["bottle"],[])
        with self.assertRaises(ValueError):
            self.do("bottle",1)
        first=rings(1)[0]
        self.do("cameo",1,card=first)
        self.assertEqual(rings(1),[])               # one for each planeswalker
        self.assertEqual(len(rings(0)),1)
        self.assertNotEqual(rings(0),[first])
        with self.assertRaises(ValueError):
            self.do("cameo",1,card=rings(0)[0])

    def test_fighters(self):
        self.p["loc"]="A"
        self.do("take",key="kampf")
        o=self.claim()
        self.assertEqual((len(o["ids"]),o["take"]),(4,2))
        self.assertTrue(all("Creature" in self.g["cards"][i]["type"] for i in o["ids"]))
        self.assertIn("kampf",self.keys(self.p))

    def of(self,tribe):
        return lambda c:c["kind"]=="normal" and "Creature" in c["type"] and tribe in c["type"].split()

    def test_call_of_the_kin(self):
        g,p=self.g,self.p
        p["loc"]="S"
        with self.assertRaises(ValueError):
            self.do("kin",tribe="Elf")
        self.give(p,self.of("Elf"),2)
        self.give(p,self.of("Elf"),1)
        with self.assertRaises(ValueError):
            self.do("kin",tribe="Goblin")
        ap=p["ap"]
        self.do("kin",tribe="Elf")
        o=self.claim()
        self.assertEqual((len(o["ids"]),len(p["cards"]),p["ap"]),(4,5,ap-1))
        self.assertTrue(all("Elf" in g["cards"][i]["type"].split() for i in o["ids"]))
        with self.assertRaises(ValueError):
            self.do("kin",tribe="Elf")
        self.assertTrue(view(g,self.ids[0],False)["kin"]["used"])

    def test_heirlooms_go_to_the_first(self):
        g,p,q=self.g,self.p,self.q
        self.assertTrue(all(x["free"] and x["left"] for x in rites.kin(g,p,inventory(g))["tribes"]))
        p["loc"]=q["loc"]="S"
        self.give(p,self.of("Zombie"),7)
        with self.assertRaises(ValueError):
            self.do("heirloom",tribe="Zombie")
        self.give(p,self.of("Zombie"),1)
        self.give(q,self.of("Zombie"),8)
        self.assertIn("S",relics.alive(g,self.ids[0],p))
        self.do("heirloom",tribe="Zombie")
        self.claim()
        self.assertIn("Bad Moon",self.names(p))
        with self.assertRaises(ValueError):
            self.do("heirloom",1,tribe="Zombie")

    def test_altar(self):
        g,p=self.g,self.p
        p["loc"]="B"
        self.give(p,self.of("Goblin"),4)
        self.give(p,lambda c:c["kind"]=="normal" and "Sorcery" in c["type"],1)
        self.assertEqual(len(view(g,self.ids[0],False)["altar"]["cards"]),4)
        with self.assertRaises(ValueError):
            self.do("altar",cards=[p["cards"][-1]])
        victim,ap=p["cards"][0],p["ap"]
        self.do("altar",cards=[victim])
        self.assertNotIn(victim,p["cards"])
        o=self.claim()
        self.assertEqual((p["ap"],o["take"]),(ap-1,2))
        self.assertTrue(all(g["cards"][i]["raises"] for i in o["ids"]))
        self.assertNotIn("Patriarch's Bidding",self.names(p))

    def test_the_altar_scorns_constructs(self):
        g,p=self.g,self.p
        p["loc"]="B"
        self.give(p,lambda c:c["kind"]=="normal" and "Artifact Creature" in c["type"],1)
        golem=p["cards"][0]
        self.assertEqual(view(g,self.ids[0],False)["altar"]["hollow"],[golem])
        ap=p["ap"]
        with self.assertRaises(ValueError):
            self.do("altar",cards=[golem])
        self.assertEqual((p["cards"],p["ap"]),([golem],ap))

    def test_prizes_never_lie_in_the_ordinary_pool(self):
        prizes={c["name"] for c in self.pool.values() if c["kind"]=="quest"}
        self.assertEqual([c["name"] for c in self.pool.values() if c["kind"]=="normal" and c["name"] in prizes],[])

    def test_the_merchant_swaps_and_sells(self):
        g,p,q=self.g,self.p,self.q
        g["npcs"]["haendler"].update(loc=p["loc"],next=float("inf"))
        q["loc"]=p["loc"]
        self.give(p,game.fine,2)
        self.give(p,lambda c:c["kind"]=="normal" and c.get("rarity")=="common" and "Land" not in c["tags"],1)
        mine,other,common=p["cards"]
        v=view(g,self.ids[0],False)
        want,second=v["shop"][:2]
        self.assertTrue(all(game.fine(g["cards"][i]) for i in v["shop"]))
        self.assertIn(want,v["cards"])                      # the goods lie open
        self.assertEqual(v["swap"]["cards"],[mine,other])
        for bad in (want,common):
            with self.assertRaises(ValueError):
                self.do("swap",card=want,give=bad)
        coins=p["coins"]
        self.do("swap",card=want,give=mine)
        self.assertEqual((sorted(p["cards"]),p["coins"]),(sorted([other,common,want]),coins))
        self.assertIn(mine,view(g,self.ids[1],False)["shop"])       # everybody sees what was given away
        with self.assertRaises(ValueError):
            self.do("swap",card=second,give=other)
        n,price=len(g["shop"]),game.WARE
        q["coins"]=price-1
        with self.assertRaises(ValueError):
            self.do("buy",1,card=mine)
        q["coins"]=price
        self.do("buy",1,card=mine)
        self.assertEqual((q["coins"],mine in q["cards"],len(g["shop"])),(0,True,n-1))
        game.restock(g)                                     # the next meeting
        self.assertEqual((len(g["shop"]),len(set(g["shop"]))),(n,n))
        self.assertNotIn(mine,g["shop"])
        close_travel(g); start(g)
        self.assertEqual(len(g["shop"]),n)

    def test_the_patriarch_wants_one_tribe(self):
        g,p=self.g,self.p
        p["loc"]=self.q["loc"]="B"
        self.give(p,self.of("Goblin"),3)
        self.give(p,lambda c:self.of("Soldier")(c) and "Goblin" not in c["type"],1)
        goblins,soldier=p["cards"][:3],p["cards"][3]
        for wrong in (goblins[:2]+[soldier],goblins[:2],[goblins[0]]*3):
            with self.assertRaises(ValueError):
                self.do("altar",cards=wrong)
        self.assertEqual(len(p["cards"]),4)
        ap=p["ap"]
        self.do("altar",cards=goblins)
        self.claim()
        self.assertEqual((len(p["cards"]),p["ap"]),(2,ap-1))
        self.assertIn("Patriarch's Bidding",self.names(p))
        self.assertEqual(view(g,self.ids[0],False)["altar"]["secret"],"")
        self.give(self.q,self.of("Elf"),3)
        with self.assertRaises(ValueError):
            self.do("altar",1,cards=self.q["cards"][:3])

    def test_the_cliffs_lie_between_two_regions(self):
        self.give(self.p,self.of("Beast"),3)
        self.p["lands"].update(G=1,R=1)
        for loc in "GR":
            self.p["loc"]=loc
            self.assertIn("jagd",self.keys(self.p))
            self.assertEqual(view(self.g,self.ids[0],False)["cliffs"]["beasts"],3)
        self.do("take",key="jagd")
        self.assertNotIn("cliffs",view(self.g,self.ids[0],False))

    def test_well_needs_life(self):
        self.p["loc"]="P"
        heal=lambda c:c["kind"]=="normal" and "Lebensgewinn" in c["tags"]
        self.give(self.p,heal,3)
        self.assertNotIn("brunnen",self.keys(self.p))
        self.give(self.p,heal,1)
        ap=self.p["ap"]
        self.do("take",key="brunnen")
        self.assertEqual(self.p["ap"],ap)
        self.claim()
        self.assertIn("Well of Lost Dreams",self.names(self.p))

    def test_hunt(self):
        self.give(self.p,lambda c:"Beast" in c["type"].split() and c["kind"]=="normal",3)
        self.p["lands"].update(G=1,R=0)
        self.assertNotIn("jagd",self.keys(self.p))
        self.p["lands"]["R"]=1
        self.do("take",key="jagd")
        self.claim()
        self.assertTrue({"Rhox","Krosan Warchief","Contested Cliffs"}<=set(self.names(self.p)))

    def test_ring_of_stones(self):
        self.p["loc"]="S"
        self.assertNotIn("steinkreis",self.keys(self.p))
        self.do("take",key="erkundeS")
        self.claim()
        self.assertIn("Henge of Ramos",self.names(self.p))
        self.p["loc"]="S"
        self.do("take",key="steinkreis")
        o=self.p["offer"]
        self.assertEqual((len(o["ids"]),o["take"]),(5,1))
        with self.assertRaises(ValueError):
            self.do("pick",id=o["id"],ids=[])
        self.claim()
        self.assertNotIn("steinkreis",self.keys(self.p))
        self.give(self.q,lambda c:c["name"]=="Henge of Ramos",1)
        self.q["loc"]="S"
        self.do("take",1,key="steinkreis")
        self.assertEqual(len(self.q["offer"]["ids"]),4)

    def test_compasses(self):
        g=self.g
        self.p["loc"]=self.q["loc"]="X"
        self.p["hints"]=self.q["hints"]=2
        reveal(g,self.p,"X"); reveal(g,self.q,"X")
        self.assertEqual([q["key"] for q in rumors(g,self.q)],["kompassX"])
        self.do("unlock",key="kompassX")
        self.claim()
        self.assertEqual((self.names(self.p),self.p["hints"]),(["Star Compass"],1))
        self.assertEqual(rumors(g,self.q),[])           # gone for everybody
        self.p["hints"]=6
        self.p["loc"]="W"
        reveal(g,self.p,"W"); reveal(g,self.p,"W")
        self.assertNotIn("kompassW",self.p["rumors"])   # one find per planeswalker
        self.p["ap"]=1
        for _ in range(2):                              # it points home, as often as you like
            self.do("move",dest=self.p["home"],warp=True)
            self.p["loc"]="W"
        self.assertEqual(self.p["ap"],1)
        self.do("move",dest="A",warp=True)
        self.assertEqual(self.p["ap"],0)
        self.give(self.p,lambda c:c["name"]=="Star Compass",2)
        with self.assertRaises(ValueError):
            self.do("move",dest="W",warp=True)
        self.give(self.p,lambda c:c["name"]=="Star Compass",1)
        self.do("move",dest="W",warp=True)
        self.do("move",dest="A",warp=True)

    def test_trading_post_for_three_deals(self):
        g=self.g
        self.p["loc"]=self.q["loc"]="H"
        self.p.update(coins=20,hints=6)
        self.q["coins"]=20
        self.do("bazaar",card=g["bazaar"][0])
        self.do("cameo",card=treasures.cameos(inventory(g))[0])
        self.assertEqual(len(treasures.cameos(inventory(g))),5)
        self.assertIsNone(self.p["offer"])
        role,cols=next(iter(market(g,inventory(g)).items()))
        self.do("market",role=role,color=cols[0])
        self.claim()
        self.assertEqual(g["cards"][self.p["offer"]["ids"][0]]["name"],"Trading Post")
        self.assertIn("Händchen",self.p["offer"]["q"]["line"])
        self.claim()
        for _ in range(3):
            self.do("bazaar",1,card=g["bazaar"][0])
        self.assertIsNone(self.q["offer"])

    def test_trading_post_survives_the_end_of_the_journey(self):
        g=self.g
        self.p.update(loc="H",coins=5,hints=5,deals=2)
        role,cols=next(iter(market(g,inventory(g)).items()))
        self.do("market",role=role,color=cols[0])
        close_travel(g)
        self.assertIn("Trading Post",self.names(self.p))

    def test_herald(self):
        self.give(self.p,lambda c:"Goblin" in c["type"].split() and c["kind"]=="normal",5)
        self.assertIsNone(view(self.g,self.ids[0],False)["herald"])
        self.give(self.p,lambda c:"Goblin" in c["type"].split() and c["kind"]=="normal",1)
        self.assertEqual(view(self.g,self.ids[0],False)["herald"],dict(tribe="Goblin"))
        with self.assertRaises(ValueError):
            self.do("herald",1)
        self.do("herald")
        self.claim()
        self.assertIn("Brass Herald",self.names(self.p))
        self.assertIsNone(view(self.g,self.ids[0],False)["herald"])

    def test_ring_for_the_last_flight(self):
        g=self.g
        for n in (0,1):
            g["npcs"]["wetterlicht"]["loc"]=g["players"][self.ids[n]]["loc"]
            self.do("board",n,dest="D")
        close_travel(g)
        self.assertIn("Sisay's Ring",self.names(self.q))
        self.assertNotIn("Sisay's Ring",self.names(self.p))
        self.assertEqual(view(g,self.ids[1],False)["ring"],self.ids[1])

    def test_nobody_flew(self):
        close_travel(self.g)
        self.assertNotIn("ring",self.g["honors"])

    def shoot(self,n,hits):
        self.g["players"][self.ids[n]]["loc"]="W"
        self.do("shoot",n)
        for hit in hits:
            goal=view(self.g,self.ids[n],False)["range"]["goal"]
            self.do("shoot",n,at=goal if hit else (0 if goal>50 else 100))

    def test_shooting_range(self):
        self.shoot(0,[1,1,1])
        self.assertEqual(self.names(self.p),["Daru Encampment","Heavy Ballista"])
        with self.assertRaises(ValueError):
            self.do("shoot",at=50)
        self.shoot(1,[1,1,1])
        self.assertEqual(self.names(self.q),["Daru Encampment","Heavy Ballista"])
        self.shoot(2,[0,0,0])
        self.assertEqual(self.names(self.g["players"][self.ids[2]]),[])
        self.assertTrue(view(self.g,self.ids[2],False)["range"]["over"])
        close_travel(self.g); start(self.g)
        self.p["loc"]="W"
        self.assertIsNone(view(self.g,self.ids[0],False)["range"])   # once per campaign

    def test_a_fire_mage_shoots_for_the_cannoneers(self):
        g=self.g
        burn=lambda c:c.get("burns")
        look=lambda n=0:view(g,self.ids[n],False)["range"]
        self.assertTrue({"Shock","Firebolt","Volcanic Hammer","Fire // Ice"}<={c["name"] for c in g["cards"].values() if burn(c)})
        self.assertFalse({"Tremor","Aftershock"}&{c["name"] for c in g["cards"].values() if burn(c)})
        self.give(self.p,lambda c:c["kind"]=="normal" and c["color"]=="R" and "Land" not in c["tags"] and not burn(c),9)
        self.p["loc"]="W"
        self.assertFalse(look()["fire"])                    # red alone does not smell of smoke
        self.shoot(0,[1,0,0])
        self.give(self.p,lambda c:c["name"]=="Shock",1)
        shock=self.p["cards"][-1]
        self.assertTrue(look()["over"])                     # one round per journey
        close_travel(g); start(g)
        self.p["loc"]="W"
        self.assertEqual((look()["fire"],look()["hits"]),(shock,[]))
        coins=self.p["coins"]
        self.shoot(0,[1,1,1])
        self.assertIn("Orcish Cannoneers",self.names(self.p))
        self.assertEqual(self.p["coins"],coins+1)
        self.assertTrue(look()["over"] and look()["fire"])
        close_travel(g); start(g)
        self.p["loc"]="W"
        self.assertIsNone(look())                           # both done
        self.give(self.q,lambda c:c["name"]=="Orcish Cannoneers",9)
        self.give(self.q,lambda c:c["name"]=="Shock",1)
        self.q["loc"]="W"
        self.assertFalse(look(1)["fire"])                   # no cannoneers left, no fire

    def test_no_camps_left(self):
        self.give(self.q,lambda c:c["name"]=="Daru Encampment",9)
        coins=self.p["coins"]
        self.shoot(0,[1,0,0])
        self.assertEqual((self.p["cards"],self.p["coins"]),([],coins+1))

    def test_sphinx_asks_for_the_grail(self):
        self.assertNotIn("besitzSol Grail",[q["key"] for q in sphinx.about_players(self.g,self.ids[0])])
        self.give(self.p,lambda c:c["name"] in ("Sol Grail","Hedron Archive") and c["kind"]=="quest",9)
        asked={q["key"]:q for q in sphinx.about_players(self.g,self.ids[1])}
        self.assertEqual(asked["besitzSol Grail"]["q"],"Wer ist im Besitz des Sonnenkelchs?")
        self.assertNotIn("besitzHedron Archive",asked)      # eight copies are no riddle

    def test_editor_keeps_the_cards(self):
        g=new(binder={i:dict(c) for i,c in self.pool.items()})
        q=dict(next(q for q in g["quests"] if q["key"]=="kookus"))
        cards=q.pop("cards")
        configure(g,dict(q,action="quest",cost=3,show=1,take=1))
        got=next(q for q in g["quests"] if q["key"]=="kookus")
        self.assertEqual((got["cards"],got["cost"],got["take"]),(cards,3,5))
        with self.assertRaises(ValueError):
            configure(g,dict(q,action="quest",key="neu"))

class Duels(unittest.TestCase):
    """Challenges in the arena: what is asked for, who gets it, and that nobody loses a card twice."""
    @classmethod
    def setUpClass(cls):
        cls.pool=game.collection()

    do,claim,give,names=Treasures.do,Treasures.claim,Treasures.give,Treasures.names

    def setUp(self):
        Treasures.setUp(self)
        self.a,self.b=self.ids[:2]
        self.p["loc"]=self.q["loc"]="A"
        self.give(self.p,lambda c:c["kind"]=="normal" and c["color"]=="G" and "Creature" in c["type"],2)
        self.give(self.q,lambda c:c["kind"]=="normal" and c["color"]=="R" and "Creature" in c["type"],2)
        self.give(self.q,lambda c:c["kind"]=="normal" and c["color"]=="U" and "Creature" in c["type"],2)

    def arena(self,n=0):
        return view(self.g,self.ids[n],False)["arena"]

    def fight(self,winner):
        m=self.g["games"][-1]
        self.do("result",0,id=m["id"],winner=winner)
        self.assertNotIn("prize",m)
        self.do("result",1,id=m["id"],winner=winner)
        return m

    def test_winner_gets_what_was_asked_for(self):
        g,p,q=self.g,self.p,self.q
        self.assertIn("R",self.arena()["rivals"][self.b]["wishes"])
        self.assertNotIn("W",self.arena()["rivals"][self.b]["wishes"])
        with self.assertRaises(ValueError):
            self.do("arena",player=self.b,wish="W")
        self.do("arena",player=self.b,wish="R")
        t=self.arena(1)["dares"][0]
        with self.assertRaises(ValueError):
            self.do("reply",0,id=t["id"],wish="R")       # nobody accepts a challenge of their own
        self.do("reply",1,id=t["id"],wish="G")
        before=(set(p["cards"]),set(q["cards"]))
        m=self.fight(self.a)
        self.claim()
        prize=m["prize"]
        self.assertEqual(g["cards"][prize]["color"],"R")
        self.assertEqual((set(p["cards"]),set(q["cards"])),(before[0]|{prize},before[1]-{prize}))
        with self.assertRaises(ValueError):
            self.do("result",id=m["id"],winner=self.b,override=True)
        with self.assertRaises(ValueError):
            self.do("arena",player=self.b,wish="R")      # once per journey
        self.assertEqual(self.arena()["rivals"],{})
        asked={x["key"]:x["right"] for x in game.sphinx.about_players(g,self.ids[2])}
        self.assertEqual((asked["arenasieger"],asked["duellant"]),([self.a],[self.a]))

    def test_colour_and_role_together(self):
        g,q=self.g,self.q
        q["cards"]=[]
        self.give(q,lambda c:c["kind"]=="normal" and c["color"]=="R" and "Creature" not in c["type"],3)
        self.give(q,lambda c:c["kind"]=="normal" and c["color"]=="R" and "Günstige Kreatur" in c["tags"],1)
        self.give(q,lambda c:c["kind"]=="normal" and c["color"]=="U" and c["tags"] and "Günstige Kreatur" not in c["tags"],1)
        wanted=q["cards"][3]
        asks=self.arena()["rivals"][self.b]["wishes"]
        self.assertIn("R|Günstige Kreatur",asks)
        self.assertNotIn("U|Günstige Kreatur",asks)
        with self.assertRaises(ValueError):
            self.do("arena",player=self.b,wish="U|Günstige Kreatur")
        self.do("arena",player=self.b,wish="R|Günstige Kreatur")
        self.do("reply",1,id=self.arena(1)["dares"][0]["id"],wish="G")
        self.assertEqual(self.fight(self.a)["prize"],wanted)

    def test_one_duel_of_each_kind(self):
        g,p,q=self.g,self.p,self.q
        for t,name in ((p,"Crusade"),(q,"Bad Moon")):
            self.give(t,lambda c:c["kind"]=="quest" and c["name"]==name,1)
        cards=(p["cards"][-1],q["cards"][-1])
        self.do("arena",player=self.b,wish="R")
        self.do("reply",1,id=self.arena(1)["dares"][0]["id"],wish="G")
        self.fight(self.a)
        self.claim()
        rival=self.arena()["rivals"][self.b]
        self.assertEqual((rival["wishes"],rival["shiny"]),([],True))
        self.do("arena",player=self.b,card=cards[0])
        self.do("reply",1,id=self.arena(1)["dares"][0]["id"],card=cards[1])
        self.fight(self.b)
        self.claim(1)
        self.assertEqual(self.arena()["used"],[True,True])
        asked={x["key"]:x["right"] for x in game.sphinx.about_players(g,self.ids[2])}
        self.assertEqual((asked["arenasieger"],asked["duellant"]),([self.b],[self.a,self.b]))

    def test_lands_and_glittering_cards_are_safe(self):
        g,q=self.g,self.q
        q["cards"]=[]
        self.give(q,lambda c:c["kind"]=="quest" and c["color"]=="R",3)
        self.give(q,lambda c:c["kind"]=="normal" and "Land" in c["tags"],3)
        self.assertEqual(self.arena()["rivals"],{})
        with self.assertRaises(ValueError):
            self.do("arena",player=self.b,wish="R")

    def test_legendary(self):
        g,p,q=self.g,self.p,self.q
        shiny=lambda name:lambda c:c["kind"]=="quest" and c["name"]==name
        self.give(p,shiny("Crusade"),1)
        crusade=p["cards"][-1]
        with self.assertRaises(ValueError):
            self.do("arena",player=self.b,card=crusade)  # the other side has nothing that glitters
        self.give(q,shiny("Bad Moon"),1)
        moon=q["cards"][-1]
        with self.assertRaises(ValueError):
            self.do("arena",player=self.b,card=p["cards"][0])
        self.do("arena",player=self.b,card=crusade)
        t=self.arena(1)["dares"][0]
        self.assertIn(crusade,view(g,self.b,False)["cards"])
        with self.assertRaises(ValueError):
            self.do("reply",1,id=t["id"],wish="G")
        self.do("reply",1,id=t["id"],card=moon)
        self.assertLessEqual({crusade,moon},game.busy(g))
        self.fight(self.b)
        self.claim(1)
        self.assertLessEqual({"Bad Moon","Crusade"},set(self.names(q)))
        self.assertNotIn(crusade,p["cards"])
        self.assertFalse(game.busy(g))

    def test_decline_and_walk_away(self):
        self.do("arena",player=self.b,wish="R")
        self.do("reply",1,id=self.arena(1)["dares"][0]["id"],no=True)
        self.assertEqual(self.arena()["dares"],[])
        self.do("arena",player=self.b,wish="R")
        t=self.arena(1)["dares"][0]
        self.p["loc"]="H"
        with self.assertRaises(ValueError):
            self.do("reply",1,id=t["id"],wish="G")
        self.assertEqual(self.g["games"],[])

    def test_end_of_the_journey(self):
        for told,disputed in ((True,False),(True,True),(False,False)):
            with self.subTest(told=told,disputed=disputed):
                self.setUp()
                self.do("arena",player=self.b,wish="R")
                self.do("reply",1,id=self.arena(1)["dares"][0]["id"],wish="G")
                m=self.g["games"][-1]
                if told:
                    self.do("result",id=m["id"],winner=self.a)
                if disputed:
                    self.do("result",1,id=m["id"],winner=self.b)
                    told=False
                n=len(self.p["cards"])
                game.close_travel(self.g)
                self.assertEqual(len(self.p["cards"])-n,int(told))
                self.assertEqual(bool(m.get("closed")),not told)
                self.assertEqual(self.g["dares"],[])

class Cycling(unittest.TestCase):
    """The Stoic Champion's packs, played with the real binder."""
    @classmethod
    def setUpClass(cls):
        cls.pool=game.collection()

    do,keys,claim=Treasures.do,Treasures.keys,Treasures.claim

    def setUp(self):
        Treasures.setUp(self)
        self.p["loc"]="A"
        self.gift=next(i for i,c in self.g["cards"].items() if c["kind"]=="normal" and c["color"]=="R" and "Land" not in c["tags"])
        self.p["cards"].append(self.gift)

    def test_pack_brings_matching_cycling_cards(self):
        g,p=self.g,self.p
        p["lands"].update(W=0,U=0,B=0,R=5,G=0)
        ap=p["ap"]
        self.assertEqual([(x["n"],x["extra"]) for x in view(g,self.ids[0],False)["champion"]["packs"]],[(2,2)]*4+[(1,3)])
        self.do("champion",pack="Stoic Champion",card=self.gift)
        got=[g["cards"][i] for i in p["cards"]]
        self.assertEqual([c["name"] for c in got].count("Stoic Champion"),2)
        self.assertEqual([(c["cycles"],c["color"]) for c in got if c["name"]!="Stoic Champion"],[(True,"R")]*2)
        self.assertEqual((p["ap"],self.gift in p["cards"]),(ap-1,False))
        self.assertTrue(view(g,self.ids[0],False)["champion"]["used"])
        with self.assertRaises(ValueError):
            self.do("champion",pack="Astral Slide",card=p["cards"][0])

    def test_needs_a_card_a_spark_and_the_arena(self):
        p=self.p
        with self.assertRaises(ValueError):
            self.do("champion",pack="Astral Slide",card="")
        p["loc"]="G"
        with self.assertRaises(ValueError):
            self.do("champion",pack="Astral Slide",card=self.gift)
        p.update(loc="A",ap=0)
        with self.assertRaises(ValueError):
            self.do("champion",pack="Astral Slide",card=self.gift)
        self.assertIn(self.gift,p["cards"])

    def test_packs_run_out(self):
        g=self.g
        for i in list(inventory(g)):
            if g["cards"][i]["name"]=="Astral Slide":
                self.q["cards"].append(i)
        self.assertNotIn("Astral Slide",[x["name"] for x in view(g,self.ids[0],False)["champion"]["packs"]])

    def test_cards_that_reward_cycling_are_no_normal_reward(self):
        for c in self.pool.values():
            if c["name"] in game.cycling.PACKS:
                self.assertEqual((c["kind"],c.get("cycles")),("quest",None))

    def test_cycling_lands_at_the_reflecting_pool(self):
        g,p=self.g,self.p
        p["loc"]="P"
        self.assertNotIn("spiegelland",self.keys(p))
        g["cards"]["STEPPE"]=dict(next(c for c in g["cards"].values() if c["kind"]=="quest"),name="Secluded Steppe")
        self.do("take",key="spiegelland")
        self.claim()
        self.assertIn("STEPPE",p["cards"])
        self.assertNotIn("spiegelland",self.keys(self.q))

class Rumors(unittest.TestCase):
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(5)
        self.g=g=new(binder=demo())
        self.me=join(g,dict(name="A",loc="G"))
        start(g)
        self.p=g["players"][self.me]

    def do(self,action,**data):
        return act(self.g,self.me,False,dict(action=action,**data))

    def keys(self):
        return [q["key"] for q in quests(self.g,self.p,inventory(self.g))]

    def test_rumor_then_unlock(self):
        p=self.p
        self.assertEqual(p["rumors"],["expeditionG"])      # two clues at the start: heard at once
        self.assertNotIn("expeditionG",self.keys())
        v=view(self.g,self.me,False)
        self.assertEqual(v["rumors"][0]["key"],"expeditionG")
        self.assertTrue(v["rumors"][0]["ready"])
        msg=self.do("unlock",key="expeditionG")
        self.assertIn("Nebel",msg)
        self.assertEqual(p["hints"],0)
        self.assertIn("expeditionG",self.keys())
        self.assertEqual(view(self.g,self.me,False)["rumors"],[])
        with self.assertRaises(ValueError):
            self.do("unlock",key="expeditionG")

    def test_too_far_off_and_one_per_visit(self):
        g,p=self.g,self.p
        p["hints"]=0
        g["quests"].append({**QUEST_DEFAULTS,"key":"extraW","loc":"W","title":"Zweites Gerücht","kind":"cards",
                            "cost":1,"show":3,"take":2,"price_hints":1})
        self.do("move",dest="W")                            # 0 clues + 1 for the new place: expeditionW misses 1
        self.assertEqual(p["hints"],1)
        self.assertEqual([k for k in p["rumors"] if k.endswith("W")],["expeditionW"])
        self.do("move",dest="G")
        self.do("move",dest="W")                            # next visit brings the next rumour
        self.assertIn("extraW",p["rumors"])
        p["hints"]=0
        self.do("move",dest="G")
        with self.assertRaises(ValueError):
            self.do("unlock",key="expeditionG")             # heard, but not affordable

    def test_clue_from_quest_reveals(self):
        g,p=self.g,self.p
        p["rumors"]=[]
        p["hints"]=0
        g["quests"]=[q for q in g["quests"] if q["key"]!="expeditionG"]
        next(q for q in g["quests"] if q["key"]=="streifG")["hints"]=1
        g["quests"].append({**QUEST_DEFAULTS,"key":"hidden","loc":"G","title":"Versteckt","kind":"cards",
                            "cost":1,"show":3,"take":2,"price_hints":2})
        self.do("take",key="streifG")
        o=p["offer"]
        self.do("pick",id=o["id"],ids=o["ids"][:o["take"]])    # the quest itself brought a clue, still 1 short
        self.assertEqual(p["hints"],1)
        self.assertIn("hidden",p["rumors"])

class Market(unittest.TestCase):
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(7)
        self.g=g=new(binder=demo())
        self.me=join(g,dict(name="A",loc="G"))
        self.other=join(g,dict(name="B",loc="G"))
        start(g)
        self.p=g["players"][self.me]

    def do(self,action,who=None,**data):
        return act(self.g,who or self.me,False,dict(action=action,**data))

    def test_hidden_without_payment_or_elsewhere(self):
        self.assertNotIn("market",view(self.g,self.me,False))
        self.do("move",dest="H")
        self.assertIn("market",view(self.g,self.me,False))
        self.p["coins"]=0
        self.assertNotIn("market",view(self.g,self.me,False))
        with self.assertRaises(ValueError):
            self.do("market",role="Ramp",color="G")

    def test_buy_reserves_and_gives_nothing_back(self):
        g,p=self.g,self.p
        self.do("move",dest="H")
        coins,hints=p["coins"],p["hints"]
        m=view(g,self.me,False)["market"]
        role=next(r for r,c in m.items() if "G" in c)
        self.do("market",role=role,color="G")
        o=p["offer"]
        self.assertEqual((p["coins"],p["hints"]),(coins-1,hints-1))
        self.assertTrue(o["take"]==1 and o["ids"])
        self.assertTrue(all(role in g["cards"][i]["tags"] and "G" in g["cards"][i]["color"] for i in o["ids"]))
        self.assertFalse(set(o["ids"])&set(view(g,self.other,False)["cards"]))
        self.do("pick",id=o["id"],ids=[])
        self.assertEqual((p["coins"],p["hints"]),(coins-1,hints-1))
        self.assertIsNone(p["offer"])

    def test_missing_colour_is_refused(self):
        g=self.g
        for c in g["cards"].values():
            if "Ramp" in c["tags"] and "W" in c["color"]:
                c["tags"]=[t for t in c["tags"] if t!="Ramp"]
        self.do("move",dest="H")
        self.assertNotIn("W",view(g,self.me,False)["market"].get("Ramp",""))
        with self.assertRaises(ValueError):
            self.do("market",role="Ramp",color="W")

class Guild(unittest.TestCase):
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(3)
        self.g=g=new()
        self.me=join(g,dict(name="A",loc="G"))
        start(g)
        self.p=g["players"][self.me]
        self.p.update(loc="H",ap=0,lands=dict(W=0,U=0,B=0,R=2,G=8))

    def do(self,action,**data):
        return act(self.g,self.me,False,dict(action=action,**data))

    def state(self):
        return view(self.g,self.me,False)["guild"]

    def fetch(self):
        o=self.p["offer"]
        self.do("pick",id=o["id"],ids=o["ids"])

    def test_donation_fills_library(self):
        p=self.p
        self.assertEqual(self.state(),dict(state="help",need=24,goal=34,price="donation"))
        self.do("guild")
        self.assertEqual((p["coins"],p["hints"]),(0,0))
        self.fetch()
        self.assertEqual(library(p),34)
        got=[self.g["cards"][i] for i in p["cards"]]
        self.assertTrue(all(set(c["color"])<={"R","G"} for c in got))
        count=lambda c:sum(c in x["color"] for x in got)
        self.assertGreater(count("G"),count("R"))
        p["cards"]=p["cards"][:5]
        self.assertEqual(self.state()["state"],"done")
        with self.assertRaises(ValueError):
            self.do("guild")

    def test_artifact_then_free(self):
        g,p=self.g,self.p
        p.update(coins=0,hints=0)
        relic=next(i for i,c in g["cards"].items() if "Artefakt" in c["tags"] and c["kind"]=="normal")
        p["cards"]=[relic]
        p["sent"]=[relic]
        self.assertEqual(self.state()["price"],"artifact")
        self.do("guild")
        self.assertNotIn(relic,p["cards"])
        self.assertIn(relic,g["returns"])
        self.fetch()
        self.assertEqual(library(p),34)
        p.update(cards=[],flags=[])
        self.assertEqual(self.state()["price"],"free")
        self.do("guild")
        self.assertEqual(len(p["offer"]["ids"]),24)

    def test_refusals(self):
        p=self.p
        p["ap"]=1
        self.assertEqual(self.state()["state"],"sparks")
        with self.assertRaises(ValueError):
            self.do("guild")
        p.update(ap=0,lands=dict(W=0,U=0,B=0,R=0,G=34))
        self.assertEqual(self.state()["state"],"full")
        with self.assertRaises(ValueError):
            self.do("guild")
        p.update(loc="G",lands=dict(W=0,U=0,B=0,R=0,G=8))
        with self.assertRaises(ValueError):
            self.do("guild")

    def test_no_lands_means_home_colour(self):
        self.p["lands"]=dict.fromkeys(COLORS,0)
        self.do("guild")
        self.assertTrue(all(self.g["cards"][i]["color"] in ("","G") for i in self.p["offer"]["ids"]))

    def test_real_guild_cards_replace_placeholders(self):
        g=self.g
        self.assertFalse(any(c["kind"]=="guild" for c in g["cards"].values()))
        own=[i for i,c in g["cards"].items() if c["color"]=="G" and c["kind"]=="normal" and "Land" not in c["tags"]][:30]
        for i in own:
            g["cards"][i]["kind"]="guild"
        self.do("guild")
        self.assertTrue(set(self.p["offer"]["ids"])<=set(own))

    def test_placeholders_leave_the_binder_alone(self):
        before=set(inventory(self.g))
        self.do("guild")
        ids=self.p["offer"]["ids"]
        self.assertEqual(before,set(inventory(self.g)))
        self.assertTrue(all(self.g["cards"][i].get("placeholder") for i in ids))
        self.assertLessEqual({self.g["cards"][i]["name"] for i in ids},{"Mons's Goblin Raiders","Woodland Druid"})

    def test_counsel(self):
        g,p=self.g,self.p
        p["ap"]=5
        self.assertEqual(view(g,self.me,False)["advisers"],[])   # still has clues
        p["hints"]=0
        self.assertIn("guff",view(g,self.me,False)["advisers"])
        self.do("counsel",npc="guff")
        self.assertEqual(p["hints"],1)
        p["hints"]=0
        with self.assertRaises(ValueError):
            self.do("counsel",npc="guff")
        g["npcs"]["wetterlicht"]["loc"]="H"
        with self.assertRaises(ValueError):
            self.do("counsel",npc="wetterlicht")               # she can still take you along
        p["flags"].append("wetterlicht")
        self.do("counsel",npc="wetterlicht")
        self.assertEqual(p["hints"],1)

class Sphinx(unittest.TestCase):
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(11)
        self.g=g=new()
        self.ids=[join(g,dict(name=n,loc="G")) for n in "ABCD"]
        start(g)
        self.ps=[g["players"][i] for i in self.ids]
        for p in self.ps:
            p["loc"]="V"

    def do(self,action,n=0,**data):
        return act(self.g,self.ids[n],False,dict(action=action,**data))

    def solve(self,n=0,ok=True):
        self.do("riddle",n)
        r=self.ps[n]["riddle"]
        good=r["right"][0]
        bad=next(k for k,_ in r["options"] if k not in r["right"])
        return self.do("answer",n,answer=good if ok else bad)

    def take(self,n=0):
        o=self.ps[n]["offer"]
        self.do("pick",n,id=o["id"],ids=o["ids"][:1])
        return self.g["cards"][o["ids"][0]]

    def question(self,key,n=0):
        return next((q for q in game.sphinx.about_players(self.g,self.ids[n]) if q["key"]==key),None)

    def test_rewards_scale(self):
        for n,right in enumerate((0,1,2)):
            p=self.ps[n]
            coins,hints,ap=p["coins"],p["hints"],p["ap"]
            for k in range(3):
                self.solve(n,k<right)
            self.assertEqual((p["coins"]-coins,p["hints"]-hints,p["ap"]),[(0,0,ap),(0,1,ap),(1,1,ap)][n])
            self.assertIsNone(p["offer"])
            self.assertFalse(view(self.g,self.ids[n],False)["master"])
            with self.assertRaises(ValueError):
                self.do("riddle",n)

    def test_master_prize_only_twice(self):
        got=[]
        for n in range(3):
            for _ in range(3):
                self.solve(n)
            self.assertEqual(len(self.ps[n]["offer"]["ids"]),3)
            self.assertIn(self.take(n)["rarity"],("uncommon","rare","mythic","special"))
            ap=self.ps[n]["ap"]
            self.solve(n)
            self.assertEqual(self.ps[n]["ap"],ap-1)
            got.append(self.take(n))
            with self.assertRaises(ValueError):
                self.do("riddle",n)
        self.assertEqual([c["name"]==game.PRIZE for c in got],[True,True,False])
        self.assertIn(got[2]["rarity"],("rare","mythic","special"))

    def test_master_needs_spark_and_can_fail(self):
        for _ in range(3):
            self.solve()
        self.take()
        self.ps[0]["ap"]=0
        with self.assertRaises(ValueError):
            self.do("riddle")
        self.ps[0]["ap"]=1
        self.solve(ok=False)
        self.assertIsNone(self.ps[0]["offer"])

    def test_secret_and_no_reroll(self):
        self.do("riddle")
        r=dict(self.ps[0]["riddle"])
        v=view(self.g,self.ids[0],False)
        self.assertEqual(set(v["riddle"]),{"q","options","master"})
        self.assertNotIn("riddle",v["p"])
        self.do("move",dest="H")
        self.assertIsNone(view(self.g,self.ids[0],False)["riddle"])
        self.do("move",dest="V")
        self.assertEqual(self.ps[0]["riddle"],r)
        with self.assertRaises(ValueError):
            self.do("riddle")
        with self.assertRaises(ValueError):
            self.do("answer",answer="nobody")

    def test_every_answer_of_a_tie_counts(self):
        green=[i for i,c in self.g["cards"].items() if c["color"]=="G" and "Land" not in c["tags"]]
        self.ps[0]["cards"],self.ps[1]["cards"]=green[:2],green[2:4]
        self.assertEqual(self.question("farbeG")["right"],self.ids[:2])

    def test_foils_and_duels_after_first_round(self):
        g=self.g
        foil=next(i for i,c in g["cards"].items() if c["foil"] and c["name"]=="Mogg War Marshal")
        key="foil eine Goblin-Beschwörung"
        self.ps[1]["cards"]=[foil]
        g["games"].append(dict(id="x",pair=self.ids[:2],kind="Swiss",round=1,winner=self.ids[0],proposal=None))
        self.assertIsNone(self.question(key))
        self.assertIsNone(self.question("siege"))
        g["round"]=2
        self.assertIsNone(self.question(key))              # not handed out yet
        self.ps[1]["sent"]=[foil]
        q=self.question(key)
        self.assertEqual((q["q"],q["right"]),("In wessen Bibliothek glitzert eine Goblin-Beschwörung wie Sternenstaub?",[self.ids[1]]))
        self.assertEqual(self.question("siege")["right"],[self.ids[0]])
        self.assertEqual(self.question("niederlagen")["right"],[self.ids[1]])

    def test_carousel_lands_and_riddle_master(self):
        g=self.g
        land=next(i for i,c in g["cards"].items() if "Land" in c["tags"])
        g["cards"][land].update(kind="carousel",name="Castle Sengir",name_de="Schloss Sengir")
        self.ps[2]["history"]=[land]
        q=self.question("reiseCastle Sengir")
        self.assertEqual((q["q"],q["right"]),("Wer hat „Schloss Sengir“ bereist?",[self.ids[2]]))
        g["trials"]={"1":{self.ids[0]:3,self.ids[1]:0}}
        self.assertIsNone(self.question("meister",0))      # only asked about someone else
        self.assertEqual(self.question("meister",1)["right"],[self.ids[0]])
        self.assertEqual(self.question("ahnungslos",0)["right"],[self.ids[1]])

    def test_alone_and_new_journey(self):
        g=self.g
        for t in self.ps[1:]:
            t["out"]=True
        for _ in range(3):
            self.solve(ok=False)                            # card questions still work alone
        close_travel(g)
        start(g)
        self.assertEqual(self.ps[0]["sphinx"],dict(asked=0,right=0))

class Specials(unittest.TestCase):
    """Quest cards glitter and stay; quests draw from commons or from everything rarer."""
    def setUp(self):
        random.seed(7)
        self.g=new(binder=demo())
        self.id=join(self.g,dict(name="A",loc="G"))
        start(self.g)
        self.p=self.g["players"][self.id]

    def test_tiers(self):
        for n,c in enumerate(self.g["cards"].values()):
            c["rarity"]=("common","uncommon","rare","mythic","special")[n%5]
        for tier in ("common","uncommon"):
            for kind in ("cards","rich","any","artifacts"):
                ids,_=reward(self.g,self.p,dict(kind=kind,show=6,rarity=tier),inventory(self.g))
                self.assertEqual(len(ids),6)
                self.assertEqual(len(set(ids)),6)
                commons=sum(self.g["cards"][i]["rarity"]=="common" for i in ids)
                self.assertEqual(commons,5 if tier=="common" else 1,(tier,kind))
        self.p["loc"]="G"
        ids,_=reward(self.g,self.p,dict(kind="cards",show=3,rarity="common"),inventory(self.g))
        self.assertTrue(all(self.g["cards"][i]["color"]=="G" for i in ids))

    def test_tier_runs_dry(self):
        for c in self.g["cards"].values():
            c["rarity"]="common"
        ids,_=reward(self.g,self.p,dict(kind="rich",show=6,rarity="uncommon"),inventory(self.g))
        self.assertEqual(len(set(ids)),6)

    def test_special_cards_stay(self):
        i=next(i for i,c in inventory(self.g).items() if c["kind"]=="normal" and "Artefakt" in c["tags"] and "Land" not in c["tags"])
        self.p["cards"].append(i)
        self.assertIn(i,game.artifacts(self.g,self.p))
        self.g["cards"][i]["special"]=True
        self.assertNotIn(i,game.artifacts(self.g,self.p))
        self.p["loc"]="X"
        with self.assertRaises(Exception):
            act(self.g,self.id,False,dict(action="scrap",resource="coins",ids=[i]))
        self.assertIn(i,self.p["cards"])

    def test_database_mark(self):
        import cards, tempfile, os
        path=os.path.join(tempfile.mkdtemp(),"old.sqlite3")
        old=sqlite3.connect(path)
        old.executescript(cards.SCHEMA.replace(",\n    special INTEGER NOT NULL DEFAULT 0,\n    rarity_override TEXT",""))
        self.assertNotIn("special",[r[1] for r in old.execute("PRAGMA table_info(cards)")])
        old.close()
        for n in range(2):
            con=cards.connect(path)
            self.assertIn("special",[r[1] for r in con.execute("PRAGMA table_info(cards)")])
            con.close()
        self.assertTrue(game.placeholders()["prize"]["special"])

    def test_explore_everywhere(self):
        self.p["ap"]=20
        self.assertEqual({q["loc"] for q in self.g["quests"] if q["key"].startswith("erkunde")},set(self.g["places"]))
        for loc in "XDHSVAP":
            self.p["loc"]=loc
            before=(len(self.p["cards"]),sum(self.p["lands"].values()),self.p["coins"])
            act(self.g,self.id,False,dict(action="take",key="erkunde"+loc))
            o=self.p["offer"]
            self.assertEqual(len(o["ids"]),3)
            colours={"X":"BR","S":"G","V":"U"}.get(loc)
            for i in o["ids"]:
                c=self.g["cards"][i]
                if colours:
                    self.assertTrue(set(c["color"])<=set(colours) and c["color"])
                if loc=="A":
                    self.assertIn("Creature",c["type"])
                if loc=="D":
                    self.assertTrue("Artefakt" in c["tags"] or "Artifact" in c["type"])
            act(self.g,self.id,False,dict(action="pick",id=o["id"],ids=o["ids"]))
            dig=loc=="X"
            self.assertEqual((len(self.p["cards"]),sum(self.p["lands"].values()),self.p["coins"]),
                             (before[0]+3+int(dig),before[1],before[2]+1))
            with self.assertRaises(ValueError):
                act(self.g,self.id,False,dict(action="take",key="erkunde"+loc))
        digs=[i for i in self.p["cards"] if self.g["cards"][i]["name"]=="Archaeological Dig"]
        self.assertEqual(len(digs),1)
        self.assertTrue(game.special_card(self.g["cards"][digs[0]]))
        self.assertEqual(sum(c["name"]=="Archaeological Dig" for c in self.g["cards"].values()),8)
        self.assertEqual(game.find_gift(self.g,self.p,"Archaeological Dig"),"")
        self.g["round"]=2
        start(self.g)
        self.p["loc"]="X"
        self.assertNotIn("erkundeX",[q["key"] for q in quests(self.g,self.p,inventory(self.g))])

    def test_stall(self):
        for n,c in enumerate(self.g["cards"].values()):
            c["rarity"]=("common","uncommon","rare")[n%3]
        self.g["bazaar"]=game.stock_stall(self.g)
        self.assertEqual(len(self.g["bazaar"]),8)
        self.assertTrue(all(self.g["cards"][i]["rarity"]!="common" for i in self.g["bazaar"]))
        self.assertEqual(len({self.g["cards"][i]["name"] for i in self.g["bazaar"]}),8)
        for c in self.g["cards"].values():
            c["rarity"]="common"
        self.assertEqual(game.stock_stall(self.g),[])          # rather empty than commons
        for n,c in enumerate(self.g["cards"].values()):
            c["rarity"]=("common","uncommon","rare")[n%3]
        self.p.update(loc="H",coins=1)
        self.g["bazaar"]=[next(i for i,c in inventory(self.g).items() if c["rarity"]==r) for r in ("uncommon","rare")]
        cheap,dear=self.g["bazaar"]
        self.assertEqual(view(self.g,self.id,False)["prices"],{cheap:1,dear:2})
        with self.assertRaises(ValueError):
            act(self.g,self.id,False,dict(action="bazaar",card=dear))
        act(self.g,self.id,False,dict(action="bazaar",card=cheap))
        self.assertEqual((self.p["coins"],self.g["bazaar"]),(0,[dear]))

    def test_dig_site_shows_a_rare(self):
        for n,c in enumerate(self.g["cards"].values()):
            c["rarity"]=("common","uncommon","uncommon","rare")[n%4]
        q=next(q for q in self.g["quests"] if q["key"]=="relikte")
        self.p["loc"]="D"
        ids,_=reward(self.g,self.p,q,inventory(self.g))
        self.assertEqual(len(set(ids)),6)
        self.assertIn("rare",[self.g["cards"][i].get("rarity") for i in ids])

    def test_yavimaya(self):
        ids,_=reward(self.g,self.p,dict(kind="wild",show=2),inventory(self.g))
        self.assertEqual([self.g["cards"][i]["kind"] for i in ids],["wild","wild"])


class Relics(unittest.TestCase):
    """Mangara's peace, Tocasia's dig and the places that turn grey."""
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(3)
        self.g=new(binder=demo())
        self.ids=[join(self.g,dict(name=n,loc="G")) for n in "ABC"]
        start(self.g)
        self.ps=[self.g["players"][i] for i in self.ids]

    def do(self,action,n=0,**data):
        return act(self.g,self.ids[n],False,dict(action=action,**data))

    def card(self,p,color):
        i=next(i for i,c in inventory(self.g).items() if c["kind"]=="normal" and c["color"]==color and "Land" not in c["tags"])
        game.gain(self.g,p,[i])
        return i

    def test_mangara(self):
        g,(a,b,_)=self.g,self.ps
        red,blue=self.card(a,"R"),self.card(a,"U")
        self.assertNotIn("mangara",view(g,self.ids[0],False))
        a.update(ap=20,hints=3)
        for key in ("erkundeG","streifG","expeditionG"):
            if key=="expeditionG":
                a["unlocked"].append(key)
            self.do("take",key=key)
            o=a["offer"]
            self.do("pick",id=o["id"],ids=o["ids"][:o["take"]])
        v=view(g,self.ids[0],False)["mangara"]
        self.assertEqual(set(v["wants"]),{"R","W"})
        self.assertIn(red,v["cards"]["R"])
        self.assertEqual((v["cards"]["W"],v["ready"]),([],False))
        white=self.card(a,"W")
        self.assertTrue(view(g,self.ids[0],False)["mangara"]["ready"])
        for bad in (dict(R=red),dict(R=red,W=blue),dict(R=red,W=red)):
            with self.assertRaises(ValueError):
                self.do("peace",cards=bad)
        self.do("peace",cards=dict(R=red,W=white))
        o=a["offer"]
        self.assertNotIn(red,a["cards"])
        with self.assertRaises(ValueError):
            self.do("pick",id=o["id"],ids=[])                # the diamond cannot be left behind
        self.do("pick",id=o["id"],ids=o["ids"])
        gem=g["cards"][o["ids"][0]]
        self.assertEqual((gem["name"],gem["color"],game.special_card(gem)),("Moss Diamond","G",True))
        # Gone for everybody else, but one planeswalker may earn several.
        b["deeds"]=list(a["deeds"])
        self.assertNotIn("mangara",view(g,self.ids[1],False))
        a["deeds"]+=["erkundeR","streifR","expeditionR"]
        a["loc"]="R"
        self.assertIn("mangara",view(g,self.ids[0],False))
        q=next(q for q in game.sphinx.about_players(g,self.ids[1]) if q["key"]=="besitzMoss Diamond")
        self.assertEqual((q["q"],q["right"]),("Wer besitzt „Moosdiamant“?",[self.ids[0]]))

    def test_dig(self):
        g,(a,b,c)=self.g,self.ps
        with self.assertRaises(ValueError):
            self.do("dig",tile=0)
        self.assertEqual(len(g["dig"]["bag"]),9)
        rest=sorted(g["dig"]["bag"],key=lambda x:x=="diamond")      # the last diamond may not be left to somebody who has one
        self.assertEqual(rest.count("diamond"),2)
        g["dig"]["bag"]=rest[:5]+[rest[7]]+rest[5:7]+[rest[8]]
        for p in self.ps:
            p.update(loc="D",hints=0)
        tile=0
        for n,p in enumerate(self.ps):
            for _ in range(3):
                self.do("dig",n,tile=tile)
                if p["offer"]:
                    self.do("pick",n,id=p["offer"]["id"],ids=p["offer"]["ids"])
                with self.assertRaises(ValueError):
                    self.do("dig",(n+1)%3,tile=tile)         # one tile, one find
                tile+=1
            with self.assertRaises(ValueError):
                self.do("dig",n,tile=20)
        self.assertEqual(len(g["dug"]),2)                      # everything buried for three players was found
        self.assertEqual(len(set(g["dug"].values())),2)
        v=view(g,self.ids[0],False)["dig"]
        self.assertEqual((v["left"],sum(x is not None for x in v["field"])),(0,9))
        self.assertNotIn("bag",json.dumps(view(g,self.ids[0],False)["dig"]))

    def test_dig_whole_campaign(self):
        for count in (1,2,4,8):
            g=new(binder=demo())
            ids=[join(g,dict(name=str(i),loc="G")) for i in range(count)]
            for r in (1,2,3):
                g["round"]=r
                start(g)
                for n,i in enumerate(ids):
                    for k in range(3):
                        game.relics.dig(g,i,dict_player(g,i),n*3+k)
                        g["players"][i]["offer"]=None
            owners=list(g["dug"].values())
            self.assertEqual(len(owners),len(set(owners)))
            # Now and then a diamond stays buried because its finder already owned one.
            self.assertTrue(min(5,count)-1<=len(owners)<=min(5,count) and owners)

    def test_grey_places(self):
        g,(a,b,_)=self.g,self.ps
        a.update(ap=0)
        self.assertEqual(set(view(g,self.ids[0],False)["alive"]),{"H","V","D","U"})   # the merchant is in the bazaar
        for t in (a,b):                                        # a duel needs something to lose on both sides
            self.assertNotIn("A",view(g,self.ids[0],False)["alive"])
            self.card(t,"R")
        self.assertIn("A",view(g,self.ids[0],False)["alive"])
        a["sphinx"]["asked"]=3
        a["digs"]=3
        a["runes"]=dict(seq="WUBRGWUB",n=4,over=True)
        a["flags"].append("arena")
        a["lands"]["G"]=2
        self.assertEqual(set(view(g,self.ids[0],False)["alive"]),set("HP"))      # one card without an artifact: nothing for the thieves
        self.card(a,"R")
        self.assertEqual(set(view(g,self.ids[0],False)["alive"]),set("HPX"))
        a["cards"]=[]
        self.assertEqual(set(view(g,self.ids[0],False)["alive"]),set("HP"))

    def test_rumours_tell_type_and_limit(self):
        g,p=self.g,self.ps[0]
        rare=dict(next(q for q in g["quests"] if q["key"]=="expeditionG"),key="einmalig",limit="global")
        g["quests"].append(rare)
        p.update(loc="G",rumors=["expeditionG","einmalig"])
        told={r["key"]:(r["cost"],r["limit"]) for r in view(g,self.ids[0],False)["rumors"]}
        self.assertEqual(told,{"expeditionG":(2,"repeat"),"einmalig":(2,"global")})

    def test_basic_lands_run_out(self):
        g,p,other=self.g,self.ps[0],self.ps[1]
        g["landpool"]=10
        left=lambda: basics_left(g)
        self.assertEqual(left(),dict.fromkeys("WUBRG",10))
        other["lands"].update(G=9,U=8,B=9,W=9,R=9)
        p.update(ap=9,offer=None)
        self.do("take",key="erkundeG")              # one forest, the pool owes the other two
        self.assertEqual((p["lands"]["G"],sum(p["lands"].values())),(1,1))
        self.assertEqual(p["offer"]["scarce"],dict(loc="G",n=2))
        self.assertEqual(view(g,self.ids[0],False)["owed"],{"G":2})
        self.assertEqual(view(g,self.ids[1],False)["calls"],["G"])
        self.assertIn("Wäldern",other["news"]["text"])
        self.do("pick",id=p["offer"]["id"],ids=p["offer"]["ids"])
        other.update(loc="P",hints=0,offer=None)
        with self.assertRaises(ValueError):
            self.do("release",1,color="U")          # nobody waits for islands
        self.do("release",1,color="G")
        self.assertEqual((p["lands"]["G"],other["lands"]["G"],other["hints"]),(2,8,1))
        other["lands"]["G"]-=1                      # a forest becomes free in some other way
        self.assertTrue(tick(g))
        self.assertEqual((p["lands"]["G"],g["owed"]),(3,[]))
        p["lands"]=dict.fromkeys("WUBRG",0)
        other["lands"]=dict.fromkeys("WUBRG",10)
        coins=p["coins"]
        with unittest.mock.patch("game.random.randrange",return_value=0):
            self.do("take",key="streifG")               # no forest left: none to choose either
        self.assertEqual((sum(p["lands"].values()),p["coins"]),(0,coins))
        self.assertFalse(any(i.startswith("land-") for i in p["offer"]["ids"]))
        self.do("pick",id=p["offer"]["id"],ids=[])
        g["owed"]=[]
        p["offer"]=dict(ids=["land-G-0"])           # a land on offer is spoken for
        other["lands"]["G"]=8
        self.assertEqual(left()["G"],1)
        p.update(offer=None,loc="P",lands=dict(W=3,U=0,B=0,R=0,G=0))
        with self.assertRaises(ValueError):
            self.do("shrine",lands=dict(W=0,U=0,B=0,R=0,G=3))
        self.do("shrine",lands=dict(W=1,U=0,B=0,R=0,G=2))
        self.assertEqual(left()["G"],0)

    def test_whirl_respects_the_land_supply(self):
        g=self.g
        g["landpool"]=1
        ids=game.carousel.basics(g,8)
        lands=[i for i in ids if i.startswith("land-")]
        self.assertEqual((len(set(ids)),len(lands)),(8,5))
        self.assertTrue(all(i in g["cards"] for i in ids if i not in lands))

    def test_older_room(self):
        g=self.g
        del g["places"]["D"],g["paths"]["D"],g["places"]["P"],g["paths"]["P"],g["dig"],g["layout"],g["dug"],g["peace"]
        g["quests"]=[q for q in g["quests"] if q["loc"]!="D"]
        for q in g["quests"]:
            q["lands"]="WUBRG"
            q.pop("basics")
        for p in self.ps:
            del p["deeds"],p["digs"]
        self.assertTrue(upgrade(g))
        self.assertFalse(upgrade(g))
        self.assertEqual({q["key"] for q in g["quests"] if q["loc"]=="D"},{"erkundeD","relikte"})
        self.assertFalse(any("lands" in q for q in g["quests"]))
        self.assertEqual(next(q for q in g["quests"] if q["key"]=="streifG")["basics"],40)
        self.assertIn("P",routes(g,"H"))
        self.assertIn("D",routes(g,"H"))
        view(g,self.ids[0],False)

def dict_player(g,i):
    g["players"][i]["loc"]="D"
    return g["players"][i]

class Minigames(unittest.TestCase):
    """Agatha's cauldron and the runes of the academy."""
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(5)
        self.g=new(binder=demo())
        self.ids=[join(self.g,dict(name=n,loc="G")) for n in "AB"]
        start(self.g)
        self.p=self.g["players"][self.ids[0]]
        # Only two recipes and three books, so the outcome is known.
        for c in self.g["cards"].values():
            if len(c["color"])>1:
                c["color"]=""
        free=[c for c in self.g["cards"].values() if c["kind"]=="normal" and len(c["color"])==1 and "Land" not in c["tags"]]
        for n,c in enumerate(free[-6:]):
            c.update(color="WU" if n<4 else "BR",name=f"Gold {n//2}")
        for n,c in enumerate(free[:3]):
            c.update(color="",name=f"Tome of Tests {n}",tags=["Artefakt"])

    def do(self,action,**data):
        return act(self.g,self.ids[0],False,dict(action=action,**data))

    def card(self,color):
        i=next(i for i,c in inventory(self.g).items() if c["kind"]=="normal" and c["color"]==color and "Land" not in c["tags"])
        game.gain(self.g,self.p,[i])
        return i

    def test_brew(self):
        g,p=self.g,self.p
        w,w2,u,r=self.card("W"),self.card("W"),self.card("U"),self.card("R")
        self.assertIn("B",view(g,self.ids[0],False)["alive"])
        with self.assertRaises(ValueError):
            self.do("brew",cards=[w,u])             # not in Urborg
        p["loc"]="B"
        v=view(g,self.ids[0],False)["cauldron"]
        self.assertEqual((set(v["cards"]),v["recipes"],v["used"]),({w,w2,u,r},["BR","WU"],False))
        tome=next(i for i,c in inventory(g).items() if c["name"].startswith("Tome"))
        game.gain(g,p,[tome])
        self.assertIn(tome,view(g,self.ids[0],False)["cauldron"]["cards"])      # she looks at it and declines
        for bad in ([w,w2],[w],[w,w],[w,r],[w,tome],[w,u,r],"WU",None):
            with self.assertRaises(ValueError):
                self.do("brew",cards=bad)
        self.assertEqual(len(p["cards"]),5)
        ap=p["ap"]
        self.do("brew",cards=[u,w])
        self.assertIsNone(p["offer"])               # one card, no choice
        self.assertEqual((p["cards"][:-1],p["ap"]),([w2,r,tome],ap))
        self.assertEqual(g["cards"][p["cards"][-1]]["color"],"WU")
        self.assertIn(w,inventory(g))
        self.assertNotIn("B",view(g,self.ids[0],False)["alive"])
        with self.assertRaises(ValueError):
            self.do("brew",cards=[w2,self.card("U")])

    def test_rarity_of_the_brew(self):
        g,p=self.g,self.p
        p["loc"]="B"
        gold=[c for c in g["cards"].values() if c["color"]=="WU"]
        for a,b,left,expected in (("common","common",("common","rare"),"common"),("uncommon","rare",("common","rare"),"rare"),
                                  ("common","rare",("common","rare"),"common"),("rare","rare",("common",),"common"),("common","common",("rare",),"rare")):
            p.update(cards=[],flags=[])
            for n,c in enumerate(gold):
                c["rarity"]=left[n%len(left)]
            w,u=self.card("W"),self.card("U")
            g["cards"][w]["rarity"],g["cards"][u]["rarity"]=a,b
            self.do("brew",cards=[w,u])
            self.assertEqual(g["cards"][p["cards"][-1]]["rarity"],expected)

    def test_special_cards_stay_out_of_the_cauldron(self):
        w=self.card("W")
        self.g["cards"][w]["special"]=True
        self.p["loc"]="B"
        self.assertEqual(view(self.g,self.ids[0],False)["cauldron"]["cards"],[])

    def test_runes(self):
        g,p=self.g,self.p
        with self.assertRaises(ValueError):
            self.do("runes")
        p.update(loc="U",hints=0,coins=0)
        self.do("runes")
        p["runes"].update(seq=p["runes"]["seq"][:8])        # a journey begun with the shorter game
        for n in range(3,11):
            v=view(g,self.ids[0],False)
            self.assertEqual((v["circle"]["n"],len(v["circle"]["seq"])),(n,n))
            self.assertNotIn("runes",v["p"])        # the rest of the sequence stays secret
            self.assertFalse(any(a==b for a,b in zip(v["circle"]["seq"],v["circle"]["seq"][1:])))
            self.do("runes",guess=v["circle"]["seq"])
            self.assertEqual((p["hints"],p["coins"]),(1,0))
            self.assertEqual(len(p["cards"]),sum(n>=k for k in (4,6,8,10)))
        self.assertIsNone(p["offer"])
        cards=[g["cards"][i] for i in p["cards"]]
        book=cards.pop(2)
        self.assertIn("Tome",book["name"])
        self.assertTrue(all("U" in c["color"] and {"Counterspell","Card Draw"}&set(c["tags"]) for c in cards))
        self.assertEqual(len({c["name"] for c in cards}),3)
        with self.assertRaises(ValueError):
            self.do("runes",guess="W")
        self.assertNotIn("U",view(g,self.ids[0],False)["alive"])

    def test_wrong_rune_ends_it(self):
        p=self.p
        p["loc"]="U"
        self.do("runes")
        for bad in ("",None,"WUBRG",["W"]):
            with self.assertRaises(ValueError):
                self.do("runes",guess=bad)
        right=p["runes"]["seq"][0]
        self.do("runes",guess=next(c for c in "WUBRG" if c!=right))
        self.assertTrue(p["runes"]["over"])
        self.assertEqual(view(self.g,self.ids[0],False)["circle"]["seq"],"")
        start(self.g)
        self.assertIsNone(p["runes"])

class Race(unittest.TestCase):
    """Grenzo's goblin race between the journey and the whirl of time."""
    def setUp(self):
        game.TRAVEL=game.WARP=0
        random.seed(3)
        self.now=1000.0
        self.clock=unittest.mock.patch("race.time.time",lambda:self.now)
        self.clock.start()
        self.addCleanup(self.clock.stop)
        self.g=g=new()
        self.ids=[join(g,dict(name=str(i),loc="R")) for i in range(3)]
        start(g)

    def do(self,action,n=0,**data):
        return act(self.g,self.ids[n],n==0,dict(action=action,**data))

    def run_race(self,bets,scores,winner=None):
        """From the bets to the result; `winner` overrules chance."""
        g=self.g
        close_travel(g)
        for n,b in enumerate(bets):
            self.do("bet",n,runner=b)
        self.now=g["race"]["go"]+1
        for n,x in scores.items():
            self.do("cheer",n,score=x)
        self.now=g["race"]["go"]+race.CHEER+race.GRACE
        tick(g)
        if winner is not None:
            g["race"]["order"]=[winner]+[n for n in range(4) if n!=winner]
        self.now=g["race"]["go"]+race.RUN+2
        tick(g)

    def test_talk_in_shiv_names_the_favourite_by_looks(self):
        g=self.g
        tips=view(g,self.ids[0],False)["grenzo"]
        self.assertEqual(len(tips),1)
        said=[m for m in sorted(race.MARK,key=tips[0].find) if m in tips[0]]
        self.assertEqual((len(said),said[-1]),(2,race.MARK[g["race"]["fav"]]))      # the winner always comes last
        self.assertNotIn("race",view(g,self.ids[0],False))
        g["players"][self.ids[0]]["loc"]="G"
        self.assertNotIn("grenzo",view(g,self.ids[0],False))

    def test_poison_cabinet(self):
        g=self.g
        self.do("take",key="grenzo")
        o=g["players"][self.ids[0]]["offer"]
        self.assertEqual(len(o["ids"]),2)
        for i in o["ids"]:
            self.assertIn("Spotremoval",g["cards"][i]["tags"])
            self.assertIn(g["cards"][i]["color"],("R","B"))
        self.do("pick",id=o["id"],ids=o["ids"][:1])
        self.assertNotIn("grenzo",[q["key"] for q in quests(g,g["players"][self.ids[0]],inventory(g))])

    def test_bets_pay_and_the_best_drummer_gets_grenzo(self):
        g=self.g
        for i in self.ids:
            g["players"][i]["coins"]=2
        self.run_race([1,1,2],{0:.4,1:.9,2:1},winner=1)
        self.assertEqual([g["players"][i]["coins"] for i in self.ids],[4,4,1])
        names=lambda n:[g["cards"][i]["name"] for i in g["players"][self.ids[n]]["cards"]]
        self.assertEqual((names(0),names(1),names(2)),([],["Grenzo, Dungeon Warden"],[]))
        self.now+=race.SHOW
        tick(g)
        self.assertEqual(g["stage"],"Karussell")

    def test_without_treasure_only_honour(self):
        g=self.g
        for i in self.ids:
            g["players"][i]["coins"]=0
        self.run_race([1,-1,2],{0:1},winner=1)
        self.assertEqual([g["players"][i]["coins"] for i in self.ids],[0,0,0])
        self.assertNotIn("grenzo",g["honors"])

    def test_unwon_prize_stays_in_the_pot(self):
        g=self.g
        g["cards"]["TROMMEL"]=dict(next(c for c in g["cards"].values() if c["kind"]=="quest"),name="Goblin War Drums")
        self.run_race([1,1,1],{},winner=2)
        race.skip(g); start_round(g,2)
        for i in self.ids:
            g["players"][i]["coins"]=1
        self.run_race([1,2,2],{0:.1},winner=1)
        got=sorted(g["cards"][i]["name"] for i in g["players"][self.ids[0]]["cards"])
        self.assertEqual(got,["Goblin War Drums","Grenzo, Dungeon Warden"])

    def test_last_race_has_no_winner(self):
        g=self.g
        start_round(g,3)
        close_travel(g)
        v=view(g,self.ids[0],False)["race"]
        self.assertEqual((v["mystery"],v["blast"],v["prize"]),(True,False,[]))
        for n in range(3):
            self.do("bet",n,runner=0)
        self.now=g["race"]["go"]+race.CHEER+race.GRACE
        tick(g)
        self.assertTrue(view(g,self.ids[0],False)["race"]["blast"])
        self.now=g["race"]["go"]+race.RUN+2
        tick(g)
        self.assertEqual((g["race"]["won"],g["honors"]),([],{}))

    def test_nothing_leaks_and_rules_hold(self):
        g=self.g
        close_travel(g)
        with self.assertRaises(ValueError):
            self.do("cheer",score=1)
        self.do("bet",runner=3)
        other=view(g,self.ids[1],False)["race"]
        self.assertEqual((other["bets"],other["paid"],other["placed"]),({},[],[self.ids[0]]))
        with self.assertRaises(ValueError):
            self.do("bet",runner=2)
        with self.assertRaises(ValueError):
            self.do("bet",1,runner=9)
        self.assertIsNone(g["race"]["go"])
        self.now+=race.BET          # the third one sleeps
        tick(g)
        self.assertEqual(g["race"]["go"],self.now+race.LEAD)
        self.now=g["race"]["go"]+1
        self.do("cheer",score=.5)
        with self.assertRaises(ValueError):
            self.do("cheer",score=1)
        v=view(g,self.ids[0],False)["race"]
        self.assertEqual((v["fav"],v["order"],v["score"]),(None,None,{}))

    def test_odds(self):
        r=dict(fav=0,bets={},score={})
        self.assertAlmostEqual(race.odds(r)[0],2/3)
        r=dict(fav=0,bets=dict(a=0,b=1,c=1),score=dict(a=.7,b=1,c=.4))      # equal averages of the fans
        good,bad=race.odds(r)[:2]
        self.assertAlmostEqual(good/bad,6)
        r["score"]=dict(a=0,b=1,c=1)
        self.assertTrue(.55<race.odds(r)[0]<2/3)

    def test_skipping_returns_the_stakes(self):
        g=self.g
        close_travel(g)
        coins=g["players"][self.ids[0]]["coins"]
        self.do("bet",runner=1)
        self.do("next",stage="Rennen")
        self.assertEqual((g["stage"],g["players"][self.ids[0]]["coins"]),("Karussell",coins))

    def test_older_room_goes_straight_to_the_whirl(self):
        self.g["race"]=None
        close_travel(self.g)
        self.assertEqual(self.g["stage"],"Karussell")

def start_round(g,n):
    g["round"]=n
    g["stage"]="Swiss"
    start(g)

class Whirl(unittest.TestCase):
    """Teferi's whirl of time."""
    def table(self,lands,real=False):
        random.seed(5)
        self.now=time.time()
        g=self.g=new(binder=demo())
        self.ids=[join(g,dict(name=str(i),loc="G")) for i in range(len(lands))]
        if real:
            for i,c in list(g["cards"].items())[:12]:
                c.update(kind="carousel",name="Land "+i,tags=["Land"])
        start(g)
        for i,n in zip(self.ids,lands):
            g["players"][i]["lands"]["G"]=n
        close_travel(g)
        game.race.skip(g)
        return g

    def later(self,g,seconds):
        """Move the clock of the running whirl forward."""
        for x in g["carousel"]["groups"]:
            x["at"]=[t-seconds for t in x["at"]]
            x["done"]=x["done"] and x["done"]-seconds

    def lands(self,i):
        return game.carousel.owned(self.g,self.g["players"][i])

    def test_order_and_choice(self):
        g=self.table([5,1,3,9])
        self.assertEqual(g["stage"],"Karussell")
        group=g["carousel"]["groups"][0]
        self.assertEqual(group["waves"],[[self.ids[1],self.ids[2]],[self.ids[0],self.ids[3]]])
        self.assertEqual(len(group["items"]),5)
        kinds=[x["id"].startswith("land-") for x in group["items"]]
        self.assertEqual((sum(kinds),len(kinds)-sum(kinds)),(3,2))
        self.assertFalse(set(x["id"] for x in group["items"]) & set(inventory(g)))
        first=group["items"][0]["id"]
        with self.assertRaises(ValueError):
            act(g,self.ids[1],False,dict(action="recall",card=first))    # still looking
        self.later(g,6)
        with self.assertRaises(ValueError):
            act(g,self.ids[0],False,dict(action="recall",card=first))    # second pair
        act(g,self.ids[1],False,dict(action="recall",card=first))
        with self.assertRaises(ValueError):
            act(g,self.ids[2],False,dict(action="recall",card=first))    # taken
        with self.assertRaises(ValueError):
            act(g,self.ids[1],False,dict(action="recall",card=group["items"][1]["id"]))
        self.assertEqual(self.lands(self.ids[1]),2)
        act(g,self.ids[2],False,dict(action="recall",card=group["items"][1]["id"]))
        self.assertLessEqual(group["at"][1],time.time())                 # nobody waits longer than necessary

    def test_time_runs_out(self):
        g=self.table([5,1,3,9,9])
        self.assertFalse(tick(g))
        self.later(g,60)
        self.assertTrue(tick(g))
        self.assertEqual([self.lands(i) for i in self.ids],[6,2,4,10,10])
        self.later(g,5)
        self.assertTrue(tick(g))
        weak,better=g["carousel"]["groups"]
        self.assertEqual((weak["waves"],len(weak["items"])),([[self.ids[1]]],2))
        self.assertTrue(all(g["cards"][x["id"]]["kind"]=="carousel" for x in weak["items"]))
        self.assertEqual(len(better["items"]),5)
        self.assertTrue(all("Land" not in g["cards"][x["id"]]["tags"] for x in better["items"]))
        self.assertEqual(len(view(g,self.ids[0],False)["carousel"]["groups"]),1)
        self.assertEqual(len(view(g,None,True)["carousel"]["groups"]),2)
        for _ in range(2):
            self.later(g,60)
            tick(g)
        self.assertEqual((g["stage"],g["carousel"]),("Deckbau",None))
        self.assertEqual(self.lands(self.ids[1]),3)

    def test_nobody_behind(self):
        g=self.table([2,2,2])
        self.later(g,60)
        tick(g)
        self.later(g,5)
        tick(g)
        self.assertEqual(g["stage"],"Deckbau")

    def test_game_master_moves_on(self):
        for count in range(1,9):
            g=self.table(list(range(count)))
            act(g,None,True,dict(action="next",stage="Karussell"))
            self.assertEqual(g["stage"],"Deckbau")
            self.assertTrue(all(self.lands(i)>n for n,i in enumerate(self.ids)))
            owned=[x for p in g["players"].values() for x in p["cards"]]
            self.assertEqual(len(owned),len(set(owned)))

    def test_real_lands_replace_placeholders(self):
        g=self.table([1,2,3,4],real=True)
        self.assertFalse(any(c.get("placeholder") for c in g["cards"].values()))

    def test_warning(self):
        g=self.table([1,30])
        self.assertEqual([view(g,i,False)["landstock"]["low"] for i in self.ids],[True,False])


if __name__=="__main__":unittest.main()
