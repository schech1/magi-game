# Bauprompt für Magic Expedition

**Status — Konzept freigegeben zur Durchsicht. Umsetzung wartet auf ein ausdrückliches Startsignal.**

Du bist für Game Design, Entwicklung, Tests und Dokumentation dieses Projekts verantwortlich. Dieser Auftrag ist eigenständig lesbar. Die folgenden Regeln berücksichtigen die jüngsten Entscheidungen aus der Konzeptphase.

**Startbedingung.** Erst wenn ich dir ausdrücklich sage, dass du mit diesem Bauprompt loslegen sollst, darfst du das Projekt bearbeiten, Code schreiben, Abhängigkeiten installieren, Server kontaktieren oder etwas bereitstellen. Das Lesen, Besprechen und Überarbeiten des Prompts gilt noch nicht als Start. Nach dem Start arbeite in spielbaren Schritten bis zur vollständigen Umsetzung. Benenne Annahmen, zeige Zwischenergebnisse und prüfe sie. Rückfragen sind nur bei echten Blockaden nötig.

## 1. Was wir bauen

Baue eine deutschsprachige, auf Smartphones installierbare Progressive Web App für einen gemeinsamen Spieleabend mit zwei bis acht Spielern und einer Spielleitung. Die Spielleitung kann selbst einen der acht Plätze belegen. Ergänze einen Solomodus zum Testen von Inhalten.

Die Spieler reisen gleichzeitig durch eine düstere Fantasywelt, erfüllen Quests, tauschen Karten und verbessern über mehrere Runden ihr Deck. Die App verwaltet eine tatsächlich vorhandene Magic-Kartensammlung in einem Ultimate-Guard-Binder. Die Duelle spielen wir mit echten Karten am Tisch. Die App übernimmt Paarungen, Ergebniserfassung, Weltveränderungen und den Turnierabschluss. Eine Simulation der Kartenduelle gehört nicht zum Auftrag.

Die Hauptziele sind ein spielbares Deck für jeden, spannende Entscheidungen trotz knapper Karten und möglichst wenig Verwaltungsaufwand am Tisch. Die Gruppe soll miteinander verhandeln, rätseln und auf eine gemeinsame Welt reagieren können.

### Verbindlichkeit

- Die beschriebenen Spielregeln gelten als Vorgabe. Mit **Testwert** oder **Vorschlag** bezeichnete Details sind veränderbare Ausgangswerte. Halte sie in Kampagnenvorlagen und im Editor konfigurierbar.
- Trenne Inhalte, Spielregeln und Darstellung. Karten, Regionen, NPCs, Dialoge, Belohnungen, Ereignisse und Questketten müssen sich später über den Editor erweitern lassen.
- Echte Bestände haben Vorrang. Solange meine Binderliste fehlt, nutze klar gekennzeichnete, getrennte Demodaten. Erfinde keine Angaben über meine Sammlung.

## 2. Spielabend und Turnier

Die Spielleitung erstellt eine Kampagne, wählt Welt, Inventar, Regelvorlage, Rundenzahl und Zeitlimits. Beitritt per QR-Code oder kurzem Raumcode und Namen. Spieler benötigen kein dauerhaftes Konto. Speichere ihren Zugang für eine Wiederverbindung.

Jede Runde hat folgende Schritte.

1. Questphase mit gleichzeitiger Bewegung, Quests, Handel und Events.
2. Offene Entscheidungen abschließen, Rückgaben verbuchen, neue Karten ausgeben und Decks bauen.
3. Paarungen bekannt geben und Paper Magic spielen.
4. Eine Seite meldet das Ergebnis, die andere bestätigt. Die Spielleitung kann Konflikte klären.
5. Tabelle, Welt, persönliche Fortschritte und AP für die nächste Phase aktualisieren. Nach der letzten Runde den Sieger ermitteln, die Chronik anzeigen und die Rückgabe organisieren.

| Runde | Deckgröße für das anschließende Duell | Testwert für AP | Testwert für die Questzeit |
|---|---:|---:|---:|
| 1 | 30 Karten | 16 | 20 Minuten |
| 2 | 40 Karten | 12 | 15 Minuten |
| Ab 3, auch in Runde 4 | 60 Karten | 12 | 15 Minuten |

Die Kartensammlung der Spieler bleibt über die Runden erhalten. Runde eins dient der Entdeckung, Runde zwei der Spezialisierung, spätere Runden bieten anspruchsvollere Quests und stärkere Einzelkarten. Für den ersten Test gilt die angegebene Deckgröße als Mindestgröße. Der Veranstalter kann genaue Größen festlegen.

