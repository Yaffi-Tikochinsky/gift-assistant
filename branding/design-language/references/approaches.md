# Visual approaches (reference for the design-language skill)

A catalog of clean, professional approaches to spread directions across. Every approach must
still pass section 3d (clean test, palette system, no flat-color cartoon drawings). The
"avoid" column is where each approach usually turns amateur.

Use: pick directions from DIFFERENT groups. For a twist, combine two approaches from different
groups (e.g. editorial grid + data-as-ornament). Never reuse the same pair in two projects.

## A. Typography-led
| Approach | Key traits | Avoid | Fits |
|---|---|---|---|
| Swiss / International | strict grid, one huge number or word, asymmetric balance, sans 900 vs 300 | centering everything, more than 2 weights | any; festive with one accent |
| Editorial magazine | columns, serif display, pull quotes, captions, generous margins, folios | tiny body text, decorative dividers | luxury, warm, festive-editorial |
| Kinetic type | words that move, scale or reveal on events; layout built around one headline | constant looping motion, many moving words | festive, launches |
| Hand-lettered accent | one handwritten word or mark on a strict typographic system | handwriting for body text, more than one script | warm, gifts, personal moments |
| Oversized letterform | one giant letter or number used as the image, often cropped by the frame | several giant elements competing | festive, bold brands, event dates |
| Stacked poster headline | tight leading, justified block of 2 to 4 words, big weight contrast inside the block | long sentences, more than one block per screen | events, campaigns, announcements |
| Big numerals | tabular figures as the hero data (days, prices, counts), labels tiny beside them | decorative numbers that carry no data | dashboards, countdowns, budgets |
| Type as texture | a word or name repeated into a quiet field behind content, low contrast | texture behind body text, high contrast patterns | festive backgrounds, brand pages |
| Serif + mono voice | an expressive serif for content, a monospace for labels, data and states | three or more families, mono for long text | tickets, catalogs, technical-luxury |
| Monospace system | the whole interface in mono, like receipts and labels, strong grid | low contrast, cramped lines | tickets, logs, tools, orders |
| Outline + solid pairing | one word outlined, one solid, in the same headline | outline type at small sizes, outlines in body | posters, festive headers |
| Rotated / spine labels | labels set vertically like book spines or tabs, guiding the eye along edges | rotating body text, more than one rotation angle | catalogs, archives, collections |
| Manifesto line | one large sentence as the hero of the screen, everything else secondary | two hero sentences, decorative quotes without meaning | onboarding, about pages, empty states |
| Hebrew scribal display | a display face inspired by scribal or classic Hebrew letterforms for one title | sacred texts as decoration, scribal style for UI text | judaica, Haredi audiences, invitations |
| Bilingual balance | Hebrew and Latin set as equals with a shared baseline and matched weights | mismatched sizes, Latin dominating an RTL layout | international products, brands |
## B. Line and mark
| Approach | Key traits | Avoid | Fits |
|---|---|---|---|
| Monoline illustration | single stroke weight, open forms, one small accent fill | shading, many colors, outline + fill cartoon | warm, community, gifts |
| Data-as-ornament | the main graphic IS the data: rules, dots, arcs, rings, ticks | chart junk, legends that explain decoration | any; makes the product's data the hero |
| Architectural / blueprint | construction lines, dimensions, grid paper, callouts | dense hatching, fake technical noise | precise, technical, premium tools |
| Hairline pattern | one geometric motif repeated as a quiet texture at low contrast | high-contrast busy patterns behind text | luxury, festive (as a background field) |

