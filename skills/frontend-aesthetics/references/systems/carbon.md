# IBM Carbon Design System — verified visual-design fact sheet

Fetched 2026-12-24. Every fact carries a source tag. Nothing here is from memory unless marked "(unverified, from memory)".

**Source keys**
- Website repo `carbon-design-system/carbon-website@main`, `src/pages/…`: `[sp]` elements/spacing/overview.mdx · `[g-ov]` elements/2x-grid/overview.mdx · `[g-us]` elements/2x-grid/usage.mdx · `[ty-ov]` elements/typography/overview.mdx · `[ty-sets]` …/type-sets.mdx · `[ty-strat]` …/style-strategies.mdx · `[col-ov]` elements/color/overview.mdx · `[col-us]` elements/color/usage.mdx · `[mo-ov]` elements/motion/overview.mdx · `[mo-ch]` elements/motion/choreography.mdx · `[ic-us]` elements/icons/usage.mdx · `[btn-us]` components/button/usage.mdx · `[btn-st]` components/button/style.mdx · `[dt-st]` components/data-table/style.mdx · `[a11y]` guidelines/accessibility/color.mdx
- npm tarballs: `[@layout]` @carbon/layout@11.65.0 `js/generated/layout-tokens.js` · `[@type]` @carbon/type@11.73.0 `es/index.js` · `[@motion]` @carbon/motion@11.59.0 · `[@themes]` @carbon/themes@11.88.0 `scss/generated/_themes.scss` · `[@colors]` @carbon/colors@11.64.0 `es/index.js`

## 1. Spacing

Scale uses "multiples of two, four, and eight" so it complements the grid and type scale `[sp]`. Values confirmed in `[@layout]`.

| Token | px | rem | | Token | px | rem |
|---|---|---|---|---|---|---|
| spacing-01 | 2 | 0.125 | | spacing-08 | 40 | 2.5 |
| spacing-02 | 4 | 0.25 | | spacing-09 | 48 | 3 |
| spacing-03 | 8 | 0.5 | | spacing-10 | 64 | 4 |
| spacing-04 | 12 | 0.75 | | spacing-11 | 80 | 5 |
| spacing-05 | 16 | 1 | | spacing-12 | 96 | 6 |
| spacing-06 | 24 | 1.5 | | spacing-13 | 160 | 10 |
| spacing-07 | 32 | 2 | | | | |

- One scale serves both jobs: small increments for "detail-level designs" inside components, larger ones "to control the density of a design" between components `[sp]`. The page does **not** assign a hard within/between cut-off. `[@layout]` still exports a separate older `layout-01…07` scale = 16/24/32/48/64/96/160px, which is the layout end of the same numbers.
- In practice (component specs): 16px (`spacing-05`) is the standard horizontal padding for buttons, table cells and columns; 8px for icon padding; 24–48px for panel insets `[btn-st][dt-st]`.
- Proximity = relationship: "As more space is added between elements, their perceived relationship weakens"; group with space instead of divider lines `[sp]`.
- More surrounding space = more importance; headings get less space as they descend in rank `[sp]`.
- "Sections of a UI are allowed to be dense, but the whole page should not be crowded" — white space lets the eye rest `[sp]`.
- Off-scale values "should be avoided whenever possible". Tokens are not responsive; at a breakpoint, jump a step (e.g. 16px at 1440 → 8px at 768) `[sp]`.

## 2. 2x Grid

- **Mini unit = 8px.** Column, row and box sizes, margins and padding are multiples of it; this keeps "a consistent visual rhythm" `[g-ov]`.
- **2x rule:** divide or multiply by two. Fluid grids divide (16 → 8 → 4 → 2 columns); fixed grids tile a base box and multiply `[g-ov]`.
- Padding is 16px at all standard breakpoints; "always align type to the edge of box padding" `[g-ov]`.

