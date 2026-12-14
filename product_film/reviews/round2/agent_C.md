# Visual-realism review: jewellery film, 20-30 s segment

Reviewer stance: commercial product photographer / image forensics. Independent judgement, no knowledge of how the film was made.

## Basis and limits

All ten listed frames were inspected at full size, plus enlarged crops and simple pixel measurements made from those same ten frames (nothing else was read).

- Shot A, top-down: `frame_0484_t20.12s`, `frame_0520_t21.62s`, `frame_0560_t23.29s`, `frame_0574_t23.88s`
- Hard cut between 23.88 s and 24.12 s
- Shot B, low-angle hero + title: `frame_0580_t24.12s`, `frame_0620_t25.79s`, `frame_0660_t27.46s`, `frame_0661_t27.50s`, `frame_0700_t29.12s`, `frame_0708_t29.46s`

Limits: these are JPEG stills, so fine grain and codec behaviour are partly masked. Only one truly consecutive pair (0660/0661) was supplied, so flicker is tested on one pair; motion is otherwise inferred from frames 0.6-1.7 s apart. Motion blur cannot be judged from frames this slow-moving. The final fade-out is not in the supplied frames.

## Verdict in one line

This is a competent path-traced CG render, not photography. Shot B survives a first glance; Shot A does not survive a professional's first glance. **Score: 62 / 100** (Shot A about 52, Shot B about 70).

---

## 1. First glance: photograph or render?

- **Shot A (0484, 0520, 0560, 0574): render.** It reads as CG within a second. The stone looks like a procedural texture, the cord is a flawless swept tube, and the whole frame is uniformly clean.
- **Shot B (0580-0708): passes a casual first glance** as a macro product photo. The shallow focus, warm key and metal gradients are convincing at viewing size. It fails on a second look (stone surface, dead-matte cord, noise-free blur, frozen frame).

Geometry is rigidly consistent between frames and across the cut (same bezel, same two sliders, same bar proportions, consistent light direction). That points to a 3D render rather than generative video.

## 2. Details that give away artificial production

1. **The stone is not the same surface in the two shots.** In Shot A (0484-0574) the travertine is covered in dense, large, pure-black pits, some as long as the cord is thick. In Shot B (0620, 0660, in-focus band around y=620-720) the same slab shows only small, pale tan, shallow flecks. Grazing light should make real pits darker and more obvious, not make them vanish. This is the most damaging single item because the cut at 24 s puts the two side by side.
2. **Pits are flat black blobs, not cavities** (0484, 0560; crop right of the loop around x=1100-1500, y=380-700). No lit far wall, no rim, no depth, no dust or filler inside. They clip to RGB 0. All are stretched in one direction with a spatter-like distribution.
3. **Pits change colour where they should not.** Inside the warm reflected patch within the loop (0560, around x=850-1000, y=720-790) the pits turn orange/rust, while identical pits in full direct light stay pure black. A weaker bounce cannot light a cavity that the key light leaves black.
4. **Veining looks procedural.** In Shot A the banding forms concentric, contour-map loops (0484 left half, 0560 centre). Cut travertine shows roughly parallel bedding or cloudy patches, not topographic rings.
5. **Veins have relief in Shot B.** In 0620 and 0660 the colour bands shade like ridges, so the slab reads as wind-rippled sand or poured plaster. Honed stone has flat colour banding; only the pits have relief. This looks like the colour map driving a bump map.
6. **Stone is purely diffuse at grazing angle** (0580-0708). A honed slab seen at roughly 10 degrees shows a visible sheen and a faint smeared reflection of the product and the bright background. There is none.
7. **The silicone cord is geometrically perfect** (0484 clasp area around x=930-1100, y=200-340; 0660). Constant cross-section, perfectly planar loop, no sag, no mould parting line, perfect hemispherical end caps. A few faint lint-like streaks are present on the cord in 0484, which helps, but they are too sparse to offset the rest.
8. **Cord-to-metal joint is a zero-width line** (0484 around x=610, y=590 and x=960, y=790; 0660 at the right end of the bar). No gap, no adhesive line, no shadow line, no bevel.
9. **Defocused areas carry almost no grain.** High-pass residual in blurred stone in 0660 is about 1 code value (regions x=1300-1800, y=900-1060 and x=800-1400, y=20-120). Sensor grain does not depend on focus, so real footage keeps grain in the blur. Video compression can also flatten this, so treat it as supporting evidence rather than proof.
10. **Metal is flawless** (0660 bar face). No micro-scratches, no fingerprints, no polishing haze, no dust. Two tiny specks at the left end of the bar are the only blemish.
11. **Last two seconds are a frozen frame** (see section 8). Nothing in the image moves or shimmers under the title.

## 3. Do the metal reflections obey real optics?

