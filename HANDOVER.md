# Funkenreise · Übergabe an den nächsten Agenten

Stand 24. Dezember 2026. Gearbeitet wird auf `master` in [schech1/magi-game](https://github.com/schech1/magi-game). Die LAN-Installation auf 192.168.1.249:8787 läuft seit dem 24. Dezember 2026 mit `v20261224131305` (`funkenreise-v50`), Vorgänger ist `v20261223164156`.

## Was dem Nutzer wichtig ist

- Auf Deutsch, kurz und konkret antworten. Die App soll sich auf dem Handy wie ein melancholisches 16-Bit-Fantasy-RPG anfühlen. Die Weltkarte, Figur und Begegnung stehen im Mittelpunkt. Wenig Text, jeweils eine Entscheidung. Keine dauerhafte Leiste voller Aktionen.
- Orte antippen, durch Aufträge wischen oder mit Pfeilen blättern. Inventar über das Kartensymbol, Spielleitung und Phasenwechsel über das Menü oben rechts. Verwaltung getrennt vom Spielfeld halten.
- Bis zu acht Spieler und eine optional mitspielende Leitung. Die App verwaltet die Reise, reale Binderexemplare und das Turnier. Die Duelle finden mit Papierkarten am Tisch statt.
- Nur Karten im alten Kartenrahmen verwenden, auch bei Vorschlägen und Platzhaltern.
- Bei längerer Arbeit den Kontext im Blick behalten und diese Datei vor einem Wechsel aktualisieren. Keine Kennwörter, Sitzungstokens oder privaten Schlüssel eintragen.

## So funktioniert das Spiel im Code

- Neuer Titel **Funkenreise · Ein Planeswalker-Abenteuer**. Orte aus Dominaria: Benalia, Tolarianische Akademie, Urborg, Shiv, Llanowar, Bazaar of Baghdad (Mitte), Yavimaya, Visitarium (Sphinx), Arena von Estark, Caves of Koilos (Artefakte), Tocasia's Dig Site (Artefakte, neben Koilos).
- Begriffe: Reise = der ganze Abend, Runde = Etappe bis Duell, Etappe = Questphase. Im Code heißt die Etappe weiter `stage=="Reise"`. Typ und Zeichen jeder Quest (`typeline`, `questTypes`, `errands` in scene.js) setzt der Dialog immer direkt unter die Überschrift. Neue Quests und Figuren dort eintragen.
- Quests sind Daten in `g["quests"]` (`world.default_quests`). Je Farbregion: „Erkunde X“ (1 Funke, drei Karten der Region, einmal pro Spieler), eine günstige Quest (1 Funke, 2 aus 4) und eine Expedition (2 Funken, 3 aus 6, 2 Hinweise zum Freischalten). Dazu Bibliotheksschein in Tolaria (1 Funke, Petschaft) und die Quests für feste Questkarten. Die Spielleitung bearbeitet, löscht und ergänzt alles im Tab „Quests & Orte“. Questtexte erklären die Belohnung bewusst nicht. Gezeigt/Behalten muss später an den echten Kartenpool angepasst werden.
- Belohnungen werden nie automatisch vergeben. Der Spieler wählt und bestätigt mit „Belohnung annehmen“. Die Karten fliegen ins Inventar oben rechts.
- Standardländer (`game.bonus`): 3 beim Erkunden einer Farbregion, 1 für die erste weitere Quest je Region und Reise. Dazu mit `BASIC_CHANCE` ein Standardland unter den Karten (Feld `basics`). Mehrere gleiche Länder liegen als Stapel mit Zahl. Der Vorrat ist begrenzt (`g["landpool"]`, Vorgabe `BASIC_STOCK`): Wer Länder ausgibt, fragt `world.basics_left`. Fehlt etwas, merkt `game.owe` den Anspruch in `g["owed"]`, `game.repay` (in `tick`) verteilt freie Länder nach Wartezeit, `release` ist die Rückgabe am Pool. `v["calls"]` nennt dem Browser die gerufenen Farben, `o["scarce"]` die Lücke in der Belohnung.
- Schrein: nur am Reflecting Pool (`P`). `shrine` bekommt die gewünschte Verteilung `lands`, die Summe muss gleich bleiben.
- Spähen vor einer Quest gibt es nicht mehr. Alles, was kostet, läuft im Client über `bill`, `askPrice` und `spend` (scene.js).
- Bazaar of Baghdad: Shop mit 8 Karten für 1 oder 2 Treasure, für alle gleich, neu bei jedem Reisestart (`g["bazaar"]`). Dazu „Feilschen im Basar“ (2 Funken, beliebige Karten, wiederholbar).
- Feste Questkarten ([treasures.py](treasures.py)): Questart `bundle` gibt alle Karten aus `cards`, `choice` eine davon. Zuordnung über den englischen Namen, nur Arten `quest` und `legend`. Bedingungen `compass` und `hunt`. Einmalige Preise stehen in `g["honors"]` (Trading Post `post`, Messingherold, Ring), Käufe in `p["deals"]`, der letzte Fluggast in `g["flown"]`, die Schießübung in `p["range"]` und die Feuerprobe in `p["blaze"]` (`treasures.lane` wählt, Auslöser ist ein Zauber mit `burns` aus `cards.BURNS`). Den Sonnenkelch legt `game.new` an einen zufälligen Ort. Sprüche in `tales` (scene.js). 
- `treasures.guided` nennt die Orte, zu denen Weltenwandeln nichts kostet: mit einem Kompass das Startgebiet, mit vier alle.
- Beim Kompass kostet das Freischalten 2 Hinweise und löst die Quest sofort ein, damit niemand umsonst bezahlt.
- Caves of Koilos: „Tief in den Höhlen von Koilos“ (1 Funke, Artefakte) und die Verwertung von Karten.
- Rarität: `rarity` an der Quest ist `common` (Commons plus eine Uncommon), `uncommon` (alles Seltenere plus eine Common) oder leer (`world.reward`). Eigene Raritäten: Spalte `rarity_override`, gesetzt mit `py cards.py rarity`.
- Besondere Karten: Spalte `special` in cards.sqlite3, gesetzt mit `py cards.py special`. Sie glitzern und sind vor Gilde und Koilos geschützt (`game.special_card`). Welche Karten es sind, nennt der Nutzer noch.
- Die speziellen Quests erarbeitet der Nutzer noch.
- Erkunden gibt es an jedem Ort, Standardländer nur in den Farbregionen, einmal pro Spieler im ganzen Spiel. Die Felder `area` (Farben der Karten), `gift` (Archaeological Dig an der Dig Site, `game.find_gift`) und `rare` (garantierte Rares) stehen an der Quest, nicht im Editor.
- Diamanten (`relics.py`): `g["peace"]` und `g["dug"]` merken, wer welchen von Mangara bzw. aus der Ausgrabung hat. `p["deeds"]` sammelt abgeschlossene Quests. Die sechs Hiebe zählt nur der Client.
- Minispiele (`minigames.py`): Kessel in Urborg (`brew`, Merker `brew` in `flags`, eine Karte ohne Auswahl, Stufe nach den Zutaten, Agathas Absagen in `retorts` in scene.js) und Runen der Akademie (`runes`, Stand in `p["runes"]`, nie Treasure als Belohnung, Preise in `PRIZE`, Tempo in `sing` in scene.js). Der Client bekommt immer nur den fälligen Teil der Folge, der Server prüft jede Runde. Bücher erkennt `BOOK` am Namen (Tome, Archive usw.), neue zählen nach dem Import von selbst.
- Ohne Funken liefert `relics.alive` die Orte mit freien Aktionen, die übrigen werden grau (`.ash`).
- Riten ([rites.py](rites.py)): Ruf der Sippe in Yavimaya (`kin`, `heirloom`, Schätze in `KIN`) und Altar in Urborg (`altar`, eine Kreatur für Sprüche oder drei eines Volkes für Patriarch's Bidding, Karten mit `raises` aus dem Regeltext in `cards.collection`). Beide geben ein Angebot der Art `rite`.
- Duelle ([duel.py](duel.py), `public/duel.js`): offene Forderungen in `g["dares"]`, angenommene als Partie der Art `Arena` in `g["games"]` mit `stakes` (Wunsch oder Glitzerkarte je Spieler), `legendary` und danach `prize`. Der Kampf läuft am Tisch, das Spiel kennt nur das Ergebnis.
- Lampe von Kookus ([lamp.py](lamp.py)): `g["thief"]` ist der Dieb aus `THIEVES`, `p["briefed"]` merkt das Gespräch mit den Hütern. Beschreibungen und Sprüche in `thieves` (scene.js). Solange Aladdin's Lamp nicht im Bestand ist, prägt das Spiel einen Platzhalter. `also` an einer Quest ist ein zweiter Ort (Klippen in Llanowar und Shiv). Danach steht die Quest `lampe` (Bedingung `polish`) in Shiv offen, außer für den, der Kookus beschworen hat. Ohne Dschinns gilt die Aktion `touch` (mitnehmen oder putzen).
- Alis Sonderware ([treasures.py](treasures.py)): `CAMEOS`, `RING` (einer pro Spieler, Merker `ring` in `done`) und `BOTTLE` (Flasche samt Dschinn, Aktion `bottle`).
- Cycling-Pakete (`cycling.py`, `championPage`): Karten mit der Fähigkeit tragen `cycles`, gesetzt in `cards.collection` aus dem Regeltext. Hauptkarten der Pakete haben die Art `quest`. Die Länder für den Reflecting Pool stehen in `world.CYCLING_LANDS` und erscheinen nach dem Import als `quest`.
- Goblinrennen (`race.py`, `public/race.js`): eigene Phase `Rennen` zwischen Reise und Zeitstrudel, läuft über `game.tick`. Der Server legt Favorit, Stürze und Sieger fest, der Client zeichnet und misst den Takt. Wetten der anderen sind bis zum Start verborgen. Preise in `PRIZES`: fehlt eine Karte im Bestand, entfällt sie.
- Zeitstrudel (`carousel.py`): eigene Phase `Karussell` zwischen Rennen und Deckbau, läuft über `game.tick`. In dieser Phase fragt der Client alle 1,2 Sekunden nach.
- `game.modernize` bringt ältere Räume einmalig auf den neuen Stand (`LAYOUT`).
- Der Nebel (`mist` in atmosphere.js) deckt die ganze Karte. `aimFog` rechnet aus, was frei ist: bekannte Orte (`known`), das Land zwischen zwei bekannten Orten und gegangene Wege (`trails`, alle Wege stehen in `ways`). Nicht gegangene Wege behalten ein Nebelband. `weaveGaps` sind die wandernden Lücken.
- Weltenwandeln zeigt `portal`. Die Karte lehnt sich leicht gegen die Reiserichtung (`lean`, `LEAN` in scene.js), der Rahmen `.lookout` schneidet sie ab. Kartengröße auf Handys: `--map` in modern.css.
- Fahrender Händler: `g["shop"]` bleibt über Reisen bestehen, `game.restock` füllt bei jeder Begegnung auf. `swap` einmal pro Reise (Merker `tausch`), `buy` für `WARE`. `game.fine` sagt, was gute Ware ist. Normale Exemplare einer Questkarte macht `cards.collection` ebenfalls zu Questkarten.
- Bilder: Neue Motive stehen mit fertigem Prompt in [docs/grafikauftraege.md](docs/grafikauftraege.md). Die alten Zeichenprogramme sind gelöscht.
- Alis Stand im Basar (`game.stock_stall`, `stall_price`): acht Uncommons oder Seltenere pro Reise für 1 oder 2 Treasure.
- Gerüchte: `price_hints`, `price_coins` und `near` an der Quest. `game.reveal` zeigt pro Besuch höchstens ein neues Gerücht, `game.unlock` bezahlt. Je Spieler in `rumors` und `unlocked`, beides bleibt.
- Schwarzmarkt (`game.market`, `game.blackmarket`): nur im Basar mit mindestens 1 Treasure und 1 Hinweis. Wünsche in `wishes` (scene.js), Farbe auf dem Pentagramm, zwei verschiedene Karten zur Wahl.
- Abenteurergilde (`game.guild`, `join_guild`, `guild_cards`): Commodore Guff im Basar, einmal pro Reise, ohne Funken und unter `DECK_MIN` + `GUILD_SPARE`. Karten nur aus der Art `guild`, bis dahin Platzhalter.
- NPC-Rat (`game.advisers`, `counsel`): ein Hinweis pro Figur und Reise, nur ohne eigene Hinweise und wenn sie sonst nichts haben.
- Rätselsphinx ([sphinx.py](sphinx.py), `game.riddle`, `answer`): drei freie Fragen, gestaffelter Lohn, dann die Meisterfrage. Sphinx's Revelation gibt es zweimal (`PRIZES`), der Nutzer besitzt genau zwei Exemplare. Foil-Fragen erst ab Runde 2 und für ausgegebene Karten (`sent`). Fragen nach bereisten Ländern greifen bei der Art `carousel`.
- Quest-Stufen: einmalig pro Spieler violett, legendär (einmal am Tisch) gold mit Glitzern.
- Zugangsbedingungen im Quest-Editor (`cond`): N Karten einer Farbe, N Artefakte, N Länder, alle fünf Farben, als Erster am Ort (`g["firsts"]`), bestimmte Karte, N Karten einer Rolle. Eine Quest erscheint nur, wenn sie erfüllbar ist.
- Aktionspunkte heißen Funken und erscheinen als glühende Kugeln (`orbs` in app.js). Intern heißt das Feld weiter `ap`.
- Die Farbregionen liegen auf einem Ring (`world.RING`, WUBRG). Reisen zu Nachbarn ist kostenlos und dauert 10 Sekunden (`game.TRAVEL`). Weltenwandeln (`move` mit `warp`) erreicht jeden Ort in 2 Sekunden (`game.WARP`) und kostet einen Funken. In der Zeit läuft die Figur sichtbar über die Karte, auch bei den anderen Spielern, und der Server lehnt andere Aktionen mit „Du bist noch unterwegs.“ ab.
- Reisen haben kein festes Zeitlimit. Die Spielleitung startet mit `omen` den Endspurt (Dauer `g["minutes"]`), alle sehen „Das Jahr neigt sich dem Ende zu“. Die eigene Figur hat einen pulsierenden Ring und ein „Du“-Schild.
- Hochformat auf dem Handy: Es ist entweder die Karte zu sehen oder der Ort (`tall` in scene.js, `sheeted` erkennt das Hochformat). Bei der Ankunft füllt das Ortsbild einmal den Bildschirm (`landfall` in atmosphere.js, gemerkt in `greeted`), danach öffnet sich das große Fenster. „‹ Karte“ oder der Griff führt zurück, beim Reisen erscheint die Karte von selbst. Im Querformat und am Laptop stehen Karte und Ort weiter nebeneinander.
- Mitspieler leuchten auf der Karte in der Farbe, von der sie die meisten Karten haben (`game.tint`). Der eigene Ring pulsiert dezent alle 3,2 s.
- Beim Reisen läuft die eigene Figur im Dialog von Ort zu Ort. Die Lupe auf Karten ist ein Augen-Symbol.
- Belohnung: Man darf weniger Karten wählen als erlaubt. Liegengelassenes bringt nichts. Hinweise sind auf sechs begrenzt (`world.CLUE_CAP`, `game.clue`). Jeder Ort bringt einen Hinweis, aber nur beim ersten Besuch im ganzen Abenteuer (`p["known"]`). Auswahl und Annehmen stehen oben, ein Pfeil unten rechts zeigt weiteren Inhalt an.
- Frühes Lager: Wer mit Funken übrig das Lager aufschlägt, ist `rested`: Die Paarungsanzeige meldet „startet mit einer Karte mehr auf der Hand“ (am Tisch umzusetzen). Unabhängig davon spart `game.camp` bis zu `SAVE` übrige Funken in `p["saved"]` auf.
- Orte entdecken: `p["found"]` sind die Orte, zu denen jemand zu Fuß darf, `p["known"]` die besuchten, `p["spots"]` die Fenster dazu. `OPENS` (world.py) sagt, welche Erkundung was öffnet, `spot`, `open_routes` und `explored` (game.py) machen den Rest. Alte Räume kennen von Anfang an alles. `game.DISCOVER=False` schaltet es für Tests ab. Im Client heißen unbekannte Orte über `placeName` „?“, `spotted` reiht die Fenster auf.
- Rennbahn als eigener Ort: wartet auf Auftrag 11. Dann `PLACES`, `PATHS`, Koordinaten und `lore` ergänzen, `OPENS["R"]` umstellen, Grenzo mit Tipp und Verlies umziehen und sie nach dem ersten Rennen allen zeigen.
- Offene Welt im Deckbau: `game.roaming` (Client: `roams`) gilt für `Reise` und `Deckbau`. `camp` leert die Funken und gibt die Duelle frei, `quests` blendet alles mit Kosten aus, `close_world` rechnet vor Rennen und Turnier alles Offene ab. Neue Aktionen, die Funken kosten, im Block „these all cost sparks“ in `view` ausblenden.
- Caves of Koilos auf der Weltkarte: Felsbogen mit zerbrochenem Thran-Tor, phyrexianischem Glühen, Dünen und Stacheln, nach den Artworks von Caves of Koilos (APC, DMU), Thran Portal und Portal to Phyrexia.
- Fundstücke gibt es erst im Moment der Ankunft: `depart` merkt sich in `p["due"]` und `p["ahead"]`, was wartet, `settle` (in `tick`) gibt es heraus. `v["wake"]` sagt dem Browser, wann er wieder fragen soll. Meldungen stehen in `p["news"]`, Norins Fenster in `p["spook"]`. Neue Funde bitte in `land` ergänzen. Fenster mit Bild zeichnet `tableau` (scene.js).
- Begegnungen zu Fuß (`game.roadside`): Der erste Gang über einen Weg landet in `p["trails"]` und bringt mit `ROAD` Prozent 1 Treasure (mit `DOUBLE` Prozent 2), höchstens `FINDS` pro Reise. Merker `fund` in `flags`, letzte Begegnung in `p["met"]`, Texte in `encounters` (scene.js), Bilder `road-0.webp` bis `road-7.webp` in derselben Reihenfolge.
- Zeichen statt Erklärungen: `gainRow`, `backs` und `flow` (scene.js) zeigen kleine Kartenrücken. Einfache Quests haben keinen Text, besondere nur den Spruch der Figur.
- Joven und Chandler in Koilos (`scrap`): 1 Artefakt gegen 1 Treasure oder einmal pro Reise 2 beliebige Karten gegen 1 Funken. Erst den Tausch wählen, dann die Karten als Bilder. Karten in offenen Angeboten sind ausgenommen.
- Kartenwahl (Belohnung, Koilos) schaltet nur den Rahmen der Karte um (`pickIn`, `syncCount`), es wird nichts neu gezeichnet.
- Tauschen: eigene Seite „Die Tauschbörse“ im Basar. „X ist auch hier“ öffnet den Tauschdialog mit X. Mit Petschaft erscheint oben ein Petschaft-Symbol, das alle anderen Petschaft-Träger (`sealers`) zeigt und von dort den Tauschdialog öffnet.
- Inventar: nach Farbe (häufigste zuerst), dann Name. Das Menü (`views` in scene.js) zeigt Kartentypen, lohnende Karten, Völker (ab `FOLK` Kreaturen) und Rollen. `themes` an der Karte (`copies`, `cycling`) kommt aus dem Regeltext (`cards.themes`), laufende Räume gleicht `game.upgrade` ab.
- Klang: `music.js` ist die Partitur und läuft als Worker, die Handys errechnen alles selbst (keine Audiodateien). `sound.js` spielt ab: `moment` wählt die Musik (Titelbild und Lobby, Rennen im Takt von `race.BEAT`, Zeitstrudel mit der Titelmelodie rückwärts), `herald` meldet neue Karten (Glitzerkarte, Foil, Sonnenkelch). Kurze Töne bleiben bei `chime` in art.js. Ab Werk ist der Ton aus. Hörprobe: `output/musik/hoerprobe_bauen.py`.
- Die Deckmarkierung im Inventar ist entfernt, sie hatte keine Spielwirkung.
- Die Währung heißt in der Oberfläche „Treasure“. Die Karte zeigt die kostenlosen Wege vom Standort.
- Handel aus der Ferne nur, wenn beide ein Petschaft besitzen. Ohne Petschaft nur gemeinsam im Bazaar of Baghdad. Handelsangebote laufen als animierte Bahnen zwischen zwei Figuren.
- Wandernde NPCs in `g["npcs"]` (`game.wander`): Fahrender Händler (Laden ist dort, wo er steht), Norin der Vorsichtige (flieht, wenn jemand ankommt, einmal +1 Hinweis), die Wetterlicht (einmal pro Reise kostenlos zu jedem Ort). Andere Planeswalker stehen als Figuren auf der Karte und im Ortsdialog.
- Mana-Kartei: gedruckte Laden für den Kartenpool, Lade = Farbe, Fach = Manawert (`cards.slot`, vorn in `pocket`). `cards.plan` teilt volle Fächer mit den Buchstaben D G N Q S T und legt bei Platzmangel weitere Laden an. `game.upgrade` gleicht `pocket` in laufenden Räumen mit der Datenbank ab. `pickTour` in desk.js ist die Sammelrunde über alle Spieler. Das Modell ist ein 3D-Build auf claude.ai, die Druckdateien liegen lokal in output/mana-kartei (nicht in Git).
- Lagerfächer sieht nur die Spielleitung. Neue Abenteuer werden nur am Laptop erstellt, mit Namen. Die Leitung spielt bei Bedarf per Handy über den QR-Code mit.
- Der Demo-Binder besteht aus echten Karten (Commons und Uncommons) aus [demo_cards.json](demo_cards.json), erzeugt mit `python3 tools/scryfall_demo.py`. Bilder kommen vom Scryfall-CDN, Handys brauchen also Internet. Beim Binder-Import sucht der Browser die Bilder per Namen über die Scryfall-API. Räume, die vor dieser Umstellung angelegt wurden, behalten die erfundenen Karten.
- Alte Räume werden beim Laden durch `game.upgrade` ergänzt.

## Dokumentation

[README](README.md) erklärt den Schnellstart. [Spielregeln](docs/spielregeln.md), [Spielelemente](docs/spielelemente/README.md), [Spielleitung](docs/spielleitung.md) und [Editor](docs/editor.md) beschreiben den Iststand. Der [Bauprompt](docs/Bauprompt.md) enthält den größeren Zielumfang einschließlich offener Ideen. Bei Abweichungen gelten die jüngsten Nutzerentscheidungen und der tatsächlich implementierte Stand.

## Einstieg in den Code

| Datei | Aufgabe |
|---|---|
| [server.py](server.py) | Python 3.11+, HTTP, POST /api, SQLite, Zugriff je Sitzung und Schutz vor mehrfach ausgeführten Befehlen |
| [game.py](game.py) | Phasen, Funken, Quests, Inventar, Handel und rollenabhängige Sicht in `view` |
| [world.py](world.py) | Demobinder, Wege und Ring, Kartenrollen, Ziehung, Verfügbarkeit und Ley-Linien |
| [cards.py](cards.py) | Kartendatenbank `cards.sqlite3` aus dem ManaBox-Export, Rollen, Farbidentität, Bilder ([Kartenimport](docs/kartenimport.md)) |
| [relics.py](relics.py) | Mangara, Tocasias Ausgrabung, graue Orte |
| [treasures.py](treasures.py) | Feste Questkarten, ihre Figuren und die Schießübung |
| [minigames.py](minigames.py) | Agathas Kessel und die Runen der Akademie |
| [duel.py](duel.py) | Duelle in der Arena, Einsätze und Gewinn |
| [lamp.py](lamp.py) | Die gestohlene Lampe von Kookus |
| [rites.py](rites.py) | Ruf der Sippe in Yavimaya und Altar in Urborg |
| [cycling.py](cycling.py) | Pakete des Stoischen Champions in der Arena |
| [race.py](race.py) | Grenzos Goblinrennen (Phase `Rennen`) |
| [carousel.py](carousel.py) | Teferis Zeitstrudel (Phase `Karussell`) |
| [sphinx.py](sphinx.py) | Fragen der Rätselsphinx |
| [tournament.py](tournament.py) | Swiss, Freilose, Gegnerpunkte, Entscheidungsspiele und Rangliste |
| [public/app.js](public/app.js) | Abfragen alle 1,8 Sekunden, lokale Sitzung, Aktionen, Spezialorte, Turnier, Verwaltung und Editor |
| [public/scene.js](public/scene.js) | Titel, Lobby, Karte, Begegnungen, Inventar, Wischen und Menü |
| [public/art.js](public/art.js) und [style.css](public/style.css) | Sprites, Klänge, Glühwürmchen, Layout und Schriftarten. Die Karte und der Titel sind lokale WebP-Dateien. |
| [public/desk.js](public/desk.js) | Kartenübergabe: Ausgabe und Rückgabe mit Bild, beide Seiten bestätigen (`game.hand`, Zwischenstand in `handing` und `returns`) |
| [public/cast.js](public/cast.js) | Wählbare Figuren und Porträts der Questgeber |
| [public/atmosphere.js](public/atmosphere.js) und [atmosphere.css](public/atmosphere.css) | Tageslicht, Nebel, Ortsbilder, Portal, Lagerfeuer, Observer-Kamera, Turnier und Siegerehrung |
| [public/music.js](public/music.js) und [sound.js](public/sound.js) | Komponierte Musik und Klänge, Wiedergabe |
| [public/life.js](public/life.js) und [modern.css](public/modern.css) | Bewegung auf der Karte und moderne Designschicht über style.css |

Der tatsächliche Stack ist Python mit SQLite und direkt ausgeliefertem JavaScript. Node wird für die Browserprüfung gebraucht. Pro Raum wird ein JSON-Spielstand gespeichert. Nur eine Serverinstanz pro Datenbank betreiben. Bei neuen Browserdateien die Offline-Liste und Versionskennung in [sw.js](public/sw.js) mitpflegen.

## Testen

`python3 -m unittest test_game` prüft die Regeln. Für den Tischtest einen Server mit eigenem Datenordner starten und in einem zweiten Terminal `python3 tabletest.py` ausführen:

```sh
GAME_DATA=/tmp/funkenreise-test GAME_PORT=8799 python3 server.py
TEST_URL=http://127.0.0.1:8799/ python3 tabletest.py
```

Unter Windows heißt der Aufruf `py`. `playtest.cjs` ist veraltet. Was geprüft ist und was nicht, steht im [Testprotokoll](docs/testprotokoll.md).

## Betrieb ohne Verlust von Spielständen

- LAN-Host `192.168.1.249`, Dienst `nebelpfad.service`, Link `/opt/nebelpfad/current`, Datenbank `/var/lib/nebelpfad/game.sqlite3`. Letzte bekannte Vorgängerversion vor dem Wechsel ist `/opt/nebelpfad/v20261218140638`. Vor Änderungen den aktuellen Link prüfen.
- Der Vorschaudienst `nebelpfad-snes.service` auf 8788 ist gestoppt und deaktiviert. Sein eigener Datenbestand wurde separat belassen. Für die laufende Fassung [deploy/install.sh](deploy/install.sh) und [Betriebsanleitung](docs/betrieb.md) verwenden. Das Installationsskript schaltet den Versionslink um und startet den Dienst neu.
- Cloudflare-Ziel bleibt `http://192.168.1.249:8787`. Der öffentliche Hostname und der Zugriffsschutz wurden hier nicht verifiziert. Die LAN-Adresse selbst liefert HTTP. Der Raumzugang hängt an Browserprofil und Origin. Ein Wechsel zwischen IP und Domain übernimmt die lokale Sitzung nicht automatisch.

## Offen

1. **Gildenpool:** Der Nutzer kauft Karten und schickt einen ManaBox-Export. Import mit `--kind guild`, danach entfallen die Platzhalter.
2. **Einkaufsliste des Nutzers, daran erinnern:** 8 Archaeological Dig (fest geplant), vielleicht 8 Ornithopter und 8 Onulet für Tocasia's Dig Site.
3. **Diamanten und Karussell-Länder:** laufen mit Platzhaltern. Exporte folgen, Arten `quest` und `carousel`.
4. **Bestand:** Dünne Rollen stehen in der [Rollenmatrix](docs/rollenmatrix.md), der Nutzer füllt sie auf. Weitere Artefakte für die Ausgrabung, weitere Bücher (Tomes) und mehrfarbige Karten für den Kessel folgen.
5. **Questreihen:** genau eine pro Farbe. Der Inhalt kommt vom Nutzer, vorher nicht bauen.
6. **Spielbarkeit prüfen:** besonders die Zahl der Länder und Runde 3, siehe [Balancing](docs/balancing.md).
7. **playtest.cjs** an die aktuelle Oberfläche anpassen.
