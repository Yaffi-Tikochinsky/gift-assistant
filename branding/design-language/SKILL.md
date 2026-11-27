---
name: design-language
description: Create a design language (visual direction) for a website or app UI that looks like the work of a senior graphic designer, not a template. Use when asked for a design language, visual direction, look and feel, brand style, or "make it beautiful / professional" for a product's interface.
---

# Design language

The goal is work a client would pay a senior designer for. A design language is an IDEA
expressed visually, not a color scheme applied to a generic layout.

## 1. Understand the product before drawing
- Read the existing code, README, branding folders and any reference files first.
- List the product's REAL data and moments: what numbers, states, entities and events it has
  (e.g. scores, streaks, dates, constraints, approvals). The graphics will be built from these.
- List what makes the product different. The design should make that difference visible.
- If the user gave a reference of quality (a file, a site), study what makes it work and
  match that bar.

## 2. One metaphor per direction
- Each direction starts from a metaphor for the product (a race track, a score, a blueprint,
  a seal...), and the metaphor must turn the product's real data into vector graphics:
  position, length, size or fill encode actual values (e.g. a runner's place on the track
  IS their score; each sun ray IS a day).
- Directions must differ in IDEA, not only in palette. If two directions share a layout and
  differ only in colors and fonts, one of them is not a direction. Replace it.
- Prefer 3 to 6 directions, each developed in depth, over many shallow ones.

## 3a. Choose the mood first (it sets color, type, shape and motion)
Restraint is not a goal in itself. A dull, faded page is a failure as much as a noisy one.
Before drawing, name the mood from the domain, the audience and the key moment, and state it
in one line on the exploration page. Moods can be combined (e.g. "festive + classic").
The table is a compass with starting points, not a recipe (see 3c).

| Mood | Fits | Color | Type | Shape | Motion budget |
|---|---|---|---|---|---|
| Quiet / restrained | finance, health, legal, admin tools, dashboards | neutrals + 1 low-chroma accent | calm sans, tabular numbers | thin lines, lots of air | minimal, functional only |
| Festive / energetic | gifts, celebrations, events, kids, food, fitness, games | calm base (neutral or pastel); pastel surfaces may be dominant; one medium-strength accent for the focal point; electric colors only when the subject calls for it (see 3d) | bold display (700 to 900) against light text; big numbers; strong size contrast | crisp lines, dots, arcs and precise geometric marks; pastel fills may be large, saturated fills stay small | one celebratory moment per flow + quick, springy micro-interactions |
| Quiet luxury | jewelry, judaica, premium brands, high-end services | deep base (navy, ink, bottle green, burgundy) + metallic used only as fine detail | high-contrast serif + refined sans | hairlines, frames, generous margins, few elements | slow and soft (fades, gentle lifts) |
| Warm / community | groups, education, social, nonprofits | warm mid-tones, 2 accents | friendly rounded sans | soft corners, hand-drawn touches | gentle, encouraging feedback |
| Precise / technical | dev tools, engineering, data | cool neutrals + 1 signal color | mono or grotesk, strict scale | grid, rulers, diagrams | snappy, informative |

- The mood must be felt within one second of seeing the screen. Check this explicitly.
- Audience adjusts the mood, it does not erase it (e.g. a conservative audience gets
  festive colors and bold type, but classic forms, modest imagery and no human figures).

## 3b. Discipline (holds in every mood)
- Graphics encode data; decoration never replaces meaning.
- One coherent system per direction: a fixed palette, one shape language, one icon family,
  one stroke system.
- The number of accent colors comes from the chosen mood, not from taste in the moment.
- Effects are chosen, not stacked: no glow + glass + gradient on the same element; no emoji
  as icons; no generic icon-kit tile on every card; not "icon in rounded square + title +
  chips" as the whole layout.
- Motion follows the mood's budget and is always tied to an event. No looping decorative
  motion; dashed lines never flow. One exception: a signature gradient may sweep while the
  product is working (e.g. the agent is thinking) and stops when it finishes; respect
  prefers-reduced-motion.

## 3c. Creativity (very important: never one fixed style)
The mood says what the user should FEEL; it never dictates a single look. Designs must not
repeat themselves across directions, across projects, or across your own earlier outputs.
- Directions must differ in technique, not only in metaphor. Pick approaches from
  references/approaches.md (about 37, in six groups: typography-led, line and mark,
  structure and layout, surface and depth, image-led, signature gradient), each direction from a different group.
  No two directions use the same approach. Combining two approaches from different groups is
  a good source of a twist.
- Creativity lives in the idea and the composition, never in the number of colors or details.
- Each direction must break at least one expectation of its own mood (a festive design with
  an unexpected restrained grid; a luxury design with one playful detail). Name the twist.
