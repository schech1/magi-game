# Architektur

Die installierte Version nutzt die auf dem LAN-Host vorhandene Python-Standardbibliothek, SQLite und direkt ausgeliefertes JavaScript. Der Browser fragt den Stand alle 1,8 Sekunden ab. Das erspart für den ersten Test Node-Laufzeit, Build und Container auf dem Zielgerät.

| Modul | Aufgabe | Einstieg |
|---|---|---|
| server.py | Statische Dateien, JSON-Befehle, Transaktion, Zugang | request, Handler |
| game.py | Kampagne, Phasen, Rechte, Inventar, Handel und Quests | act, explore, special, view |
| world.py | Orte, Ring der Regionen, Rollen, Demoexemplare und Ziehungen | inventory, reward, ley, routes |
| cards.py | Kartendatenbank cards.sqlite3: Import, Scryfall-Daten, Rollen, Bilder | import_csv, collection |
| tournament.py | Paarung, Punkte, Finale und Ergebnis | draw, standings, advance |
| public | Browser und Pixelgrafik | [Client](../public/README.md) |

POST /api nutzt action, room, token und nonce. create erstellt einen Raum, join einen Platz, state liefert die rollenbezogene Sicht. Ein unveränderter Revisionsstand liefert nur same. Das Zugangstoken bleibt im Browser und wird serverseitig gehasht. Fernseher verwenden ein frisches Zuschauerprofil.

Die Tabelle rooms speichert pro Code ein JSON-Dokument. commands verhindert die erneute Verarbeitung derselben Anfrage. Eine Prozesssperre serialisiert Zustandsänderungen vor dem SQLite-Commit. Nur eine Serverinstanz pro Datei betreiben. Ein Fehler verwirft den veränderten Zustand. Timer werden beim nächsten Zugriff ausgewertet.

Vor einer Schemaänderung Bestand sichern und bestehende Räume migrieren. Für neue Rollen ROLES, TAGS, NPC-Titel und die Zuordnung im Client gemeinsam aktualisieren. Eigene Quests laufen über configure und quests. Die [Tests](testprotokoll.md) prüfen zentrale Invarianten.
