# Kartenimport

## Kartendatenbank (empfohlen)

Die eigene Sammlung liegt in `cards.sqlite3`. Neue Abenteuer verwenden sie automatisch. Gepflegt wird sie mit `cards.py`:

```
py cards.py import cardpool.csv              # ManaBox-Export als normaler Bestand
py cards.py import quest.csv --kind quest    # eigener Pool nur für feste Questbelohnungen
py cards.py images                           # Kartenbilder nach data/images laden
py cards.py show "Weber des Hasses"          # alles zu einer Karte
py cards.py identity "Hate Weaver" UBR       # eigene Farbidentität
py cards.py role "Terror" +Discard -Spotremoval
py cards.py roles                            # Rollen mit Anzahl
```

Zu jeder Karte werden Scryfall-Daten (exakter Druck, Oracle-Text, Typ, Rarität, Farbidentität) gespeichert. Rollen werden aus Typ, Manawert und Oracle-Text erkannt und lassen sich von Hand ändern. Manuelle Rollen und Farbkorrekturen bleiben bei jedem neuen Import erhalten. Gleiche Drucke in mehreren Zeilen meldet der Import als Fehler.

Die Bestandsart legt fest, wo eine Karte auftaucht: `normal` für Quests, Basar und Händler, `quest` nur als feste Questbelohnung, `legend`, `sign` und `wild` für die besonderen Quests.

## Import im Browser (älteres Format)

In der Lobby Editor öffnen, Datei wählen und Bestand ersetzen. Importiere vor der ersten eigenen Quest. [Beispiel-CSV](../public/beispiel.csv) zeigt das Format mit vier Zeilen und reicht allein nicht für eine Partie. Nutze UTF-8 und einfache, durch Semikolon getrennte Werte ohne eingebettete Semikolons oder Zeilenumbrüche. Alternativ eine JSON-Liste verwenden.

```json
[
  {"id":"G001","name":"Dornenwache","color":"G","mana":2,"tags":["Kreatur","Günstige Kreatur"],"kind":"normal","pocket":"01-02-05"}
]
```

Jede Zeile steht für ein bestimmtes Exemplar. IDs haben maximal 28 ASCII-Buchstaben oder Ziffern und sind eindeutig. Für pocket empfehlen sich führende Nullen für Band, Seite und Fach. Farben als W, U, B, R, G, Kombinationen wie RG oder leer für farblos. mana ist ein ganzzahliger Manawert. Tags in CSV mit | trennen.

Die Suche verwendet die Schreibweisen Günstige Kreatur, Spotremoval, Card Draw, Massremoval, Ramp, Counterspell, Große Kreatur, Elf und Farbfixing. Verwende zusätzlich Kreatur bzw. Land. Für die Wildnis acht Länder mit Tag Land und acht Artefakte vorsehen. Für den Basar je zweimal Azorius, Orzhov, Dimir und Rakdos aufnehmen.

| kind | Vergabe |
|---|---|
| normal | Allgemeine Quests und Händler |
| wild | Persönliche Wildnisquest |
| sign | Petschaft-Auswahl |
| legend | Fest gebundene Einzelkarte |

Standardländer zählen separat. Die App importiert 1 bis 4000 Exemplare. Bei Fehlern doppelte IDs, falsche Farben, unbekannte Pools und fehlende Spalten prüfen. Prüfe Stückzahlen und Tagverteilung vorab selbst.
