# Funkenreise · Ein Planeswalker-Abenteuer

[Spiel im LAN öffnen](http://192.168.1.249:8787/) · [Tischhilfe](output/pdf/Tischhilfe.pdf) · [Regelbuch](output/pdf/Spielregeln.pdf)

Eine spielbare Testfassung für einen Tisch mit bis zu acht Spielern. In der App sammelt und handelt ihr Karten. Gespielt wird auf Papier. Der fiktive Binder eignet sich zum Ausprobieren der Abläufe. Für echte Duelle mit erspielten Karten importiert ihr eure Sammlung vor dem Start.

## In fünf Minuten ausprobieren

1. Am Laptop „Neues Abenteuer“ wählen und einen Namen vergeben. Unter Regeln, Quests & Orte und Kartenpool das Abenteuer vorbereiten.
2. Alle Spieler, auch die Spielleitung, scannen den QR-Code mit dem Handy und setzen sich ans Feuer. Dann „Aufbruch!“.
3. „Erkunde Llanowar“ annehmen und mit „Belohnung annehmen“ bestätigen. Das Kartensymbol oben öffnet das Inventar. Tippt auf einen Ort zum Reisen. Blättert mit den Pfeilen oder wischt über den Dialog.
4. Die Leitung beendet über das Menü oben rechts die Reise, lost das Turnier aus und ermittelt den Sieger.

Die Spielleitung hängt am Browserprofil. Raumcode aufbewahren und Website-Daten behalten. Ein neuer Tab im gleichen Profil teilt denselben Platz. Ein anderes Gerät oder ein eigenes Browserprofil hat einen eigenen Platz.

## Branch feature/nebelpfad-snes

Der Browser lädt das neue Titelbild und die illustrierte Karte aus dem Ordner public. [Bildprompts](docs/bildprompts.md) und die Lizenzdateien der lokalen Schriften liegen im Projekt. Die SNES-Fassung läuft auf dem bisherigen Port 8787. Für Updates gilt deploy/install.sh. Der getrennte Vorschaudienst auf Port 8788 ist deaktiviert.

## Dokumentation

- [Spielleitung](docs/spielleitung.md), [Regeln](docs/spielregeln.md), [Kurzregeln](docs/kurzregeln.md), [Spielelemente](docs/spielelemente/README.md)
- [Binderimport](docs/kartenimport.md), [Editor](docs/editor.md), [Balancing](docs/balancing.md)
- [Architektur](docs/architektur.md), [Serverbetrieb](docs/betrieb.md), [Tests und Grenzen](docs/testprotokoll.md)
- [Bauprompt mit dem Zielumfang](docs/Bauprompt.md), [Übergabe](HANDOVER.md)

## Lokal starten

Python 3.11 oder neuer mit SQLite genügt für den Betrieb. Starte im Projektordner `python3 server.py` und öffne [localhost](http://127.0.0.1:8787/). Mit GAME_PORT, GAME_DATA und GAME_HOST lassen sich Port, Datenordner und Bindeadresse setzen. Die Spielstände liegen standardmäßig in data/game.sqlite3.

`python3 -m unittest -v` prüft die Regeln. Auf einem laufenden Testserver erzeugt `python3 tabletest.py` einen eigenen Demoraum mit acht Teilnehmern. Für den Browsertest zuerst `npm ci`, dann `node playtest.cjs`. Setze CHROME bei abweichendem Chrome-Pfad und TEST_URL für einen anderen Server.

Der LAN-Betrieb ist auf ein vertrauenswürdiges lokales Netz ausgelegt. Die aktuelle HTTP-Adresse liefert keine installierbare PWA auf fremden Handys. Unter HTTPS oder localhost sind Manifest, Service Worker und eine gespeicherte Poolansicht vorhanden.
