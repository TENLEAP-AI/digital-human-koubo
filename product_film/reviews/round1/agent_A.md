# Review A — visual realism, first 10 seconds (jewellery film)

**Reviewer role:** commercial product photographer / image-forensics.
**Material:** 11 review proxies, 960x540 JPEG, all viewed: 0004, 0036, 0066, 0096, 0100, 0144, 0145, 0146, 0190, 0196, 0240.
**Method:** visual inspection of every frame at 1x and on 2-3x enlargements, plus simple pixel measurements (grain statistics, tonal percentiles, sub-pixel tracking of the stone, edge profiles, frame differences).
**Limits:** these are quarter-HD JPEG proxies. Anything that depends on fine detail (micro-scratches, colour fringing, grain structure) is judged with reduced certainty, and I say so where it matters. Time stamps imply 24 fps (frame n = (n-1)/24 s).

**Verdict: 62 / 100.** My judgement is that this is a competent CG render dressed with a film grade and grain, not camera footage. A lay viewer on a phone will probably accept it; an art director, retoucher or jeweller will call it CG within two or three seconds of the macro shot.

---

## What is in the 10 seconds

Three shots, measured by tracking the white stone:

| Shot | Frames | What happens | Stone width (px) |
|---|---|---|---|
| A | 0004-0096 (0.1-4.0 s) | Starts fully defocused, focus arrives by 0036, camera drifts/pushes | 145 -> 164 -> 180 |
| B | 0100-0190 (4.1-7.9 s) | Macro, slow push with slight leftward drift | 262 -> 284 -> 306 |
| C | 0196-0240 (8.1-10.0 s) | Frontal wide, fast pull-back | 129 -> 70 |

Cuts fall between 0096/0100 and 0190/0196, that is at almost exactly 4.0 s and 8.0 s.

---

## 1. First glance: photograph or render?

Render. Not an obvious one, but a render.

- **0036, 0066, 0096:** the first impression is "nice product visualisation". Rectangle plate, perfect disc, perfect ring, uniform pink metal with soft blurry reflections.
- **0100-0190:** the macro is where it gives itself away. At this magnification a real piece shows polishing lines, a solder seam, a slightly irregular bezel lip, dust on the metal. Here every surface is clean and mathematically even.
- **0196, 0240:** the wide shot is the most photographic of the three, mainly because the product is small and the soft, low-contrast grade hides the surfaces. 0240 would pass as a real catalogue frame for most viewers.

What works in its favour and should be kept: plausible depth of field, soft directional shadow, a few dust specks on the ground near the contact point (0100, 0144-0146, 0190), live grain, a real parallax between near and far parts of the piece.

## 2. Details that give away artificial production

Ranked by how fast a professional would notice them.

1. **Metal with no surface history (0100, 0144-0146, 0190).** The plate is a flawless gradient. No lapping direction, no hairline scratches, no fingerprints, no dust, no waviness in the reflections. Real polished rose gold at this scale never looks like that, even after retouching.
2. **CAD-perfect construction (0100, 0145).** The bezel is a perfectly concentric ring with a perfectly even highlight line all the way round. The joint between bezel and plate is a clean geometric intersection with no solder fillet. The plate's top edge shows as two razor-clean parallel lines. The plate corners in 0036 and 0240 are dead sharp with no rolled edge.
3. **The stone is a flat white disc (all frames).** Mean colour is about RGB 205/201/197 in every frame and from every angle; its median brightness stays at 202-204 across all three shots. It does not respond to the change of view at all.
4. **Compressed tonal range.** After removing grain, the metal spans roughly L 60-183 in every close frame. In the wide shot the whole image spans about 75-215 (0240) and peaks at 218 (0196): no white, no black, not one specular hit on a polished metal object. Polished metal in a real studio produces clipped highlights and near-black reflections side by side.
5. **Grain behaves like an overlay.** High-pass grain strength is 4.4-5.0 levels in every frame, every shot, every corner. It is essentially luminance-only (Y std 6-7 against Cb/Cr std 0.5-0.9; R/G/B grain correlation 0.99-1.00) and spatially white. It is temporally live (frame-to-frame correlation about 0.00 across 0144-0146), which is good. Caveat: JPEG chroma subsampling suppresses chroma noise, so this is supporting evidence, not proof. But grain this heavy and this uniform on a studio macro shot is not what a camera at base ISO gives you; it reads as applied.
6. **Ghosted left end of the plate (0036, 0066, 0100, 0144-0146, 0190).** The out-of-focus left end shows a pale, almost transparent vertical strip with a fairly straight boundary, then the plate. The measured profile is step, plateau, ramp, not the smooth S-curve of a defocused edge. It may be a defocused bright reflection, or under-sampled depth of field. Either way it reads as a blending artefact and it sits in frame for most of the first eight seconds.
7. **Featureless ground where it is in focus (0145, contact zone).** The surface under the bezel is sharp, yet shows no paper fibre, pore or texture, only the grain and three or four specks. In 0196/0240 the same surface suddenly has soft veining. The two looks do not obviously belong to one material.
8. **Perfectly linear camera travel and grid-timed cuts** (see section 8).

