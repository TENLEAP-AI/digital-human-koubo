# Apple HIG fact sheet (visual design rules)

Source: HIG DocC JSON on developer.apple.com, fetched 2026-12-24. All items verified against the fetched JSON unless marked "(unverified, from memory)". Format: rule — why — [slug]. Units are points; on the web treat 1 pt ≈ 1 CSS px.

## 1. Design principles (current wording)
`design-principles` was "reintroduced" June 8, 2026 with eight principles; the "hierarchy / harmony / consistency" trio appears in no fetched page.
- Purpose "Make something meaningful"; Agency "Let people do things their own way"; Responsibility "Act in people's best interest"; Familiarity "Build on what people know"; Flexibility "Adapt to diverse contexts and needs"; Simplicity "Be clear and direct"; Craft "Care about every detail"; Delight "Make it human". [design-principles]
- "Simplicity isn't minimalism"; "every element earning its place". [design-principles]
- "Establish hierarchy" — recognizable controls and consistent structure show where people are and what comes next. [design-principles]
- "Keep visuals and interactions consistent" — set an element's look once, apply it everywhere; speeds learning. [design-principles]
- "Don't mistake delight for decoration" — people are doing a task. [design-principles]

## 2. Layout
- Most important items go top and leading — people scan in reading order. [layout]
- Align elements; use indentation for hierarchy — aligned items read as related, indented as subordinate; alignment "makes an app look neat and organized". [layout]
- Group related items with negative space, container shapes, or separator lines. [layout]
- Progressive disclosure (menus, disclosure triangles, nested views) — too much content and choice slows finding things. [layout]
- Differentiate controls from content: no solid or semi-opaque background beneath controls, use a scroll edge effect; extend full-bleed backgrounds under bars and sidebars. [layout]
- Lay out by available space (size classes), not device or orientation; keep functionality identical, change only how much is visible (tab bar becomes sidebar). [layout]
- Respect safe areas, system margins, layout guides; restrict text width for readability. [layout]
- "Use consistent spacing" or it stops reading as a grid (tvOS: 60 pt top/bottom and 80 pt side insets, 40 pt gutters). [layout]
- Toolbar: at most 3 groups; title under 15 characters; custom corner radii concentric with the bar's corners. [toolbars]
- Sidebar: at most 2 hierarchy levels; one sheet at a time; form fields stacked with consistent widths. [sidebars, sheets, text-fields]
- iOS 16/20 pt margins and an 8-pt grid are not in the fetched pages (unverified, from memory).

## 3. Hit targets and spacing
| Platform | Default control | Minimum control |
|---|---|---|
| iOS, iPadOS | 44x44 pt | 28x28 pt |
| macOS | 28x28 pt | 20x20 pt |
| tvOS | 66x66 pt | 56x56 pt |
| visionOS | 60x60 pt | 28x28 pt |
| watchOS | 44x44 pt | 28x28 pt |
[accessibility]
- Hit region may exceed the visible control. About 12 pt padding around bezelled elements, about 24 pt around bezel-less ones — prevents wrong taps; spacing is "as important as size". [buttons, accessibility]

## 4. Typography
| Platform | Default size | Minimum size |
|---|---|---|
| iOS, iPadOS | 17 pt | 11 pt |
| macOS | 13 pt | 10 pt |
| tvOS | 29 pt | 23 pt |
| visionOS | 17 pt | 12 pt |
| watchOS | 16 pt | 12 pt |
[typography, accessibility]

iOS/iPadOS text styles at Large (default) Dynamic Type size [typography]:
| Style | Weight | Size | Leading | Emphasized weight |
|---|---|---|---|---|
| Large Title | Regular | 34 | 41 | Bold |
| Title 1 | Regular | 28 | 34 | Bold |
| Title 2 | Regular | 22 | 28 | Bold |
| Title 3 | Regular | 20 | 25 | Semibold |
| Headline | Semibold | 17 | 22 | Semibold |
| Body | Regular | 17 | 22 | Semibold |
| Callout | Regular | 16 | 21 | Semibold |
| Subhead | Regular | 15 | 20 | Semibold |
| Footnote | Regular | 13 | 18 | Semibold |
| Caption 1 | Regular | 12 | 16 | Semibold |
| Caption 2 | Regular | 11 | 13 | Semibold |

macOS built-in text styles [typography]:
| Style | Weight | Size | Line height | Emphasized weight |
|---|---|---|---|---|
| Large Title | Regular | 26 | 32 | Bold |
| Title 1 | Regular | 22 | 26 | Bold |
| Title 2 | Regular | 17 | 22 | Bold |
| Title 3 | Regular | 15 | 20 | Semibold |
| Headline | Bold | 13 | 16 | Heavy |
| Body | Regular | 13 | 16 | Semibold |
| Callout | Regular | 12 | 15 | Semibold |
| Subheadline | Regular | 11 | 14 | Semibold |
| Footnote | Regular | 10 | 13 | Semibold |
| Caption 1 | Regular | 10 | 13 | Medium |
| Caption 2 | Medium | 10 | 13 | Semibold |

- "In general, avoid light font weights": use Regular, Medium, Semibold, Bold; not Ultralight, Thin, Light — hard to see when small. [typography]
- "Minimize the number of typefaces" — too many obscures hierarchy and looks "internally inconsistent or poorly designed". [typography]
- Hierarchy from weight, size, and colour; it must survive text-size changes. [typography]
- Leading: loose for wide columns and long passages; tight only where height is constrained, never for 3+ lines. [typography]
- Tracking varies by size (SF Pro, 1/1000 em): 11 pt +6, 12 pt 0, 13 pt -6, 15 pt -16, 17 pt -26, 20 pt -23, 22 pt -12, 28 pt +14, 34 pt +12, 80 pt and up 0. [typography]
- Text must enlarge at least 200%: stack side-by-side views, let rows grow, reduce columns, minimise truncation. [accessibility, typography, layout]
- Brand font for headlines, system font for body and captions — tuned for small-size legibility. [branding]