| Breakpoint | Min width px / rem | Columns | Column size at breakpoint | Padding | Margin |
|---|---|---|---|---|---|
| sm | 320 / 20 | 4 | 80px | 16 | 0 |
| md | 672 / 42 | 8 | 80px | 16 | 16 |
| lg | 1056 / 66 | 16 | 64px | 16 | 16 |
| xlg | 1312 / 82 | 16 | 80px | 16 | 16 |
| max | 1584 / 99 | 16 | 96px | 16 | 24 |

`[g-ov]`. Above max, margins expand or columns are added in twos `[g-us]`.

**Gutter modes** `[g-us]`

| Mode | Gutter | Use when | Reason given |
|---|---|---|---|
| Wide (default) | 32px | Separate items with separate destinations; text-heavy; **all labelled form fields** | "Type never hangs into the gutter"; maximum breathing room for legibility |
| Narrow | 16px (container hangs 16px into gutter) | Most common in product | Text inside containers lines up with headings outside them |
| Condensed | 1px | Dashboards, overview pages, tile portals — pieces "that form a larger picture" | Needs a 1px `$border-subtle` on tiles so gutters read |

Mixing modes is "the rule rather than the exception" because labelled inputs need 32px `[g-us]`.

- **Fixed sizing scale** for icons, tiles, vertical margins: 8, 16, 24, 32, 48, 64, 80px `[g-ov]`.
- **Aspect ratios** for boxes/tiles: 1:1, 2:1, 2:3, 3:2, 4:3, 16:9 — "heighten the perception of unity" `[g-ov]`.
- **Key lines:** every layout needs visible vertical and horizontal lines that several objects share, so "the eye can follow content more easily" `[g-ov]`.
- Same scale for everything is a failure: content "at the same scale" gives "no sense of hierarchy"; contrast comes from size, negative space and asymmetry `[g-us]`.

## 3. Typography

- Typeface IBM Plex. Stacks: `'IBM Plex Sans','Helvetica Neue',Arial,sans-serif`; mono `'IBM Plex Mono','Menlo','DejaVu Sans Mono','Bitstream Vera Sans Mono',Courier,monospace` `[ty-ov]`.
- **Weights: Light 300, Regular 400, SemiBold 600 only** `[ty-ov][@type]`. SemiBold "is ideal for section headers, but should not be used for long text". A much larger light style can outrank a smaller bold one `[ty-ov]`.
- **Scale formula** (first step 12px): `Xn = Xn-1 + {INT[(n-2)/4] + 1} × 2` `[ty-ov]` → 12, 14, 16, 18, 20, 24, 28, 32, 36, 42, 48, 54, 60, 68, 76, 84, 92… `[@type]`. The step grows by 2px every four steps.
- **Two type sets:** productive (`-01`, base 14px, fixed headings) for task-focused product UI where "space efficiency is key"; expressive (`-02`, base 16px, fluid headings) for reading and marketing. Never use fluid headings inside a container `[ty-sets][ty-strat]`.
- Don't mix type sets inside one component or region: size signals hierarchy, and mixing "could jumble the hierarchy" `[ty-strat]`.
- Line-height pairing: `body-compact-01` with `heading-compact-01`; `body-01` with `heading-01` `[ty-strat]`.

**Productive tokens** `[@type]` (line-height px rounded from the ratio)

| Token | Size | Line-height | Weight | Letter-spacing |
|---|---|---|---|---|
| label-01 / helper-text-01 / legal-01 | 12 | 1.333 (16) | 400 | 0.32px |
| code-01 (mono) | 12 | 1.333 (16) | 400 | 0.32px |
| code-02 (mono) | 14 | 1.429 (20) | 400 | 0.32px |
| body-compact-01 | 14 | 1.286 (18) | 400 | 0.16px |
| body-01 | 14 | 1.429 (20) | 400 | 0.16px |
| heading-compact-01 | 14 | 1.286 (18) | 600 | 0.16px |
| heading-01 | 14 | 1.429 (20) | 600 | 0.16px |
| heading-compact-02 | 16 | 1.375 (22) | 600 | 0 |
| heading-02 | 16 | 1.5 (24) | 600 | 0 |
| heading-03 | 20 | 1.4 (28) | 400 | 0 |
| heading-04 | 28 | 1.286 (36) | 400 | 0 |
| heading-05 | 32 | 1.25 (40) | 400 | 0 |
| heading-06 | 42 | 1.199 (~50) | 300 | 0 |
| heading-07 | 54 | 1.199 (~65) | 300 | 0 |


