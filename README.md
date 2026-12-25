# Funkenreise · Ein Planeswalker-Abenteuer

[Kurzregeln](docs/kurzregeln.md) · [Regelbuch](docs/spielregeln.md) · [Spielelemente](docs/spielelemente/README.md)

Eine spielbare Testfassung für einen Tisch mit bis zu acht Spielern. In der App reist ihr durch Dominaria, sammelt und tauscht Karten. Gespielt wird auf Papier. Die Karten stammen aus der eigenen Sammlung in `cards.sqlite3`, ohne sie springt ein Demo-Binder ein.

## In fünf Minuten ausprobieren

1. Am Laptop „Neue Reise“ wählen und einen Namen vergeben. Unter Regeln, Quests & Orte und Kartenpool die Reise vorbereiten.
2. Alle Spieler, auch die Spielleitung, scannen den QR-Code mit dem Handy und setzen sich ans Feuer. Dann „Aufbruch!“.
3. „Erkunde Llanowar“ annehmen und mit „Belohnung annehmen“ bestätigen. Das Kartensymbol oben öffnet das Inventar. Tippt auf einen Ort, um dorthin zu gehen. Blättert mit den Pfeilen oder wischt über den Dialog.
4. Die Leitung startet über das Menü oben rechts den Endspurt oder beendet die Etappe, gibt die Karten aus, lost das Turnier aus und ermittelt den Sieger.

Die Spielleitung hängt am Browserprofil. Raumcode aufbewahren und Website-Daten behalten. Ein neuer Tab im gleichen Profil teilt denselben Platz. Ein anderes Gerät oder ein eigenes Browserprofil hat einen eigenen Platz.

## Dokumentation

- [Spielleitung](docs/spielleitung.md), [Regeln](docs/spielregeln.md), [Kurzregeln](docs/kurzregeln.md), [Spielelemente](docs/spielelemente/README.md)
- [Kartenimport](docs/kartenimport.md), [Editor](docs/editor.md), [Balancing](docs/balancing.md), [Kartenbox](docs/kartenbox.md)
- [Architektur](docs/architektur.md), [Serverbetrieb](docs/betrieb.md), [Tests und Grenzen](docs/testprotokoll.md)
- [Bauprompt mit dem Zielumfang](docs/Bauprompt.md), [Übergabe](HANDOVER.md)

Regelblätter als PDF erzeugt `python3 docs/print_rules.py` (braucht ReportLab) in output/pdf.

## Lokal starten

Python 3.11 oder neuer mit SQLite genügt für den Betrieb. Starte im Projektordner `python3 server.py`, unter Windows `py server.py`, und öffne [localhost](http://127.0.0.1:8787/). Mit GAME_PORT, GAME_DATA und GAME_HOST lassen sich Port, Datenordner und Bindeadresse setzen. Die Spielstände liegen standardmäßig in data/game.sqlite3.

`python3 cards.py images` lädt die Kartenbilder einmalig in den Datenordner. Ohne sie kommen sie bei Bedarf von Scryfall. Damit Handys im selben WLAN mitspielen können, GAME_HOST auf 0.0.0.0 setzen.

`python3 -m unittest -v` prüft die Regeln. Auf einem laufenden Testserver erzeugt `python3 tabletest.py` einen eigenen Demoraum mit acht Teilnehmern. Der Browsertest `node playtest.cjs` (zuerst `npm ci`) ist noch nicht an die aktuelle Oberfläche angepasst. Setze CHROME bei abweichendem Chrome-Pfad und TEST_URL für einen anderen Server.

Der LAN-Betrieb ist auf ein vertrauenswürdiges lokales Netz ausgelegt. Die aktuelle HTTP-Adresse liefert keine installierbare PWA auf fremden Handys. Unter HTTPS oder localhost sind Manifest, Service Worker und eine gespeicherte Poolansicht vorhanden.
