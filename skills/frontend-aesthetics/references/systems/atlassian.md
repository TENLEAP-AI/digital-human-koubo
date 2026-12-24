# Atlassian Design System (ADS) — verified visual-design fact sheet

Fetched 2026-12-24. Every fact carries a source tag. Nothing here is from memory unless marked "(unverified, from memory)". Atlassian's own docs say token values "are subject to change and indicative only; use names rather than copied pixels" `[ads:radius]`.

**Source keys** (all npm tarballs, read with `npm pack`)
- `@atlaskit/tokens@20.17.0`, `dist/esm/artifacts/`: `[tok-space]` tokens-raw/atlassian-spacing.js · `[tok-shape]` tokens-raw/atlassian-shape.js · `[tok-typo]` tokens-raw/atlassian-typography.js (+ themes/atlassian-typography-finesse.js) · `[tok-light]` / `[tok-dark]` tokens-raw + themes atlassian-light.js / atlassian-dark.js · `[tok-motion]` tokens-raw + themes atlassian-motion.js
- `[prim]` @atlaskit/primitives@23.2.1 `dist/esm/responsive/constants.js`, `media.js`, `compiled/components/focusable.compiled.css`, `constellation/*.mdx`
- `[grid]` @atlaskit/grid@1.3.6 `dist/esm/config.js`
- `[btn]` @atlaskit/button@25.8.6 `dist/esm/new-button/variants/shared/button-base.{js,compiled.css}`
- `[motion-pkg]` @atlaskit/motion@10.0.6 `dist/esm/utils/durations.js`, `curves.js`
- `[ads:<topic>]` @atlaskit/ads-mcp@3.0.6 `dist/esm/generated/structured-content/guidelines-structured-content.js` — Atlassian's bundled foundations text (spacing, grid, elevation, radius, border, color, accents, tokens, typography, iconography, accessibility); `[ads:components]` = `components.js` in the same folder

## 1. Spacing

- **8px base unit** = `space.100`. The suffix is the percentage of the base (`space.200` = 200% = 16px). Scale runs 0–80px `[ads:spacing]`.
- Reason: a limited scale gives "a more harmonious experience" and is the foundation for responsive design and density modes `[ads:spacing]`; tokens "reduce decision making" `[ads:tokens]`.

| Token | px | Range | Token | px | Range |
|---|---|---|---|---|---|
| space.0 | 0 | small | space.250 | 20 | medium |
| space.025 | 2 | small | space.300 | 24 | medium |
| space.050 | 4 | small | space.400 | 32 | large |
| space.075 | 6 | small | space.500 | 40 | large |
| space.100 | 8 | small | space.600 | 48 | large |
| space.150 | 12 | medium | space.800 | 64 | large |
| space.200 | 16 | medium | space.1000 | 80 | large |

`[tok-space]`. Negative tokens −2 to −32px exist for breaking out of padding; prefer the Bleed primitive `[ads:spacing]`.

| Range | Use for | Examples given |
|---|---|---|
| Small 0–8px | "small and compact pieces of UI" | Icon-to-text gap; padding of badges, icon buttons, table cells, inputs; gap between repeated items (button group); title-to-description in a card; trigger-to-menu gap |
| Medium 12–24px | "larger and less dense pieces of UI" | Padding of larger components (buttons); avatar/large icon to content; vertical spacing between card elements |
| Large 32–80px | "the largest pieces of UI and for layout elements" | Space between page content blocks (page top to header); alignment inside large content |

`[ads:spacing][tok-space]`

Layout principles `[ads:spacing]`:
- **Similarity:** equal spacing makes items read as one collection (tables, lists).
- **Proximity:** "elements that are placed close to one another are assumed to be related"; related closer, unrelated further.
- **Hierarchy:** rank with scale and white space; don't "give every element the same visual importance".
- **Rhythm:** repeated equal spacing = predictable scanning; varied spacing = points of attention.
- **Optical adjustment:** nudge by scale steps when visual weight makes exact spacing look unbalanced.

Implementation: three layout primitives — **Box** (container: padding, background), **Stack** (vertical gap), **Inline** (horizontal gap) — mirror Figma auto layout; children carry no margins `[prim][ads:spacing-primitives]`.

## 2. Grid and breakpoints

