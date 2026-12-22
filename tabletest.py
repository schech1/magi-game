"""Exercise an isolated eight-person demo room on a running server."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import secrets
from urllib.request import Request, urlopen
from urllib.error import HTTPError

url = os.environ.get("TEST_URL","http://127.0.0.1:8787/").rstrip("/")+"/api"
tokens=[secrets.token_urlsafe(24) for i in range(9)]
room=""

def api(i,action,**kw):
    d=dict(room=room,action=action,token=tokens[i],nonce=secrets.token_urlsafe(),**kw)
    req=Request(url,json.dumps(d).encode(),headers={"Content-Type":"application/json"})
    try:
        with urlopen(req, timeout=15) as result:
            return json.load(result)
    except HTTPError as exc:
        if exc.code!=400:raise
        return json.load(exc)

def all_players(action,**kw):
    with ThreadPoolExecutor(max_workers=8) as executor:
        return list(executor.map(lambda i:api(i,action,**kw),range(1,9)))

if __name__=="__main__":
    room=api(0,"create")["room"]
    for i in range(1,9):
        assert api(i,"join",name="Demo "+str(i),loc="R")["me"]
    assert api(0,"next",stage="Lobby")["stage"]=="Reise"
    views=all_players("take",key="streifR")
    views=[api(i,"pick",id=v["p"]["offer"]["id"],ids=v["p"]["offer"]["ids"][:v["p"]["offer"]["take"]]) for i,v in zip(range(1,9),views)]
    ids=[i for v in views for i in v["p"]["cards"]]
    assert len(ids)==len(set(ids))>=8
    assert all(v["p"]["ap"]==15 for v in views)
    print("Eight players claim in parallel, distinct copies, no lost sparks")
    for n in range(3):
        assert api(0,"next",stage="Reise")["stage"]=="Rennen"
        assert all("error" not in v for v in all_players("bet",runner=n))
        whirl=api(0,"next",stage="Rennen")
        assert whirl["stage"]=="Karussell" and len(whirl["carousel"]["groups"][0]["items"])==9
        assert api(0,"next",stage="Karussell")["stage"]=="Deckbau"
        state=api(0,"next",stage="Deckbau")
        matches=[m for m in state["games"] if not m["winner"]]
        assert len(matches)==4
        for m in matches:
            api(0,"result",id=m["id"],winner=m["pair"][0],override=True)
        end=api(0,"next",stage="Swiss")
        if n<2:
            assert end["stage"]=="Reise"
            assert all(v["p"]["ap"]>=12 for v in all_players("state"))
            if n==0:
                if any(q["key"]=="kookus" for q in api(1,"state")["quests"]):
                    results=all_players("take",key="kookus")
                    assert len([r for r in results if "error" in r])==7
                    print("Round 2: exactly one legendary award")
                else:
                    print("Round 2: no legendary card in the pool, race skipped")
    assert end["winner"] and end["stage"]=="Ende"
    print("Three Swiss rounds, one winner")

