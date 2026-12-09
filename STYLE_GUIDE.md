# BizPilot Brand & Visual Style Guide (`STYLE_GUIDE.md`)

## 1. Brand Identity — "Marigold & Plum"
Warm, confident, Indian-market-first identity. Never generic Material blue/purple gradients, never emoji icons, never sparkle icons for AI.

### Light Theme Tokens
| Token | Hex | Usage |
|---|---|---|
| `plum` | `#4B1D3F` | Brand headers, hero panel, active nav |
| `plumTint` | `#F3E3EE` | Selected chips, subtle highlights |
| `marigold` | `#F5A623` | Primary CTA fill (`#2B1020` ink on marigold) |
| `marigoldPressed` | `#D98E0B` | Pressed CTA state |
| `peacock` | `#0B7285` | AI assistant orb, info badges, primary chart series |
| `peacockTint` | `#D6EEF2` | AI briefing & chat surface |
| `cream` | `#FAF5EB` | App scaffold background |
| `surface` | `#FFFFFF` | Elevated cards |
| `sand` | `#EDE3D2` | Dividers, input fills, skeleton placeholders |
| `ink` | `#231A24` | Primary text (> 12:1 contrast on Cream/Surface) |
| `inkSecondary` | `#5F5663` | Secondary text (> 5.2:1 contrast) |
| `leaf` | `#2F7D32` | Paid / In Stock (paired with icon + label) |
| `chilli` | `#D4540A` | Low Stock / Pending Approval (paired with icon + label) |
| `brick` | `#B3261E` | Overdue / Out of Stock / Reject (paired with icon + label) |

### Dark Theme Tokens
- Background `#181019`, Surface `#241A26`, Elevated `#2E2230`, Ink `#F4EDF2`, Secondary `#BDB2C0`, Marigold `#FFB84D`, Peacock `#4FB8C9`.

## 2. Typography
- **Headings & Big Numbers**: `Baloo 2` (supports Latin, Devanagari, Kannada, Tamil; tabular figures `tnum` on all amounts).
- **Body**: `Noto Sans` (with Devanagari/Kannada/Tamil fallbacks).
- Minimum body size `16sp`, secondary `14sp`, screen title `22–24sp`, hero numbers `28–32sp`.

## 3. Shape, Spacing & Accessibility
- 8dp grid, 16dp screen padding, 16dp card radius, 14dp button radius.
- Minimum touch target `48 x 48dp`; primary bottom CTA `56dp` tall.
- Status colours ALWAYS paired with an icon + text label.
- Motion (`MotionSpec`): `150–350ms`, `Curves.easeOutCubic`, automatically disabled when system `disableAnimations` or in-app Low-Bandwidth mode is active.