Mostly yes, and this is the strongest part of the work.

- **Correct:** the bar's front face in 0660 darkens toward the bottom on the right segment, where it should mirror its own cast shadow on the ground, and stays bright on the left segment, where the ground in front is lit. The disc's cylindrical wall in 0484 (around x=720-820, y=680-780) shows bands running parallel to its axis, as a cylinder must. A warm reflected lobe from the bar's sunlit inner face lands inside the loop (0560), on the correct side for the light direction. Light direction is consistent across the cut: shadows fall lower-right in Shot A and camera-right/slightly forward in Shot B, which matches the camera's new position.
- **Wrong or weak:**
  - Every upward-facing polished face in Shot A (bar top edge, both slider tops) is a featureless dark brown (0484, 0560). A real overhead camera sees itself, its lens, the rig and ceiling in those faces. The reflected world is empty.
  - With a key light hard enough to cut those crisp shadows, polished curved metal must show small, clipped images of the source with a little glare. Only 0.04-0.07 % of pixels exceed 250 in Shot B. The bezel rim in 0660 has a soft pink highlight instead of a hot point. The one glint present is the blurred spot on the left slider (0660 around x=480, y=440).
  - That blurred glint is a soft-edged blob. A real out-of-focus specular is a hard-edged disc showing the aperture shape.
  - Slider tops in 0484 show streaky, brushed-looking reflections, while the bar face in 0660 is a clean mirror. Either the finish is inconsistent or the environment is streaky; neither reads as deliberate.

## 4. Does the product appear to float?

- **Shot A (0484-0574): no obvious float**, but the height of the bar section is hard to read. The cord's shadow is attached on both sides, which says the cord lies on the stone, while the bar's shadow is thrown far wider.
- **Shot B (0620, 0660): partially.** The bar hovers a few millimetres above the stone, with lit stone visible between the bar's lower edge and its shadow (0660 around x=200-330, y=660-700, and under the right-hand cord around x=640-800, y=650-720). The whole piece balances on the lowest point of the bezel rim, the right-hand bend of the cord and the rear clasps. This is physically possible for a rigid body, but a soft cord carrying a heavy metal bar would sag and settle. A perfectly planar loop held clear of the surface reads as an object placed by coordinates, not set down by hand. Viewers will sense "hovering" at the left end of the bar.

## 5. Shadows and contact relationships

- **Direction and length are self-consistent** (about 45 degrees elevation by shadow length against object height in 0484), and they match across the cut.
- **Edges are uniformly razor-sharp** near and far from the caster (0484 lower-right shadow; 0660 right-hand shadow). For a sun-like source this is acceptable at this scale, but there is no visible penumbra growth at all, even from the raised bar.
- **Shadow density is flat and the colour is neutral grey-olive** (0660 around x=600-880, y=560-720). On a bright cream slab the shadow should be visibly lifted and warmed by bounce, most strongly close to the object.
- **Contact darkening is missing** where the bezel rim meets the stone (0660 around x=380-400, y=700-710) and where the cord touches at the right-hand bend. The object meets its shadow, but there is no tight, dark contact line.
- **Stone pits ignore the shadow.** Inside the cast shadow in 0484 the pits are as black and as crisp as outside it, which reinforces the "decal" look.

## 6. Depth of field and focus

- **Shot B is plausible in layout.** Focus sits on the bezel and bar face; the sliders a few centimetres behind are strongly blurred; a narrow sharp band crosses the full frame width on the stone at about y=660-720 (measured edge energy roughly doubles in that band), which is what a flat focal plane over a flat table should do.
- **What is unlike a real lens:**
  - Blur is a clean Gaussian-like smear with no aperture-shaped bokeh, no edge fringing, no colour fringing in front of or behind focus, no vignette.
  - The in-focus zone is soft. Metal edges are 2-3 px wide and stone micro-detail looks smeared, as if upscaled or heavily denoised.
  - No grain in the blur (section 2, item 9).
- **No focus change occurs** in the supplied frames. Focus is locked from 0580 to 0708, so pulls and breathing cannot be assessed.
- **Shot A** is sharp edge to edge, which is correct for a flat subject square to the lens.

## 7. Do any materials look plastic?

- **Silicone cord: yes, it looks like matte modelling clay** (0660; right-hand flare into the bar). No sheen at grazing angle, no translucency at thin edges, no surface variation. Real silicone picks up a broad soft highlight under a hard side light and collects dust.
- **Cabochon: reads as resin or printed enamel, not mother-of-pearl** (0620, 0660 around x=330-450, y=580-690). It has a painted-looking cloud pattern and one soft white streak, but no colour shift, no depth, no crisp reflection of the key light, and it looks flat rather than domed.
- **Rose-gold metal: convincing as metal**, but showroom-perfect.
- **Stone: reads as plaster or sand in Shot B**, as covered above.