- **12 columns** in the main content area `[ads:grid][grid]`. Content may span 12, 6 or 4 columns, or sit centred on 8, 10 or 12 `[ads:grid]`.
- Breakpoints follow **viewport** width, not content-area width; opening a side nav doesn't change the breakpoint `[ads:grid]`.

| Breakpoint | Min width | Device note in code | Gutter | Margin |
|---|---|---|---|---|
| xxs | 0 | mobile | 16 | 16 |
| xs | 30rem / 480px | phablet | 16 | 16 |
| sm | 48rem / 768px | tablet | 16 | 24 |
| md | 64rem / 1024px | laptop desktop | 24 | 32 |
| lg | 90rem / 1440px | monitor | 32 | 32 |
| xl | 110.5rem / 1768px | large high res | 32 | 40 |

`[prim]` (constants.js, media.js). Column count per breakpoint is not in the text; code uses 12 throughout `[grid]`.

| Grid type | Max width incl. margins | Use | Reason |
|---|---|---|---|
| Fixed-wide (default) | 1296px | Dashboards, directories, search results | Structure without needing full width |
| Fixed-narrow | 864px | Blogs, articles, docs | "limit line length and increase readability" |
| Fluid | none | Kanban boards, whiteboards | Use sparingly: at large viewports "text lines can become too long and visual relationships… break down" |

`[ads:grid]`

- Align only **top-level containers** (cards, tables, forms, text blocks) to columns. Buttons, icons and everything inside a container use space tokens, not the grid `[ads:grid]`.
- Never let content overflow into gutters or margins. Overlays sit outside the grid `[ads:grid]`.

## 3. Typography

- Atlassian Sans (derived from Inter) for UI, Atlassian Mono (derived from JetBrains Mono) for code `[ads:typefaces]`. Fallback stack: `ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", Ubuntu, "Helvetica Neue", sans-serif` `[tok-typo]`.
- **Scale:** minor third (×1.2), rounded to the nearest multiple of 4, base 16px. **Line-height:** headings ≈1.2×, body ≈1.5×, also rounded to a multiple of 4 "to align with… spacing and iconography" `[ads:typefaces]`.

| Token | Size / line-height | Weight | Use |
|---|---|---|---|
| font.heading.xxlarge | 32 / 36 | bold | Brand/marketing |
| font.heading.xlarge | 28 / 32 | bold | Brand; page titles |
| font.heading.large | 24 / 28 | bold | App page titles (e.g. forms) |
| font.heading.medium | 20 / 24 | bold | Large components (modals) |
| font.heading.small | 16 / 20 | bold | Small components |
| font.heading.xsmall | 14 / 20 | bold | Small components |
| font.heading.xxsmall | 12 / 16 | bold | Fine print; sparingly |
| font.body.large | 16 / 24 | 400 | Long-form text |
| font.body (default) | 14 / 20 | 400 | Default in components |
| font.body.small | 12 / 16 | 400 | Fine print; sparingly |
| font.metric.large / medium / small | 28/32 · 24/28 · 16/20 | bold | Emphasised numbers |

`[tok-typo]`. Heading "bold" is 653 in the default typography theme and 600 in the `typography-finesse` theme `[tok-typo]`.

- **Weights** `[tok-typo][ads:applying-typography]`: regular 400 (paragraphs) · medium 500 (components and any text beside an icon — "icon stroke width is designed to align with medium weight text") · semibold 600 (use with caution; fallback fonts render it as bold) · bold 653 (sparingly).
- Heading rules `[ads:typography][ads:applying-typography]`: one h1 per page, don't skip levels; use heading styles, not bolded body; no heading smaller than body; heading at most 2× body size; adjacent levels should differ by 2–4 sizes. Inside components use body text at a heavier weight instead of heading styles.
- Minimum 16px for long-form reading; 12px only for fine print `[ads:applying-typography]`.
- **Line length:** 60–80 characters including spaces (≈10–12 words); shorter on small devices `[ads:applying-typography]`.
- Hierarchy tools: weight and style for titles; size and colour (`color.text` → `.subtle` → `.subtlest`) for primary vs secondary `[ads:applying-typography][tok-light]`.

## 4. Colour tokens

