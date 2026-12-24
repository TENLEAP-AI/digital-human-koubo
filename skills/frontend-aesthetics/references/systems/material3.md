# Material Design 3 — verified fact sheet

Source tags (all fetched and read; m3.material.io itself was NOT reachable):
- **[MW]** npm `@material/web@2.5.0`, `tokens/versions/v0_192/_md-*.scss` — the token set the 2.5.0 components actually consume.
- **[MWL]** same package, `tokens/versions/latest/sass/_md-*.scss` — header says "Google Material 3, Version 34.0.21" (newer, M3-Expressive-era spec).
- **[MWsrc]** same package, component source (`elevation/internal/_elevation.scss`, `button/internal/_touch-target.scss`, `dialog/internal/animations.js`, `internal/motion/animation.js`, `tokens/_md-comp-*.scss`).
- **[AX]** `androidx/androidx@androidx-main`: `window/window-core/.../WindowSizeClass.kt`, `compose/material3/adaptive/adaptive-layout/.../PaneScaffoldDirective.kt`, `.../navigationsuite/NavigationSuiteScaffold.kt`, `compose/material3/.../InteractiveComponentSize.kt`.
- **[MCU]** `material-foundation/material-color-utilities@main`: `concepts/contrast_for_accessibility.md`, `concepts/dynamic_color_scheme.md`, `concepts/scheme_generation.md`, `typescript/dynamiccolor/color_spec_2021.ts`, `contrast_curve.ts`.
- **[calc]** WCAG ratio computed from hex values in [MWL] `_md-ref-palette.scss`.

1dp = 1 CSS px on web. Source rem values converted at 16px.

## 1. Type scale [MW] `_md-sys-typescale.scss` (identical in [MWL])

Font: Roboto for both `brand` and `plain`; weights regular 400 / medium 500 / bold 700 [MW `_md-ref-typeface.scss`].

| Role | Size/Line (px) | Weight | Tracking (px) |
|---|---|---|---|
| display-large | 57/64 | 400 | -0.25 |
| display-medium | 45/52 | 400 | 0 |
| display-small | 36/44 | 400 | 0 |
| headline-large | 32/40 | 400 | 0 |
| headline-medium | 28/36 | 400 | 0 |
| headline-small | 24/32 | 400 | 0 |
| title-large | 22/28 | 400 | 0 |
| title-medium | 16/24 | 500 | 0.15 |
| title-small | 14/20 | 500 | 0.1 |
| body-large | 16/24 | 400 | 0.5 |
| body-medium | 14/20 | 400 | 0.25 |
| body-small | 12/16 | 400 | 0.4 |
| label-large | 14/20 | 500 | 0.1 |
| label-medium | 12/16 | 500 | 0.5 |
| label-small | 11/16 | 500 | 0.5 |

Rules that fall out of the numbers:
- Only 3 weights. Large text (display/headline/title-large) is weight 400; hierarchy comes from size, not bold. Weight 500 is reserved for small UI text (labels, small titles).
- Line-height ratio shrinks as size grows: ~1.12 at 57px, 1.25–1.33 at 24–32px, 1.43–1.5 at 14–16px; all line heights are multiples of 4px.
- Tracking is positive only on text ≤16px, zero on 22–45px, negative on the largest.
- `label-large/medium` have a `weight-prominent` = 700 [MW].
- Emphasized set [MWL `_md-sys-typescale-emphasized.scss`]: same sizes, one weight step up (400→500, 500→700 static; variable axis `wght` 500/600).
- Caveat: `@material/web` lists `*-tracking` under `$unsupported-tokens` in `tokens/_md-sys-typescale.scss`, so the web components do not apply tracking.

## 2. Shape / corner scale [MW] `_md-sys-shape.scss`

| Token | px | Used by (verified in comp tokens) |
|---|---|---|
| none | 0 | app bars, nav bar/rail |
| extra-small | 4 | text field (filled = top corners only), menu, snackbar, plain tooltip |
| small | 8 | chips |
| medium | 12 | cards, small FAB, rich tooltip |
| large | 16 | FAB, extended FAB, nav drawer (end corners) |
| extra-large | 28 | dialog, large FAB |
| full | 9999 | buttons, search bar |

[MWL] adds `large-increased` 20, `extra-large-increased` 32, `extra-extra-large` 48. Checkbox container is a hardcoded 2px [MW].
Pattern: radius grows with component size — dense controls 4–8, containers 12–28, pills for actions.

## 3. Elevation [MW] `_md-sys-elevation.scss`

