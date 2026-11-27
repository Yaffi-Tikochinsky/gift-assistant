# Palettes (reference for the design-language skill)

Starting points, not finished brands: adapt hue, ramp and roles to each product, and never
copy one palette unchanged into two projects. Key colors come from the user's own projects
(tourshuttle, Dynamo). Ramps are interpolated in OKLab and contrast ratios are computed with
the WCAG 2 formula; regenerate them with the same method when adapting a palette.

How to use: pick by mood, assign roles from ramp steps (never raw hex in components), keep
neutrals at 70%+ of the area, brand at most 20%, accent at most 10%.

## STONE & LIGHT (tourshuttle) · warm / community + quiet

A complete two-layer system in production (palette layer + semantic layer, light and dark).
Harmony: warm stone neutrals + sage / olive brand + dusk-blue accent + a little gold.

| Ramp | Steps |
|---|---|
| stone | `#F8F6F0` 50 · `#F2EEE4` 100 · `#E6DFD0` 200 · `#D6CCB6` 300 · `#BDAE90` 400 · `#857560` 600 · `#554A3C` 800 |
| sage | `#F0F3E8` 50 · `#E4EBD5` 100 · `#D4E0BF` 200 · `#BCCDA0` 300 · `#8A9C68` 500 |
| olive | `#6D7A46` 500 · `#5A663A` 600 · `#47512D` 700 |
| sky | `#EDF4F6` 50 · `#C4DBE4` 200 · `#93BCCB` 400 |
| dusk | `#7D93A6` 400 · `#4C6378` 600 · `#3B4F61` 700 · `#233040` 900 |
| gold | `#E8CF96` 300 · `#C9A04F` 500 · `#94702C` 700 |
| clay | `#F4E2D9` 100 · `#9C553A` 600 |

| Role | Light | Dark |
|---|---|---|
| bg | stone-50 | `#121B20` |
| surface | `#FFFEFA` | `#1A262C` |
| border | stone-200 | `#2B3C43` |
| text | `#2A3542` | `#E7E2D6` |
| text-muted | `#75695A` | `#A99D89` |
| heading | dusk-900 | `#F1ECDF` |
| primary | olive-600 | sage-300 |
| accent / link | dusk-600 | sky-400 |
| success / warning / danger | olive-500 / gold-700 / clay-600 | sage-300 / gold-300 / `#E0A083` |
| art line / accent | dusk-700 / gold-500 | `#C9BFA8` / gold-300 |

Contrast: text on bg 11.5:1 (AA), muted on bg 5.0:1 (AA), on-primary on primary 5.9:1 (AA).

## KINETIC · קינטי · Festive / energetic, clean

Source: Dynamo design languages, 05. Harmony: neutral + vivid complementary pair. The best fit for a festive product that must stay clean: warm paper, near-black type, one hot orange for the moment that matters, deep green as the quiet brand.

| Ramp | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| neutral | `#F1ECE2` | `#D6D1C8` | `#BCB7AE` | `#A39D95` | `#8A847D` | `#726C65` | `#5B554F` | `#453F39` | `#302A25` | `#1C1712` |
| brand | `#E0E1D7` | `#C8D1C6` | `#A4BAAD` | `#7CA092` | `#4F8475` | `#1F6B5C` | `#245B4E` | `#254B40` | `#253C32` | `#222D25` |
| accent | `#F4E2D4` | `#F9D2BF` | `#FDBAA0` | `#FF9F7C` | `#FF7E53` | `#FF5B1F` | `#D25022` | `#A64421` | `#7C381F` | `#552B1B` |

| Role | Value |
|---|---|
| bg | neutral 1 `#F1ECE2` |
| surface | neutral 2 `#D6D1C8` |
| border | neutral 3 `#BCB7AE` |
| text | neutral 10 `#1C1712` |
| text-muted | neutral 7 `#5B554F` |
| brand | brand 6 `#1F6B5C` |
| accent (one dose) | accent 6 `#FF5B1F` |
| accent-soft (backgrounds of chips/states) | accent 2 `#F9D2BF` |