- **Naming:** `color.[property].[role].[emphasis].[state]` `[ads:color]`.
  - property: `background`, `text`, `icon`, `border`
  - role: `brand`, `danger`, `warning`, `success`, `information`, `discovery`, `neutral`, `selected`, `focused`, `input`, `accent.[hue]`
  - emphasis: `subtlest` … `boldest` (contrast against the default surface)
  - state: `hovered`, `pressed`
- **Why semantic:** tokens resolve per theme, so "choose tokens based on meaning… not specific values"; "don't use a token just because the colors appear to match. This can break the experience in other themes." One change propagates everywhere `[ads:tokens]`.
- Roles `[ads:color]`: danger = destructive/error; warning = caution; success = completed/valid; information = passive notice; brand = primary action; discovery = new/AI; selected = persistent choice; accent hues = categories whose colour carries no meaning (never for status).
- Pairing `[ads:color]`: `*.bold` backgrounds take `color.text.inverse`; subtle backgrounds take the matching role text (e.g. `color.text.danger`). Bold warning takes `color.text.warning.inverse` (dark text).
- Selection ≠ focus: keep the selected treatment and add the focus ring; pair selection colour with a second cue (checkmark, underline, shape) `[ads:color][ads:border]`.

| Token | Light | Dark | Use |
|---|---|---|---|
| color.text | #292A2E | #CECFD2 | Primary text |
| color.text.subtle | #505258 | #A9ABAF | Secondary: navigation, field labels |
| color.text.subtlest | #6B6E76 | #96999E | Tertiary: metadata, placeholder, helper |
| color.link | #1868DB | #669DF1 | Links; underline on hover |
| color.background.brand.bold | #1868DB | #669DF1 | Primary button |
| color.background.neutral | #0515240F | #CECED912 | Default button (translucent) |
| color.border | #0B120E24 | #E3E4F21F | Dividers, flat cards |
| color.border.bold | #7D818A | #7E8188 | Neutral border that passes 3:1 |
| color.border.input | #8C8F97 | #7E8188 | Field boundary |
| color.border.focused | #4688EC | #8FB8F6 | Focus ring |

