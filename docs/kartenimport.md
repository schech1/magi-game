# Kartenimport

## Kartendatenbank

Die Sammlung liegt in `cards.sqlite3`. Neue Abenteuer verwenden sie automatisch. Gepflegt wird sie mit `cards.py`:

```
py cards.py import cardpool.csv              # ManaBox-Export als normaler Bestand
py cards.py import gilde.csv --kind guild    # Pool der Abenteurergilde
py cards.py images                           # Kartenbilder nach data/images laden
py cards.py show "Weber des Hasses"          # alles zu einer Karte
py cards.py identity "Hate Weaver" UBR       # eigene Farbidentität
py cards.py role "Terror" +Discard -Spotremoval
py cards.py roles                            # Rollen mit Anzahl
py cards.py special "Hate Weaver"            # besondere Karte (mit - am Ende zurücknehmen)
py cards.py special                          # alle besonderen Karten
```

Auf Linux und macOS `python3` statt `py` verwenden.

Zu jeder Karte werden Scryfall-Daten gespeichert: exakter Druck, Oracle-Text, Typ, Rarität und Farbidentität. Rollen erkennt das Programm aus Typ, Manawert und Oracle-Text. Rollen und Farben, die du von Hand änderst, bleiben bei jedem Import erhalten. Ein Import ersetzt den Bestand seiner Art, die anderen bleiben. Doppelte Zeilen desselben Drucks meldet er.

| Art | Wo die Karten auftauchen |
|---|---|
| normal | Quests, Basar (nur Uncommon und besser), Händler, Schwarzmarkt, Geschenke der Sphinx |
| guild | nur bei Commodore Guff |
| carousel | nur in Teferis Zeitstrudel |
| quest | feste Belohnung einer Quest, Preis der Sphinx, Diamanten |
| book | nur Bücherlohn der Runen in der Akademie, neben den Büchern der Art `normal` |
| wild | Länder und Artefakte in Yavimaya |
| legend | feste Belohnung, einmal am Tisch |
| sign | Petschafte in der Tolarianischen Akademie |

Der aktuelle Bestand: 1045 `normal`, 125 `quest`, 8 `sign` und 6 `book`. Hedron Archive (8) und Mana Prism (7) stehen als `quest`, obwohl sie in `cardpool.csv` noch vorkommen. Vor einem neuen Import als `normal` müssen sie dort heraus. Yavimayas Wurzeln fehlt, bis Karten der Art `wild` da sind. Welche Quest welche Karte gibt, steht unter [Quests](spielelemente/quests.md). Zugeordnet wird über den englischen Namen, neue Exemplare zählen nach dem Import von selbst. Etwa dreißig Einzelstücke der Art `quest` haben noch keine Quest und tauchen bis dahin nicht auf.

Welche Rolle in welcher Farbe fehlt, zeigt die [Rollenmatrix](rollenmatrix.md). Nach einem Import mit `py tools/role_matrix.py` neu erstellen.

## Besondere Karten

Besondere Karten glitzern leicht in jeder Auswahl und im Inventar. Die Gilde nimmt sie nicht als Preis und in Koilos kann man sie nicht eintauschen. Ein freiwilliger Tausch mit Mitspielern bleibt möglich. Die Markierung `special` gilt für alle Drucke einer Karte und bleibt bei jedem Import erhalten. Karten der Arten `legend` und `quest` sind immer besonders, Sphinx's Revelation also auch. Laufende Abenteuer behalten den Stand, mit dem sie angelegt wurden.

## Commons und Uncommons

Quests beziehen sich auf eine von zwei Stufen. Commons sind echte Commons, Uncommons alles Seltenere, also auch Rares und Mythics. Ist noch eine passende Karte frei, kommt eine Karte der anderen Stufe dazu.

Sonderdrucke, die Scryfall als „special“ führt (Time Spiral), bekommen beim Import die Rarität ihres ersten normalen Drucks. Mit `py cards.py rarity "Name" uncommon` legst du eine eigene fest. Sie gilt für alle Drucke und bleibt bei jedem Import erhalten. Karten ohne bekannte Rarität, etwa aus dem Demo-Binder, passen in beide Stufen.

## Platzhalter

`placeholders.json` enthält eine Gildenkarte pro Farbe, Sphinx's Revelation (Ravnica Remastered, Nr. 383, zwei Stück) und Archaeological Dig (Invasion, Nr. 320, acht Stück). Dazu kommen die fünf Diamanten aus Mirage (je zwei) und elf schwächere Länder für den Zeitstrudel (je zwei, bei Bedarf mehr). Sind Länder der Art `carousel` importiert, werden nur diese verwendet. Diamanten importierst du als Art `quest`. Sobald eine Archaeological Dig im Bestand ist, zählen nur noch die importierten. Importiere sie als Art `quest`, damit sie nicht in normalen Quests auftaucht. Platzhalter der Gilde entfallen, sobald echte Gildenkarten importiert sind. Die Datei entsteht mit `py tools/placeholders.py`. Alle Karten des Projekts sollen den alten Kartenrahmen haben.

## Import im Browser

In der Lobby lässt sich unter Kartenpool für einen einzelnen Raum eine Datei laden. Sie ersetzt dort den Bestand aus der Datenbank. Die [Beispiel-CSV](../public/beispiel.csv) zeigt das Format: UTF-8, durch Semikolon getrennt, ohne Semikolons in den Werten. Alternativ eine JSON-Liste:

```json
[
  {"id":"G001","name":"Dornenwache","color":"G","mana":2,"tags":["Kreatur","Günstige Kreatur"],"kind":"normal","pocket":"01-02-05"}
]
```

Jede Zeile ist ein Exemplar. IDs sind eindeutig und haben höchstens 28 ASCII-Zeichen. Farben sind W, U, B, R, G, Kombinationen wie RG oder leer. `mana` ist ganzzahlig, Tags in CSV mit | trennen. Erlaubt sind die Arten normal, legend, sign und wild und 1 bis 4000 Exemplare. Eigene Quests erst nach dem Import anlegen.
