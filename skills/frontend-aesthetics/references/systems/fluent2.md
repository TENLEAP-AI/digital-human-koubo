# Microsoft Fluent 2 — verified fact sheet

Source tags (all fetched and read; fluent2.microsoft.design itself was NOT reachable):
- **[TK]** npm `@fluentui/tokens@1.0.0-alpha.25` (npm `latest` tag, modified 2026-12), files under `lib/global/*.js`, `lib/alias/*.js`, `lib/utils/*.js`. Spot-checked identical to `microsoft/fluentui@master` `packages/tokens/src/global/{spacings,borderRadius,curves,durations}.ts`.
- **[RC]** `microsoft/fluentui@master`, `packages/react-components/<pkg>/library/src/...` style files (Button, Input, Card, DialogSurface, Tab, MenuItem, Checkbox, Switch, Tooltip, PopoverSurface, Avatar, Drawer, react-tabster focus helpers, motion Collapse).
- **[V8]** `microsoft/fluentui@master` `packages/style-utilities/src/styles/CommonStyles.ts` (Fluent UI React v8).
- **[calc]** WCAG ratio or box height computed from the verified values.

## 1. Spacing ramp [TK `global/spacings.js`]

Same values for `spacingHorizontal*` and `spacingVertical*`:

| Suffix | px |
|---|---|
| None | 0 |
| XXS | 2 |
| XS | 4 |
| SNudge | 6 |
| S | 8 |
| MNudge | 10 |
| M | 12 |
| L | 16 |
| XL | 20 |
| XXL | 24 |
| XXXL | 32 |

Rules: 4px base unit; the "Nudge" steps (6, 10) and XXS (2) exist only to fit text/icons inside controls of a fixed height, not for layout. The ramp stops at 32 — page-level spacing beyond that is not tokenized. Usage seen in [RC]: icon-to-text gap 4–6; control horizontal padding 8/12/16 (S/M/L button); card padding 8/12/16; popover padding 12/16/20; dialog padding 24 with 8 gap.

## 2. Corner radius [TK `global/borderRadius.js`]

| Token | px | Used by [RC] |
|---|---|---|
| None | 0 | square shape, underline input |
| Small | 2 | checkbox, small card |
| Medium | 4 | button (all sizes), input, tab, menu item, tooltip, popover, medium card, default focus ring |
| Large | 6 | large card |
| XLarge | 8 | dialog surface |
| 2XLarge / 3XLarge / 4XLarge / 5XLarge / 6XLarge | 12 / 16 / 24 / 32 / 40 | newer large surfaces |
| Circular | 10000 | pills, avatars, circular buttons |

Pattern: controls 4px, surfaces 4–8px; radius scales with container size.

## 3. Typography [TK `global/fonts.js`, `global/typographyStyles.js`]

Font stack: `'Segoe UI', 'Segoe UI Web (West European)', -apple-system, BlinkMacSystemFont, Roboto, 'Helvetica Neue', sans-serif`; monospace `Consolas, 'Courier New', Courier, monospace`. Weights: Regular 400, Medium 500, Semibold 600, Bold 700.

| Style | Size/Line (px) | Weight | Tokens |
|---|---|---|---|
| caption2 (+Strong 600) | 10/14 | 400 | Base100 |
| caption1 (+Strong 600, Stronger 700) | 12/16 | 400 | Base200 |
| body1 (+Strong 600, Stronger 700) | 14/20 | 400 | Base300 |
| body2 | 16/22 | 400 | Base400 |
| subtitle2 (+Stronger 700) | 16/22 | 600 | Base400 |
| subtitle1 | 20/28 | 600 | Base500 |
| title3 | 24/32 | 600 | Base600 |
| title2 | 28/36 | 600 | Hero700 |
| title1 | 32/40 | 600 | Hero800 |
| largeTitle | 40/52 | 600 | Hero900 |
| display | 68/92 | 600 | Hero1000 |

Rules: default body is 14/20 (not 16); every heading is semibold 600 and body is 400 — hierarchy = size + one weight jump; emphasis inside a size uses the Strong (600) variant, not a larger size; no letter-spacing tokens exist; line-height ≈ 1.3–1.43x.

## 4. Stroke widths [TK `global/strokeWidths.js`]

Thin 1px (all default borders, dividers) · Thick 2px (focus, selected/active indicators) · Thicker 3px · Thickest 4px.

## 5. Shadows [TK `utils/shadows.js`, `alias/lightColor.js`, `alias/darkColor.js`]

Every shadow = ambient layer (no offset, small blur) + key layer (y offset = half the blur):