Contrast (computed): text on bg 15.1:1 (AA) · muted on bg 6.2:1 (AA) · accent on bg 2.6:1 (decor only) · bg on accent (button label) 2.6:1 (decor only) · text on accent (dark button label) 5.7:1 (AA) · accent 8 on bg 5.1:1 (AA).

Chroma (OKLCH): brand 0.08 (muted) · accent 0.21 (vivid) · bg 0.014.

If the accent fails as text on bg, use it only for marks and large UI, use accent 8 or 9 for accent text, and pick the button label (light or dark) that passes.

## PULSE · פולס · Festive + editorial

Source: Dynamo design languages, 01. Harmony: warm monochrome + one red accent. Wine-dark type on cream; red only for 'today' / the chosen item. Feels like a well-printed program.

| Ramp | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| neutral | `#F4EEE3` | `#DED2CA` | `#C9B7B2` | `#B49D9B` | `#9F8484` | `#8A6B6E` | `#765358` | `#623C44` | `#4E2530` | `#3A0F1E` |
| brand | `#F1EADD` | `#EBE3D5` | `#E4D9C8` | `#DBCEB9` | `#D2C2AA` | `#C9B79C` | `#AE9683` | `#94766B` | `#7A5854` | `#613B3E` |
| accent | `#F5E1D5` | `#F6CFBF` | `#F6B29F` | `#F3917C` | `#ED6B54` | `#E5402A` | `#C3372B` | `#A32E2B` | `#842529` | `#661D25` |

| Role | Value |
|---|---|
| bg | neutral 1 `#F4EEE3` |
| surface | neutral 2 `#DED2CA` |
| border | neutral 3 `#C9B7B2` |
| text | neutral 10 `#3A0F1E` |
| text-muted | neutral 7 `#765358` |
| brand | brand 6 `#C9B79C` |
| accent (one dose) | accent 6 `#E5402A` |
| accent-soft (backgrounds of chips/states) | accent 2 `#F6CFBF` |

Contrast (computed): text on bg 14.4:1 (AA) · muted on bg 5.8:1 (AA) · accent on bg 3.6:1 (AA large/UI) · bg on accent (button label) 3.6:1 (AA large/UI) · text on accent (dark button label) 4.0:1 (AA large/UI) · accent 8 on bg 6.1:1 (AA).

Chroma (OKLCH): brand 0.04 (muted) · accent 0.21 (vivid) · bg 0.016.

If the accent fails as text on bg, use it only for marks and large UI, use accent 8 or 9 for accent text, and pick the button label (light or dark) that passes.

## INSIGNIA · חותם · Quiet luxury

Source: Dynamo design languages, 04. Harmony: deep teal + metallic + one warm accent. Dark teal surfaces or cream pages; gold only as hairlines and small marks; orange for the single action.

| Ramp | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| neutral | `#F2EBDD` | `#D7D6CA` | `#BDC1B7` | `#A3ACA5` | `#8A9892` | `#718581` | `#59716F` | `#415F5E` | `#2A4D4E` | `#0F3B3E` |
| brand | `#F0E7D3` | `#EDE0C4` | `#E8D6AE` | `#E3CA94` | `#DDBE77` | `#D8B25A` | `#B39C58` | `#8F8655` | `#6C7050` | `#495B4A` |
| accent | `#F2E1D0` | `#F1D3BE` | `#EFBEA2` | `#ECA583` | `#E68A5F` | `#E0703C` | `#BB6941` | `#976043` | `#745744` | `#514D43` |

| Role | Value |
|---|---|
| bg | neutral 1 `#F2EBDD` |
| surface | neutral 2 `#D7D6CA` |
| border | neutral 3 `#BDC1B7` |
| text | neutral 10 `#0F3B3E` |
| text-muted | neutral 7 `#59716F` |
| brand | brand 6 `#D8B25A` |
| accent (one dose) | accent 6 `#E0703C` |
| accent-soft (backgrounds of chips/states) | accent 2 `#F1D3BE` |

