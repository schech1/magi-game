# Kartenbox

Aufgaben für Christoph: eine tragbare Box aus dem 3D-Drucker, in der die Karten nach Farbe und Manawert stehen. Wie die App die Fächer benennt, steht in der [Spielleitung](spielleitung.md#mana-kartei).

> **Der Koffer fehlt noch.** Die Laden sollen in einen fertigen Koffer passen, und den sucht Matthias erst. Bis die Innenmaße hier stehen, bitte nur die Probelade drucken und keinen ganzen Satz.
>
> **Innenmaße des Koffers:** noch offen

## Was feststeht

- Die Karten kommen **ohne Hüllen** in die Box.
- Acht Laden: Weiß, Blau, Schwarz, Rot, Grün, Gold, Grau und Ausgabe.
- Trenner 1 bis 6 für den Manawert, in Grau zusätzlich L für Länder, in der Ausgabe 1 bis 8 für die Spieler.
- Die Box muss sich tragen lassen, auch hochkant.

## Richtmaße

Noch nicht an echten Karten geprüft. Gerechnet mit 0,35 mm je Karte und etwa 1660 Karten, also mit Reserve für die laufende Bestellung.

| | Maß |
|---|---|
| Karte | 63 × 88 mm |
| Lade innen | 66 × 180 mm |
| Lade außen | etwa 70 × 190 mm |
| Höhe mit Trennern | etwa 100 mm |
| Koffer innen, zwei Reihen mit je vier Laden | mindestens 400 × 300 × 110 mm bei geschlossenem Deckel |
| Gewicht der Karten | rund 3 kg |

## Jetzt möglich

- [ ] **Kartendicke messen:** 100 Karten ohne Hülle locker stapeln. 35 mm bestätigen die Rechnung. Das Ergebnis hier eintragen.
- [ ] **Druckfläche nennen:** Passt eine Lade von 190 mm Länge in einem Stück auf den Drucker?
- [ ] **Eine Probelade drucken**, mit einigen losen Trennern. Am besten Rot, dort stehen die meisten farbigen Karten.
- [ ] **Ausprobieren:** Lassen sich die Karten gut durchblättern und einzeln ziehen? Sind die Zahlen von oben lesbar?

## Worauf es beim Entwurf ankommt

- **Einzelne Laden**, die sich herausnehmen und auf dem Tisch nebeneinanderstellen lassen.
- **Lose Trenner in Kerben**, damit die Fächer mit dem Kartenpool wachsen. Die App rechnet bisher mit 7 mm Abstand.
- **Buchstaben-Trenner** D, G, N, Q, S und T für volle Fächer, zum Beispiel „Rot 2 G–M“.
- **Ein Füllblock je Lade**, der den leeren Platz schließt, damit nichts umfällt.
- **Schrift in Kontrastfarbe.** Ton in Ton ist kaum lesbar. Schwarz und Grau deutlich unterscheiden.
- **Glatte Innenkanten**, denn ohne Hüllen verkratzen und knicken die Karten leicht.
- **Standardländer:** Vorgeschlagen sind 250 Stück, der Stapel ist etwa 90 mm lang. Unterwegs passt er in die Lade Ausgabe, denn die ist dann leer. Am Tisch hilft ein kleiner Ständer mit fünf Fächern.

## Wenn der Koffer da ist

- [ ] Innenmaße oben eintragen (Matthias)
- [ ] Laden an den Koffer anpassen
- [ ] Schaumstoff im Deckel, der leicht auf die Karten drückt

## Wenn die bestellten Karten eingescannt sind

- [ ] `CARD_MM` in [cards.py](../cards.py) auf die gemessene Dicke setzen. Dort stehen noch 0,7 mm für Karten mit Hülle.
- [ ] `NOTCHES` in [cards.py](../cards.py) an die Kerben der fertigen Lade anpassen
- [ ] `python3 cards.py slots` ausführen (Windows: `py cards.py slots`). Die Liste zeigt, welche Laden und Trenner wirklich nötig sind.
- [ ] Den ganzen Satz drucken