- Standardmäßig drei frei konfigurierbare Swiss-Runden. Die erste Runde wird gelost. Danach möglichst gleich viele Punkte paaren, Wiederholungen vermeiden, unvermeidbare Wiederholungen erklären und Freilose gleichmäßig verteilen. Unterstütze auch ungerade Spielerzahlen, Rückzug und nachträgliche Ergebniskorrekturen.
- Testwert für die Wertung sind 3 Punkte für einen Sieg, 1 für ein Unentschieden und 0 für eine Niederlage. Ein Freilos gibt 3 Punkte und zählt für Quests und Aufholmechaniken weder als Sieg noch als Niederlage.
- Lege die Entscheidung bei Gleichstand vor dem Start fest. Vorschlag für die Rangfolge sind Matchpunkte, dann die Summe der Punkte bisheriger Gegner. Bei verbleibendem Gleichstand an der Spitze entscheidet ein Best-of-One. Bei mehr als zwei Gleichplatzierten verwende ein kurzes ausgelostes K.-o.-Turnier mit Freilosen und einem eindeutigen Sieger. Bei einem Remis im Entscheidungsspiel folgt ein weiteres Spiel. Optional kann die Gruppe direkt bei Punktgleichheit um Platz eins ausspielen.
- Zusätzliche Best-of-One-Partien in der Arena und freie Duelle sind möglich. Trenne diese klar von Swiss-Wertung, Entscheidungsspielen und Aufholbonus. Für Arena-Belohnungen gelten persönliche Limits.
- Ergebnisse können Portale, NPCs, neue Wege, Titel, Quests und Weltzustände freischalten. Sieger erhalten etwa Einfluss auf das nächste Event. Niederlagen verbessern die Chancen auf gezielte Verstärkung.
- Die Spielleitung kann pausieren, fortsetzen, Zeit hinzufügen und Phasen wechseln. Alle Spieler können sich bereit melden. Beende die Phase auf Wunsch vorzeitig, sobald alle bereit sind. Pausen frieren Timer und Reservierungen ein.

## 3. Welt, Stimmung und Navigation

Gestalte eine melancholische Dark-Fantasy-Welt in eigenständiger 16-Bit-Pixelkunst. Als Stimmungsreferenz dient die düstere Atmosphäre älterer SNES-Fantasy-Rollenspiele. Nutze neblige Wälder, verlassene Festungen, fahles Mondlicht, glühende Ruinen, gedämpfte Farben und sparsame Animationen. Orientiere dich bei der Lesbarkeit der Routen an klassischen Oberweltkarten und verzweigten Roguelike-Karten. Verwende eigene Figuren, Grafiken, Texte, Musik und Kartenlayouts. Ermögliche eigene Lore-Inhalte und vom Nutzer bereitgestellte Assets.

Fünf Hauptbiome stehen für Weiß/Ebene, Blau/Insel, Schwarz/Sumpf, Rot/Gebirge und Grün/Wald. **Alle fünf Hauptbiome sind direkt miteinander verbunden.** Jeder andere Biomwechsel braucht genau eine Bewegung. Zeige auf dem Handy bevorzugt die Wege des ausgewählten Orts, damit sich die Verbindungen nicht überlagern. Zusätzliche Orte erhalten eigene, überschaubare Wege. Testwert für eine ausgebaute Welt sind etwa 18 Orte und 30–40 Quests.

Die Karte zeigt Positionen, NPCs, Händler, Questsymbole, persönliche Erschöpfung, Reisekosten, Ereignisse und die Stärke der Ley-Linien. Zeige Farben und Funktionen zusätzlich mit Symbolen und Text. Halte konkrete verdeckte Karten geheim.

Verteile folgende besondere Orte sinnvoll auf der Karte.

- **Sich entfaltende Wildnis** mit einmaliger persönlicher Quest für Nichtstandardländer wie Ash Barrens und Evolving Wilds sowie hilfreiche Artefakte. Prüfe, dass die hinterlegten Exemplare für die Gruppe reichen.
- **Schreine** in jedem Biom zum Tauschen eigener Standardländer im Verhältnis 1 zu 1 gegen die dortige Grundfarbe. Das ist eine eigene Spielaktion.
- **Basar von Bagdad** für Handel, die persönliche Petschaft-Quest und Händler.
- **Arena** für freiwillige Best-of-One-Duelle.
- **Hof des Schrottsammlers** für die Abgabe entbehrlicher Karten.
- **Rätsel-Sphinx**, Spezialisten für Deckschwächen, verborgene Orte und später wandernde Händler, Grenzgebiete und wechselnde Welt-Events.

## 4. AP, Schätze, Hinweise und Fortschritt

Testwerte sind 1 AP pro Bewegung, 2 AP pro einfacher Quest, 3 AP pro anspruchsvoller Quest und 4 AP pro legendärer Quest. Handel und die Nutzung von Hinweisen kosten standardmäßig keine AP. AP werden zu Phasenbeginn neu gesetzt. Schätze und Hinweise bleiben erhalten.

