# Funkenreise · Übergabe an den nächsten Agenten

**Spielbar unter [192.168.1.249:8787](http://192.168.1.249:8787/).** Auf dem lokalen Branch `feature/nebelpfad-snes` weiterarbeiten. Der Nutzer hat ausdrücklich denselben Port für die neue Fassung verlangt. Die letzte Aufgabe war diese Übergabe. Es gibt keinen laufenden Umbau oder ausstehenden Release.

## Was dem Nutzer wichtig ist

- Auf Deutsch, kurz und konkret antworten. Die App soll sich auf dem Handy wie ein melancholisches 16-Bit-Fantasy-RPG anfühlen. Die Weltkarte, Figur und Begegnung stehen im Mittelpunkt. Wenig Text, jeweils eine Entscheidung. Keine dauerhafte Leiste voller Aktionen.
- Orte antippen, durch Aufträge wischen oder mit Pfeilen blättern. Inventar über das Kartensymbol, Spielleitung und Phasenwechsel über das Menü oben rechts. Verwaltung getrennt vom Spielfeld halten.
- Bis zu acht Spieler und eine optional mitspielende Leitung. Die App verwaltet die Reise, reale Binderexemplare und das Turnier. Die Duelle finden mit Papierkarten am Tisch statt.
- Bei längerer Arbeit den Kontext im Blick behalten und diese Datei vor einem Wechsel aktualisieren. Keine Kennwörter, Sitzungstokens oder privaten Schlüssel eintragen.

## Umbau „Funkenreise“ (18.12.2026, noch nicht auf dem LAN-Host installiert)

- Neuer Titel **Funkenreise · Ein Planeswalker-Abenteuer**. Orte aus Dominaria: Benalia, Tolarianische Akademie, Urborg, Shiv, Llanowar, Bazaar of Baghdad (Mitte), Yavimaya, Visitarium (Sphinx), Arena von Estark, Caves of Koilos (Artefakte).
- Quests sind Daten in `g["quests"]` (`world.default_quests`). Je Farbregion: „Erkunde X“ (1 Funke, drei Karten der Region, einmal pro Spieler), eine günstige Quest (1 Funke, 2 aus 4) und eine bessere (2 Funken, 3 aus 6). Dazu Bibliotheksschein in Tolaria (1 Funke, Petschaft), Yavimayas Wurzeln und Der letzte Hüter ab Runde 2. Die Spielleitung bearbeitet, löscht und ergänzt alles im Tab „Quests & Orte“. Questtexte erklären die Belohnung bewusst nicht. Gezeigt/Behalten muss später an den echten Kartenpool angepasst werden.
- Belohnungen werden nie automatisch vergeben. Der Spieler wählt und bestätigt mit „Belohnung annehmen“. Die Karten fliegen ins Inventar oben rechts.
- Standardländer: Jede Quest in einer Farbregion bringt pro Reise zusätzlich 3, dann 2, dann 1 Standardland (`game.bonus`). Mehrere gleiche Länder liegen als Stapel mit Zahl.
- Bazaar of Baghdad: Shop mit 6 Karten für je 2 Treasure, für alle gleich, neu bei jedem Reisestart (`g["bazaar"]`). Dazu „Feilschen im Basar“ (2 Funken, beliebige Karten, wiederholbar) und „Der Handelsposten“ (legendär, Trading Post).
- Caves of Koilos: „Tief in den Höhlen von Koilos“ (1 Funke, Artefakte) und die Verwertung von Karten.
- Quest-Stufen: einmalig pro Spieler violett, legendär (einmal am Tisch) gold mit Glitzern.
- Zugangsbedingungen im Quest-Editor (`cond`): N Karten einer Farbe, N Artefakte, N Länder, alle fünf Farben, als Erster am Ort (`g["firsts"]`), bestimmte Karte, N Karten einer Rolle. Eine Quest erscheint nur, wenn sie erfüllbar ist.
- Aktionspunkte heißen Funken und erscheinen als glühende Kugeln (`orbs` in app.js). Intern heißt das Feld weiter `ap`.
- Die Farbregionen liegen auf einem Ring (`world.RING`, WUBRG). Reisen zu Nachbarn ist kostenlos und dauert 10 Sekunden (`game.TRAVEL`). Weltenwandeln (`move` mit `warp`) erreicht jeden Ort in 2 Sekunden (`game.WARP`) und kostet einen Funken. In der Zeit läuft die Figur sichtbar über die Karte, auch bei den anderen Spielern, und der Server lehnt andere Aktionen mit „Du bist noch unterwegs.“ ab.
- Reisen haben kein festes Zeitlimit. Die Spielleitung startet mit `omen` den Endspurt (Dauer `g["minutes"]`), alle sehen „Das Jahr neigt sich dem Ende zu“. Die eigene Figur hat einen pulsierenden Ring und ein „Du“-Schild.
- Mitspieler leuchten auf der Karte in der Farbe, von der sie die meisten Karten haben (`game.tint`). Der eigene Ring pulsiert dezent alle 3,2 s.
- Beim Reisen läuft die eigene Figur im Dialog von Ort zu Ort. Die Lupe auf Karten ist ein Augen-Symbol; beim Spähen vergrößert ein Antippen der Karte.
- Belohnung: Man darf weniger Karten wählen als erlaubt. Liegengelassenes bringt einen Hinweis pro Quest, in Koilos ein Treasure pro Karte (`game.finish`). Hinweise sind auf sechs begrenzt (`world.CLUE_CAP`, `game.clue`). Jeder neu entdeckte Ort bringt einen Hinweis. Auswahl und Annehmen stehen oben, ein Pfeil unten rechts zeigt weiteren Inhalt an.
- Frühes Lager: Wer mit Funken übrig das Lager aufschlägt, ist `rested`: +1 Funke zu Beginn der nächsten Reise, und die Paarungsanzeige meldet „startet mit einer Karte mehr auf der Hand“ (am Tisch umzusetzen).
- Caves of Koilos auf der Weltkarte: Felsbogen mit zerbrochenem Thran-Tor, phyrexianischem Glühen, Dünen und Stacheln, nach den Artworks von Caves of Koilos (APC, DMU), Thran Portal und Portal to Phyrexia. Neu malbar mit `tools/koilos_map.py` (braucht Pillow) aus der alten `world.webp`.
- Plünderer von Koilos: erst die Belohnung wählen (1 Funke für 2 Karten, 1 Treasure oder 1 Hinweis für 1 Karte), dann die Karten als Bilder. Karten in offenen Angeboten sind ausgenommen.
- Kartenwahl (Belohnung, Koilos) schaltet nur den Rahmen der Karte um (`pickIn`, `syncCount`), es wird nichts neu gezeichnet.
- Tauschen: eigene Seite „Die Tauschbörse“ im Basar. „X ist auch hier“ öffnet den Tauschdialog mit X. Mit Petschaft erscheint oben ein Petschaft-Symbol, das alle anderen Petschaft-Träger (`sealers`) zeigt und von dort den Tauschdialog öffnet.
- Die Deckmarkierung im Inventar ist entfernt, sie hatte keine Spielwirkung.
- Die Währung heißt in der Oberfläche „Treasure“. Die Karte zeigt die kostenlosen Wege vom Standort.
- Handel aus der Ferne nur, wenn beide ein Petschaft besitzen. Ohne Petschaft nur gemeinsam im Bazaar of Baghdad. Handelsangebote laufen als animierte Bahnen zwischen zwei Figuren.
- Wandernde NPCs in `g["npcs"]` (`game.wander`): Fahrender Händler (Laden ist dort, wo er steht), Norin der Vorsichtige (flieht, wenn jemand ankommt, einmal +1 Hinweis), die Wetterlicht (einmal pro Reise kostenlos zu jedem Ort). Andere Planeswalker stehen als Figuren auf der Karte und im Ortsdialog.
- Lagerfächer sieht nur die Spielleitung. Neue Abenteuer werden nur am Laptop erstellt, mit Namen. Die Leitung spielt bei Bedarf per Handy über den QR-Code mit.
- Der Demo-Binder besteht aus echten Karten (Commons und Uncommons) aus [demo_cards.json](demo_cards.json), erzeugt mit `python3 tools/scryfall_demo.py`. Bilder kommen vom Scryfall-CDN, Handys brauchen also Internet. Beim Binder-Import sucht der Browser die Bilder per Namen über die Scryfall-API. Räume, die vor dieser Umstellung angelegt wurden, behalten die erfundenen Karten.
- Alte Räume werden beim Laden durch `game.upgrade` ergänzt. Tests: 10 Regeltests, `tabletest.py` und `playtest.cjs` bestanden lokal auf Port 8791.

## Stand und Quellen

| Stand | Bedeutung |
|---|---|
| `d699fc6` auf `main` | Ältere Oberfläche vor der Neugestaltung |
| `e91dd76` | Spielbare SNES-Oberfläche mit eigener Karte, Pixelfigur, Tonoption und Inventar |
| `f33a7c2` | Dokumentation und Tischhilfe für den endgültigen Port 8787 |

Beim Übergabecheck war der Arbeitsbaum sauber und kein Git-Remote konfiguriert. Die ausgelieferten Dateien `index.html`, `scene.js`, `app.js`, `style.css`, `art.js` und `sw.js` antworteten auf Port 8787 mit HTTP 200 und waren bytegleich mit den lokalen Fassungen.

[README](README.md) erklärt den Schnellstart. [Spielregeln](docs/spielregeln.md), [14 Spielelemente](docs/spielelemente/README.md), [Spielleitung](docs/spielleitung.md) und [Editor](docs/editor.md) beschreiben den Iststand. Der [Bauprompt](docs/Bauprompt.md) enthält den größeren Zielumfang einschließlich offener Ideen. Bei Abweichungen gelten die jüngsten Nutzerentscheidungen und der tatsächlich implementierte Stand.

## Einstieg in den Code

| Datei | Aufgabe |
|---|---|
| [server.py](server.py) | Python 3.11+, HTTP, POST /api, SQLite, Zugriff je Sitzung und Schutz vor mehrfach ausgeführten Befehlen |
| [game.py](game.py) | Phasen, Funken, Quests, Inventar, Handel und rollenabhängige Sicht in `view` |
| [world.py](world.py) | Demobinder, Wege und Ring, Kartenrollen, Ziehung, Verfügbarkeit und Ley-Linien |
| [cards.py](cards.py) | Kartendatenbank `cards.sqlite3` aus dem ManaBox-Export, Rollen, Farbidentität, Bilder ([Kartenimport](docs/kartenimport.md)) |
| [tournament.py](tournament.py) | Swiss, Freilose, Gegnerpunkte, Entscheidungsspiele und Rangliste |
| [public/app.js](public/app.js) | Abfragen alle 1,8 Sekunden, lokale Sitzung, Aktionen, Spezialorte, Turnier, Verwaltung und Editor |
| [public/scene.js](public/scene.js) | Titel, Lobby, Karte, Begegnungen, Inventar, Wischen und Menü |
| [public/art.js](public/art.js) und [style.css](public/style.css) | Sprites, Klänge, Glühwürmchen, Layout und Schriftarten. Die Karte und der Titel sind lokale WebP-Dateien. |
| [public/cast.js](public/cast.js) | Wählbare Figuren und Porträts der Questgeber |
| [public/atmosphere.js](public/atmosphere.js) und [atmosphere.css](public/atmosphere.css) | Tageslicht, Nebel, Ortsbilder, Weltenriss, Lagerfeuer, Observer-Kamera, Turnier und Siegerehrung |
| [public/life.js](public/life.js) und [modern.css](public/modern.css) | Bewegung auf der Karte und moderne Designschicht über style.css |

Der tatsächliche Stack ist Python mit SQLite und direkt ausgeliefertem JavaScript. Node wird für die Browserprüfung gebraucht. Pro Raum wird ein JSON-Spielstand gespeichert. Nur eine Serverinstanz pro Datenbank betreiben. Bei neuen Browserdateien die Offline-Liste und Versionskennung in [sw.js](public/sw.js) mitpflegen.

## Reproduzieren und testen

Im Projektordner in einem Terminal starten. Der gesonderte Datenordner hält Tests von vorhandenen Räumen getrennt.

```sh
GAME_DATA=/private/tmp/nebelpfad-handover python3 server.py
```

In einem zweiten Terminal auf demselben Rechner ausführen. Für Playwright bei fehlenden Paketen zuerst `npm ci`. Bei abweichendem Chrome-Pfad `CHROME` setzen.

```sh
python3 -m unittest -v
python3 tabletest.py
node playtest.cjs
```

Die letzten beiden Prüfungen legen eigene Demoräume an. Standardziel ist localhost auf Port 8787. Für einen gezielten LAN-Test kann `TEST_URL=http://192.168.1.249:8787/` gesetzt werden. Die lokale Testinstanz wurde beendet.

- Acht Regeltests bestanden. Der parallele Test am LAN-Backend mit acht Spielern vergab eine legendäre Karte einmal, insgesamt 41 verschiedene Exemplare und ermittelte nach drei Swiss-Runden einen Sieger.
- Die neue Oberfläche wurde lokal und vor der Umschaltung auf dem Vorschaudienst mit zwei Chrome-Profilen bis zum Sieger getestet. Enthalten waren die Vorschau, Reise, Inventarauswahl, Rollenfilter und gegenseitige Ergebnisbestätigung. Nach dem Wechsel auf 8787 wurden die ausgelieferten Dateien geprüft.
- Offen bleiben echte iOS-/Android-Geräte, Smart-TV, PWA-Installation über eine öffentliche HTTPS-Adresse, Wiederherstellung aus Backup und ein kompletter Abend mit acht Menschen. [Testprotokoll](docs/testprotokoll.md)

## Betrieb ohne Verlust von Spielständen

- LAN-Host `192.168.1.249`, Dienst `nebelpfad.service`, Link `/opt/nebelpfad/current`, Datenbank `/var/lib/nebelpfad/game.sqlite3`. Letzte bekannte Vorgängerversion vor dem Wechsel ist `/opt/nebelpfad/v20261218140638`. Vor Änderungen den aktuellen Link prüfen.
- Der Vorschaudienst `nebelpfad-snes.service` auf 8788 ist gestoppt und deaktiviert. Sein eigener Datenbestand wurde separat belassen. Für die laufende Fassung [deploy/install.sh](deploy/install.sh) und [Betriebsanleitung](docs/betrieb.md) verwenden. Das Installationsskript schaltet den Versionslink um und startet den Dienst neu.
- Cloudflare-Ziel bleibt `http://192.168.1.249:8787`. Der öffentliche Hostname und der Zugriffsschutz wurden hier nicht verifiziert. Die LAN-Adresse selbst liefert HTTP. Der Raumzugang hängt an Browserprofil und Origin. Ein Wechsel zwischen IP und Domain übernimmt die lokale Sitzung nicht automatisch.

## Sinnvolle nächste Schritte bei einem Folgeauftrag

1. **Echten Binder testen.** Die Sammlung des Nutzers liegt in `cards.sqlite3` (1060 Exemplare aus `cardpool.csv`) und wird für neue Abenteuer automatisch verwendet. Pflege mit `cards.py`, siehe [Kartenimport](docs/kartenimport.md). Derselbe physische Binder darf derzeit nur in einer aktiven Kampagne eingesetzt werden.
2. **Kartenausgabe absichern.** Ein bereits ausgehändigtes Exemplar kann nach einem Handel für den neuen Besitzer zur Ausgabe erscheinen, während die alte Rückgabe noch offen ist. Bisher prüft die Leitung die Reihenfolge. Die nächste technische Verbesserung wäre eine serverseitige Sperre vor erneuter Ausgabe samt Test für Rückgabe und Übergabe.
3. **Spielbarkeit prüfen.** Die Deckziele wachsen von 30 über 40 auf 60 Karten. Die Funken-Budgets sind 16, 12 und 16. Die Länderfolge startet je Spieler und Biom pro Reise neu, der persönliche Eid bleibt verbraucht. Besonders Runde drei mit realen Farben, Mana und knappen Rollen testen. [Balancing](docs/balancing.md)
4. **Später ausbauen.** Sitzungswiederherstellung, raumübergreifendes Inventar, komplexe Questbedingungen, NPC-Dialoge und Vorlagen, Koop und Welt-Events sind noch offen. Diese Liste ist eine Priorisierung für künftige Aufträge.
