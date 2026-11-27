"""Builds references/palettes.md for the design-language skill.
Key colors come from the user's own projects (tourshuttle tokens, Dynamo design languages).
Ramps are interpolated in OKLab; contrast ratios use the WCAG 2 formula."""

import sys

OUT = sys.argv[1]


def hex_to_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def rgb_to_hex(c):
    return "#" + "".join(f"{round(max(0, min(1, v)) * 255):02X}" for v in c)


def lin(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def delin(v):
    return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def to_oklab(h):
    r, g, b = (lin(v) for v in hex_to_rgb(h))
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (x ** (1 / 3) for x in (l, m, s))
    return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s]


def from_oklab(L, a, b):
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return rgb_to_hex([delin(max(0, v)) for v in (r, g, bb)])


def mix(h1, h2, t):
    a, b = to_oklab(h1), to_oklab(h2)
    return from_oklab(*[x + (y - x) * t for x, y in zip(a, b)])


def ramp(light, dark, steps=10):
    return [mix(light, dark, i / (steps - 1)) for i in range(steps)]


def accent_ramp(color, light, dark):
    # tints toward the light neutral, shades toward the dark neutral; the key color sits at step 6
    tints = [mix(light, color, t) for t in (0.08, 0.2, 0.38, 0.58, 0.8)]
    shades = [mix(color, dark, t) for t in (0.18, 0.36, 0.54, 0.72)]
    return tints + [color] + shades


def chroma(h):
    _, a, b = to_oklab(h)
    return (a * a + b * b) ** 0.5


def vivid(c):
    return "vivid" if c >= 0.15 else ("medium" if c >= 0.08 else "muted")