Contrast (computed): text on bg 10.3:1 (AA) · muted on bg 4.4:1 (AA large/UI) · accent on bg 2.7:1 (decor only) · bg on accent (button label) 2.7:1 (decor only) · text on accent (dark button label) 3.8:1 (AA large/UI) · accent 8 on bg 4.3:1 (AA large/UI).

Chroma (OKLCH): brand 0.12 (medium) · accent 0.15 (vivid) · bg 0.020.

If the accent fails as text on bg, use it only for marks and large UI, use accent 8 or 9 for accent text, and pick the button label (light or dark) that passes.

## ARENA · זירה · Quiet luxury, sporty

Source: Dynamo design languages, 02. Harmony: racing green + brass + coral. Old-club feeling: green, cream and brass; coral marks progress.

| Ramp | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| neutral | `#EFE6D2` | `#D5D1BE` | `#BBBDAB` | `#A2A997` | `#899585` | `#718272` | `#5A6F61` | `#435D4F` | `#2C4B3F` | `#143A2F` |
| brand | `#ECE1C8` | `#E7D8B8` | `#E1CCA1` | `#D9BF87` | `#D1B068` | `#C9A24A` | `#A88F47` | `#877B44` | `#67693F` | `#485639` |
| accent | `#F0DCC7` | `#F1CEB7` | `#F1B89F` | `#F09F84` | `#ED8266` | `#E8664A` | `#C26146` | `#9D5B42` | `#79533D` | `#554A38` |

| Role | Value |
|---|---|
| bg | neutral 1 `#EFE6D2` |
| surface | neutral 2 `#D5D1BE` |
| border | neutral 3 `#BBBDAB` |
| text | neutral 10 `#143A2F` |
| text-muted | neutral 7 `#5A6F61` |
| brand | brand 6 `#C9A24A` |
| accent (one dose) | accent 6 `#E8664A` |
| accent-soft (backgrounds of chips/states) | accent 2 `#F1CEB7` |

Contrast (computed): text on bg 10.1:1 (AA) · muted on bg 4.4:1 (AA large/UI) · accent on bg 2.6:1 (decor only) · bg on accent (button label) 2.6:1 (decor only) · text on accent (dark button label) 3.8:1 (AA large/UI) · accent 8 on bg 4.2:1 (AA large/UI).

Chroma (OKLCH): brand 0.12 (medium) · accent 0.17 (vivid) · bg 0.028.

If the accent fails as text on bg, use it only for marks and large UI, use accent 8 or 9 for accent text, and pick the button label (light or dark) that passes.

## BLUEPRINT · שרטוט · Precise / technical

Source: Dynamo design languages, 03. Harmony: ink + steel + copper accent. Drafting paper and ink; copper for the live value.

| Ramp | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| neutral | `#E9E4DA` | `#D1CEC7` | `#B9B8B4` | `#A1A3A1` | `#8A8F8F` | `#747A7D` | `#5F676C` | `#4A545B` | `#36424A` | `#23303A` |
| brand | `#E2DFD6` | `#D9D7D0` | `#CACBC7` | `#BBBEBD` | `#A9B0B2` | `#9AA3A8` | `#838D93` | `#6C777E` | `#57626A` | `#424E57` |
| accent | `#E7DACD` | `#E4CCB9` | `#DEB69B` | `#D79E7A` | `#CD8355` | `#C46A2E` | `#A66036` | `#88573B` | `#6B4C3D` | `#4F423D` |

| Role | Value |
|---|---|
| bg | neutral 1 `#E9E4DA` |
| surface | neutral 2 `#D1CEC7` |
| border | neutral 3 `#B9B8B4` |
| text | neutral 10 `#23303A` |
| text-muted | neutral 7 `#5F676C` |
| brand | brand 6 `#9AA3A8` |
| accent (one dose) | accent 6 `#C46A2E` |
| accent-soft (backgrounds of chips/states) | accent 2 `#E4CCB9` |