`[tok-light][tok-dark]`. Neutral fills and borders are **alpha colours**, so they adapt to whatever surface is beneath; body text is near-black/near-white, not pure. Hover and pressed are darker steps of the same token (brand bold #1868DB → #1558BC → #144794) `[tok-light]`. Other tokens: `opacity.disabled` 0.4, `opacity.loading` 0.2 `[tok-light]`.

- **Contrast:** 4.5:1 regular text, 3:1 large text and graphics; never colour alone `[ads:accessibility]`. Required boundaries and state indicators need 3:1; decorative dividers don't — "do not turn every separator into a bold border" `[ads:border]`. Check contrast against the *rendered* background, including translucent layers, in each theme `[ads:elevation]`.

## 5. Elevation

Four levels — sunken, default, raised, overlay — plus an overflow shadow for scroll edges `[ads:elevation]`.

| Level | Surface light / dark | Shadow (light) | Use |
|---|---|---|---|
| Sunken | #F8F8F8 / #18191A | none | Recessed grouping on the default surface only (Kanban column) |
| Default `elevation.surface` | #FFFFFF / #1F1F21 | none; separate with white space or `color.border` | Page and flat content |
| Raised | #FFFFFF / #242528 | `0 1px 1px #1E1F2140, 0 0 1px #1E1F214F` | Movable cards only |
| Overlay | #FFFFFF / #2B2C2F | `0 8px 12px #1E1F2126, 0 0 1px #1E1F214F` | Modals, dropdowns, floating toolbars, anything being dragged |
| Overflow | — | `0 0 8px #1E1F2129, 0 0 1px #1E1F211F` | Content scrolled under an edge |

`[tok-light][tok-dark][ads:elevation]`

- Every shadow is a soft directional layer plus a 1px perimeter layer `[tok-light]`.
- **Dark mode:** shadows are hard to see, so "higher elevations also use lighter surface colors"; the dark overlay shadow adds a 1px light outline (`0 0 0 1px #BDBDBD1F`) `[ads:elevation][tok-dark]`.
- Restraint: "Clickability alone does not require raised elevation." Prefer white space, borders or container backgrounds for grouping; "excessive shadows create visual noise." Raised emphasis is limited to one focal point `[ads:elevation]`.
- Always pair a surface with its matching shadow; never mix levels. Inside raised/overlay surfaces, divide with white space or borders, not sunken fills `[ads:elevation]`.
- Scroll cut-offs: start with a border; use the overflow shadow only where a border could be missed `[ads:elevation]`.

## 6. Radius, borders, focus

| Token | px | Role |
|---|---|---|
| radius.xsmall | 2 | Small details: badges, checkboxes, keyboard shortcuts |
| radius.small | 4 | Supporting: lozenges, tags, tooltips, compact buttons |
| radius.medium | 6 | Interactive: buttons, inputs, selects, nav items |
| radius.large | 8 | Containment: cards, dropdown menus, floating UI |
| radius.xlarge | 12 | Large page elements: modals, tables, Kanban columns |
| radius.xxlarge | 16 | Video players |
| radius.full | 9999 | Avatars, pills, user-related UI |

`[tok-shape][ads:radius]`. Radius is chosen by **role**, and grows with the size of the element.

- Border widths `[tok-shape]`: default 1px; selected indicator 2px; focus ring 2px.
- **Focus ring:** 2px solid `color.border.focused`, offset 2px outside the element (or inset by 2px for inputs), on `:focus-visible` only `[prim]`. Ring radius = element radius + 2px `[ads:radius]`. Don't remove an outline without a working replacement; make sure it isn't clipped by overflow `[ads:border]`.
- State changes must not shift layout: reserve the space for thicker indicators `[ads:border]`.

## 7. Buttons and icons

- Default button: height 32px, horizontal padding 12px, radius 6px, weight 500, icon gap 4–6px. Compact: height 24px, radius 4px `[btn]`.
- Appearances: default, primary, subtle, danger, warning, discovery `[btn]`. "Limit to one primary button per section"; subtle for secondary actions; danger sparingly; buttons for actions, links for navigation `[ads:components]`.
- Labels: verb first, 1–3 words, sentence case, no punctuation `[ads:components]`.
- Icons: 16×16px default; 12px sparingly (chevrons, validation messages, tags/badges); 1.5px stroke `[ads:iconography]`.

## 8. Motion

| Token | ms | Use |
|---|---|---|
| duration.xxshort | 50 | List-item hover, selected, focus |
| duration.xshort | 100 | Press feedback, popup dismiss |
| duration.short | 150 | Button hover/press, popup enter |
| duration.medium | 200 | Modal and flag exit |
| duration.long | 250 | Modal and flag enter |
| duration.xlong | 400 | Panel and page transitions |
| duration.xxlong | 600 | Onboarding steps, full-screen overlays |

`[tok-motion]`

| Easing | Curve | Use |
|---|---|---|
| out.practical | cubic-bezier(0.4, 1, 0.6, 1) | Everyday enters, state changes |
| in.practical | cubic-bezier(0.6, 0, 0.8, 0.6) | Exits ("getting out of the way") |
| out.bold | cubic-bezier(0, 0.4, 0, 1) | Attention-grabbing arrival (flags) |
| inout.bold | cubic-bezier(0.4, 0, 0, 1) | Scale and reposition (modals) |

`[tok-motion]`

Patterns in the component recipes `[tok-motion]`: exits are faster than enters (popup 150 in / 100 out; modal 250 / 200); movement is small (slide 8px in, 4px out; modal scales 0.95 → 1; avatar 0.8 → 1) and paired with a fade. Respect reduced-motion settings `[ads:accessibility]`. The older `@atlaskit/motion` constants are small 100 / medium 350 / large 700ms `[motion-pkg]`.

## Not verified

- atlassian.design pages were unreachable; guidance text comes from Atlassian's `@atlaskit/ads-mcp` bundle, which describes itself as "authored agent guidelines and design-system-docs foundations content" — wording may differ from the public site.
- Column count per breakpoint and the public breakpoints table (rendered by a component; only 12 columns, gutters and margins confirmed from code).
- Bitbucket mirror: only `design-system/tokens/README.md` and `tokens/constellation/index/{examples,props}.mdx` were fetched before Bitbucket began returning a human-verification page; nothing in this sheet depends on it.