| Token | Value | Used by [RC] |
|---|---|---|
| shadow2 | `0 0 2px A, 0 1px 2px K` | disabled card, (deprecated) shadowed input, primary-button focus |
| shadow4 | `0 0 2px A, 0 2px 4px K` | card at rest |
| shadow8 | `0 0 2px A, 0 4px 8px K` | card hover, tooltip |
| shadow16 | `0 0 2px A, 0 8px 16px K` | popover |
| shadow28 | `0 0 8px A, 0 14px 28px K` | — |
| shadow64 | `0 0 8px A, 0 32px 64px K` | dialog |

Colors: light A `rgba(0,0,0,0.12)`, K `rgba(0,0,0,0.14)`; dark A `0.24`, K `0.28` (doubled, because shadows vanish on dark surfaces). `*Lighter` variants 0.06/0.07, `*Darker` 0.20/0.24; brand shadows (`shadow*Brand`) A 0.30, K 0.25.
Rule: the number is the key blur in px; resting cards 4, hover +1 step (4→8), flyouts 16, modal 64. Tooltip, popover and dialog surfaces also carry a 1px `colorTransparentStroke` border [RC] (presumably so they keep an edge in forced-colors mode — inferred, not stated in source).

## 6. Motion [TK `global/durations.js`, `global/curves.js`]

Durations: UltraFast 50 · Faster 100 · Fast 150 · Normal 200 · Gentle 250 · Slow 300 · Slower 400 · UltraSlow 500 ms. Nothing above 500ms.

| Curve | cubic-bezier |
|---|---|
| curveAccelerateMax / Mid / Min | 0.9,0.1,1,0.2 / 1,0,1,1 / 0.8,0,0.78,1 |
| curveDecelerateMax / Mid / Min | 0.1,0.9,0.2,1 / 0,0,0,1 / 0.33,0,0.1,1 |
| curveEasyEaseMax | 0.8,0,0.2,1 |
| curveEasyEase | 0.33,0,0.67,1 |
| curveLinear | 0,0,1,1 |

Usage [RC]: Button color/background/border transitions = 100ms (Faster) + EasyEase; Input focus underline grows in 200ms (Normal), leaves in 50ms (UltraFast); Collapse default 200ms EasyEaseMax (Snappy 150ms, Relaxed 400ms); fade defaults to Linear. All transitions drop to 0.01ms under `prefers-reduced-motion` [RC Button, Input].
Rule: decelerate for entering, accelerate for exiting, easy-ease for on-screen state changes; hover feedback ≤ 100ms.

## 7. Color

### Neutrals [TK `global/colors.js`, `alias/lightColor.js`, `alias/darkColor.js`]
Grey ramp: 50 steps named by lightness, `grey[2]` #050505 … `grey[98]` #fafafa, plus 99, white, black; alpha ramps (5–90%) of white/black.

| Alias | Light | Dark | Role |
|---|---|---|---|
| NeutralForeground1 | grey14 #242424 | white | primary text |
| NeutralForeground2 | grey26 #424242 | grey84 | secondary text, subtle-button label |
| NeutralForeground3 | grey38 #616161 | grey68 | tertiary / placeholder |
| NeutralForeground4 | grey44 #707070 | grey60 | least-emphasis text |
| NeutralForegroundDisabled | grey74 #bdbdbd | grey36 | disabled |
| NeutralBackground1 | white | grey16 #292929 | primary surface (cards, dialogs, controls) |
| NeutralBackground2 | grey98 | grey12 | page / secondary surface |
| NeutralBackground3 | grey96 | grey8 | tertiary |
| NeutralBackground4 / 5 / 6 | grey94 / 92 / 90 | grey4 / black / grey20 | deeper layers |
| NeutralStroke1 | grey82 #d1d1d1 | grey40 | control borders |
| NeutralStroke2 | grey88 | grey32 | dividers |
| NeutralStroke3 | grey94 | grey24 | subtle dividers |
| NeutralStrokeAccessible | grey38 #616161 | grey68 | borders that must reach 3:1 |
| BackgroundOverlay (scrim) | black 40% | black 50% | |

Layering: Background1 is the front surface and 2→5 recede (each darker) in both themes — so in dark mode the raised surface (grey16) is lighter than the canvas (grey12/8). Primary text is grey14, not black; the default dark surface is grey16, not black.
Interaction = ramp steps, not overlays [TK]: Background1 hover grey96 → pressed grey88 → selected grey92 (light); Stroke1 hover grey78 → pressed grey70; subtle (transparent) controls hover grey96 / pressed grey88 / selected grey92.
Contrast on white [calc]: Foreground1 15.5:1, Foreground2 10.1:1, Foreground3 6.2:1, Foreground4 4.95:1, Disabled 1.9:1; Stroke1 1.5:1 and Stroke2 1.3:1 (decorative) vs StrokeAccessible 6.2:1. Input uses Stroke1 on three sides and StrokeAccessible on the bottom edge to satisfy 3:1 [RC Input]. Dark on grey16: 14.6 / 10.0 / 6.5 / 5.1 [calc].