- Schätze dienen als Währung für Händler, Auktionen, Bestechung und besondere Aufträge. Hinweise liefern Informationen, decken Angebote auf oder schalten bestimmte Rätsel frei. Quests können beide Ressourcen zusätzlich zu Karten vergeben. Plane früh erreichbare Quellen für Hinweise ein.
- Testwert für den Aufholbonus nach einer Swiss-Niederlage ist 1 zusätzlicher AP in der nächsten Questphase, ab zwei Niederlagen in Folge 2 zusätzliche AP insgesamt. Siege setzen die Serie zurück. Ein optionaler Abzug von 1 AP für ausschließlich siegreiche Spieler ist standardmäßig deaktiviert. Prüfe die Auswirkungen im Spieltest.
- Der Schrottsammler tauscht Karten gegen AP, Schätze oder Hinweise. Testwert sind zwei entbehrliche Nichtlandkarten für 1 AP, höchstens einmal pro Phase. Schütze Standardländer und gebundene Questkarten. Verhindere Endlosschleifen aus Belohnung, Verwertung und erneutem Questabschluss.
- Unterscheide aktuellen Besitz, jemals besessene Karten, dauerhafte Freischaltungen und verbrauchte Karten. Spezialisierung kann Quests öffnen oder sperren. Beispielhaft schafft ein hoher Grünanteil Vertrauen im Wald, viele schwarze Karten wecken Misstrauen bei einem Orden. Standardländer zählen standardmäßig nicht für Farbruf. Keine dauerhaften AP-Rabatte durch Farbspezialisierung. Eine einfarbige Strategie soll knapp möglich bleiben.
- Jeder Ort hat mindestens eine wiederholbare, grundsätzlich zugängliche Basisquest. Besondere persönliche oder globale Limits dürfen sie nicht sperren. Falls keine geeigneten Karten mehr verfügbar sind, biete eine klar angekündigte Ressourcenalternative an. Kein AP-Verbrauch für eine nicht lieferbare Belohnung.

## 5. Kartenangebote und Länder

### Einmalige Einstiegsquest pro Biom

Jeder Spieler darf pro Kampagne in jedem Biom einmal ein Paket erspielen. Vorgesehen sind vier zufällige Karten des Bioms, eine mehrfarbige Karte mit der Biomfarbe und die regulären Standardländer nach der folgenden Regel. Biete die Einstiegsquest bevorzugt als erste Quest an. Der Länderbonus wird pro Quest genau einmal gezählt. Der einmalige Anspruch auf das Paket bleibt bei einem Phasenwechsel verbraucht.

### Standardländer

Führe einen getrennten Zähler **pro Spieler, Biom und Questphase**. Jede erfolgreich abgeschlossene Biomquest zählt, auch eine wiederholbare. Reisen, Vorschauen, Abbrüche und gescheiterte Versuche zählen nicht.

| Abschluss im Biom | Normaler Bonus | Reduzierter Bonus bei ausreichendem Bestand |
|---|---:|---:|
| Erster | 3 | 2 |
| Zweiter | 2 | 1 |
| Dritter | 1 | 0 |
| Ab dem vierten | Standardländer dürfen in regulären Angeboten auftauchen | Ebenso |

Zu Beginn jeder neuen Questphase startet die Folge in jedem Biom wieder von vorn. Die Länder kommen in den ersten drei Abschlüssen zusätzlich zur normalen Beute. Ab dem vierten Abschluss dürfen sie einen gewöhnlichen lokalen Angebotsplatz einnehmen.

**Testwert für „genug Länder“** sind insgesamt 12, 17 bzw. 24 eigene Standardländer bei 30, 40 bzw. 60 Karten. Prüfe die Schwelle vor jedem Abschluss neu. Der Abzug beträgt höchstens ein Land pro Bonus und kann den Bonus niemals negativ machen. Zeige die aktuelle Regel und den nächsten Bonus an. Berücksichtige Länder bereits im Besitz und digital zugewiesene Exemplare jeweils genau einmal.

Die Spielleitung kann einen separaten Grundländervorrat nach Typ und Stückzahl führen. Erlaube, überschüssige verdiente Länder als Guthaben zu führen und nur benötigte Mengen physisch auszugeben. Standardländer sind vom Spielerhandel ausgeschlossen. Nichtstandardländer sind handelbar.

### Wiederholbare Gebietsquest und verdeckte Karten

Diese Regel ist für alle fünf Hauptbiome verbindlich. Sie gilt unabhängig vom festen mehrfarbigen Platz der Einstiegsquest.

