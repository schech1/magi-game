import random
import unittest
import sqlite3
import time
from game import *
import game
import server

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
        self.do("peek",key="expeditionG")
        view2=view(self.g,self.ids[1],False)
        self.assertEqual(view2["cards"],{})
        self.assertNotIn("offer",view2["players"][self.ids[0]])
        self.assertNotIn("p",view(self.g,None,False))
        o=self.p["offer"]
        self.assertTrue(all(i not in inventory(self.g) for i in o["ids"]))
        self.do("take",id=o["id"])
        self.assertEqual(self.p["cards"],[])
        self.do("pick",id=o["id"],ids=o["ids"][:o["take"]])
        self.assertEqual(self.p["cards"],o["ids"][:o["take"]])
        self.assertEqual(self.p["hints"],1)
        self.assertNotIn("pocket",next(iter(view(self.g,self.ids[0],False)["cards"].values())))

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
        self.assertEqual(self.p["lands"]["G"],5)
        with self.assertRaises(ValueError):
            self.do("take",key="erkundeG")
        keys=[q["key"] for q in quests(self.g,self.p,inventory(self.g))]
        self.assertEqual(keys,["streifG","expeditionG"])

    def test_fewer_cards_give_a_clue(self):
        self.do("take",key="streifG")
        o=self.p["offer"]
        coins,hints=self.p["coins"],self.p["hints"]
        self.do("pick",id=o["id"],ids=[])
        self.assertEqual((self.p["coins"],self.p["hints"]),(coins,hints+1))   # one clue per quest, however many left
        self.assertEqual(self.p["cards"],[])

    def test_koilos_pays_treasure(self):
        self.p["loc"]="X"
        self.do("take",key="koilos")
        o=self.p["offer"]
        coins,hints=self.p["coins"],self.p["hints"]
        self.do("pick",id=o["id"],ids=o["ids"][:o["take"]-1])
        self.assertEqual((self.p["coins"],self.p["hints"]),(coins+1,hints))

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
        self.assertEqual(sorted(routes(self.g,"W")),["G","H","S","U","V"])

    def test_clue_cap(self):
        p=self.p
        p["hints"]=CLUE_CAP-1
        self.do("move",dest="R")
        self.do("move",dest="B")
        self.assertEqual(p["hints"],CLUE_CAP)
        with self.assertRaises(ValueError):
            self.do("scout")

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
        self.assertEqual(self.p["ap"],other["ap"]+1)
        self.assertFalse(self.p["rested"])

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
        self.assertEqual(len(g["bazaar"]),6)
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
        self.assertEqual(keys,["feilschen","handelsposten"])
        self.do("take",key="handelsposten")
        self.assertEqual(g["cards"][self.p["offer"]["ids"][0]]["name"],"Trading Post")
        self.claim()
        self.assertNotIn("handelsposten",[q["key"] for q in quests(g,g["players"][self.ids[1]],inventory(g))])
        old=set(g["bazaar"])
        g["stage"]="Swiss"; g["round"]=2
        start(g)
        self.assertEqual(len(g["bazaar"]),6)
        self.assertFalse(old & set(g["bazaar"]) - set(inventory(g)))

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
        self.do("board",dest="V")
        self.assertEqual(self.p["loc"],"V")
        self.assertEqual(ship["loc"],"V")
        with self.assertRaises(ValueError):
            self.do("board",dest="G")
        norin=self.g["npcs"]["norin"]
        norin["loc"]="X"
        hints=self.p["hints"]
        self.do("move",dest="H")
        self.do("move",dest="X")
        self.assertNotEqual(norin["loc"],"X")
        self.assertEqual(self.p["hints"],hints+3)   # two new places and Norin's lost note

    def test_lands(self):
        p=self.p
        for expected in [3,2,1]:
            self.assertEqual(bonus(self.g,p),expected)
            self.do("take",key="streifG")
            self.claim()
        self.assertEqual(p["lands"]["G"],6)
        start(self.g)
        p["lands"]["W"]=6
        for expected in [3,2,1]:
            self.assertEqual(bonus(self.g,p),expected)
            p["counts"]["G"]=p["counts"].get("G",0)+1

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
        self.do("send",player=self.ids[0],card=i)
        self.do("trade",player=self.ids[1],card=i,price=1)
        self.do("accept",1,id=self.g["trades"][0]["id"])
        self.assertNotIn(i,inventory(self.g))
        self.assertIn(i,self.g["players"][self.ids[1]]["cards"])

    def test_reserve_and_return(self):
        self.do("take",key="streifG")
        self.claim()
        key=self.p["cards"][0]
        self.do("send",player=self.ids[0],card=key)
        self.do("remove",player=self.ids[0],card=key)
        self.assertNotIn(key,inventory(self.g))
        self.do("returned",card=key)
        self.assertIn(key,inventory(self.g))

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
            self.assertTrue(o["paid"])
            data.update(action="pick",id=o["id"],ids=o["ids"][:o["take"]],nonce=code())
            v=server.request(con,data)
            self.assertEqual(len(v["p"]["cards"]),o["take"])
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
        self.assertTrue(all(c["img"].startswith("/img/") and c["rarity"] and c["set"] for c in cards))
        self.assertTrue(all(t in ROLES+["Kreatur","Land","Artefakt"] for c in cards for t in c["tags"]))
        research=next(c for c in cards if c["name"]=="Compulsive Research")
        self.assertNotIn("Discard",research["tags"])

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
        self.assertTrue(set(offered[1:])<=set(inventory(g)))

    def test_special_quests_hidden_without_cards(self):
        p=self.g["players"][self.ids[0]]
        p["loc"]="S"
        self.assertNotIn("wurzeln",[q["key"] for q in quests(self.g,p,inventory(self.g))])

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
        g["quests"].append({**QUEST_DEFAULTS,"key":"hidden","loc":"G","title":"Versteckt","kind":"cards",
                            "cost":1,"show":3,"take":2,"price_hints":2})
        self.do("take",key="streifG")
        o=p["offer"]
        self.do("pick",id=o["id"],ids=o["ids"][:o["take"]-1])  # leave one card: +1 clue, still 1 short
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
        self.assertTrue(o["paid"] and o["take"]==1 and o["ids"])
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

if __name__=="__main__":unittest.main()