- Borrow from outside the web: packaging, posters, book covers, signage, textiles, stamps,
  architecture, craft. Say where each direction's inspiration comes from.
- Avoid your defaults: before showing, list the choices you made by habit (rounded cards,
  the same font pair, the same layout skeleton) and replace at least one per direction.
- Surprise test: if a direction looks like something you have produced before, or like the
  first idea anyone would have for this product, push it further or replace it.

## 3d. Clean, vivid, professional (color and illustration discipline)
Energy comes from contrast, scale, rhythm and motion, never from the number of colors.

Color
- Use a professional palette SYSTEM, not hand-picked hex values:
  - a neutral ramp (8 to 12 tonal steps, slightly tinted, never pure gray),
  - a brand ramp and an accent ramp built the same way,
  - semantic colors (success, warning, error) taken from ramps, not invented ad hoc.
  Every color on screen has a role (background, surface, border, text, muted text, accent,
  state) and comes from a ramp step. Start from references/palettes.md (curated, with chroma
  and contrast) or search all 194 palettes by product type and measured vividness:
  `python scripts/palettes_db.py find --query <words> --max-primary 0.15 --aa` (soft) or
  `--min-primary 0.17` (electric)
  (data: references/colors-analyzed.csv, built from the MIT ui-ux-pro-max colors.csv; do not
  load the whole file). Adapt to the product; never copy one palette unchanged into two projects. Build adapted ramps and check
  contrast in code (scripts/build_palettes.py shows the method), never by eye.
- Harmony is deliberate: monochrome + accent, analogous, or split-complementary. Name it.
- Color temperament. Default: colorful and calm.
  - Backgrounds: any accepted background color is fine, including white, off-white, beige,
    cream, stone or a soft tint. Choose it for the mood, not by habit.
  - Pastel surfaces may be dominant: a full pastel band or strip, pastel cards, pastel
    rulers / bars, or soft painted color washes and blotches behind content (like the
    sage-and-sky washes in the tourshuttle hero art). Keep them low in chroma (about 0.03
    to 0.08) and let type and line art stay crisp on top.
  - Brand and accent: medium strength (chroma about 0.08 to 0.15); the focal accent may be a
    little stronger than the rest.
  - Gentle gradients are allowed where they mean something (light, sky, depth, a soft
    transition between two related tints, the chosen item). They are a detail, never the
    leading idea of the design, and never stacked with glow or glass.
  - Exception, the signature gradient (group F in references/approaches.md). It is a design
    direction in its own right, chosen only sometimes, never a layer added to every
    direction: at most one direction per exploration uses it, and only when the product
    suits it. Its stops are high-contrast hues, far apart on the color wheel (end stops at
    least about 90 degrees apart in OKLCH hue, e.g. violet to orange, green to fuchsia to
    turquoise), all strongly saturated (chroma 0.15 and up), so the gradient reads as a vivid
    spectrum, not a soft blend. It still belongs to the design: the direction's palette is
    built around these hues, and each stop appears elsewhere as a solid accent or as a pastel
    tint of it on a surface; a stop whose hue appears nowhere else in the design is wrong.
    Defined once as a token and interpolated in OKLCH; between distant hues add a middle stop
    (or choose the hue path) so the middle stays vivid and never turns gray or muddy. It
    appears only on tiny elements: the product mark, the
    "working" line, the selected item's outline, small icon fills, one hairline, one key
    word. It covers at most 5% of the screen, always runs in the same direction, marks only
    the product or the moment that matters (working, chosen, focused), and never sits
    behind text.
  - Electric, highly saturated colors (chroma 0.17 and up) only when the subject calls for it:
    gaming, nightlife, music, sports energy, launches, kids' active play, bold tech or creative
    showcases. Say why on the exploration page.
  - Avoid: saturated primaries over large areas, and a page with no color at all where the
    mood asks for warmth or celebration.
  Measure chroma in code (scripts/palettes_db.py) instead of judging by eye.
- Proportions: calm areas cover at least 70% of the screen. Calm means neutrals (white,
  off-white, beige, cream, stone) AND pastel tints; brand at most 20%, the strongest accent at
  most 10%. Many hues are fine in small, purposeful doses (data series, tags); large
  saturated areas are not.
- Saturated color never fills large areas behind content; one hero band or key shape at most.
  (Pastel surfaces are not saturated and may be large; see color temperament.)
- Vividness = one pure, bright accent placed exactly where the eye should land (the chosen
  item, the main number, the primary button), on a calm field.
- Check every text/background pair against the quality gate (4.5:1).

Illustration
- Prefer line art with one stroke weight (1.5 to 2 px at display size), or a few precise
  geometric marks (rules, dots, arcs, rings). Fills only as small accents.
- At most about 5 distinct shapes per illustration; no scenes, no objects drawn as big flat
  color areas, no outline-plus-fill cartoon style, no clip-art drawings of products.
