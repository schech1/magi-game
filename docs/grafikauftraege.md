# Grafikaufträge

Hier stehen Bilder, die dem Spiel noch fehlen. Jeder Auftrag nennt Motiv, Größe, Dateinamen und einen fertigen Prompt. Ist ein Bild da, kommt es nach `public/` und der Auftrag wandert nach unten zu „Erledigt“.

**Stil für alle:** 16-Bit-Pixelkunst wie auf dem SNES, passend zu [koilos.webp](../public/koilos.webp) und [torsten.webp](../public/torsten.webp). Keine Schrift, kein Rahmen, kein Logo. Porträts und Szenen sind 288 × 192 Pixel groß, gespeichert als WebP ohne Verlust.

## Offen

Zurzeit sind keine Motive offen.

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