1. Erzeuge pro Angebot drei unterschiedliche verfügbare Exemplare. Platz eins ist lokal. Platz zwei passt zu einer lokalen Rolle, etwa Elf oder Ramp im Wald. Für Platz drei würfle **einmal pro Angebot mit 50 % Wahrscheinlichkeit** einen Bezug zu einer anderen Farbe aus.
2. Ohne Fremdfarbentreffer ist Platz drei lokal. Bei einem Treffer wähle aus allen vier anderen Farben. Erlaubt sind eine rein andersfarbige Karte oder eine mehrfarbige Karte mit der aktuellen Biomfarbe und der gewählten Fremdfarbe. Testwert bei vollständigem Bestand ist Gleichverteilung der vier Zielfarben und der beiden Varianten. Die 50 % gelten für das gesamte Angebot. Auch die ersten beiden Plätze sollen im Normalfall keine Fremdfarbe einschleusen.
3. **Vor der verbindlichen Questentscheidung sind die Karten verdeckt.** Zeige Geschichte, Bedingungen, Kosten, Anzahl der Angebote, erlaubte Auswahlmenge, Länderbonus und allgemeines Belohnungsprofil. Verberge Namen, Bilder, Einzelheiten, genaue Treffer und verräterische Daten in der an den Browser gesendeten Vorschau. Die Questbeschreibung darf die Chance auf fremde Karten erklären.
4. Testwert für eine Vorschau ist **ein Hinweis für das gesamte aktuelle Angebot**. Nur der betreffende Spieler sieht die drei Karten vorab. Nach dem Bezahlen der Questkosten werden die angebotenen Karten für die eigentliche Auswahl kostenlos sichtbar. So bleiben Quests auch ohne Hinweise spielbar. Bei einem garantierten Paket sieht man die erhaltenen Karten nach Abschluss.
5. Dasselbe Angebot bleibt beim Schließen, Neuladen und Wiederverbinden erhalten. Ein bereits bezahlter Hinweis wird nie doppelt berechnet. Binde die Vorschau kurz an dieselben physischen Exemplare. Testwert sind 60 Sekunden und maximal eine reservierte Vorschau pro Spieler. Nach Ablauf möglichst dasselbe Angebot weiterverwenden. Bei erzwungenem Ersatz einer bezahlten Vorschau vor Annahme kostenlos neu anzeigen oder den Hinweis erstatten. Verhindere kostenloses Neuwürfeln durch erneutes Öffnen.
6. Eine Quest erlaubt die Wahl von einer, zwei oder allen drei Karten. Bei verbindlicher Annahme sichere Kosten und Angebot gemeinsam. Eine offene Auswahl bleibt bei Verbindungsabbruch wiederherstellbar. Zeige vorab eine nachvollziehbare Regel für nicht rechtzeitig gewählte Karten, etwa automatische Auswahl der ersten zulässigen Plätze bei Phasenende. Gib übrige Exemplare sofort frei.
7. Nutze eine gewählte fremde Karte als Reiseanreiz. Zeige nach der Wahl eine passende Spur zum anderen Biom, etwa „Die Brandmale auf dem Amulett stammen aus dem Gebirge.“ Ein Antippen markiert den Weg und nennt die dort typischen Rollen. Reisen bleibt freiwillig.

### Ley-Linien und knappe Bestände

Zeige auf der Karte die Stärke jeder Farbe. Berechne sie aus real verfügbaren regulären Exemplaren, Nachfrage und aktueller Belegung. Ein reiner Besuch darf die Beute anderer nicht sofort entwerten. Teste geglättete Werte und feste Aktualisierungsintervalle. Halte die bei Annahme angezeigte Auswahlmenge stabil.

- Testwerte für starke, schwache und versiegende Linien sind bis zu drei, zwei bzw. eine wählbare Karte. Die Obergrenze der Quest gilt weiterhin. Schütze Einstiegspakete, Länderboni und zugesicherte persönliche Belohnungen. Ergänze bei Bedarf abnehmende Vorteile für wiederholtes Farmen und einen Hinweis für den ersten Besuch einer Region.
- Bei einer leeren Kategorie suche zuerst eine inhaltlich ähnliche verfügbare Karte, dann eine zufällige reguläre Karte beliebiger Farbe. Dadurch darf die tatsächliche Fremdfarbenquote bei Knappheit von 50 % abweichen. Erfasse diese Ausnahmen getrennt von der ursprünglichen Ziehung. Reservierte, vergebene, gebundene oder noch nicht zurückgegebene Karten sind ausgeschlossen.
- Erzähle den Engpass in der Welt. Beispiel für die Karte „Die schwarzen Ley-Linien flackern. Fremde Magie sickert ins Moor.“ Nach dem Aufdecken erklärt die App bei Bedarf, weshalb im Sumpf eine blaue Karte erscheint. Vorab keine konkrete Ersatzkarte verraten.
- Wenn ein gezieltes Angebot seine versprochene Rolle nicht erfüllen kann, kündige die Abweichung vor den Kosten allgemein an. Erlaube kostenfreien Abbruch. Bei leerem Bestand bleibt die Ressourcenalternative verfügbar.

## 6. Welche Karten aus meinem Binder kommen in welche Quest?

Baue dafür einen eigenen, im Editor verständlichen Bereich. Ich möchte Rollen und Wahrscheinlichkeiten bestimmen können, ohne Hunderte Einzelkarten fest mit Quests zu verknüpfen.

- Importiere CSV und JSON mit Vorschau, Spaltenzuordnung, Dublettenprüfung und Fehlerbericht. Trenne Kartendefinition und jedes physische Exemplar. Erfasse Name, Farben, Manawert, Typen, Untertypen, Seltenheit, Rollen, Archetypen, eigenen Stärkegrad, Pool und Binderposition. Erlaube mehrere Tags pro Karte, Filter, Stapelbearbeitung und eine Liste unklassifizierter Karten. Unterstütze manuelle Korrekturen automatischer Zuordnungen.
- Definiere pro Angebotsplatz verbindliche Filter, gewichtete Vorlieben und eine Ersatzreihenfolge. Lege fest, wann ein Elf, ein Ramp-Zauber oder eine große Kreatur erscheinen kann. Ziehe ohne Zurücklegen. Wähle zunächst die Rolle nach Gewicht, dann ein verfügbares Exemplar dieser Rolle. Mehrfach getaggte Karten dürfen dasselbe Exemplar nicht mehrfach belegen. Zusammensetzung und Größe einer Kategorie sollen die eingestellten Rollenchancen nicht unbemerkt verzerren.
- **Testbeispiel Wald** für den zweiten Platz der Basisquest. In Phase eins 50 % Elf, 35 % Ramp und 15 % große Kreatur. Ab Phase drei 25 % Elf, 25 % Ramp und 50 % große Kreatur. Eine eigene Elfenquest kann den Untertyp gezielt verlangen. Berücksichtige innerhalb der Rolle die Phase, das Stärkebudget und kürzlich angebotene Karten.
- Zeige mir im Editor pro Platz die aktuell passenden Binderexemplare, Engpässe bei acht Spielern sowie eine simulierte Verteilung mit und ohne Ersatzkarten. Eine Testziehung darf keine Karte im Livebestand blockieren.
- Fest zugeordnete legendäre Exemplare gelangen niemals in Zufallsangebote, Shops oder Ersatzziehungen. Behandle auch die acht Petschaften und andere fest reservierte Pakete gesondert.

