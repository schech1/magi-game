# Browser

index.html lädt qr.js, art.js, scene.js und app.js. qr.js stammt aus qrcode-generator 1.4.4 mit dem Lizenzhinweis in der Datei. art.js definiert Pixelsprites, Glühwürmchen und Tonfolgen. scene.js zeigt Titel, Karte, Begegnungen, Inventar und Spielmenü. Die Bilder sind title.webp, world.webp, guff.webp und ali.webp. Der Client ruft rpc für Aktionen auf, render aktualisiert die Ansicht. Text aus dem Raum muss vor der Ausgabe mit e maskiert werden.

Für neue Aktionen zuerst in game.py die Rechte und Transaktion ergänzen. Danach den Button mit btn oder primary erstellen und eigene Formularfelder im Klickhandler verarbeiten. Keine geheimen Daten in HTML oder in die öffentliche Sicht legen. Der Browsertest läuft mit node playtest.cjs aus dem Projektordner.

Das Manifest und sw.js dienen dem lokalen oder HTTPS-Betrieb. Beim Aktualisieren der Offline-Dateien die Cache-Version erhöhen. Der Service Worker speichert nur statische Inhalte.