Pattern worth copying: small headings (14–16px) are SemiBold; from 20px up they drop to Regular, then Light at 42px+. Positive tracking only at 12–14px. Line-height ratio falls as size rises.

Line-length guidance: not present in any fetched Carbon page.

## 4. Color

- Neutral gray dominates and uses "subtle shifts in value to organize content into distinct zones". Blue is the single primary action colour; "additional colors are used sparingly and purposefully" `[col-ov]`.
- Gray `[@colors]`: 10 `#f4f4f4` · 20 `#e0e0e0` · 30 `#c6c6c6` · 40 `#a8a8a8` · 50 `#8d8d8d` · 60 `#6f6f6f` · 70 `#525252` · 80 `#393939` · 90 `#262626` · 100 `#161616`. Blue 60 `#0f62fe`, Blue 80 `#002d9c`.

**Themes and layering** `[col-ov][@themes]`

| Token | White | Gray 10 | Gray 90 | Gray 100 |
|---|---|---|---|---|
| background | #ffffff | #f4f4f4 | #262626 | #161616 |
| layer-01 | #f4f4f4 | #ffffff | #393939 | #262626 |
| layer-02 | #ffffff | #f4f4f4 | #525252 | #393939 |
| layer-03 | #f4f4f4 | #ffffff | #6f6f6f | #525252 |
| text-primary | #161616 | #161616 | #f4f4f4 | #f4f4f4 |
| text-secondary | #525252 | #525252 | #c6c6c6 | #c6c6c6 |
| border-subtle-01 | #c6c6c6 | #e0e0e0 | #6f6f6f | #525252 |
| interactive / link-primary | #0f62fe | #0f62fe | #4589ff / #78a9ff | #4589ff / #78a9ff |
| focus | #0f62fe | #0f62fe | #ffffff | #ffffff |

- **Light themes alternate** White ↔ Gray 10 per layer. **Dark themes get one step lighter** per layer. Depth comes from value shifts, not shadows `[col-ov]`.
- A field counts as a layer on top of its background (a field on `layer-02` uses `field-03`); text and icon tokens are shared across layers `[col-us]`.
- Tokens are role-based (`element-role-state`, e.g. `$border-subtle`, `$background-hover`) so values swap per theme; hard-coded hex breaks light/dark switching `[col-ov][col-us]`.

**State rules** `[col-ov]`: hover = half step (lighter for values Black–70, darker for 60–White); active = two full steps (Blue 60 → Blue 80); selected = one full step; secondary text/icons become primary on hover. Disabled is always gray and exempt from contrast rules.

**Contrast by step count** `[col-ov]` — small text (<24px) 4.5:1; large text and graphics 3:1.

| Colour 1 | 4.5:1 partner | 3:1 partner |
|---|---|---|
| White | 60 → Black | 50 → Black |
| 10 or 20 | 60 / 70 → Black | 50 / 60 → Black |
| 50 | 90 → Black | 80 → Black |
| 60 | 20 → White | 20 → White |
| 90 or 100 | 50 → White | 60 → White |

Rule of thumb from the table: 4–6 steps apart gives 4.5:1; 3–5 steps gives 3:1 (the count depends on where on the scale you start). WCAG AA targets: text 4.5:1, large text (≥24px regular or 19px semibold) 3:1, UI components 3:1; never colour alone `[a11y]`.

## 5. Motion