### Gezielte Deckverbesserung

Der persönliche Kartenpool zeigt Farben, Manakurve, Kreaturen, Länder, Deckgröße und Rollen. Spieler können ihre vorgesehenen Deckkarten markieren, sodass sich Deck und Gesamtpool getrennt auswerten lassen. Ein Tipp auf eine fehlende Funktion zeigt erreichbare NPCs, Wege, AP-Kosten und allgemeine Chancen.

| Gesuchte Funktion | Beispiel für einen NPC oder Auftrag |
|---|---|
| Spotremoval | Kopfgeldjäger mit gezieltem Auftrag |
| Massremoval | Teures Ritual einer Seherin, einmal pro Spieler und Phase |
| Counterspells | Wächter eines versunkenen Archivs |
| Günstige Kreaturen | Söldnerlager mit Filter für Manawert bis 2 |
| Card Draw | Archivar mit verschollenen Schriftrollen |
| Ramp | Waldhüter mit einer Quest für Manaquellen |
| Farbfixing | Kartografin in der Wildnis oder Artefakthändler |

Eine gewöhnliche Suche erhöht das Gewicht der gewünschten Rolle. Ein teurer Spezialauftrag sichert bei verfügbarem Bestand einen passenden Platz. Die konkrete Karte bleibt vorab verdeckt. Trenne im UI klar zwischen erhöhter Chance und garantiertem Treffer. Ein Hinweis zur Vorschau bleibt eine eigene Entscheidung.

## 7. Interaktion am Tisch

- **Handel** ist erlaubt, wenn beide Spieler am Basar sind oder mindestens eine Seite aktuell eine Petschaft besitzt. Prüfe den Zustand bei Abschluss erneut. Unterstütze handelbare Karten, Schätze und Hinweise. Beide stimmen der letzten Angebotsversion zu. Änderungen setzen Zustimmungen zurück. Sperre angebotene Exemplare für Parallelaktionen und buche beide Seiten gemeinsam. Zeige bei ausgegebenen Karten die notwendige physische Übergabe an.
- **Petschaften** gibt es genau achtmal, je zweimal Azorius, Orzhov, Dimir und Rakdos. Jeder Spieler kann die persönliche Quest einmal pro Kampagne abschließen. Gestalte Antworten so, dass die Spieler die Gilde beeinflussen können. Ausverkaufte Optionen verschwinden. Sichere das gewählte Exemplar beim Bestätigen. Bei einer gleichzeitigen Vergabe bleiben Kosten und Questanspruch erhalten, bis eine verfügbare Wahl gelingt. Als Ausnahme von Zufallsangeboten darf die Gildenzugehörigkeit vorab erkennbar sein.
- **Rätsel-Sphinx** stellt dynamische Fragen über andere Spieler. Beispiele sind der größte Bestand roter Karten, die meisten Niederlagen oder der Besitzer von Keeper of Kookus aus einer legendären Quest. Friere den relevanten Stand beim Stellen der Frage ein. Verwende nur sinnvoll beantwortbare Fragen. Behandle Gleichstände eindeutig, vermeide private Listen als Lösungshinweis und stelle Besitzfragen erst nach einer öffentlich bekannten Vergabe. Testwert für eine richtige Antwort ist ein Hinweis oder ein Schatz.
- **Händler** können beim Besuch Karten aus dem regulären Bestand in ein zeitlich begrenztes Sortiment übernehmen. Jede Shopkarte ist exklusiv dem Shop zugeordnet. Lege Sortiment, Preise, Laufzeit und Auffrischung fest. Wiederholtes Öffnen darf den Bestand nicht leeren. Unverkaufte Exemplare kehren in die Bibliothek zurück. Verwende für verdeckte Kaufangebote dieselbe Vorschau mit Hinweisen.
- **Weitere Module** umfassen Kooperationsquests mit beidseitiger Zustimmung, geheime Gerüchte, verdeckte Auktionen, gemeinsame Bedrohungen, zeitlich begrenzte Portale und wandernde Händler. Starke Eingriffe wie Wegzölle, Sabotage, Kartenraub oder dauerhafte Gebietssteuern bleiben optionale Ideen für spätere Spieltests.

## 8. Inventar und Spielleitung

