# Architektur

Die installierte Version nutzt die auf dem LAN-Host vorhandene Python-Standardbibliothek, SQLite und direkt ausgeliefertes JavaScript. Der Browser fragt den Stand alle 1,8 Sekunden ab. Das erspart für den ersten Test Node-Laufzeit, Build und Container auf dem Zielgerät.

| Modul | Aufgabe | Einstieg |
|---|---|---|
| server.py | Statische Dateien, JSON-Befehle, Transaktion, Zugang | request, Handler |
| game.py | Phasen, Rechte, Quests, Gerüchte, Schwarzmarkt, Gilde, Handel | act, explore, special, view |
| world.py | Orte, Ring der Regionen, Rollen, Standardquests und Ziehungen | inventory, reward, ley, routes |
| cards.py | Kartendatenbank cards.sqlite3: Import, Scryfall-Daten, Rollen, Bilder | import, collection |
| relics.py | Mangara, Tocasias Ausgrabung, graue Orte | peace, dig, prepare, alive |
| minigames.py | Agathas Kessel, Runen der Akademie | brew, runes, lesson |
| carousel.py | Teferis Zeitstrudel | begin, pick, tick, show |
| sphinx.py | Fragen der Rätselsphinx und ihre richtigen Antworten | ask, about_players, about_cards |
| placeholders.json | Platzhalter der Gilde und Preis der Sphinx | game.placeholders |
| tournament.py | Paarung, Punkte, Finale und Ergebnis | draw, standings, advance |
| public | Browser und Pixelgrafik | [Client](../public/README.md) |

POST /api nutzt action, room, token und nonce. create erstellt einen Raum, join einen Platz, state liefert die rollenbezogene Sicht. Ein unveränderter Revisionsstand liefert nur same. Das Zugangstoken bleibt im Browser und wird serverseitig gehasht. Fernseher verwenden ein frisches Zuschauerprofil.

Die Tabelle rooms speichert pro Code ein JSON-Dokument. commands verhindert die erneute Verarbeitung derselben Anfrage. Eine Prozesssperre serialisiert Zustandsänderungen vor dem SQLite-Commit. Nur eine Serverinstanz pro Datei betreiben. Ein Fehler verwirft den veränderten Zustand. Timer werden beim nächsten Zugriff ausgewertet.

Kartenbilder liefert `/img/<Scryfall-ID>.jpg` aus data/images, sonst per Weiterleitung von Scryfall. Funken heißen im Code `ap`, Hinweise `hints`, Treasure `coins`.

Geheimes bleibt auf dem Server: Die Antworten der Sphinx und der Besitz anderer Spieler stehen nicht in `view`.

Alte Räume ergänzt `game.upgrade` beim Laden, neue Spielerfelder dort eintragen. Neue Rollen gehören ans Ende von ROLES in world.py, dazu in die Regeln in cards.py, die Rollenliste in app.js und die Wünsche des Schwarzmarkts (`wishes`) in scene.js. Eigene Quests laufen über configure und quests. Die [Tests](testprotokoll.md) prüfen zentrale Invarianten.