Contrast (computed): text on bg 10.7:1 (AA) · muted on bg 4.5:1 (AA) · accent on bg 3.0:1 (AA large/UI) · bg on accent (button label) 3.0:1 (AA large/UI) · text on accent (dark button label) 3.5:1 (AA large/UI) · accent 8 on bg 4.8:1 (AA).

Chroma (OKLCH): brand 0.01 (muted) · accent 0.14 (medium) · bg 0.014.

If the accent fails as text on bg, use it only for marks and large UI, use accent 8 or 9 for accent text, and pick the button label (light or dark) that passes.

## SOLAR · טקס שמש · Warm, dark

Source: Dynamo design languages, 06. Harmony: analogous earth + saffron. Dark warm ground (use the dark end as background), saffron for data, cream for text.

| Ramp | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| neutral | `#FFF1D6` | `#EBD7BE` | `#D6BEA6` | `#C2A58F` | `#AF8D79` | `#9B7663` | `#885F4E` | `#74493A` | `#613327` | `#4E1E14` |
| brand | `#F8E2C7` | `#EECCB1` | `#DEAB90` | `#CB876D` | `#B46047` | `#9E3A24` | `#8F3521` | `#80301E` | `#722B1B` | `#632619` |
| accent | `#FEECCB` | `#FDE5BB` | `#FBDAA3` | `#F8CE86` | `#F5C064` | `#F2B33D` | `#D39636` | `#B47A2F` | `#965F28` | `#794520` |

| Role | Value |
|---|---|
| bg | neutral 1 `#FFF1D6` |
| surface | neutral 2 `#EBD7BE` |
| border | neutral 3 `#D6BEA6` |
| text | neutral 10 `#4E1E14` |
| text-muted | neutral 7 `#885F4E` |
| brand | brand 6 `#9E3A24` |
| accent (one dose) | accent 6 `#F2B33D` |
| accent-soft (backgrounds of chips/states) | accent 2 `#FDE5BB` |

Contrast (computed): text on bg 12.4:1 (AA) · muted on bg 5.0:1 (AA) · accent on bg 1.7:1 (decor only) · bg on accent (button label) 1.7:1 (decor only) · text on accent (dark button label) 7.4:1 (AA) · accent 8 on bg 3.3:1 (AA large/UI).

Chroma (OKLCH): brand 0.14 (medium) · accent 0.15 (medium) · bg 0.038.

If the accent fails as text on bg, use it only for marks and large UI, use accent 8 or 9 for accent text, and pick the button label (light or dark) that passes.

## From ui-ux-pro-max (MIT) · palettes by product type

Source: third-party/ui-ux-pro-max/colors.csv (194 palettes, see SOURCE.md and LICENSE).
Each row already has roles. Chroma and contrast below are computed here. 'Vivid' = chroma >= 0.15.
Search the CSV by product type for other domains; recompute chroma and contrast when adapting.