Verwalte eine gemeinsame Datenbank mit getrennten Beständen für reguläre, legendäre, persönliche, reservierte und temporär im Shop befindliche Karten. Unterstütze zusätzlich Starterpakete, Events, Grundländer und eine Reserve für spielbare Decks. Starterpakete sind eine optionale Balancingvariante. Teste zunächst die neuen Biomquests ohne automatisch verteilte 16 Startkarten.

Jede physische Karte bekommt eine eindeutige ID sowie eine gut lesbare Adresse für meinen Binder, zum Beispiel Band 1, Seite 12, Pocket 5. Erlaube eigene Kürzel für die mit Edding beschrifteten Pockets. Führe für jedes Exemplar sowohl die digitale Zuordnung als auch den tatsächlichen Aufenthaltsort.

- Üblicher Ablauf ist verfügbar → reserviert → zugeordnet → physisch ausgegeben → Rückgabe ausstehend → verfügbar. Berücksichtige direkte Übergaben, noch nicht ausgegebene Karten, verlorene und beschädigte Exemplare.
- Nach digitaler Abgabe einer bereits ausgehändigten Karte ist sie erst nach bestätigter Rückgabe wieder verfügbar. Eine bereits im Binder verbliebene Karte braucht keine vorgespielte Rückgabe.
- Die Spielleitung sieht je Spieler Bestand, Ressourcen, Fortschritt, offene Aktionen und Änderungen. Sie kann Karten zuweisen, einfordern und Bestände korrigieren. Dokumentiere Grund, Zeitpunkt und vorherigen Zustand. Biete nach Binderposition sortierte Ausgabe- und Rückgabelisten mit Empfänger, Einzel- und Sammelbestätigung, offenen Differenzen und optionalem Helferzugang.
- Ab der zweiten Runde zeige nur Änderungen. Am Kampagnenende gleiche alle noch ausstehenden Karten mit dem Bestand ab. Verhindere Doppelbelegung desselben physischen Exemplars über Kampagnen hinweg.

## 9. Editor und Inhalte

Biete eine geschützte Oberfläche für Welten, Karten, Orte, Wege, NPCs, Dialogantworten, Quests, Händler, Belohnungen, Ereignisse und Kampagnenvorlagen. Ich will später selbst eine neue legendäre Karte importieren, einen NPC auf die Karte setzen und eine Quest mit genau diesem Exemplar veröffentlichen können.

- Trenne Sichtbarkeit, Erfüllbarkeit, Kosten und Effekte. Ermögliche verschachtelte UND-/ODER-Gruppen für Phase, Ort, aktuelle und frühere Kartenmerkmale, Ruf, Siege, Niederlagen, Ressourcen, vorherige Quests, Besuche, Weltzustand und Kooperationspartner.
- Unterstütze Wiederholungen unbegrenzt, einmal pro Spieler, einmal pro Spieler und Phase, einmal global, einmal global pro Phase und mit frei wählbarem Limit. Bei globalem Wettlauf erhält nur eine Seite die Belohnung. Allen anderen bleiben die Kosten erspart.
- Belohnungen umfassen feste Exemplare, gewichtete Pakete, Auswahl aus drei Karten, Ressourcen, neue Wege und Folgequests. Unterstütze Sammel-, Opfer-, Erkundungs-, Handels-, Ruf-, Koop-, Comeback-, Rätsel-, Welt- und legendäre Quests.
- Zeige Vorschau und Simulation mit einem wählbaren Testspieler. Prüfe leere Pools, doppelte Bindungen legendärer Exemplare, unmögliche Bedingungen, fehlende Verbindungen, unerreichbare Kosten, zyklische Abhängigkeiten und fehlende Ersatzregeln.
- Biete Entwürfe, Duplizieren, Versionen, Import und Export. Jede Kampagne hält ihren Inhaltsstand fest. Live-Änderungen brauchen einen bewussten Übernahmeschritt mit Vorschau.

## 10. Oberflächen und Betrieb

1. **Handy** im Hochformat mit gut erreichbaren Touchflächen, Weltkarte, Ort und Quests, Pool und Deckhilfe, Handel und Profil. AP, Schätze, Hinweise, Phase und Restzeit bleiben schnell erfassbar. Während der Duelle stehen Gegner und Ergebniseingabe im Vordergrund.
2. **Spielleitung** auf Laptop oder Tablet mit Liveübersicht, Editor, Inventar, Timer, Ereignissen, Paarungen, Ergebnissen und protokollierten Korrekturen. Der Wechsel zur eigenen Spieleransicht darf keine geheimen Daten offenlegen.
3. **Öffentlicher Bildschirm** über eine eigene schreibgeschützte URL im Smart-TV-Browser. Zeige Karte, Figuren, öffentliche Erfolge, Ereignisse, Paarungen, Tabelle und Timer in gut lesbarer Größe. Verberge private Pools, Angebote, Antworten und Verwaltungsfunktionen. Der Betrieb soll auf einem kompatiblen TV ohne angeschlossenen Laptop funktionieren.

## 11. Technischer Rahmen