## 3. Do the metal reflections obey real optics?

Mostly yes in behaviour, no in content.

Correct:
- Reflections are view-dependent. The dark patches on the plate move between 0036, 0096 and 0196, and the 0144-0146 difference image shows the reflection on the right of the plate shifting with the camera.
- Reflections stay soft while the plate's edges are sharp (0036, 0145). That is right: a reflected object sits at a different optical distance from the surface carrying it.
- The dark patch to the right of the bezel (0096, 0100, 0145) is consistent with the bezel shadowing and reflecting in the plate, with the key coming from the left.
- The copper tint is carried into the reflections, as it should be on a coloured metal.

Wrong or unconvincing:
- The reflections contain nothing. No softbox edge, no card, no horizon between ground and background, no lens, no room. A near-vertical polished plate standing on a pale surface should show the ground in its lower part with a readable transition. Here it is a smooth blur, which is what a rough-metal shader in a featureless light dome produces.
- Contrast inside the metal is far too low (L 60-183). The metal reads as satin lacquer or anodised aluminium rather than polished gold.
- The lower rim of the bezel and the underside of the plate stay an even pink (0145, 0190). I see no ground bounce or darkening where they face the surface.
- 0196 and 0240: no highlight at all on the plate, the wire or the ball terminals.

## 4. Does the product float?

No, not clearly. It is grounded, but weakly.

- There is a real dark contact core under the bezel in the macro: L drops to about 70-100 against 187-200 for the open ground (0145 around x 470-560, y 420-430; 0190 around x 457, y 444). That is correct.
- The plate itself sits above the surface because the bezel is larger than the plate is tall (0145, 0240). That is physically reasonable; the piece rests on the bezel and the rear wire.
- The weak point is the wide shot. In 0240 the darkest value at the contact is about 106 and the cast shadow is only 20-25% darker than the ground. With blacks lifted that far the piece looks placed on the surface rather than pressing into it. I would call it "lightly anchored", not floating.

## 5. Shadows and contact relationships

Acceptable geometry, flat rendering.

- Direction is consistent: shadows fall to the right in all three shots (0036, 0145, 0240), the stone's highlight is at the top, the bezel shadows the plate on its right side. One key, upper left. No contradiction found.
- The shadow shape matches the object: in 0036 the plate's shadow continues into the thin shadow of the wire; in 0240 the loop casts a matching crescent.
- Penumbra width is about 8-12 px along the plate's shadow in 0036 and about 10-15 px in 0145, roughly constant. That is correct for an edge at constant height, so I do not count it as a fault.
- Shadow density is the problem: cast shadow about L 145-150 against ground 180-200 (0145). Ratio around 0.75-0.8. It is tent-flat, and combined with the lifted blacks it removes weight from the object.
- No colour bleed: a rose-gold plate this close to a pale surface should warm the ground next to it and the shadow edge. I see none in 0145 or 0190.
- The dark mass to the left of the plate in 0196 is, as far as I can tell, the defocused rear wire and its shadow, not a second light. It is ambiguous on first viewing and a little distracting.