| No | Product type | Primary | Secondary | Accent | Background | Foreground | Primary chroma | Accent chroma | Text/bg | On-primary |
|---|---|---|---|---|---|---|---|---|---|---|
| 139 | Gift & Wishlist | `#DC2626` | `#D97706` | `#EC4899` | `#FFF1F2` | `#0F172A` | 0.22 vivid | 0.21 vivid | 16.3 | 4.8 AA |
| 39 | Wedding/Event Planning | `#DB2777` | `#F472B6` | `#A16207` | `#FDF2F8` | `#831843` | 0.22 vivid | 0.12 medium | 8.8 | 4.6 AA |
| 70 | Event Management | `#7C3AED` | `#A78BFA` | `#EA580C` | `#FAF5FF` | `#4C1D95` | 0.25 vivid | 0.19 vivid | 10.2 | 5.7 AA |
| 192 | Ticketing / Box Office | `#0F172A` | `#1E293B` | `#16A34A` | `#020617` | `#F8FAFC` | 0.04 muted | 0.17 vivid | 19.3 | 17.9 AA |
| 3 | E-commerce | `#059669` | `#10B981` | `#EA580C` | `#ECFDF5` | `#064E3B` | 0.13 medium | 0.19 vivid | 9.2 | 5.6 AA |
| 4 | E-commerce Luxury | `#1C1917` | `#44403C` | `#A16207` | `#FAFAF9` | `#0C0A09` | 0.01 muted | 0.12 medium | 18.9 | 17.5 AA |
| 33 | Luxury/Premium Brand | `#1C1917` | `#44403C` | `#A16207` | `#FAFAF9` | `#0C0A09` | 0.01 muted | 0.12 medium | 18.9 | 17.5 AA |
| 26 | Subscription Box Service | `#D946EF` | `#E879F9` | `#EA580C` | `#FDF4FF` | `#86198F` | 0.26 vivid | 0.19 vivid | 7.7 | 6.1 AA |
| 122 | Card & Board Game | `#15803D` | `#166534` | `#D97706` | `#0F172A` | `#FFFFFF` | 0.14 medium | 0.16 vivid | 17.9 | 5.0 AA |
| 63 | Bakery/Cafe | `#92400E` | `#B45309` | `#92400E` | `#FEF3C7` | `#78350F` | 0.12 medium | 0.12 medium | 8.1 | 7.1 AA |
| 62 | Florist/Plant Shop | `#15803D` | `#22C55E` | `#EC4899` | `#F0FDF4` | `#14532D` | 0.14 medium | 0.21 vivid | 8.7 | 5.0 AA |
| 10 | Creative Agency | `#EC4899` | `#F472B6` | `#0891B2` | `#FDF2F8` | `#831843` | 0.21 vivid | 0.11 medium | 8.8 | 6.0 AA |
| 67 | Magazine/Blog | `#18181B` | `#3F3F46` | `#EC4899` | `#FAFAFA` | `#09090B` | 0.01 muted | 0.21 vivid | 19.1 | 17.7 AA |
| 74 | Church/Religious Organization | `#7C3AED` | `#A78BFA` | `#A16207` | `#FAF5FF` | `#4C1D95` | 0.25 vivid | 0.12 medium | 10.2 | 5.7 AA |
| 152 | Kids Learning (ABC & Math) | `#2563EB` | `#F59E0B` | `#EC4899` | `#EFF6FF` | `#0F172A` | 0.22 vivid | 0.21 vivid | 16.4 | 5.2 AA |
| 149 | Local Events & Discovery | `#EA580C` | `#F97316` | `#2563EB` | `#FFF7ED` | `#0F172A` | 0.19 vivid | 0.22 vivid | 16.8 | 5.9 AA |

Notes from the source, for the rows above:

- 139 Gift & Wishlist: Gift red + gold + surprise pink
- 39 Wedding/Event Planning: Romantic pink + elegant gold [Accent adjusted from #CA8A04]
- 70 Event Management: Excitement purple + action orange [Accent adjusted from #F97316]
- 192 Ticketing / Box Office: Event theme colors + available green + sold-out red
- 3 E-commerce: Success green + urgency orange [Accent adjusted from #F97316]
- 4 E-commerce Luxury: Premium dark + gold accent [Accent adjusted from #CA8A04]
- 33 Luxury/Premium Brand: Premium black + gold accent [Accent adjusted from #CA8A04]
- 26 Subscription Box Service: Excitement purple + urgency orange [Accent adjusted from #F97316]
- 122 Card & Board Game: Felt green + gold on dark
- 63 Bakery/Cafe: Warm brown + cream white [Accent adjusted from #F8FAFC]
- 62 Florist/Plant Shop: Natural green + floral pink
- 10 Creative Agency: Bold pink + cyan accent [Accent adjusted from #06B6D4]
- 67 Magazine/Blog: Editorial black + accent pink
- 74 Church/Religious Organization: Spiritual purple + warm gold [Accent adjusted from #CA8A04]
- 152 Kids Learning (ABC & Math): Learning blue + play yellow + fun pink
- 149 Local Events & Discovery: Event orange + map blue