Nutze als Ausgangspunkt einen modularen Monolithen mit TypeScript, React, Vite, Tailwind CSS, shadcn/ui, SVG für die Karte und CSS für Animationen. Ergänze vite-plugin-pwa, Node.js mit Fastify, Socket.IO, SQLite auf persistentem Speicher, Drizzle ORM und Zod. Verwende Vitest und Playwright. Plane Docker Compose und Caddy für die Bereitstellung. Prüfe beim Start das bestehende Projekt und die Zielumgebung. Dokumentiere begründete Abweichungen.

Trenne Kampagne, Welt, Questregeln, Belohnungsziehung, Inventar, Ressourcen, Handel, Turnier, Ereignisse, Editor und Darstellung in klar abgegrenzte Module. Nutze getestete gemeinsame Typen, versionierte Daten und definierte Ereignisse. Halte Regelberechnungen unabhängig von React und Netzwerk. Neue Inhalte sollen über Konfiguration funktionieren. Neue Mechaniken können über eigene Bedingungs-, Belohnungs- und Ereignistypen ergänzt werden.

- Der Server entscheidet über Zeit, Zufall, Sichtbarkeit, Berechtigungen und Zustand. Jede Aktion prüft Sitzung, Phase, Voraussetzungen, Kosten, Bestand und Limits. Buche zusammengehörige Änderungen atomar. Wiederholte Anfragen dürfen nur einmal wirken. Eindeutige Datenbankregeln schützen Exemplare und exklusive Quests.
- Übertrage nur rollenbezogen sichtbare Daten. Speichere Spielstand und offene Vorgänge nach jeder Aktion. Beim Wiederverbinden liefere den gültigen Stand. Erlaube offline eine gekennzeichnete Leseansicht des letzten bekannten eigenen Zustands. Verbindliche Aktionen erfordern die Verbindung zum Spielserver.
- Implementiere geschützte Verwaltung, Spielerzugänge, Sitzungswiederherstellung, revisionsfähige Änderungen, Migrationen, Sicherungen und überprüfbare Wiederherstellung. Speichere keine Passwörter im Repository, in diesem Prompt oder in Anleitungen.
- Vorgesehenes Deployment nach dem Startsignal ist der LAN-Server **192.168.1.249**. Prüfe Dienste und freie Ports vor der Einrichtung. Nutze einen eigenen Dienst und persistente Daten, bewahre vorhandene Anwendungen und Daten. Nutze die autorisierten Zugangsdaten ausschließlich für den Zugang. Dokumentiere Start, Update, Sicherung und Rückkehr zur vorherigen Version.
- Für die installierbare PWA benötigst du einen auf den Handys vertrauenswürdigen HTTPS-Zugang. Prüfe die vorhandene Domain- und Zertifikatslösung. Behandle eine reine HTTP-Testadresse im LAN als Browser-Test. Melde genau, ob Installation, Wiederverbindung und TV-Ansicht auf echten Geräten oder nur in der Simulation geprüft wurden.

## 12. Reihenfolge der Umsetzung nach Freigabe

1. **Als Erstes eine spielbare Strecke liefern.** Beginne mit Demo-Inventar, Lobby, zwei bis acht Plätzen, fünf direkt verbundenen Biomen, Reisen, AP, Basis- und Einstiegsquests, verdeckten Angeboten, Hinweisen, Länderfolge, privatem Pool, Spielleiteransicht und einem gespeicherten Phasenwechsel. Ermögliche einen schnellen Test mit zwei Browserfenstern. Gib nach erfolgreicher Prüfung Testadresse und Kurzanleitung an.
2. **Echten Binder anbinden.** Import, Tagging, Belohnungsprofile, begrenzte Bestände, Ley-Linien, Spezialisten, Rückgaben, Ausgabe und Deckhilfe ergänzen.
3. **Kompletten Spielabend ermöglichen.** Editor, Turnier, Ergebnisse, Aufholbonus, Welteffekte, Abschluss, Reserve und Wiederherstellung integrieren.
4. **Gemeinsames Spiel ausbauen.** Basar, Petschaften, Schrottsammler, Sphinx, Händler, Arena, Koop, Events und TV-Ansicht fertigmachen.
5. **Ausarbeiten und bereitstellen.** Atmosphäre, mobile Bedienung, Barrierearmut, Animationen, optional abschaltbare Musik und Effekte, Lasttests, PWA und Serverbetrieb prüfen. Dokumentation abschließen. Der erste spielbare Stand ist ein Zwischenziel.

## 13. Abnahmekriterien und Balancing

Schreibe reproduzierbare Regeltests, Integrations- und Browserprüfungen. Nutze für Simulationen einen festlegbaren Zufallsstartwert. Führe mindestens die folgenden Szenarien aus und dokumentiere die Ergebnisse.