| Level | dp | Components (verified) |
|---|---|---|
| 0 | 0 | filled/outlined card, filled button, top app bar, nav rail |
| 1 | 1 | elevated card |
| 2 | 3 | menu, navigation bar, bottom app bar, rich tooltip |
| 3 | 6 | FAB, dialog, snackbar, search bar |
| 4 | 8 | — |
| 5 | 12 | — |

Web shadow recipe [MWsrc `_elevation.scss`]: two layers of the `shadow` color (neutral0 = black).
- Key, opacity 0.3: L1 `0 1px 2px`, L2 `0 1px 2px`, L3 `0 1px 3px`, L4 `0 2px 3px`, L5 `0 4px 4px`.
- Ambient, opacity 0.15: L1 `0 1px 3px 1px`, L2 `0 2px 6px 2px`, L3 `0 4px 8px 3px`, L4 `0 6px 10px 4px`, L5 `0 8px 12px 6px`.

`elevation.surface-tint-color` is marked deprecated in [MWL]; depth is expressed by the tonal surface-container roles (section 6). Common components only use levels 0–3. Raising one level on hover: (unverified, from memory).

## 4. Motion [MW] `_md-sys-motion.scss`

Durations (ms): short1–4 = 50/100/150/200; medium1–4 = 250/300/350/400; long1–4 = 450/500/550/600; extra-long1–4 = 700/800/900/1000.

| Easing | cubic-bezier |
|---|---|
| standard | 0.2, 0, 0, 1 |
| standard-decelerate (enter) | 0, 0, 0, 1 |
| standard-accelerate (exit) | 0.3, 0, 1, 1 |
| emphasized-decelerate | 0.05, 0.7, 0.1, 1 |
| emphasized-accelerate | 0.3, 0, 0.8, 0.15 |
| emphasized (token) | 0.2, 0, 0, 1 (same as standard; the real curve is a path CSS cannot express — MWsrc approximates it as 0.3, 0, 0, 1) |
| linear | 0, 0, 1, 1 |

Worked example [MWsrc `dialog/internal/animations.js`]: dialog opens in 500ms emphasized, closes in 150ms emphasized-accelerate; opacity fades are linear. Exits are ~3x faster than enters. Ripple press grow 450ms [MWsrc `ripple.js`].
[MWL] also defines springs (damping/stiffness): spatial fast 0.9/1400, default 0.9/700, slow 0.9/300; effects fast 1/3800, default 1/1600, slow 1/800 — spatial motion may overshoot, effects (color/opacity) never do.
Which duration bucket to use for which element size is (unverified, from memory): short for small controls, medium for sheets/cards, long for full-screen.

## 5. Interaction states

State layer = the content ("on") color overlaid on the container at fixed opacity:

| State | [MWL] v34 | [MW] v0.192 |
|---|---|---|
| hover | 0.08 | 0.08 |
| focus | 0.10 | 0.12 |
| pressed | 0.10 | 0.12 |
| dragged | 0.16 | 0.16 |

Disabled [MW comp tokens]: content (label/icon/input text) 0.38; container 0.12 of on-surface (filled button, switch track); outline 0.12; filled text field container 0.04.
Focus ring [MWL `_md-sys-state-focus-indicator.scss`, MWsrc `tokens/_md-comp-focus-ring.scss`]: 3px thick, 2px outer offset, `secondary` color, grows to 8px then settles to 3px over 600ms (long4). Outlined text field outline 1px → 2px on focus; filled text field indicator 1px → 2px [MW].

## 6. Color roles and contrast

Five tonal palettes (primary, secondary, tertiary, neutral, neutral-variant) + error, each sampled by HCT tone 0 (black)–100 (white) [MCU dynamic_color_scheme.md]. Role → tone mapping [MWL `_md-sys-color.scss` / `__dark.scss`]:

| Role | Light | Dark |
|---|---|---|
| primary / on-primary | 40 / 100 | 80 / 20 |
| primary-container / on-primary-container | 90 / 30 | 30 / 90 |
| (same pattern for secondary, tertiary, error) | | |
| surface, background | N98 | N6 |
| surface-container-lowest / low / (default) / high / highest | N100 / 96 / 94 / 92 / 90 | N4 / 10 / 12 / 17 / 22 |
| surface-dim / surface-bright | N87 / N98 | N6 / N24 |
| on-surface / on-surface-variant | N10 / NV30 | N90 / NV80 |
| outline / outline-variant | NV50 / NV80 | NV60 / NV30 |
| inverse-surface / inverse-on-surface / inverse-primary | N20 / N95 / P80 | N90 / N20 / P40 |
| scrim, shadow | N0 | N0 |

