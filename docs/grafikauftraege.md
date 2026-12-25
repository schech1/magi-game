# Grafikaufträge

Hier stehen Bilder, die dem Spiel noch fehlen. Jeder Auftrag nennt Motiv, Größe, Dateinamen und einen fertigen Prompt. Ist ein Bild da, kommt es nach `public/` und der Auftrag wandert nach unten zu „Erledigt“.

**Stil für alle:** 16-Bit-Pixelkunst wie auf dem SNES, passend zu [koilos.webp](../public/koilos.webp) und [torsten.webp](../public/torsten.webp). Keine Schrift, kein Rahmen, kein Logo. Porträts und Szenen sind 288 × 192 Pixel groß, gespeichert als WebP ohne Verlust.

## Offen

Gemeinsamer Anfang für jeden Prompt:

> Original 16-bit SNES-era pixel art scene, landscape 3:2, native 288x192, crisp square pixels, limited palette, dithering, no text, no frame. Every human hand has exactly four fingers and a thumb.

### 4. Norin ergreift die Flucht

- **Datei:** `public/norin.webp` (ersetzt das jetzige Bild, neu in 288 × 192 statt 144 × 144)
- **Ort im Spiel:** Fenster bei der Ankunft an einem Ort, an dem Norin gerade steht
- **Vorlage:** die Karte Norin the Wary (Time Spiral), nur als Beschreibung, nicht abmalen. Dort hat er lange dunkle Haare, geflickte Lederkleidung mit einzelnen Panzerplatten, einen Hammer auf dem Rücken und eine leuchtende Fackel mit Metallzinken. Der grüne Kapuzenmantel passt nicht.
- **Im Spiel nötig:** nichts weiter, der Dateiname bleibt

> A wiry, frightened adventurer already running away from the viewer to the right, looking back over his shoulder with wide eyes. Long wild dark hair, patched brown hide tunic with a few mismatched bone and metal armor plates on shoulder, forearm and shins, a heavy war hammer strapped to his back. In his outstretched hand a short torch with a two-pronged metal claw around a bright yellow glow. Glowing orange canyon rocks, dust clouds behind his boots, a small folded note fluttering to the ground in the foreground. Comic panic, elegant drawing, face and torch clearly readable at phone size.

### 5. Norins Figur auf der Karte

- **Datei:** die Figur `norin` in [art.js](../public/art.js), 14 × 17 Bildpunkte wie bisher
- **Ort im Spiel:** kleine Figur auf der Weltkarte
- **Motiv:** passend zu Auftrag 4: dunkle lange Haare, braune Lederkleidung, helle Panzerplatten und eine leuchtende Fackel in der Hand. Kein grüner Umhang. Die Fackel soll man auf dem Handy erkennen.
- **Im Spiel nötig:** `sprite(…, "#5d7a4a")` in scene.js färbt ihn grün ein, das kann danach weg

### 6. Sisay schenkt dir ihren Ring

- **Datei:** `public/sisay.webp` (neu)
- **Ort im Spiel:** Fenster am Ende der Reise für den letzten Fluggast der Wetterlicht. Es ist schon eingebaut und zeigt bis dahin `wetterlicht.webp`.
- **Vorlage:** die Karten Captain Sisay (Invasion) und Sisay's Ring, nur als Beschreibung, nicht abmalen
- **Im Spiel nötig:** `/sisay.webp` in die Liste in [sw.js](../public/sw.js) eintragen und die Version erhöhen

> Captain Sisay on the deck of a flying ship at sunset, a confident dark-skinned woman with black hair in a long braid, practical red captain's jacket with bronze shoulder guards, brown leather gloves on her belt. She holds a simple golden ring out toward the viewer on her open palm, as a parting gift after a shared journey. Warm, proud, slightly teasing smile. The ring glows softly in the foreground. Sails, ropes and clouds behind her. Fully clothed, dignified, friendly.

**Dazu passend:** Die Kapitänin in [wetterlicht.webp](../public/wetterlicht.webp) sieht anders aus als Sisay. Beide Bilder sollten dieselbe Person zeigen.