- No sticker-style offset shadows, no torn-paper edges, no "cute" decoration.
- Depth and polish come from hairlines, alignment, tonal steps of one hue and negative space.

Fun without childishness
- Playfulness lives in one small surprising detail, in motion, in typographic wit or in a
  clever data mark, not in color quantity or busy drawings.
- Reference bar: editorial magazines, premium packaging, Swiss posters, well-made product
  sites; not children's books, clip-art or cartoon infographics.

Clean test (run on every mock before showing)
- Squint: is there one clear focal point?
- Proportions: neutrals at least 70% of the area? At least 40% empty space?
- Would this sit comfortably next to a premium brand's site? If it looks like a children's
  book or a craft-class poster, simplify.

## 4. Typography and vectors
- A deliberate pair: a display face with character and a quiet text face. Use contrast of
  weight and size (e.g. 900 huge vs 300 small) for hierarchy.
- Hebrew-first sites: check Hebrew glyph support (e.g. Frank Ruhl Libre, Heebo, Suez One,
  Karantina, Rubik, Assistant). Tabular numbers for data.
- Custom vector art drawn for the product, not icon kits. Define a stroke system (line
  weights, caps, colors from tokens) and write its rules down.

## 5. Deliverable: one exploration page
For each direction, a section with:
- An SVG mock composed like a poster, using the product's real content and numbers.
- Name and a one-line tagline.
- Idea (the metaphor and what data it encodes), vectors, palette swatches, typography, motion.
End with a comparison and an honest recommendation: which direction, why, and what
currently makes the existing design look weak (if there is one).

## 6. Critique before showing
Check every direction and fix or drop it if any answer is "no":
- Does the graphic encode real product data?
- Is it a different idea from the other directions, not a reskin?
- Does the mood match the domain, and is it felt in one second? Too dull is a failure too.
- Does it pass the clean test in 3d (one focal point, neutrals at least 70%, no flat-color
  cartoon drawings)?
- Do the directions use different techniques, and does each have a named twist?
- Is the number of accents what the chosen mood allows, used where it matters?
- Would a professional designer sign this? Does it look like a template?
- Does it render correctly? Open it in a browser and look at a screenshot.

## 7. After a direction is chosen
- Turn it into tokens: colors (light and dark), spacing scale, type scale, radii, shadows,
  easing. Components read tokens only.
- Write the chosen system to `design-system/MASTER.md` in the project (tokens, type, stroke
  rules, motion rules, do/don't). Page-specific deviations go to `design-system/pages/<page>.md`
  and override the master for that page only. Later sessions read these before building UI.
- Apply it to the real UI screens; keep the app logic untouched.

## 8. Quality gate (measurable, check before delivering UI)
- Contrast: body text at least 4.5:1, large text and UI glyphs at least 3:1, in light and dark.
- Visible focus states (2 to 4 px) on every interactive element; tab order matches visual order.
- Hit areas at least 44 x 44 px, with at least 8 px between targets.
- Visible feedback within 100 ms of a click or tap; buttons disabled with a progress state
  during async work; a skeleton or progress indicator when loading takes over 300 ms.
- Motion: 150 to 300 ms for micro-interactions, at most 400 ms for larger transitions; exit
  about 60 to 70% of enter; ease-out to enter, ease-in to exit; animate transform and opacity
  only; stagger list items by 30 to 50 ms; respect prefers-reduced-motion.
- One primary action per screen; secondary actions visually subordinate.
- Spacing on a 4/8 px scale; one consistent elevation (shadow) scale.
- Semantic color tokens (primary, surface, on-surface, error...), never raw hex in components.
- One icon family with one stroke width; never mix filled and outline at the same level.
- Color is never the only signal (pair it with an icon or text).
- Forms: a visible label for every field (not placeholder only), errors next to the field
  stating cause and fix.
- Body text at least 16 px, line height 1.5 to 1.75, lines of 60 to 75 characters on desktop.
- Check at 375 px width and at desktop width; no horizontal scroll; never disable zoom.

## Optional
- Ask for 1 to 3 reference sites or files the user loves before starting.
- Audience fit: state who the users are and adapt (e.g. a conservative / religious audience:
  classic and modest, no human figures, Hebrew-first).
- RTL: mirror layout and directional icons, keep numbers and Latin text in their own
  direction (bdi / dir="ltr"), check punctuation at line ends.
- Restricted networks (e.g. NetFree): self-host fonts instead of loading Google Fonts, and
  build local HTML files if an artifact or external host is blocked.
- Name each direction in the user's language plus a short English code (01 PULSE, 02 ARENA).
- Keep the exploration page in the project (e.g. branding/), so later sessions build on it.
- Never install packages or tools on your own to follow this skill; ask first.