## 6. Depth of field and focus changes

Amount plausible, character synthetic.

- **Amount:** back-of-envelope, the blur in the macro (0145) and in the wide (0240) corresponds to something like f/5-f/8 on a 100 mm macro on full frame. Believable.
- **Gradient:** the right half of the plate is sharp to the frame edge while the left end is heavily blurred (0036, 0145). That looked wrong at first, but the plate is slightly curved (its ends sit higher than its centre in 0240), so an oblique view can produce this. I do not count it as a fault.
- **Rack focus (0004 -> 0036):** in 0004 the product is fully soft while two small specks on the foreground ground (around x 35-55, y 398) are fairly crisp, so focus appears to travel from foreground to product. That is how a real rack works. Good.
- **Character problems:**
  - The blur has a soft, Gaussian-looking roll-off everywhere. There are no defined bokeh shapes even on the blown highlight at the plate's top-left corner (0036, 0100, 0145), which is a soft wedge rather than a bright, clean-edged shape.
  - The ghosted double edge on the left end (section 2, item 6).
  - No colour fringing on defocused high-contrast metal edges or highlights. Real macro lenses near open aperture usually show a little magenta/green there. At proxy size I cannot rule it out, but I see none.
  - No visible bloom or halation around the clipped highlight.
  - I could not confirm focus breathing during the rack: 0004 is too soft to measure, and the camera is moving at the same time.

## 7. Do any materials look plastic?

Yes, two of them.

- **The stone (worst offender; 0100, 0145, 0190, 0240).** It looks like satin white acrylic or enamel. The only highlight is a broad soft blob at the top (0100, peak about 250); by 0190 the stone peaks at about 216 with no highlight at all. There is no sharp reflection of a light source, no reflection of the bezel rim inside the dome, no translucency at the edge, no iridescence or body colour. The faint vertical streaks in 0100-0190 hint at a texture but are too weak to read as nacre, opal or chalcedony. Whatever the stone is supposed to be, it is not identifiable.
- **The metal (0100-0190, 0196).** The broad, low-contrast, slightly rough reflections make it read as metallic paint or plated plastic rather than solid polished gold. In 0196 the plate looks matte.
- **The ground** does not look plastic, but in focus it looks like nothing in particular (section 2, item 7).

## 8. Flicker, jumping, mechanical motion

- **Flicker:** none. Mean luminance across 0144/0145/0146 is 169.46 / 169.43 / 169.36. Grain is live, not frozen.
- **Jumping/jitter:** none. Across 0144 -> 0145 -> 0146 the stone centre moves -0.41 then -0.39 px in x and +0.13 then +0.12 px in y; its area grows 0.40% then 0.35%. Three frames is a small sample, but within it the motion is sub-pixel smooth.
- **Mechanical feel: yes.**
  - Shot A: the stone travels +47.3 px (0036 -> 0066) then +46.2 px (0066 -> 0096). Constant velocity to within 3% over 2.5 seconds, no easing, no operator correction.
  - Shot B: -0.34 px/frame over 0100 -> 0144, -0.40 px/frame over 0146 -> 0190, and the same -0.40 across the consecutive frames. Again a straight line.
  - This is either motion control or linear keyframes. Combined with the surfaces it reads as keyframes.
- **Editing:**
  - 0096 -> 0100 is a punch-in along nearly the same axis: stone width jumps 180 -> 262 px (about 1.45x) in four frames with little change of angle. That is a jump cut. It also reverses screen direction of the drift (rightward in A, leftward in B).
  - Both cuts land on the 4.0 s and 8.0 s marks. It feels like a template timeline.
  - Shot C pulls back fast: the stone shrinks 129 -> 70 px in 1.83 s. With only two samples I cannot judge its easing.