## 8. Flicker, jumping, mechanical motion

- **No flicker.** 0660 to 0661: mean brightness 162.90 against 162.84, mean absolute difference 1.6 code values, 99th percentile 7. No pops, no texture crawl visible.
- **No jumps** inside either shot. Brightness in Shot A drifts smoothly (180.3, 179.5, 178.0, 177.8), consistent with the slow push-in. The step to about 165 at 24.1 s is the cut.
- **Motion is mechanical.**
  - Shot A: the bracelet drifts about 0.72 px/frame from 0484 to 0520 and 0.69 px/frame from 0520 to 0560, then moves under 2 px over the 14 frames from 0560 to 0574. It is a constant-rate drift that parks before the cut.
  - Shot B: about 0.3 px/frame (0580 to 0620), 0.17 px/frame (0620 to 0660), then about 0.02 px/frame (0660 to 0700) and nothing after. A textbook ease-out to a dead stop.
  - From roughly 28 s the picture is effectively a still. No residual drift, no vibration, no grain shimmer.
- **Title timing:** the title is absent at 25.79 s, partly faded in at 27.46 s, and still gaining density at 29.12 s. At 29.46 s no fade-out has begun, so the title is fully legible for well under two seconds and the fade-out is squeezed into the last half second.

## 9. Score

**62 / 100.**

| Area | Score | Comment |
|---|---|---|
| Metal reflections | 75 | Optically consistent, but empty environment and no hot speculars |
| Lighting and shadow direction | 75 | Consistent across the cut |
| Shadow quality and contact | 60 | Flat, neutral, no contact line |
| Stone surface | 40 | Procedural look, mismatch between shots |
| Cord material | 45 | Dead matte, perfect geometry |
| Cabochon | 55 | Resin look |
| Lens behaviour | 60 | Layout right, character missing |
| Motion | 55 | Stable but mechanical, ends frozen |

## 10. Changes that would raise the score

Ordered by expected gain.

1. **Replace the stone with a scanned travertine material** (photogrammetry-based colour, roughness and displacement). Make pits real displaced cavities with lit walls, rough rims and some filler or dust. Remove any bump derived from the colour bands. Use the same material, scale and orientation in both shots and verify by rendering the Shot B camera on the Shot A set-up. Add honed-stone specular response so the slab shows sheen and a faint product reflection at grazing angle.
2. **Rebuild the cord shader and shape.** Add a low-level sheen, slight subsurface scattering, roughness variation, a faint mould parting line and a believable amount of dust and lint. Run a soft-body or hand-sculpted settle so the loop sags, touches the stone along its length, and is slightly asymmetric. Replace the perfect hemispherical end caps with cut ends.
3. **Ground the product.** Either let the bar and cord rest on the stone, or make the lift readable and intentional. Add tight contact occlusion at every touch point (bezel rim, cord bend, sliders).
4. **Model the joints.** Give the cord-to-bar junction a 0.1-0.2 mm gap or collar with a shadow line and a small bevel. Give the bezel-to-cabochon seat a fine dark line.
5. **Fix the shadows.** Lift and warm shadow fill from stone bounce, strongest near the object. Give the key light a physical size so the penumbra widens with distance from the caster. Let the pits lose contrast inside the cast shadow.
6. **Give the metal a real world to reflect.** Light with a modelled set (key light, flags, cards, camera and lens body overhead) rather than an empty environment, so the top faces in Shot A are not flat brown. Allow two or three small clipped speculars on the bezel rim and slider corners with slight glare. Add faint micro-scratches, a polishing haze map and one or two partial fingerprints at very low strength. Make the finish (polished or brushed) consistent on all parts.
7. **Rework the cabochon as nacre.** Layered shader with thin-film colour shift that changes with view angle, visible depth, a domed profile and a crisp reflection of the key light.
8. **Add lens character in compositing.** Hard-edged aperture-shaped bokeh with slight cat-eye toward the corners, a trace of colour fringing around out-of-focus highlights, mild vignette, gentle highlight roll-off. Add grain after defocus so blurred regions carry the same grain as sharp ones, and keep it alive on every frame.
9. **Humanise the camera.** Replace the constant-rate drift and dead stop with a move that never fully parks: keep 0.05-0.1 px/frame of residual drift plus very low-amplitude, low-frequency wobble through the title hold. Avoid any stretch of identical frames.
10. **Raise render quality.** Render at higher resolution and downsample, with more samples and less denoising, so in-focus metal edges and stone grain are crisp. Stop pits and deep shadows clipping to pure black.
11. **Editorial.** Bring the title to full density by about 27 s and start the fade-out by about 29 s so it does not snap. Soften the stone mismatch at the 24 s cut by keeping some large, recognisable pits in focus near the product in Shot B.