### 7. Tocasia älter und staubig

- **Datei:** `public/tocasia.webp` (ersetzt das jetzige Bild)
- **Ort im Spiel:** Tocasia's Dig Site
- **Im Spiel nötig:** nichts weiter, der Dateiname bleibt

> An elderly archaeologist, a woman in her late sixties, at a desert excavation at dusk. Weathered, wrinkled, clever face, grey hair in a messy bun, round glasses, brass goggles pushed up on her forehead. High-necked linen shirt, worn canvas work coat with many pockets, scarf, work gloves tucked in her belt. Covered in sand and dust, smudges on cheeks and sleeves. She carries a pickaxe over one shoulder and examines a small glowing blue Thran relic in her hand. Tent with a lantern and a half-buried ancient metal head in the dunes behind her. Dignified, dry humor, not glamorous.

### 8. Hände mit zu wenig Fingern

- **Dateien:** Bilder in `public/`, Dateinamen bleiben
- **Aufgabe:** Menschen sollen an jeder Hand vier Finger und einen Daumen haben. Verdeckte Finger sind in Ordnung. Goblins und Trolle dürfen so bleiben.

Aufgefallen beim Vergrößern:

| Datei | Stelle |
| --- | --- |
| `teferi.webp` | beide gespreizten Hände, nur vier statt fünf |
| `koilos.webp` | Chandlers Hand mit den Schlüsseln |
| `torsten.webp` | die untere Hand an der Armbrust |

Die Liste ist nur ein Anfang. Bitte alle Porträts und auch die Spielerfiguren (`hero.webp`, `mage.webp`, `knight.webp`, `elf.webp`, `dwarf.webp`) einmal vergrößert durchsehen. Tocasia und Norin werden ohnehin neu.

### 9. Ein Goblin mit seltsamem Arm

- **Datei:** `public/keepers.webp`
- **Ort im Spiel:** Shiv, vier Goblins suchen ihre Lampe
- **Aufgabe:** nur ausbessern, das Bild ist sonst sehr gut. Beim Goblin unten links passt der Winkel des ausgestreckten Arms nicht zum Körper, er scheint aus dem anderen Unterarm zu wachsen. Schulter, Ellbogen und Hand sollen eine glaubhafte Linie bilden.

> Edit only the goblin in the lower left corner: his reaching arm must start at his own shoulder, bend once at the elbow and end in a grasping hand toward the pedestal. The other arm rests as a clenched fist in front of his chest. Keep everything else in the picture exactly as it is.

### 10. Die linke Hand der Nekromantin

- **Datei:** `public/altar.webp`
- **Ort im Spiel:** Der Altar von Urborg
- **Aufgabe:** nur ausbessern, das Bild ist sonst sehr gut. Die Hand über der Schale gehört zum linken Arm, ist aber wie eine rechte Hand gezeichnet, und der Daumen fehlt. Bei einer linken Hand mit der Handfläche nach unten liegt der Daumen auf der Seite, die zu uns zeigt. Die Hand auf dem Tisch ist die rechte und bleibt so.
- **Im Spiel nötig:** nichts weiter, der Dateiname bleibt

> Edit only the raised hand above the glowing bowl. It must be her LEFT hand, palm facing down, fingers pointing to the right. The thumb is clearly visible on the side nearest to the viewer, hanging slightly down toward the bowl, next to it the index finger, then middle, ring and little finger farther away from the viewer. Exactly four fingers and one thumb. Keep the ring, bracelet, sleeve and red nails. Do not change the hand resting on the table or anything else in the picture.

### 11. Die Goblin-Rennbahn

