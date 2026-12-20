# LAN-Betrieb

Der Dienst nebelpfad.service bindet 192.168.1.249 auf Port 8787. Er verwendet ein dynamisches Systemkonto, den Versionslink /opt/nebelpfad/current und /var/lib/nebelpfad/game.sqlite3. Die Statusprüfung erfolgt über systemctl status nebelpfad.service, die Diagnose über journalctl -u nebelpfad.service. Die Daten bleiben beim Wechsel einer Version erhalten.

Vor Änderungen die laufende Datei mit der SQLite-Backup-Funktion sichern. Alternativ den Dienst stoppen, den kompletten Datenordner inklusive Dateirechten sichern und wieder starten. Für eine Wiederherstellung den Dienst stoppen, die aktuelle Fassung separat sichern, die Sicherung unter denselben Eigentumsrechten einspielen und wieder starten. Danach einen bekannten Raum im bisherigen Browser aufrufen.

Für Updates den Laufzeitcode, demo_cards.json, public, test_game.py und deploy als Archiv nach /tmp/nebelpfad-release.tgz übertragen. Prüfsumme abgleichen. Im bestehenden /opt/nebelpfad das geprüfte deploy/install.sh ausführen. Das Skript benötigt administrative Rechte, testet vor dem Umschalten und startet den Dienst neu. Vor einem Rollback den Link current auf das vorherige Versionsverzeichnis zurücksetzen und neu starten. Datenformat vorher abgleichen.

Die Freigabe ist für das eigene LAN bestimmt. Die HTTP-Verbindung verschlüsselt den Raumzugang nicht. Für die Installation auf Handys einen vertrauenswürdigen HTTPS-Namen mit Reverse Proxy einrichten. Eine neue Domain hat einen anderen Browserspeicher. Deshalb vor einer Kampagne die endgültige Adresse festlegen. Den TV-Link aus der Navigation am Fernseher öffnen. Ohne kompatiblen Browser kann man den Bildschirm spiegeln.
