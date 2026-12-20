# Prüfergebnisse der spielbaren Version

- Acht Python-Tests lokal und unter Python 3.11 auf dem LAN-Server bestanden. Dazu gehören verdeckte Vorschauen, Länderboni, acht Petschaften, Handel, Rückgabe, gleichzeitige Ansprüche in serialisierter Reihenfolge, Swiss mit 2, 4, 7 und 8 Spielern und wiederholte Befehle. Bei 2000 Ziehungen aus dem vollen grünen Demobestand gab es 988 Fremdfarbentreffer.
- Playwright mit zwei getrennten Chrome-Profilen, 1250 × 800 und 390 × 844. Lobby, Hinweis, Annahme, Pool, Deckbau, Auslosung, gegenseitige Ergebnisbestätigung und Sieger funktionierten über die LAN-Adresse.
- tabletest.py mit acht parallelen Zugangstokens und separater Spielleitung. Nach Vergrößerung der Warteschlange gelang der Durchlauf. Ein legendäres Exemplar, 40 verschiedene weitere Karten, 3 bzw. 5 Länder nach einem bzw. zwei Abschlüssen und drei Swiss-Runden mit eindeutigem Sieger. Die Leitung setzte die Ergebnisse im Test. Es wurden keine physischen Duelle gespielt.
- Nicht im Gerätebetrieb geprüft sind iPhone, Android, TV, Offline-Installation, Abbruch während der Kartenwahl, ein kompletter Abend mit acht Personen und die Wiederherstellung aus einer Datensicherung.

## Grenzen dieser Version

Die App liefert eine spielbare erste Kampagne. Es fehlen insbesondere ein übergreifender Schutz derselben Sammlung in verschiedenen Räumen, ein vollständiger NPC- und Regeleditor, Questreihen, Bestandsvorschau, Erweiterungspakete, eigene zeitgesteuerte Welt-Events, Auktionen, Koop-Aufträge und eine dauerhafte Benutzerverwaltung. Handel unterstützt einzelne Karten, Gegenvorschläge und Schätze. Bei ausgegebenen Exemplaren kontrolliert die Leitung die Reihenfolge der Rückgabe. Die Länder sind Mengenzähler. Es gibt keine automatische Garantie für die Deckqualität.
