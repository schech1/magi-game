"""Run with python3 server.py. Only public/ is served."""
import hashlib
import json
import mimetypes
import os
from pathlib import Path
import secrets
import sqlite3
import re
import time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import threading
from urllib.parse import urlsplit
import cards
import game
from world import code, require

ROOT=Path(__file__).parent
DATA=Path(os.environ.get("GAME_DATA", ROOT/"data"))
DATA.mkdir(exist_ok=True)
DB=DATA/"game.sqlite3"
LOCK=threading.Lock()

def database():
    con=sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS rooms(code TEXT PRIMARY KEY, body TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS commands(room TEXT, id TEXT, PRIMARY KEY(room,id))")
    return con

def request(con,d):
    action=d["action"]
    key=d.get("room","").upper()
    token=d.get("token","")
    require(20<=len(token)<=100,"Zugang fehlt.")
    secret=hashlib.sha256(token.encode()).hexdigest()
    nonce=d.get("nonce")
    if action=="create":
        existing=con.execute("SELECT room FROM commands WHERE id=?",(secret,)).fetchone()
        if existing:
            key=existing[0]
            action="state"
        else:
            key="".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(5))
            g=game.new(str(d.get("title",""))[:48])
            g.update(owner=secret,keys={})
            con.execute("INSERT INTO commands VALUES(?,?)",(key,secret))
            con.execute("INSERT INTO rooms VALUES(?,?)",(key,""))
    if action!="create":
        row=con.execute("SELECT body FROM rooms WHERE code=?",(key,)).fetchone()
        require(row,"Raum nicht gefunden.")
        g=json.loads(row[0])
    upgraded=action!="create" and game.upgrade(g)
    admin=g["owner"]==secret
    me=g["keys"].get(secret)
    changed=game.tick(g) or upgraded
    msg=""
    if action!="state":
        require(nonce and len(nonce)<100,"Anfrage fehlt.")
        rid=hashlib.sha256((secret+nonce).encode()).hexdigest()
        if not con.execute("SELECT 1 FROM commands WHERE room=? AND id=?",(key,rid)).fetchone():
            if action=="join":
                if not me:
                    me=game.join(g,d)
                    g["keys"][secret]=me
            elif action!="create":
                require(me or admin,"Bitte beitreten.")
                msg=game.act(g,me,admin,d)
            con.execute("INSERT INTO commands VALUES(?,?)",(key,rid))
            changed=True
    if changed:
        g["rev"]+=1
        con.execute("UPDATE rooms SET body=? WHERE code=?",(json.dumps(g,ensure_ascii=False),key))
    if action=="state" and d.get("rev")==g["rev"]:
        return {"same":True}
    return dict(room=key,msg=msg,**game.view(g,me,admin))

class GameServer(ThreadingHTTPServer):
    request_queue_size = 64

class Handler(BaseHTTPRequestHandler):
    timeout = 15
    def send(self,data,typ="application/json",status=200,cache="no-store",location=""):
        if not isinstance(data,bytes):
            data=json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type",typ)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control",cache)
        if location:
            self.send_header("Location",location)
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://cards.scryfall.io; connect-src 'self' https://api.scryfall.com; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path=urlsplit(self.path).path
        if path=="/":
            path="/index.html"
        scan=re.fullmatch(r"/img/([0-9a-f-]{36})\.jpg",path)
        if scan:
            # Card scans come from the local cache, otherwise straight from Scryfall.
            local=DATA/"images"/(scan[1]+".jpg")
            if local.is_file():
                self.send(local.read_bytes(),"image/jpeg",cache="public, max-age=604800")
            elif url:=cards.image_url(scan[1]):
                self.send(b"","text/plain",302,cache="public, max-age=3600",location=url)
            else:
                self.send({},status=404)
            return
        if "/" in path[1:] or not (ROOT/"public"/path[1:]).is_file():
            self.send({},status=404)
            return
        self.send((ROOT/"public"/path[1:]).read_bytes(),mimetypes.guess_type(path)[0] or "application/octet-stream")

    def do_POST(self):
        try:
            require(self.path=="/api" and self.headers.get("Content-Type")=="application/json","Unbekannte Anfrage.")
            length=int(self.headers["Content-Length"])
            require(0<length<1500000,"Ungültige Größe.")
            d=json.loads(self.rfile.read(length))
            with LOCK:
                con=database()
                try:
                    with con:
                        response=request(con,d)
                finally:
                    con.close()
            self.send(response)
        except (ValueError,TypeError,KeyError,StopIteration,AttributeError,IndexError) as e:
            self.send({"error":str(e) if type(e)==ValueError else "Eingaben oder Spielstand prüfen."},status=400)

    def log_message(self,*args):
        pass

if __name__=="__main__":
    host=os.environ.get("GAME_HOST","127.0.0.1")
    port=int(os.environ.get("GAME_PORT",8787))
    print("Serving",host,port,flush=True)
    GameServer((host,port),Handler).serve_forever()