### Brand [TK `global/brandColors.js`]
16-step ramp `brand[10]`…`brand[160]` (dark → light). Web default: 10 #061724, 20 #082338, 30 #0a2e4a, 40 #0c3b5e, 50 #0e4775, 60 #0f548c, 70 #115ea3, **80 #0f6cbd**, 90 #2886de, 100 #479ef5, 110 #62abf5, 120 #77b7f7, 130 #96c6fa, 140 #b4d6fa, 150 #cfe4fa, 160 #ebf3fc.

| Alias | Light | Dark |
|---|---|---|
| BrandBackground / Hover / Pressed | 80 / 70 / 40 | 70 / 80 / 40 |
| BrandBackground2 (tint) | 160 | — |
| BrandForeground1 / 2 | 80 / 70 | 100 / 110 |
| BrandForegroundLink / Hover / Pressed | 70 / 60 / 40 | 100 / 110 / 90 |
| BrandStroke1 / 2 | 80 / 140 | — |
| NeutralForegroundOnBrand | white | white |

Hover goes darker in light theme and lighter in dark. White on brand80 = 5.4:1; link brand70 on white = 6.7:1; dark link brand100 on grey16 = 5.2:1 [calc].

### Status [TK `statusColorMapping.js`, `alias/lightColorPalette.js`]
success = green, warning = orange, danger = cranberry. Each: Background1 = tint60 (palest), Background2 = tint40, Background3 = primary (solid); Foreground1 = shade10, Foreground2 = shade30; Border1 = tint40, Border2 = primary. Pattern: pale tinted background + dark same-hue text + mid border.

## 8. Focus indicator [TK, RC `react-tabster/.../createFocusOutlineStyle.ts`, Button]

Default: 2px solid `colorStrokeFocus2` outline, radius Medium (4px), shown on keyboard focus only. `colorStrokeFocus2` = black (light) / white (dark); `colorStrokeFocus1` = white (light) / black (dark) is the inner ring. Button: 1px inner Focus2 ring + 2px transparent outline; primary button adds a 2px white inner ring so the indicator stays visible on brand fill. Input instead shows a 2px brand (`CompoundBrandStroke` = brand80) bottom border on focus.

## 9. Control sizes [RC]

| Control | Small | Medium (default) | Large |
|---|---|---|---|
| Input height (`fieldHeights`) | 24 | 32 | 40 |
| Input text | caption1 12/16 | body1 14/20 | body2 16/22 |
| Button height [calc: 2x padding + line + 2 border] | 24 | 32 | 40 |
| Button padding (v / h) | 3 / 8 | 5 / 12 | 8 / 16 |
| Button min-width | 64 | 96 | 96 |
| Button text | 12/16 regular | 14/20 semibold | 16/22 semibold |
| Button icon | 20 | 20 | 24 |
| Icon-only button | 24x24 | 32x32 | 40x40 |
| Card padding and gap / radius | 8 / 2 | 12 / 4 | 16 / 6 |
| Popover padding | 12 | 16 | 20 |
| Drawer width | 320 | 592 | 940 |

Other: Checkbox indicator 16 (large 20); Switch track 40x20 (small 32x16); MenuItem min-height 32, padding 6, gap 4, max-width 290; Tooltip max-width 240; Dialog max-width 600, padding 24, gap 8, radius 8, shadow64, full-width below 480px; Avatar 16–128, default 32.
Buttons: secondary = Background1 + Stroke1 border + Foreground1; primary = BrandBackground + white, no border; subtle = transparent + Foreground2; disabled = BackgroundDisabled + ForegroundDisabled + StrokeDisabled (explicit colors, not opacity).
Note the 32px default is a desktop/pointer density; Fluent web tokens define no touch-target minimum. A 44–48px touch target on mobile: (unverified, from memory).

## 10. Breakpoints

[V8 `CommonStyles.ts`] `ScreenWidthMin*`: Small 320, Medium 480, Large 640, XLarge 1024, XXLarge 1366, XXXLarge 1920 → ranges 320–479, 480–639, 640–1023, 1024–1365, 1366–1919, 1920+. These match the Fluent 2 layout size classes, but that the Fluent 2 site uses the same numbers is (unverified, from memory); v9 `@fluentui/tokens` ships no breakpoint tokens. Only breakpoint found in v9 components: Dialog switches to full width at `max-width: 480px` [RC].
Fluent 2 grid guidance — 12 columns, margins/gutters from the spacing ramp: (unverified, from memory).
