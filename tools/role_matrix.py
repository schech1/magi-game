"""Count how often every role appears in every colour and write docs/rollenmatrix.md.

py tools/role_matrix.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import game
from world import COLORS, ROLES

NAMES = dict(zip(COLORS, ["Weiß", "Blau", "Schwarz", "Rot", "Grün"]))
THIN = 3    # fewer different cards than this and the black market soon has no real choice

def count(cards):
    cells = {}
    for c in cards:
        for role in c["tags"]:
            if role in ROLES:
                for k in c["color"] or "-":
                    cells.setdefault((role, k), {}).setdefault((c["name"], len(c["color"]) > 1), []).append(c)
    return cells

def cell(found):
    mono = {n: len(x) for (n, gold), x in found.items() if not gold}
    gold = {n: len(x) for (n, g), x in found.items() if g}
    if not found:
        return "**–**"
    text = f"{len(mono)} ({sum(mono.values())})" + (f" +{len(gold)} ({sum(gold.values())})" if gold else "")
    return f"**{text}**" if len(mono) < THIN else text

def table(cards):
    cells = count(cards)
    lines = ["| Rolle | " + " | ".join(NAMES.values()) + " | Farblos |", "|---|" + "---|" * 6]
    for role in ROLES:
        lines.append(f"| {role} | " + " | ".join(cell(cells.get((role, k), {})) for k in COLORS + "-") + " |")
    return "\n".join(lines), cells

if __name__ == "__main__":
    cards = [c for c in game.new()["cards"].values() if c["kind"] == "normal"]
    text, cells = table(cards)
    thin = []
    for role in ROLES:
        for k in COLORS:
            found = cells.get((role, k), {})
            if len([1 for (_, gold) in found if not gold]) < THIN:
                names = ", ".join(f"{n} ×{len(x)}" + (" (mehrfarbig)" if gold else "") for (n, gold), x in sorted(found.items()))
                thin.append(f"| {role} | {NAMES[k]} | {names or 'keine'} |")
    (ROOT / "docs" / "rollenmatrix.md").write_text(f"""# Rollenmatrix

Wie oft jede Rolle in jeder Farbe vorkommt. Gezählt sind die {len(cards)} normalen Karten, also alles, was Quests, Basar und Schwarzmarkt ausgeben. Neu erstellen nach einem Import: `py tools/role_matrix.py`

**So liest du sie:** `10 (54)` heißt zehn verschiedene einfarbige Karten, zusammen 54 Exemplare. `+2 (8)` sind mehrfarbige Karten dieser Farbe. Fett ist alles unter {THIN} verschiedenen einfarbigen Karten. Eine Karte kann mehrere Rollen haben.

{text}

## Dünne Stellen im Einzelnen

| Rolle | Farbe | Vorhanden |
|---|---|---|
""" + "\n".join(thin) + """

Nicht jede Lücke muss gefüllt werden: Weiß hat im alten Magic kaum Ramp, Grün keine Counterspells.

Die Rollen erkennt das Programm am Kartentext. Falsche Zuordnungen korrigierst du mit `py cards.py role "Kartenname" +Rolle -Rolle`.

[Kartenimport](kartenimport.md) · [Projektübersicht](../README.md)
""", encoding="utf-8", newline="\n")
    print(text)