- **Dateien:** `public/world.webp` (die Weltkarte, um einen Ort ergänzt)
- **Ort im Spiel:** ein neuer Ort auf der Weltkarte und das Fenster, wenn ihn jemand entdeckt. Das Fenster schneidet sein Bild aus der Karte aus.
- **Aufgabe:** eine kleine Rennbahn zwischen Shiv und dem Reflecting Pool, etwa ein Drittel von links und zwei Drittel von oben. So groß wie Tocasias Ausgrabung. Alle anderen Orte und Wege bleiben genau, wo sie sind, und das Bild behält seine Größe.
- **Im Spiel nötig:** Der Ort bekommt Namen, Koordinaten und Wege. Danach ziehen Grenzos Renntipp und das Verlies hierher, und die Erkundung von Shiv führt zur Rennbahn statt zum Reflecting Pool. Nach dem ersten Rennen kennt sie jeder.

> Edit the existing pixel art world map. Add one small new landmark in the empty land between the red volcano and the round reflecting pool: a shabby goblin racetrack seen from the same slightly raised angle. An oval dirt track with a crooked wooden fence, a tiny ramshackle grandstand patched together from planks, tattered red pennants on poles, a few torches, a finish arch made of bones and scrap wood, tyre-like ruts in the red dust. A little smoke and one broken cart wheel beside the track. Same 16-bit SNES palette, pixel size and evening light as the rest of the map. No text, no figures. Do not move or change anything else.

## Erledigt

### 1. Joven und Chandler

- **Datei:** [koilos.webp](../public/koilos.webp)
- **Ort im Spiel:** Caves of Koilos, die beiden Diebe kaufen Artefakte
- **Vorlage:** die Karten Joven und Chandler aus Homelands, nur als Beschreibung, nicht abmalen
- **Im Spiel nötig:** nichts weiter, der Dateiname bleibt

> Original 16-bit SNES-era pixel art scene, landscape 3:2, native 288x192, crisp square pixels, limited palette, dithering, no text, no frame. Two charming medieval thieves inside a dark cave lit by teal crystals. Left: a broad, grim man with long brown hair, black painted eyes, a sleeveless grey tunic, leather bracers and crossed arms. Right: a slim, grinning man with a patterned headscarf, an open white shirt under a black vest, a ring of lockpicks dangling from his fingers. Between them an open sack full of stolen brass artifacts with a warm golden glow. Witty, elegant, slightly dangerous mood. Both faces clearly visible and readable at phone size.

### 2. Begegnungen auf der Straße

- **Dateien:** `public/road-0.webp` bis `public/road-7.webp`
- **Ort im Spiel:** Begegnungsfenster beim Reisen zu Fuß
- **Einbindung:** `roadside` in scene.js wählt Bild und Text mit demselben Index aus `encounters`.

Gemeinsamer Anfang für jeden Prompt:

> Original 16-bit SNES-era pixel art scene, landscape 3:2, native 288x192, crisp square pixels, limited palette, dithering, no text, no frame. Moonlit medieval country road at the edge of a fir forest, warm lantern light, dry humor.

| Datei | Danach anhängen |
| --- | --- |
| `road-0.webp` | A wealthy, sweating merchant in velvet with far too many suitcases, handing over a single gold coin. |
| `road-1.webp` | Three embarrassed highwaymen sitting tied up under a tree, an open purse of gold coins in the foreground. |
| `road-2.webp` | An abandoned wooden cart with a broken wheel and a small glowing treasure chest, no people. |
| `road-3.webp` | A tilted noble carriage missing a wheel, an aristocrat clutching a slipping powdered wig. |
| `road-4.webp` | A large troll under a mossy stone bridge, scratching its head, holding out a gold coin with an ashamed look. |
| `road-5.webp` | Card players around a campfire, one of them staring in disbelief at an empty spot with cards left behind. |
| `road-6.webp` | A single old leather boot on a milestone, a gold coin gleaming inside it. |
| `road-7.webp` | A small goblin holding a huge map upside down, looking up with admiration. |

### 3. Feuerprobe in Benalia

Bei der Feuerprobe zeigt der Schießstand [range-fire.webp](../public/range-fire.webp). Der flammende Bolzen und der Abendhimmel unterscheiden die Szene von der normalen Schießübung. Die Zielscheibe bewegt sich auf derselben Höhe wie in [range.webp](../public/range.webp). Das Visier bleibt ein separates Sprite.