- Productive = "subtle and out of the way" for task moments (button states, dropdowns, tables). Expressive = reserved "for occasional, important moments" (page open, primary action, alerts) `[mo-ov]`.
- No linear movement: elements "speed up quickly and slow down smoothly". No decorative curves `[mo-ov]`.

| Easing | When | Productive | Expressive |
|---|---|---|---|
| Standard | Element visible start to end (expand, sort) | cubic-bezier(0.2, 0, 0.38, 0.9) | cubic-bezier(0.4, 0.14, 0.3, 1) |
| Entrance | Element appears; response to user input | cubic-bezier(0, 0, 0.38, 0.9) | cubic-bezier(0, 0, 0.3, 1) |
| Exit | Element leaves for good | cubic-bezier(0.2, 0, 1, 0.9) | cubic-bezier(0.4, 0.14, 1, 1) |

`[mo-ov]`, matched in `[@motion]`. A panel that leaves but stays recallable uses standard, not exit `[mo-ov]`.

| Duration token | ms | Use |
|---|---|---|
| fast-01 | 70 | Button, toggle |
| fast-02 | 110 | Fade |
| moderate-01 | 150 | Small expansion, short move |
| moderate-02 | 240 | Expansion, toast |
| slow-01 | 400 | Large expansion, important notification |
| slow-02 | 700 | Background dimming |

`[mo-ov][@motion]`. Larger distance or size change = longer duration. Checklist: micro-interactions 90–120ms with ease-out on user input; if average users notice the motion, reduce it; always offer a static alternative `[mo-ov]`. Stagger list/table entrances by ~20ms and keep the total under 500ms; load stable chrome first and the primary action last `[mo-ch]`.

## 6. Icons, buttons, tables, focus

- **Icons:** 16px default; 20, 24, 32px also allowed; 16/20px are tuned to pair with 14/16px Plex. Touch target ≥44px. Solid single colour at 4.5:1; match icon colour to adjacent text; centre-align with text `[ic-us]`. `[@layout]` tokens: icon-size-01 16px, icon-size-02 20px.
- **Button heights** `[btn-st]`: xs 24 · sm 32 · md 40 · lg 48 (most common in product) · xl 64 · 2xl 80. Match button height to adjacent field height; don't mix sizes in a group `[btn-us]`.
- **Button structure** `[btn-st]`: label 14px/400 (`body-compact-01`), sentence case; padding-left 16px, padding-right 64px (16px when it has an icon); icon 16px; nothing within 16px of the edge. Labels are left-aligned, icon right-aligned `[btn-us]`.
- **Emphasis** `[btn-us]`: primary = one per screen (header, modal, side panel excluded); secondary only alongside a primary and only for the negative action (Cancel/Back); tertiary for independent or sub-task actions; ghost for least emphasis; danger for destructive actions. "A layout should contain a single high-emphasis button." With more than three calls to action, use tertiary/ghost because secondary is "tonally heavy". Two or three actions = button group; more = menu button.
- **Placement** `[btn-us]`: primary on the left in full-page layouts; bottom-right (to the right of secondary) in dialogs and wizards; 16px between non-fluid buttons.
- **Data-table rows** `[dt-st]`: xs 24 · sm 32 · md 40 · lg 48 · xl 64 (xl only for two-line content). Header row matches body row height. Header 14px/600, cell 14px/400, cell padding 16px.
- **Focus** `[col-ov]`: usually a 2px border in `$focus` (Blue 60 on light, White on dark), required on every interactive element, must pass 3:1; a `$focus-inset` line (1px inset on buttons `[btn-st]`) separates ring from fill.
- **Radius tokens** exist in `[@layout]`: 0, 2, 4, 8, 16, 24px, max. Which radius each component uses was not verified.

## Not verified

- Line-length / measure guidance (absent from fetched pages).
- Per-component corner radius ("Carbon is square-cornered" is unverified, from memory).
- carbondesignsystem.com itself was not reachable; all prose comes from the website's source repo.