- **Compression:** faint blocky patches are visible in the flat background at 3x (0004). That is the proxy codec, not the production, and I did not penalise it.

## 9. Score

**62 / 100**

| Aspect | Score | Comment |
|---|---|---|
| First-glance believability | 65 | Wide shot passes, macro does not |
| Metal | 50 | Clean, low-contrast, nothing reflected |
| Stone | 40 | Reads as white plastic |
| Shadows / contact | 72 | Consistent, but flat and lifted |
| Depth of field / lens | 68 | Right amount, wrong character |
| Motion / temporal | 70 | Stable, but linear and grid-cut |
| Grade / grain | 60 | Milky, uniform overlay grain |

Frames in order of realism: 0240 best, then 0196, 0036-0096, with 0100-0190 the weakest because the macro exposes the surfaces.

## 10. Changes that would raise the score

In order of expected gain. I assume a CG pipeline; if this was in fact shot, items 1-4 translate to relighting and less retouching.

1. **Give the metal a surface.** Fine directional polishing lines, a roughness map that varies (roughly 0.05-0.15), a few hairline scratches, sparse dust and one or two faint smudges. Add a 0.05-0.1 mm slightly irregular bevel to every edge, a solder fillet where the bezel meets the plate, and a very slight unevenness to the plate so reflections bend.
2. **Light it like jewellery, with something to reflect.** Replace the featureless dome with a studio set: a strip softbox with a hard edge, black cards close to the piece to draw dark lines along the plate and bezel, a small hard source for sparkle. Let speculars clip and let the dark reflections go properly dark. Target several stops of range inside the metal, not L 60-183.
3. **Rebuild the stone.** Decide what it is. For mother-of-pearl: layered nacre with view-dependent sheen and faint pink/green iridescence, slight translucency at the rim, a glossy top coat that shows a sharp softbox shape, and a visible reflection of the bezel lip. Add a thin dark seat line between stone and bezel with a slightly irregular burnished edge. Its brightness must change when the camera moves.
4. **Fix the grade.** Remove the milky lift: true black at the contact line and in the deepest metal reflections, a real white point, a moderate S-curve. Bring the cast-shadow ratio to about 0.5-0.6 of the lit ground. Give 0196/0240 at least one specular hit on the plate edge, the wire and the ball terminals.
5. **Replace the grain.** Use scanned film grain or a sensor-noise model: stronger in shadows than highlights, with a small chroma component, spatially clumped at master resolution, added before final scaling and encoding. Cut the strength roughly in half.
6. **Use a physical lens model.** Raise depth-of-field sampling until the ghosted double edge on the left of the plate disappears (0036, 0100-0190). Add defined bokeh with an aperture shape, a touch of longitudinal colour fringing on defocused highlights, bloom/halation on clipped speculars, 2-4% focus breathing during the opening rack, and a small focus overshoot and settle when focus lands at about 1.5 s.
7. **Humanise the camera.** Ease in and out of every move, add very low-amplitude, low-frequency drift so the path is not a straight line, and render motion blur at a 180-degree shutter.
8. **Re-cut.** Replace the punch-in at 4.0 s with either one continuous move or a change of angle of at least 30 degrees. Move the cuts off the exact 4.0 s / 8.0 s marks and keep screen direction consistent across the first cut.
9. **Texture the ground.** In-focus micro texture at macro scale (fibre, pores or fine stone grain with real relief), slight unevenness, a little more irregular dust and a fibre or two. Make the macro surface and the veined surface of 0196/0240 clearly the same material.
10. **Tie object to ground.** Warm bounce from the metal onto the surface and into the shadow edge; visible ground reflection and darkening on the bezel's lower rim and the plate's underside; a slightly deeper, tighter contact shadow in the wide shot.

---

*Working files (enlarged crops and measurement scripts) are in `/tmp/claude-0/s/737285238255/scratchpad/rv1/work_A/`.*
