"""Analyze and search the 194 ui-ux-pro-max palettes (computed chroma and WCAG contrast).

  python palettes_db.py analyze
      reads references/third-party/ui-ux-pro-max/colors.csv
      writes references/colors-analyzed.csv (one row per palette, with computed columns)

  python palettes_db.py find [--query WORDS] [--min-/--max-primary X] [--min-/--max-accent X] [--aa] [--dark|--light] [-n 10]
      prints matching palettes, most vivid first. Searching does not load the whole file into context.

Chroma = OKLCH chroma (distance from the gray axis in OKLab): muted < 0.08 <= medium < 0.15 <= vivid.
"""

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "references" / "third-party" / "ui-ux-pro-max" / "colors.csv"
OUT = ROOT / "references" / "colors-analyzed.csv"


def srgb(h):
    h = h.strip().lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lin(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def chroma(h):
    r, g, b = (lin(v) for v in srgb(h))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return (a * a + bb * bb) ** 0.5


def luminance(h):
    r, g, b = (lin(v) for v in srgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def analyze():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
    fields = ["No", "Product Type", "Primary", "Secondary", "Accent", "Background", "Foreground",
              "On Primary", "On Accent", "Notes",
              "primary_chroma", "secondary_chroma", "accent_chroma", "background_chroma",
              "text_bg_contrast", "on_primary_contrast", "on_accent_contrast", "muted_text_contrast",
              "is_dark", "aa_all"]
    out = []
    for r in rows:
        tb = contrast(r["Foreground"], r["Background"])
        op = contrast(r["On Primary"], r["Primary"])
        oa = contrast(r["On Accent"], r["Accent"])
        mt = contrast(r["Muted Foreground"], r["Background"])
        out.append({
            **{k: r[k] for k in fields[:10]},
            "primary_chroma": f"{chroma(r['Primary']):.3f}",
            "secondary_chroma": f"{chroma(r['Secondary']):.3f}",
            "accent_chroma": f"{chroma(r['Accent']):.3f}",
            "background_chroma": f"{chroma(r['Background']):.3f}",
            "text_bg_contrast": f"{tb:.2f}",
            "on_primary_contrast": f"{op:.2f}",
            "on_accent_contrast": f"{oa:.2f}",
            "muted_text_contrast": f"{mt:.2f}",
            "is_dark": "yes" if luminance(r["Background"]) < 0.2 else "no",
            "aa_all": "yes" if min(tb, op, oa, mt) >= 4.5 else "no",
        })
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} palettes -> {OUT}")


def find(args):
    rows = list(csv.DictReader(open(OUT, encoding="utf-8")))
    words = [w.lower() for w in (args.query or [])]
    hits = []
    for r in rows:
        text = (r["Product Type"] + " " + r["Notes"]).lower()
        if words and not any(w in text for w in words):
            continue
        pc, ac = float(r["primary_chroma"]), float(r["accent_chroma"])
        if pc < args.min_primary or ac < args.min_accent or pc > args.max_primary or ac > args.max_accent:
            continue
        if args.aa and r["aa_all"] != "yes":
            continue
        if args.dark and r["is_dark"] != "yes" or args.light and r["is_dark"] != "no":
            continue
        hits.append(r)
    hits.sort(key=lambda r: float(r["primary_chroma"]) + float(r["accent_chroma"]), reverse=True)
    print(f"{len(hits)} match")
    for r in hits[:args.n]:
        print(f"#{r['No']} {r['Product Type']}: primary {r['Primary']} ({r['primary_chroma']}), accent {r['Accent']} "
              f"({r['accent_chroma']}), bg {r['Background']}, text/bg {r['text_bg_contrast']}, "
              f"on-primary {r['on_primary_contrast']}, AA all: {r['aa_all']}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("analyze")
    f = sub.add_parser("find")
    f.add_argument("--query", nargs="*")
    f.add_argument("--min-primary", type=float, default=0.0)
    f.add_argument("--min-accent", type=float, default=0.0)
    f.add_argument("--max-primary", type=float, default=1.0, help="e.g. 0.15 for soft palettes")
    f.add_argument("--max-accent", type=float, default=1.0)
    f.add_argument("--aa", action="store_true", help="all four text pairs pass 4.5:1")
    f.add_argument("--dark", action="store_true")
    f.add_argument("--light", action="store_true")
    f.add_argument("-n", type=int, default=10)
    a = p.parse_args()
    analyze() if a.cmd == "analyze" else find(a)
