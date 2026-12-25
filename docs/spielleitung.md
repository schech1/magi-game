# Spielleitung

## Vor dem Abend

Neue Reisen verwenden automatisch die Kartendatenbank, siehe [Kartenimport](kartenimport.md). Lege Standardländer nach Typ getrennt bereit. Verwende denselben Binder nur in einem laufenden Abenteuer, Räume wissen nichts voneinander.

Solange der Gildenpool nicht importiert ist, gibt Commodore Guff Platzhalter aus, eine Karte pro Farbe. Lege dafür Ersatzkarten bereit. Halte auch die zwei Exemplare von Sphinx's Revelation und die acht Archaeological Dig bereit, dazu die fünf Diamanten je zweimal und die Länder für den Zeitstrudel.

## Lobby

Lege die Reise am Laptop an und speichere Regeln und Quests. Alle scannen den QR-Code. Wer nach dem Aufbruch kommt, schaut nur zu. Der Observer Mode ist die öffentliche Ansicht für den Fernseher, ohne Handkarten. Er zeigt, wie viele Karten jeder schon hat, fährt bei legendären Quests und Arenaduellen an den Ort des Geschehens und feiert am Ende den Sieger mit seinen fünf besten Karten.

Beim Beitritt wählt jeder eine von acht Figuren, sie ist reine Optik. Die Leitung hängt am Browserprofil, also Website-Daten nicht löschen.

## Während der Etappe

Orte, an denen man noch nie war, liegen unter dichtem Nebel. Unentdeckte Orte heißen „?“. Der Fernseher zeigt, was irgendjemand am Tisch schon gefunden hat. Mit den verbrauchten Funken aller Spieler wird es Abend, im Endspurt Nacht.

Eine Etappe läuft ohne Zeitlimit. „Endspurt“ im Menü startet die Uhr mit der eingestellten Dauer. Danach gibt „+5 min“ mehr Zeit. „Pause“ hält alles an. Du kannst die Etappe auch direkt beenden. Offene, bezahlte Angebote füllt das Spiel dann automatisch auf.

Danach läuft Teferis Zeitstrudel von selbst, etwa eine Minute lang. „Zeitstrudel überspringen“ verteilt alle offenen Erinnerungen zufällig. Dann beginnt der Deckbau.

Im Deckbau bleibt die Welt für alles offen, was keine Funken kostet. Im Menü siehst du, wie viele Decks fertig sind. „Turnier auslosen“ schließt die Welt für alle. Sind noch Karten nicht übergeben, warnt dich das Spiel vorher.

## Karten ausgeben

Im Tab Leitung steht oben die Kartenübergabe. Wähle den Spieler, der gerade bei dir am Tisch ist. Ihr seht beide dieselben Kartenbilder und bestätigt beide. Erst dann gilt eine Karte als ausgegeben oder zurückgegeben. Wer zuerst tippt, ist egal, und solange die andere Seite fehlt, geht „Rückgängig“.

1. Zuerst Rückgaben: Du tippst „Erhalten“, der Spieler „Zurückgegeben“.
2. Dann die nach Lagerfach sortierte Ausgabe: Du tippst „Übergeben“, der Spieler „Erhalten“. Die Foil-Fragen der Sphinx hängen daran.
3. „Karten einfordern“ holt eine Karte zurück. Sie verschwindet sofort aus dem Inventar. War sie schon ausgegeben, bestätigt ihr danach die Rückgabe. Am Spielende forderst du so alle Karten ein.

### Mana-Kartei

Die gedruckte Kartei hat sieben Laden für die Karten und eine für die Ausgabe. Das Fach steht auf der Karte selbst: Die Lade ist die Farbe, die Nummer der Manawert. „Rot 3“ heißt also rote Lade, hinter Trenner 3. In jedem Fach stehen die Karten alphabetisch nach englischem Namen.

- Fach 1 enthält auch Manawert 0, Fach 6 alles ab 6.
- Mehrfarbige Karten stehen in Gold, farblose in Grau. Es zählt die Farbe der Karte, nicht die Farbidentität.
- Alle Länder stehen in Grau hinter „L“, auch farbige.
- Volle Fächer sind mit gelben Buchstaben-Trennern geteilt. „Rot 2 G–M“ heißt: rote Lade, Bereich 2, hinter dem gelben G. „Rot 2 A–F“ steht direkt hinter der 2. Es zählt der erste Buchstabe des englischen Namens.

„Sammelrunde“ in der Kartenübergabe listet alle offenen Karten aller Spieler in der Reihenfolge der Laden. Geh die Laden einmal durch, steck jede Karte in der Lade Ausgabe hinter die Nummer des Spielers und tippe sie ab. Die Nummer steht vor dem Namen. Das Abtippen merkt sich nur dieser Browser-Tab, die Übergabe bestätigt ihr danach wie gewohnt.

**Wenn der Kartenpool wächst oder schrumpft:** Nach dem Import rechnet die App die Aufteilung neu aus, auch für laufende Reisen. `python3 cards.py slots` zeigt, welche Laden und Trenner du brauchst, in welche Kerbe jeder Trenner kommt und welche Karten dahinter stehen.

- Reicht eine Lade nicht, steht dort „Lade Rot 1 von 2“. Druck die Platte dieser Farbe noch einmal und steck die Lade neben die erste. Die Fächer laufen durch.
- Fehlen Buchstaben, druck die letzte Platte aus `3-buchstaben-6-platten.3mf` nach. Sie enthält einen Satz D, G, N, Q, S und T.
- Die Rechnung nimmt 0,35 mm je Karte ohne Hülle an. Für Karten in Hüllen setzt du `CARD_MM` in [cards.py](../cards.py) auf etwa 0,7.

Eine getauschte Karte lässt sich erst neu ausgeben, wenn der frühere Besitzer sie zurückgegeben hat. Spieler bestätigen während der Etappe und im Deckbau im Inventar, im Turnier auf der Startseite. Spielst du selbst mit, genügt für deine eigenen Karten eine Bestätigung. Kann ein Spieler nicht bestätigen, etwa mit leerem Akku, schließt du die Übergabe unter „Spieler kann nicht bestätigen?“ allein ab. Das steht dann im Verlauf.

In der Spielerliste korrigierst du Funken, Treasure und Hinweise und weist freie Karten per ID zu. Im Deckbau kannst du außerdem als Nothilfe bis zu vier günstige Kreaturen einer Farbe aus dem normalen Pool ergänzen. Das ist unabhängig von Commodore Guff.

## Turnier

Vor der Auslosung lässt sich ein Ausstieg erfassen. Falsche Ergebnisse korrigierst du vor der nächsten Phase mit „Ergebnis festlegen“. Vergleiche am Ende alle Karten mit dem Binder.
