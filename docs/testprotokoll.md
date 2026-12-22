# Tests und Grenzen

Stand 22. Dezember 2026.

## Geprüft

- **Regeltests:** `python3 -m unittest test_game`, 70 Tests. Sie decken unter anderem Angebote und Reservierung, Reisen und Weltenwandeln, Endspurt, Gerüchte, Schwarzmarkt, Gilde, NPC-Rat, Sphinx, Mangara, Ausgrabung, Zeitstrudel, Handel, Rückgabe und Swiss mit verschiedenen Spielerzahlen ab.
- **Tischtest:** `python3 tabletest.py` spielt gegen einen laufenden Server mit acht gleichzeitigen Spielern drei Runden bis zum Sieger. Ohne legendäre Karte im Bestand entfällt der Wettlauf um sie.
- **Im Browser auf Handygröße:** Reise, Weltenwandeln, Endspurt, Gerücht, Schwarzmarkt, Alis Stand, Tocasias Ausgrabung, Mangara, graue Orte und Quests, Bezahlabfrage, Schrein, Portal, Nebel, Zeitstrudel (auch in der Fernsehansicht mit acht Spielern), Gilde und die drei Fragen der Sphinx. Meisterfrage und ihr Preis sind nur durch Regeltests geprüft.

## Nicht geprüft

- `playtest.cjs` erwartet noch Beschriftungen aus der Zeit vor den Funken und muss angepasst werden.
- Echte iPhones und Android-Geräte, Fernseher, Installation als App über HTTPS, Wiederherstellung aus einer Sicherung und ein ganzer Abend mit acht Menschen.

## Grenzen

- Kein Schutz, wenn derselbe Binder in zwei Räumen verwendet wird.
- Bei getauschten, schon ausgegebenen Karten kontrolliert die Spielleitung die Reihenfolge der Rückgabe.
- Keine Garantie für ein spielbares Deck, vor allem nicht für genügend Länder.
- Noch nicht gebaut: Questreihen und der echte Gildenpool.
