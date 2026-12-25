# Balancing

Alle Werte sind Startwerte und müssen am Tisch erprobt werden.

| Runde | Deckminimum | Funken | Gilde füllt auf |
|---|---|---|---|
| 1 | 30 | 16 | 34 |
| 2 | 40 | 12 | 44 |
| ab 3 | 60 | 16 | 64 |

## Was eine Etappe einbringt

Wege sind frei, Funken fließen in Quests und Weltenwandeln. In der ersten Etappe bringt „Erkunde …“ in allen fünf Regionen 15 Karten, 15 Standardländer und 5 Treasure für 5 Funken. Auf dem Ring ist jede Region zu Fuß erreichbar. Es bleiben 11 Funken für Streifzüge (1 Funke, 2 Karten), Expeditionen (2 Funken, 3 Karten) und Koilos. „Erkunde …“ gibt es nur einmal pro Spieler und Region, spätere Etappen brauchen also mehr aus den anderen Quests.

„Erkunde …“ gibt es an allen zwölf Orten: 36 Karten, 15 Standardländer, eine Archaeological Dig, eine Henge of Ramos und 12 Treasure für 12 Funken. Wer in der ersten Etappe alles erkundet, hat noch 4 Funken für alles andere.

## Worauf beim Test achten

- Ist die kleine Karte am Anfang angenehm oder zu eng? Wie viele Orte kennt jeder nach der ersten Etappe? Welcher Ort öffnet was: `world.OPENS`.
- Wird das Wandeln ins Ungewisse genutzt?
- Bleiben in Runde 1 noch Gründe für andere Quests als Erkunden?
- Reichen die Länder? Die Gilde zählt sie mit, gibt aber selbst keine aus. Ein volles Kartenkonto kann trotzdem zu wenig Mana haben. Der Zeitstrudel bringt jedem ein Land pro Runde, den Schwächsten zwei.
- Reichen 3 Standardländer beim Erkunden, 1 für die erste weitere Quest je Region und Etappe und 40 % Chance auf eines in der Auswahl?
- Runde 3 verlangt 20 Karten mehr als Runde 2. Tragen sie farblich?
- Reichen die Hinweise? 2 am Start und 11 für neue Orte auf der ganzen Reise, dazu Sphinx, Runen, Norin und Ausgrabung. Alle Expeditionen und Relikte zusammen kosten 12, jeder Kompass 1.
- Lohnt sich der Fußweg? Es gibt 30 Wege. Jeder bringt beim ersten Mal mit 50 % 1 Treasure, in 10 % dieser Fälle 2, höchstens drei Funde pro Etappe (`ROAD`, `DOUBLE`, `FINDS`). Zum Testen erhöht.
- Der Händler tauscht jede Uncommon auch gegen eine seltene Karte. Ist das zu gut? Beim Kauf kostet jede Karte 1 Treasure (`WARE`).
- Joven und Chandler zahlen für jedes Artefakt 1 Treasure, ohne Grenze pro Etappe.
- Ist die Gilde zu bequem? Sie kostet nichts, wenn man vorher alles ausgibt.
- Der Kessel tauscht zwei Karten gegen eine zweifarbige. Lohnt sich das, oder fehlen die Karten im Deck?
- Sind zehn Runen zu schwer oder zu leicht? Mitschreiben ist möglich. Wer alle schafft, bekommt pro Etappe drei Karten und ein Buch ohne Funken.
- Cycling: Der Champion hilft einmal pro Etappe, zum Testen bewusst offen. 15 Pakete liegen bereit. Ist ein Cycling-Deck damit zu leicht oder zu stark?
- Das Goblinrennen: Setzen alle auf Grenzos Tipp, bringt jede Wette im Schnitt 1 Treasure Gewinn. Ist das zu viel? `PAYOUT`, `FAVOURITE` und `SWAY` stehen in `race.py`.
- Die Schießübung: Es gibt fünf Ballisten und zwei Orcish Cannoneers. Treffen fast alle dreimal, ist sie zu leicht. `SIZE` in `treasures.py` ist die Zielgröße, `SWEEP` in `scene.js` das Tempo.
- Ruf der Sippe: Sind eine Kreatur zum Rufen und acht für den Schatz richtig? `NEED` und `GOAL` in `rites.py`.
- Duelle: Fordert jemand einen Schwächeren immer wieder heraus? Tut der Verlust einer zufälligen guten Karte zu weh? Auswahl in `duel.purse`.
- Patriarch's Bidding: Sind drei Kreaturen eines Volkes ein fairer Preis? `OFFERING` in `rites.py`.
- Altar: Lohnt sich eine Kreatur plus Funke für zwei Karten? Reichen 23 passende Karten?
- Kookus kostet 2 Funken und gibt fünf Karten, die Jagd kostet 3 und gibt drei. Lohnt sich der Wettlauf?
- Wie stark ist der kostenlose Heimweg mit einem Kompass? Kommt jemand durch Tauschen an alle vier?
- Die Expeditionen kosten 2 Hinweise zum Freischalten. Mit 2 Hinweisen am Start ist die erste sofort bezahlbar.

Die Werte stehen in `game.py` (`TRAVEL`, `WARP`, `ROAD`, `FINDS`, `MARKET_COINS`, `MARKET_HINTS`, `MARKET_SHOW`, `DECK_MIN`, `GUILD_SPARE`, `PRIZES`), `world.py` (`BASIC_CHANCE`), `relics.py` (`FIELD`, `DIGS`), `minigames.py` (`FIRST`, `LAST`), `treasures.py` (`DEALS`, `CAMEO_COINS`, `TRIBE`, `SHOTS`, `SIZE`), `carousel.py` (`LOOK`, `LEAD`, `TIME`, `LOW`), `world.py` (`CLUE_CAP`, `default_quests`) und `sphinx.py` (`ASK`). Funken, Runden und Endspurt stellt die Spielleitung in der Lobby ein.