## C. Structure and layout
| Approach | Key traits | Avoid | Fits |
|---|---|---|---|
| Bento grid | modular tiles of varied sizes, one idea per tile, consistent radius and gap | every tile the same weight, icons in every tile | dashboards, product overviews |
| Ticket / label system | tickets, tags, receipts, perforation lines, mono numbers, stamps as states | skeuomorphic textures, coffee stains | events, gifts, orders, approvals |
| Index / catalog | numbered entries, tabular alignment, small images, archive feeling | clutter, too many columns on mobile | collections, histories, catalogs |
| Ma (negative space) | very few elements, large empty fields, precise vertical rhythm | emptiness without a focal point | luxury, wellness, calm tools |

## D. Surface and depth
| Approach | Key traits | Avoid | Fits |
|---|---|---|---|
| Letterpress / stationery | deboss or emboss, fine rules, cream stock, serif, foil only as detail | foil everywhere, fake paper grain overload | luxury, judaica, invitations |
| Dark premium | near-black or deep base, one luminous accent, hairlines, soft light | neon glow on everything, low-contrast gray text | luxury, tech, evening moods |
| Single gradient field | ONE soft gradient as a hero field; everything else flat neutral | gradients on cards, buttons and text at once | festive, modern products |
| Layered planes | two or three paper-like planes with one consistent shadow scale | sticker-style offset shadows, random elevations | warm, product walkthroughs |

## E. Image-led (when real images exist)
| Approach | Key traits | Avoid | Fits |
|---|---|---|---|
| Cut-out product photos | real products cut out on a neutral field, one color band, generous space | clip-art drawings instead of photos, busy backgrounds | e-commerce, gifts, catalogs |
| Duotone imagery | photos mapped to two palette colors for one consistent mood | duotone on every image including UI icons | campaigns, editorial |

## F. Signature gradient (one saturated gradient, only on tiny elements)
A direction of its own, used only sometimes: at most one direction per exploration, never
added as a layer on top of the other directions. Surfaces stay white, neutral or pastel. The
stops are high-contrast, strongly saturated hues far apart on the wheel (end stops at least
about 90 degrees apart in OKLCH hue; e.g. violet to orange, green to fuchsia to turquoise).
The palette of the direction is built around them: each stop also appears as a solid accent
or as a pastel tint on a surface; if a stop's hue appears nowhere else, replace it. Between
distant hues add a middle stop so the middle never turns gray.
One gradient token (2 to 4 stops, OKLCH) is the product's signature and appears only where
the product itself acts or the moment matters. At most 5% of the screen; same direction
everywhere; never behind text; check each gradient glyph against the background at its
LIGHTEST stop (at least 3:1).
| Approach | Key traits | Avoid | Fits |
|---|---|---|---|
| Gradient mark | one custom glyph drawn for the product, filled with the gradient: logo, agent avatar, loader | copying an existing brand mark, several marks | AI agents, assistants, brands |
| Working line | a 1 to 2 px line or border whose gradient sweeps only while the product works, then stops | motion that keeps going when idle | AI, uploads, long tasks |
| Gradient selection | the chosen item gets a 2 px gradient outline; everything else a gray hairline | gradient on every card | choices, approvals, results |
| Gradient icon fills | small solid icons filled with the gradient on a neutral field | the icon inside a colored rounded square | feature lists, states |
| Spectral hairline | a 1 px gradient rule between zones or along the top edge | more than two per screen | headers, section breaks |
| Soft halo | a very faint blurred gradient glow only behind the mark or along the bottom edge | glow behind cards, glass | hero, empty states |
| One gradient word | a single key word of a headline filled with the gradient | gradient on small text | hero headlines |

## Combining (twists that usually work)
- Editorial grid + data-as-ornament: a magazine page whose main illustration is the data.
- Ticket system + Swiss type: clean tickets with one huge number.
- Ma + hand-lettered accent: almost empty page, one personal handwritten word.
- Dark premium + hairline pattern: deep base with a quiet woven texture.
- Bento grid + single gradient field: one tile carries the only gradient.
- Bento grid + gradient selection: pastel tiles, only the chosen tile gets the gradient outline.
- Editorial grid + gradient mark: a calm magazine page signed by one gradient glyph.