def luminance(h):
    r, g, b = (lin(v) for v in hex_to_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def verdict(r):
    return "AA" if r >= 4.5 else ("AA large/UI" if r >= 3 else "decor only")


PALETTES = [
    dict(code="KINETIC", name="קינטי", mood="Festive / energetic, clean", harmony="neutral + vivid complementary pair",
         source="Dynamo design languages, 05", light="#F1ECE2", dark="#1C1712", brand="#1F6B5C", accent="#FF5B1F",
         note="The best fit for a festive product that must stay clean: warm paper, near-black type, one hot orange for the moment that matters, deep green as the quiet brand."),
    dict(code="PULSE", name="פולס", mood="Festive + editorial", harmony="warm monochrome + one red accent",
         source="Dynamo design languages, 01", light="#F4EEE3", dark="#3A0F1E", brand="#C9B79C", accent="#E5402A",
         note="Wine-dark type on cream; red only for 'today' / the chosen item. Feels like a well-printed program."),
    dict(code="INSIGNIA", name="חותם", mood="Quiet luxury", harmony="deep teal + metallic + one warm accent",
         source="Dynamo design languages, 04", light="#F2EBDD", dark="#0F3B3E", brand="#D8B25A", accent="#E0703C",
         note="Dark teal surfaces or cream pages; gold only as hairlines and small marks; orange for the single action."),
    dict(code="ARENA", name="זירה", mood="Quiet luxury, sporty", harmony="racing green + brass + coral",
         source="Dynamo design languages, 02", light="#EFE6D2", dark="#143A2F", brand="#C9A24A", accent="#E8664A",
         note="Old-club feeling: green, cream and brass; coral marks progress."),
    dict(code="BLUEPRINT", name="שרטוט", mood="Precise / technical", harmony="ink + steel + copper accent",
         source="Dynamo design languages, 03", light="#E9E4DA", dark="#23303A", brand="#9AA3A8", accent="#C46A2E",
         note="Drafting paper and ink; copper for the live value."),
    dict(code="SOLAR", name="טקס שמש", mood="Warm, dark", harmony="analogous earth + saffron",
         source="Dynamo design languages, 06", light="#FFF1D6", dark="#4E1E14", brand="#9E3A24", accent="#F2B33D",
         note="Dark warm ground (use the dark end as background), saffron for data, cream for text."),
]


def table(row_name, colors):
    cells = " | ".join(f"`{c}`" for c in colors)
    return f"| {row_name} | {cells} |"


lines = [
    "# Palettes (reference for the design-language skill)",
    "",
    "Starting points, not finished brands: adapt hue, ramp and roles to each product, and never",
    "copy one palette unchanged into two projects. Key colors come from the user's own projects",
    "(tourshuttle, Dynamo). Ramps are interpolated in OKLab and contrast ratios are computed with",
    "the WCAG 2 formula; regenerate them with the same method when adapting a palette.",
    "",
    "How to use: pick by mood, assign roles from ramp steps (never raw hex in components), keep",
    "neutrals at 70%+ of the area, brand at most 20%, accent at most 10%.",
    "",
    "## STONE & LIGHT (tourshuttle) · warm / community + quiet",
    "",
    "A complete two-layer system in production (palette layer + semantic layer, light and dark).",
    "Harmony: warm stone neutrals + sage / olive brand + dusk-blue accent + a little gold.",
    "",
    "| Ramp | Steps |",
    "|---|---|",
    "| stone | `#F8F6F0` 50 · `#F2EEE4` 100 · `#E6DFD0` 200 · `#D6CCB6` 300 · `#BDAE90` 400 · `#857560` 600 · `#554A3C` 800 |",
    "| sage | `#F0F3E8` 50 · `#E4EBD5` 100 · `#D4E0BF` 200 · `#BCCDA0` 300 · `#8A9C68` 500 |",
    "| olive | `#6D7A46` 500 · `#5A663A` 600 · `#47512D` 700 |",
    "| sky | `#EDF4F6` 50 · `#C4DBE4` 200 · `#93BCCB` 400 |",
    "| dusk | `#7D93A6` 400 · `#4C6378` 600 · `#3B4F61` 700 · `#233040` 900 |",
    "| gold | `#E8CF96` 300 · `#C9A04F` 500 · `#94702C` 700 |",
    "| clay | `#F4E2D9` 100 · `#9C553A` 600 |",
    "",
    "| Role | Light | Dark |",
    "|---|---|---|",
    "| bg | stone-50 | `#121B20` |",
    "| surface | `#FFFEFA` | `#1A262C` |",
    "| border | stone-200 | `#2B3C43` |",
    "| text | `#2A3542` | `#E7E2D6` |",
    "| text-muted | `#75695A` | `#A99D89` |",
    "| heading | dusk-900 | `#F1ECDF` |",
    "| primary | olive-600 | sage-300 |",
    "| accent / link | dusk-600 | sky-400 |",
    "| success / warning / danger | olive-500 / gold-700 / clay-600 | sage-300 / gold-300 / `#E0A083` |",
    "| art line / accent | dusk-700 / gold-500 | `#C9BFA8` / gold-300 |",
    "",
    f"Contrast: text on bg {contrast('#2A3542', '#F8F6F0'):.1f}:1 ({verdict(contrast('#2A3542', '#F8F6F0'))}), "
    f"muted on bg {contrast('#75695A', '#F8F6F0'):.1f}:1 ({verdict(contrast('#75695A', '#F8F6F0'))}), "
    f"on-primary on primary {contrast('#FBFAF4', '#5A663A'):.1f}:1 ({verdict(contrast('#FBFAF4', '#5A663A'))}).",
    "",
]

for p in PALETTES:
    neutral = ramp(p["light"], p["dark"])
    acc = accent_ramp(p["accent"], p["light"], p["dark"])
    brand = accent_ramp(p["brand"], p["light"], p["dark"])
    muted = neutral[6]
    lines += [
        f"## {p['code']} · {p['name']} · {p['mood']}",
        "",
        f"Source: {p['source']}. Harmony: {p['harmony']}. {p['note']}",
        "",
        "| Ramp | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
        table("neutral", neutral),
        table("brand", brand),
        table("accent", acc),
        "",
        "| Role | Value |",
        "|---|---|",
        f"| bg | neutral 1 `{neutral[0]}` |",
        f"| surface | neutral 2 `{neutral[1]}` |",
        f"| border | neutral 3 `{neutral[2]}` |",
        f"| text | neutral 10 `{neutral[9]}` |",
        f"| text-muted | neutral 7 `{muted}` |",
        f"| brand | brand 6 `{p['brand']}` |",
        f"| accent (one dose) | accent 6 `{p['accent']}` |",
        f"| accent-soft (backgrounds of chips/states) | accent 2 `{acc[1]}` |",
        "",
        "Contrast (computed): "
        f"text on bg {contrast(neutral[9], neutral[0]):.1f}:1 ({verdict(contrast(neutral[9], neutral[0]))}) · "
        f"muted on bg {contrast(muted, neutral[0]):.1f}:1 ({verdict(contrast(muted, neutral[0]))}) · "
        f"accent on bg {contrast(p['accent'], neutral[0]):.1f}:1 ({verdict(contrast(p['accent'], neutral[0]))}) · "
        f"bg on accent (button label) {contrast(neutral[0], p['accent']):.1f}:1 ({verdict(contrast(neutral[0], p['accent']))}) · "
        f"text on accent (dark button label) {contrast(neutral[9], p['accent']):.1f}:1 ({verdict(contrast(neutral[9], p['accent']))}) · "
        f"accent 8 on bg {contrast(acc[7], neutral[0]):.1f}:1 ({verdict(contrast(acc[7], neutral[0]))}).",
        "",
        f"Chroma (OKLCH): brand {chroma(p['brand']):.2f} ({vivid(chroma(p['brand']))}) · accent {chroma(p['accent']):.2f} ({vivid(chroma(p['accent']))}) · bg {chroma(p['light']):.3f}.",
        "",
        "If the accent fails as text on bg, use it only for marks and large UI, use accent 8 or 9 for accent text, and pick the button label (light or dark) that passes.",
        "",
    ]

import csv
from pathlib import Path

CSV = Path(OUT).parent / "third-party" / "ui-ux-pro-max" / "colors.csv"
PICK = [139, 39, 70, 192, 3, 4, 33, 26, 122, 63, 62, 10, 67, 74, 152, 149]
rows = {int(r["No"]): r for r in csv.DictReader(open(CSV, encoding="utf-8"))}
lines += [
    "## From ui-ux-pro-max (MIT) · palettes by product type",
    "",
    f"Source: third-party/ui-ux-pro-max/colors.csv ({len(rows)} palettes, see SOURCE.md and LICENSE).",
    "Each row already has roles. Chroma and contrast below are computed here. 'Vivid' = chroma >= 0.15.",
    "Search the CSV by product type for other domains; recompute chroma and contrast when adapting.",
    "",
    "| No | Product type | Primary | Secondary | Accent | Background | Foreground | Primary chroma | Accent chroma | Text/bg | On-primary |",
    "|---|---|---|---|---|---|---|---|---|---|---|",
]
for n in PICK:
    r = rows[n]
    cp, ca = chroma(r["Primary"]), chroma(r["Accent"])
    tb = contrast(r["Foreground"], r["Background"])
    op = contrast(r["On Primary"], r["Primary"])
    lines.append(f"| {n} | {r['Product Type']} | `{r['Primary']}` | `{r['Secondary']}` | `{r['Accent']}` | `{r['Background']}` | `{r['Foreground']}` "
                 f"| {cp:.2f} {vivid(cp)} | {ca:.2f} {vivid(ca)} | {tb:.1f} | {op:.1f} {verdict(op)} |")
lines += ["", "Notes from the source, for the rows above:", ""]
lines += [f"- {n} {rows[n]['Product Type']}: {rows[n]['Notes']}" for n in PICK]
lines.append("")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("written", OUT, len(lines), "lines")
