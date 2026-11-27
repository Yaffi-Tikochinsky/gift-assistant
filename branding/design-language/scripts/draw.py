"""Random draw for the wildcard direction of the design-language skill.

Real randomness (unseeded), so two runs suggest different starting points. The draw is a
prompt to break habits, not a rule: drop any item that would fail the quality gate.

Usage: python draw.py [mood words...]      e.g.  python draw.py festive gifts
"""

import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

APPROACHES = {
    "typography-led": ["Swiss / International", "Editorial magazine", "Kinetic type", "Hand-lettered accent"],
    "line and mark": ["Monoline illustration", "Data-as-ornament", "Architectural / blueprint", "Hairline pattern"],
    "structure and layout": ["Bento grid", "Ticket / label system", "Index / catalog", "Ma (negative space)"],
    "surface and depth": ["Letterpress / stationery", "Dark premium", "Single gradient field", "Layered planes"],
}
INSPIRATION = [
    "a museum exhibition poster", "a perfume or chocolate box", "a vintage train timetable",
    "a modern bank note", "a botanical field guide", "a theatre playbill", "a watch dial",
    "a hotel key card and room folio", "a pharmacy label system", "an airport wayfinding sign",
    "a sports scoreboard", "a recipe card box", "a stamp sheet", "a fabric swatch book",
    "a printed wedding invitation", "a record sleeve", "a seed packet", "a map legend",
]
CONSTRAINTS = [
    "use only one typeface family", "no rounded corners anywhere", "one strong diagonal in the layout",
    "the main number at least 4x the body size", "color only on interactive elements",
    "a dark background", "all illustration in a single continuous line", "a strict 12-column grid with one break",
    "text set in two sizes only", "one full-bleed color band", "no borders, only spacing and tone",
    "every graphic built from circles", "an oversized Hebrew letter as the hero",
]
MOODS = ["Quiet / restrained", "Festive / energetic", "Quiet luxury", "Warm / community", "Precise / technical"]


def csv_palette(words):
    path = HERE / "references" / "third-party" / "ui-ux-pro-max" / "colors.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    matching = [r for r in rows if any(w.lower() in (r["Product Type"] + " " + r["Notes"]).lower() for w in words)]
    # a few unrelated palettes join the pool, so the seed is not always the same obvious match
    return random.choice(matching + random.sample(rows, 4))


def main():
    words = sys.argv[1:]
    group_a, group_b = random.sample(list(APPROACHES), 2)
    palette = csv_palette(words)
    print("Wildcard draw (a starting point, not a rule):")
    print(f"- Approach: {random.choice(APPROACHES[group_a])} + {random.choice(APPROACHES[group_b])}")
    print(f"- Inspired by: {random.choice(INSPIRATION)}")
    print(f"- Constraint: {random.choice(CONSTRAINTS)}")
    print(f"- Mood twist: borrow one trait from '{random.choice(MOODS)}'")
    print(f"- Palette seed: #{palette['No']} {palette['Product Type']} "
          f"(primary {palette['Primary']}, accent {palette['Accent']}, bg {palette['Background']})")


if __name__ == "__main__":
    main()
