# Browser

index.html lädt qr.js, art.js, scene.js und app.js. qr.js stammt aus qrcode-generator 1.4.4 mit dem Lizenzhinweis in der Datei. art.js definiert Pixelsprites, Glühwürmchen und Tonfolgen. scene.js zeigt Titel, Karte, Begegnungen, Inventar und Spielmenü. Die Spielgrafiken liegen als WebP-Dateien neben index.html. Der Client ruft rpc für Aktionen auf, render aktualisiert die Ansicht. Text aus dem Raum muss vor der Ausgabe mit e maskiert werden.

Für neue Aktionen zuerst in game.py die Rechte und Transaktion ergänzen. Danach den Button mit btn oder primary erstellen und eigene Formularfelder im Klickhandler verarbeiten. Keine geheimen Daten in HTML oder in die öffentliche Sicht legen. Der Browsertest läuft mit node playtest.cjs aus dem Projektordner.

Das Manifest und sw.js dienen dem lokalen oder HTTPS-Betrieb. Beim Aktualisieren der Offline-Dateien die Cache-Version erhöhen. Der Service Worker speichert nur statische Inhalte.

## Minispiele

Die fünf Manasymbole in art.js folgen der Farbreihenfolge W, U, B, R, G. Die Positionen der Steine in scene.js beziehen sich auf die Fassungen in runes.webp und pentagram.webp.

Für Grenzos Rennen nutzt race.js die 384 × 256 Pixel große Strecke track.webp. Die acht Bilder in chariots.webp sind je 96 × 64 Pixel groß. Die beiden Spalten zeigen die Galoppphasen. Die Reihen zeigen von oben nach unten Rote Mütze, Hörnerhelm, Augenklappe und Federbusch. Die Porträts racer0.webp bis racer3.webp folgen derselben Reihenfolge. Der Geist liegt separat in wisp.webp.

Die älteren Zeichenprogramme unter tools erzeugen frühere Fassungen der Porträts und Minispiele. Insbesondere race_art.py verwendet eine andere Bildaufteilung. Für Experimente mit diesen Programmen einen separaten Ausgabeordner wählen.