(v0.192 [MW] used on-*-container = tone 10 in light; v34 uses 30.)

Why it works [MCU contrast_for_accessibility.md]: "a difference of 40 in tone guarantees a WCAG contrast ratio ≥ 3.0; a difference of 50 guarantees ≥ 4.5". Every role/on-role pair above is ≥ 60 tones apart, so pairing `X` with `on-X` is always AA regardless of hue. Never pair across families (e.g. `primary` text on `primary-container`).
Baseline checks [calc]: on-surface on surface 16.2:1; on-surface-variant 8.9:1; white on primary40 6.4:1; on-primary-container on primary-container 7.2:1; outline on surface 4.3:1 (meets 3:1 for boundaries); outline-variant 1.6:1 (decorative dividers only — never the sole boundary of an input).
Contrast targets by level [MCU color_spec_2021.ts, `ContrastCurve(low, normal, medium, high)`]: on-surface 4.5/7/11/21; on-surface-variant 3/4.5/7/11; primary vs surface 3/4.5/7/7; on-primary 4.5/7/11/21; outline 1.5/3/4.5/7; outline-variant 1/1/3/4.5. Default scheme guarantees 4.5:1 text/icons and 3:1 required non-text; high-contrast guarantees 7:1 and 4.5:1 [MCU].
Dark theme is not inversion: surfaces are tone 4–24 (not pure black), accents move to tone 80, and "higher" containers get lighter.

## 7. Layout and adaptive

Window size classes [AX `WindowSizeClass.kt`]: width lower bounds 600 / 840 / 1200 / 1600 dp; height lower bounds 480 / 900 dp.

| Class | Width (dp) | Panes [AX PaneScaffoldDirective] | Default nav [AX NavigationSuiteScaffold] |
|---|---|---|---|
| Compact | < 600 | 1 | navigation bar (bottom) |
| Medium | 600–839 | 1 (2 optional via `...TwoPanesOnMediumWidth`) | navigation rail |
| Expanded | 840–1199 | 2, 24dp spacer | navigation rail |
| Large | 1200–1599 | 3, 24dp spacer | navigation rail |
| Extra-large | ≥ 1600 | 3, 24dp spacer | navigation rail |

- Compact *height* (< 480dp) or tabletop posture also forces the navigation bar [AX].
- Default pane preferred width 360dp (412dp on Large/XL) [AX].
- Using a permanent navigation drawer at Expanded and above: (unverified, from memory).
- Window margins 16dp compact / 24dp medium and up: (unverified, from memory); only the 24dp inter-pane spacer is verified.
- 8dp layout grid with 4dp for small adjustments: (unverified, from memory) — consistent with every verified dimension being a multiple of 4.
- Touch target: minimum 48x48dp even when the visual is smaller — [AX InteractiveComponentSize.kt]; `@material/web` implements it as an invisible `max(48px, 100%)` hit area around 40px controls [MWsrc].

## 8. Component dimensions [MW comp tokens unless noted]

| Component | Value |
|---|---|
| Button | height 40, padding 24 (16 on the icon side), pill; [MWL] sizes XS 32 / S 40 / M 56 / L 96 / XL 136 with padding 12/16/24/48/64, icon 20/20/24/32/40 |
| Icon button | 40 container, 24 icon |
| FAB | 56 (small 40, large 96), icon 24 (36 large); extended height 56 |
| Text field | height 56 [MWL], side padding 16, icon 24 |
| Chip | height 32 |
| List item | 56 / 72 / 88 for one/two/three lines, avatar 40, icon 24, vertical padding 12 |
| Menu item | 48 |
| Top app bar | 64 small / 112 medium / 152 large |
| Navigation bar | 80 high, indicator 64x32 ([MWL] new `nav-bar` 64) |
| Navigation rail | 80 wide, indicator 56x32 ([MWL] collapsed 96) |
| Navigation drawer | 360 wide, item indicator 336x56 |
| Bottom app bar | 80 |
| Tab | 48 high, 3px active indicator |
| Search bar | 56 |
| Snackbar | 48 single line / 68 two lines |
| Switch | 52x32 track |
| Checkbox | 18 icon in 40 state layer |
| Divider / outline | 1px |

Pattern: icons are 24; interactive visuals are 32–56 with a 40px state layer for small controls; one-line rows step 48 → 56 → 72 → 88.
