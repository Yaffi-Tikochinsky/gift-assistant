# Design system: "Drawer · Post" (direction 06B)

Source: `branding/design-directions-v11.html`. Built with the design-language skill.
Components read the CSS variables in `static/index.html` only; no raw hex in rules.

## Idea
The agent's memory is a library card-index drawer, and every card is an envelope.
- The main view is the front index card, with a tab that names the current step.
- Suggestions are index cards with a tab `0N · price ₪`.
- Postal marks are states, never decoration only:
  - dashed red rubber stamp: the choice / a warning;
  - blue postmark with today's date: something was saved to memory;
  - airmail stripe: the bottom edge of the main card (the one decorative element).
- Not implemented yet (needs data the API does not send): tab position = price within the budget,
  postage stamp value = the recipient's coming age, postmark = days until the event.

## Tokens
| Token | Value | Role |
|---|---|---|
| `--bg` | #F1EADF | page (cream) |
| `--card` | #FFFDF9 | front card, inputs |
| `--card-back` | #FBF7EF | suggestion cards |
| `--line` | #C9BEAF | card borders, dotted form lines |
| `--ink` | #2A2723 | text (14.6:1 on card) |
| `--muted` | #6E655A | secondary text (5.6:1 on card, 4.8:1 on bg) |
| `--tab-1..3` | #C3E4CB, #F7D3AE, #C4DCF2 | card tabs (mint, apricot, sky; chroma 0.04 to 0.06) |
| `--stamp` | #F9D9CF | postage stamp fill |
| `--red` | #C8452D | stamp lines, large marks |
| `--red-text` | #B23A24 | small red text (5.9:1 on card) |
| `--blue` | #2E5DA8 | postmark, focus ring (6.4:1 on card) |

Type: Frank Ruhl Libre (titles, the stamp), Heebo (UI and body, 16 px, line height 1.6).
Spacing: 4/8 scale (`--s1` 4px ... `--s6` 48px). Radius: 5px cards, 4px tabs and buttons.
One shadow: `0 1px 0 var(--line)` (paper edge).

## Lines
- Solid 1px: card edges, the rule under a title.
- Dotted (1px, gap 3px, round caps): form rows, list separators, the spine guide.
- Dashed (3 2): rubber stamps and the inner ring of the postmark.
- Never more than one postmark and one rubber stamp per view.

## Motion
- Stamp lands on choose/save: scale 1.15 to 1, 250 ms, ease-out.
- While the agent works: the status line's dots fade in sequence; it stops when the answer arrives.
- `prefers-reduced-motion`: no animation.

## Do / Don't
- Do: one primary button per view (ink fill); secondary buttons outlined.
- Do: keep decoration in one corner; the rest is type on lines.
- Don't: emoji as icons, gradients, shadows other than the paper edge, rounded "pill" chips.