## 5. Colour
- Contrast (WCAG AA values used by Accessibility Inspector): text up to 17 pt, any weight, 4.5:1; 18 pt, any weight, 3:1; bold text, any size, 3:1. Check both light and dark. [accessibility]
- Dark Mode page: never below 4.5:1; for custom foreground/background pairs "strive for a contrast ratio of 7:1, especially in small text". [dark-mode]
- Never rely on colour alone; add shapes, icons, or labels (red-green and blue-orange named as problem pairs). [accessibility, color]
- "Avoid using the same color to mean different things" — a colour marking interactivity must not style static text. [color]
- Use semantic colours by purpose, never repurposed (no separator colour as text). Labels: primary / secondary / tertiary / quaternary, plus placeholder, separator, link. [color]
- Background hierarchy: primary for the overall view, secondary for groups within it, tertiary for groups within secondary. [color]
- Every custom colour needs light, dark, and increased-contrast variants; system values change between releases, so don't hard-code. [color]
- Accent colour "judiciously": broad use "can overwhelm your interface and dilute its impact"; reserve for primary actions and status. Colour a primary action's background, not its label; "refrain from adding color to the background of multiple controls". [branding, color]
- Reference RGB (light / dark): blue 0,136,255 / 0,145,255; red 255,56,60 / 255,66,69; green 52,199,89 / 48,209,88. Grays 2–6 light: 174,174,178; 199,199,204; 209,209,214; 229,229,234; 242,242,247; dark: 99,99,102; 72,72,74; 58,58,60; 44,44,46; 28,28,30 — neutrals carry a slight blue tint. [color, image alt text]

## 6. Dark Mode
- Dark colours "aren't necessarily inversions" of light ones: dimmer backgrounds, brighter foregrounds. [dark-mode]
- Two background sets: base (dimmer, recedes) and elevated (brighter, advances) — stacked dark surfaces (popovers, sheets) get depth from lightness. [dark-mode]
- "Soften the color of white backgrounds" in images so they don't glow. [dark-mode]
- Avoiding pure black/white is not stated; darkest system gray is 28,28,30 (inferred, not stated by Apple).

## 7. Materials, depth, Liquid Glass
- A material "creates a sense of depth, layering, and hierarchy"; Liquid Glass is the functional layer (controls, navigation) floating above content. [materials]
- "Don't use Liquid Glass in the content layer" — confuses hierarchy. On custom controls use it "sparingly", for the most important functional elements only. [materials]
- Regular variant for text-heavy components (alerts, sidebars, popovers); clear variant only over rich media, plus a 35%-opacity dark dimming layer when content is bright. [materials]
- Standard materials: ultra-thin, thin, regular (default), thick. Thicker gives better contrast for text; thinner preserves context. Choose by purpose, not apparent colour. [materials]
- Scroll edge effects "aren't decorative": use only behind floating elements, one per view. [scroll-views]

## 8. Motion
- "Add motion purposefully… Don't add motion for the sake of adding motion." [motion]
- "Aim for brevity and precision in feedback animations" — brief reads as lightweight. [motion]
- No custom motion on frequent interactions; let people cancel, never make them wait. [motion]
- Motion follows the gesture (revealed by sliding down, dismissed by sliding up) and is never the only information channel. [motion]
- Reduce Motion: tighten springs, replace x/y/z transitions with fades, no z-axis or blur animation, track gestures directly. [accessibility]
- No UI durations or easing curves are given; only 30–60 fps for games and avoiding sustained oscillation near 0.2 Hz. [motion]

## 9. Icons and SF Symbols
- All icons share "size, level of detail, stroke thickness (or weight), and perspective". [icons]
- Match icon weight to adjacent text; nine symbol weights map to SF weights; three scales (small, medium, large) relative to cap height. [icons, sf-symbols]
- Optical, not geometric, centring: bake padding into asymmetric icons; adjustments are "very small, but they can have a big impact". [icons]
- Outline beside text (toolbars, lists); fill for selection and tab bars; enclosed variants for small sizes. [sf-symbols]

## 10. Buttons
- "Keep the number of prominent buttons to one or two per view" — more raises cognitive load. [buttons]
- "Use style — not size" to mark the preferred choice; equal sizes signal a set, mixed sizes look inconsistent. [buttons]
- Custom buttons always need a press state, or they feel unresponsive. [buttons]
- Roles: normal, primary (accent colour), cancel, destructive (red); never make a destructive action primary. [buttons]
- Labels: verb first, title-style capitalization ("Add to Cart"); tab labels single words. [buttons, tab-bars]

## 11. Writing
- "If you can use fewer words, do so." Most important information first. [writing]
- Verbs on buttons and links ("Send", not "Let's do it!"); no "Click here". [writing]
- Title case (formal) or sentence case (casual): pick per element type, apply consistently. [writing]
- Drop possessives ("Favorites", not "Your Favorites"); avoid "we" ("Unable to load content"). [writing]
- Errors: beside the problem, no blame, state the fix ("Choose a password with at least 8 characters"); no "oops!". [writing]
- Empty states need a next step and a button; loading shows placeholders immediately; branding defers to content. [writing, loading, branding]