- Acht parallele Spieler konkurrieren um die letzte Karte, dieselbe legendäre Quest und die letzte Petschaft einer Gilde. Kein Exemplar wird doppelt vergeben. Keine erfolglose Aktion zieht AP ab.
- Die verdeckte Vorschau enthält auch in der Netzwerkantwort keine Kartendaten. Eine Vorschau kostet einmal einen Hinweis. Neuladen, doppelte Klicks, Ablauf, Pause und Wiederverbindung sind korrekt.
- Bei ausreichendem Bestand erzeugen viele Ziehungen ungefähr 50 % Angebote mit genau einem Fremdfarbenplatz. Prüfe alle vier Zielfarben und beide Varianten. Weise erzwungene Ersatzziehungen bei Knappheit getrennt aus.
- Prüfe 3–2–1, 2–1–0, das Überschreiten der Schwelle mitten in der Folge und den Neustart pro Biom, Spieler und Phase. Der einmalige Biomauftrag bleibt verbraucht. Spielerhandel mit Standardländern ist gesperrt, der Schrein funktioniert.
- Simuliere zwei, vier und acht Spieler mit identischen und gemischten Farbwünschen, einfarbigen Strategien, leerem Rollenbestand, fehlenden Ländern und knappen Shops. Teste außerdem sieben Spieler, Freilose, Remis, Ausscheiden und Gleichstände bis zum eindeutigen Sieger.
- Prüfe Handelsabbrüche, weggetauschte Voraussetzungen, Sphinx-Gleichstände, exklusive Händlerkarten, Ausgabe, Rückgabe und fehlende Exemplare. Teste Serverneustart während einer offenen Auswahl, getrennte Rollen und öffentliche TV-Daten.
- Miss Kartenmenge, Farbpassung, Kurve, verfügbare Länder, Zahl sinnvoller Aktionen, unbrauchbare Angebote und Zeit für die physische Ausgabe. Prüfe besonders den Sprung von 40 auf 60 Karten. Bei beispielhaft 17 bzw. 24 Ländern steigt der Bedarf von 23 auf 36 Nichtlandkarten. Sechs bis neun neue Karten reichen ohne Reserven im bisherigen Pool dafür nicht aus.
- Biete vor Kampagnenbeginn eine Bestandsprüfung und vor jedem Deckbau eine Prüfung pro Spieler. Bei Lücken nutze eine vorab reservierte Abenteurergilde mit einfachen Kreaturen, günstigen Zaubern, Interaktion und Farbfixing. Teste bei Bedarf höhere spätere AP-Budgets, größere Pakete oder vorbereitete Startpakete. Zeige, wenn der physische Bestand für eine Absicherung nicht ausreicht. Leite Balancingänderungen aus Messwerten ab und dokumentiere sie.

## 14. Abschluss und Dokumentation

Erstelle die Dokumentation auf Deutsch, pflege sie während der Umsetzung und gleiche sie am Ende mit dem tatsächlich getesteten Stand ab. Liefere mindestens folgende Dateien und verlinke sie untereinander.

| Datei oder Verzeichnis | Inhalt |
|---|---|
| README.md | Einstieg, Voraussetzungen, Schnellstart, Demozugänge ohne Geheimnisse, Projektstruktur, Tests, Links und aktueller Funktionsumfang |
| docs/spielregeln.md | Vollständiges Regelbuch mit einem durchgespielten Beispiel vom Beitritt bis zum Sieger |
| docs/kurzregeln.md | Druckbare einseitige Spielhilfe für den Tisch |
| docs/spielleitung.md | Vorbereitung, Binder, Raumstart, Phasen, Korrekturen, Kartenübergabe, Konflikte und Abschluss |
| docs/spielelemente/ | Je eine eigene Seite für Welt und Bewegung, Ressourcen, Länder und Schreine, Ley-Linien, Quests, Ziehungen und Hinweise, Deckhilfe, NPCs, Händler, Handel und Petschaften, Sphinx, Arena, Events, Swiss und Weltfortschritt |
| docs/editor.md | Schrittfolgen für neue Karten, Orte, NPCs, Rollen, Dialoge, Questketten und legendäre Belohnungen mit vollständigen Beispielen |
| docs/kartenimport.md | Datenfelder, Tags, Binderbeschriftung, Beispiel-CSV und JSON, Validierung und Fehlerbehebung |
| docs/architektur.md | Modulgrenzen, Datenmodell, Zustandswechsel, Schnittstellen, Echtzeitereignisse und Erweiterungspunkte |
| docs/betrieb.md | Deployment, HTTPS, PWA-Installation, TV, Sicherung, Wiederherstellung, Updates und Fehlerdiagnose |
| docs/balancing.md | Konfigurierbare Werte, Annahmen, Simulationsresultate, Grenzen und offene Spieltestfragen |
| docs/testprotokoll.md | Geprüfte Szenarien, tatsächliche Ergebnisse, bekannte Fehler und ungeprüfte Geräte |
| Modul-READMEs | Aufgaben, öffentliche Schnittstellen, Beispiele, Abhängigkeiten und Tests der jeweiligen Komponenten |

Beschreibe für jedes Spielelement Zweck, Ablauf, Kosten, Bedingungen, Auswirkungen, Konfigurationsmöglichkeiten, Grenzfälle und mindestens ein Beispiel. Ergänze ein Inhaltsverzeichnis sowie eine druckbare Fassung von Regelbuch und Kurzregeln. Kennzeichne geplante oder noch ungeprüfte Funktionen eindeutig.

Schließe mit einem kurzen Übergabebericht ab. Nenne funktionierende Zugänge, den schnellsten Testablauf, durchgeführte Prüfungen, verwendete Annahmen, verbleibende Einschränkungen und die wichtigsten Dokumentationslinks.
