# Review E — Cinematography (lens behaviour, camera movement, lighting and shadow realism)

**Visual-realism score: 63 / 100**

**Production verdict:** almost certainly a full CG render (path-traced, with rendered depth of field and a grain/"film" grade applied on top), not camera footage. Confidence about 85-90 %.

**Basis and limits.** All 28 listed frames were viewed. They are 960x540 JPEG proxies, so micro-detail (scratches, fringing of 1-2 px at master resolution) is partly below what I can see. Only two runs of truly consecutive frames exist (144-146 and 432-434); everything else about motion is inferred from frames 1-2 s apart. In addition to looking, I measured luminance, grain and edge positions on these same files; numbers below are from those measurements (8-bit code values, proxy pixels).

---

## 1. First glance: photograph or render?

Split verdict by shot size.

- **Wide and medium shots (3 and 7: frames 240, 286, 580, 640, 690)** pass at first glance. Soft backlit shadow, veined stone, heavy grain and a flat grade give a plausible "editorial stills" look.
- **Macro shots (1, 2, 5: frames 36-190, 388-478)** read as CG within a second. The metal is flawless, the white stone is a featureless disc, the strap is a perfectly smooth tube, and nothing clips or sparkles.
- **Top-down shot 6 (484, 530, 574)** is the weakest. A geometrically perfect hoop on a surface whose pits look printed on, with a uniform cut-out shadow. It reads as a product configurator render.

A trained eye calls it CG by the middle of shot 2. A lay viewer on a phone might accept shots 3 and 7.

## 2. Details that give away artificial production

1. **The tabletop is three different surfaces.**
   - Shots 1, 2, 4, 5 (100, 144, 350, 432): an almost featureless off-white sweep with a handful of specks.
   - Shots 3 and 7 (240, 286, 580): a softly veined marble with long horizontal wood-grain-like bands and almost no pits.
   - Shot 6 (484-574): a heavily pitted travertine, with roughly 20 dark dashes inside the hoop alone.
   - In frame 286 the surface around the hoop is in focus and those pits are not there. At macro scale (shot 4, where a ferrule of about 7-8 mm spans about 170 px) pits of that size would be 40-60 px craters. Instead there are pin-specks.
   - The pits in shot 6 have no relief: no lit rim, no internal shadow under a roughly 45 degree key, all stretched along the same screen axis. This is an albedo texture, not holes.
2. **Nothing ever clips.** Over the whole film only 0.00-0.27 % of pixels exceed 250, and most of those are grain peaks. p99 luminance is 200-219 in every frame. Mirror-polished rose gold under a medium-hard key produces specular kicks that blow out and halate. Here the brightest metal highlight is a creamy pink (36, 100, 325).
3. **Grain is an overlay, not sensor noise.**
   - High-pass sigma is 5.5-6.5 in every frame of every shot, regardless of framing or exposure.
   - R/G/B correlation of the grain is 1.00, so it is pure luma with zero chroma noise.
   - It is temporally uncorrelated (r = -0.01 between frames 144 and 145).
   - A real base-ISO product shoot would be nearly clean. A noisy one would carry chroma noise and far more noise in the shadows than the 4.0 (highlights) to 7.8 (lower mids) spread measured here. The grain is also coarse enough to be obvious on a 540p proxy, so it is being used to hide render cleanliness.
4. **Zero lens signature.**
   - R and B edge profiles on the plate edge (432-434) are in perfect register: no longitudinal or lateral chromatic aberration.
   - No visible vignette, no field curvature (shot 6 is equally sharp corner to corner), no flare or veiling glare around bright metal, no halation.
   - Defocused highlights (frame 4 left end, frame 382 rear ferrule) are soft featureless blobs with no rim, no iris shape, no cat-eye and no onion-ring.
5. **Immaculate surfaces at macro magnification.** Frames 100-190 and 432-478 show polished plate at roughly 15-20 px/mm on the proxy with no micro-scratches, polishing lines, dust, lint on the strap or fingerprints. The bezel-to-stone seat is perfectly concentric with no gap or glue line. A few specks on the table near the contact point (100, 350) are a good touch, but none sit on the product.
6. **No caustics or coloured bounce.** Curved polished ferrules and bezel under a directional key should throw bright kicks and warm reflected patches onto a white table. There are none (292-382, 484-574). Shadows next to rose gold are neutral grey.
7. **Reflections are equally fuzzy at every shot size.** See question 3.
8. **Perfect hoop.** In shot 6 the cord is a CAD-perfect circle of constant section. Outside my scope, but it compounds the lighting tells.

## 3. Metal reflections and lighting consistency

**What is right.**
- Reflections are genuinely view-dependent. The dark patch on the plate reshapes between 388 and 432 into two dark zones split by a bright vertical streak, and the pattern slides during shot 1. This is ray-traced or real, not a baked texture.
- The lower part of the plate lightens where it should mirror the table (144, 190).
- Key direction is consistent in every shot: rear three-quarter from camera-left at about 45 degrees elevation, with shadows falling toward camera-right (36, 196, 286, 484, 640). Shadow length in the top-down (about equal to object height) agrees with the low-angle shots.
- Penumbra width is consistent between the top-down (about 6-8 px) and the macro (about 40-60 px at roughly 6x the magnification). This implies one source of roughly 6 degrees angular size. That is a real strength.

**What is wrong.**
- **The reflection content is not a studio.** A polished plate is lit by what it sees. A jewellery DP builds long feathered gradients from strip boxes and cards, with hard flag edges for contrast. The plate here reflects amorphous brown blotches (36, 100, 196, 388): the signature of a blurred HDRI dome or a slightly rough metal shader.
- **Blur of the reflection does not track depth of field.** In macro, a soft reflection can be excused because the virtual image is out of focus. But the blotch is just as shapeless in the deep-focus frames (196, 580-690), where a real mirror plate would resolve a recognisable lens, flag edge or card edge. So the softness comes from shader roughness or environment blur.
- **Specular quality contradicts the shadows.** The shadows indicate a medium-hard source of about 6 degrees. That source should appear on the cabochon and the toroidal bezel as a small, defined, very bright highlight. Instead the stone shows a broad dull glow (100, 144, 190) and the bezel a soft cream band.
- **Fill is too high and too even.** The vertical front face of the stone and the camera-facing side of the strap (432, 478) are as bright as the key-lit tabletop, with no form-revealing falloff across the strap's section. The key-to-fill ratio is about 1.3:1. This looks like a dome light plus one directional light.
- **Tonal range.** The darkest 1 % of the image sits at 135-141 in shots 3 and 7, and at 42-70 in the macros. Shadows under jewellery at 53 % grey means there is no black anywhere and no occlusion core.

## 4. Does the product float?

Mostly no, with reservations.

- Contact is established at the bottom of the bezel (144-190, a tight dark point at about x=465, y=425) and under the ferrules (350, 382).
- The plate itself hovers about 3 mm above the table with a strip of lit table between its lower edge and its shadow (96, 100, 388-478). This is geometrically legitimate, because the bezel is taller than the plate and a rigid hoop would rest on bezel and clasp.
- However, because the key is behind the product, the detached shadow falls toward camera. With no dark occlusion core, the plate and strap in shot 5 (432-478) do read as levitating for the first second.
- In the wide shots (286, 580-690) the hoop feels laid on the surface with no weight, because shadow density is uniform right up to the object.

## 5. Shadows and contact relationships

- Direction, length and penumbra are consistent across shots, as described above. That is better than most CG.
- **Missing contact core.** Real contact shadows darken sharply in the last fraction of a millimetre. Here density is flat (shot 3 p1 = 135-141).
- **No bounce in the shadow.** The shadow under and beside the plate should pick up warm rose-gold bounce and bright kicks off the bezel. It is uniformly neutral (144, 484).
- **Shadow offset is nearly uniform around the hoop in shot 6** (about 25-35 px everywhere). A hoop resting on a tall bezel at the front and small ferrules at the back should show its shadow closing in toward the clasp. It barely does, which adds to the pasted-on look.
- **Pits pass under the shadow with unchanged contrast and no relief** (484-574). This confirms a flat texture.
- The broad diagonal shadow band across the top of the table (286, 580-690) is a nice gobo or window cue, but it is never motivated in the macro shots or the top-down.

## 6. Depth of field, bokeh and focus changes

- **Plausible:** depth-of-field falloff is geometrically correct. The focal plane intersects the table where the in-focus part touches it (specks sharp at y of about 385-415 in 350 and 382, foreground and background blurred). Blur scales sensibly with shot size (very shallow in 100-190, deep in 286).
- **Opening focus resolve (frame 4 to 36):** believable in timing. The right end of the plate is already crisp in frame 4 while the stone is soft, then both are sharp by frame 36.
- **Shot 4 rack:** holds on the rear ferrule for about 1.4 s (292, 325), pulls in under 1 s (325 to 350), then holds on the front ferrule (350, 382). The timing is good and it lands cleanly. What is missing:
  - No focus breathing that I can separate from the track (framing drift is monotonic).
  - No overshoot or settle. With frames 1 s apart I cannot rule this out, but 350 and 382 are identically sharp.
  - The defocused rear-ferrule highlight (382, about x=370, y=215) is a soft blob, not an optical disc.
- **Too perfect elsewhere:** during a continuous macro push-in (shot 2) and a 2.8x pull-back (shot 3), focus stays locked on the bezel with no hunting or buzz. That indicates a CG focus target or flawless motion control.
- **Top-down (shot 6):** sharp to the corners with no falloff or vignette. Acceptable for a flat subject, but it adds to the scanner look.

## 7. Do any materials look plastic?

Yes.

- **The white stone is the worst offender** (100-190, 388, 580-690). It is a flat, satin, uniformly lit white disc with a faint vertical streak. It has no crisp window highlight, no depth, no translucency, no iridescence and no rim darkening. It reads as an injection-moulded ABS or porcelain button, not mother-of-pearl, opal, enamel or ceramic.
- **Strap and cord** (292-382, 432-478, 484): a perfectly smooth beige tube with flat shading, no surface texture, no sheen gradient, no lint. It reads as matte plastic or rubber. If it is meant to be silicone, that may be literally correct, but it looks cheap in macro.
- **Rose gold:** the colour is right. The finish reads slightly satin or lacquered because reflections are soft and never clip. It looks like PVD-coated plastic trim rather than polished metal.
- **Stone tabletop:** printed laminate (see question 2, item 1).

## 8. Flicker, jumps and camera motion

- **Flicker: none.** Mean luminance is 169.5 / 169.4 / 169.4 on frames 144-146 and 168.2 / 168.4 / 168.7 on 432-434 (the latter drift is framing). Residual frame difference is grain only. Exposure is stable across each shot. Frame 716 is darker (179 to 134) because it sits in the end fade-out, not because of flicker.
- **Jumps: none seen.** Sub-pixel motion across 144-146.
- **Shot 5:** the plate edge advances exactly 5.0 px per frame across 432, 433, 434. Average speeds are about 4.0 px/frame for 388 to 432 and about 4.3 for 434 to 478, so the move is a smooth eased curve peaking mid-shot. Edges stay crisp. Expected 180 degree blur is only about 2.5 px at proxy scale, so I cannot prove motion blur is absent.
- **Shot 1:** a combined arc and push while the focus resolves. The plate's right edge moves 703, 770, 827 (2.2 then 1.9 px/frame), while the far-left end stays at x=281-285 and the top at y=187-189 for all four frames over 4 s. Parallax of the defocused clasp behind the plate proves it is a real 3D move, not a 2D zoom. But pinning a pivot to within 2 px over 4 s is look-at-constraint precision. It is also still at full speed at the cut.
- **Shot 2:** arcing macro push-in, decelerating (disc diameter about 265, 300, 325 px). Smooth and believable for motion control. Not achievable by hand on a macro rail with focus held this well.
- **Shot 3:** plate width 420, 230, 150 px. That is a 2.8x pull-back with a rise in 3.75 s, at roughly constant or slightly accelerating speed, still moving at the cut. A jib can do it, but the speed and the perfectly held focus read as a CG camera or a zoom. It is the least "luxury" move in the film.
- **Shot 6:** slow drift and push with slight translation. Fine.
- **Shot 7:** creeping push, left edge 142, 125, 113 px with the right edge fixed at 321-324 (about 0.28 then 0.24 px/frame). Fine, but again perfectly pivoted.
- **Overall:** every move is mathematically smooth with zero operator texture. There is no micro-vibration at macro magnification, no start or stop settle, no slight horizon drift. That is believable only as high-end motion control (Bolt or Milo class). It is not believable as a slider, jib or macro rail, where magnified vibration is always visible at this scale. Seven consecutive perfect moves is itself a tell.

## 9. Score

**63 / 100.**

| Area | Score | Comment |
|---|---|---|
| Shadow geometry, light direction, depth-of-field geometry | about 80 | Consistent and physically coherent |
| Camera moves | about 65 | Smooth, no flicker, but sterile and over-constrained |
| Lens character | about 45 | No aberration, vignette, flare, breathing or bokeh structure |
| Specular behaviour and highlight handling | about 45 | Nothing clips, reflections shapeless, no caustics |
| Surface and continuity cues affecting lighting realism | about 50 | Tabletop changes character per shot, plastic stone, no micro-defects |

## 10. Concrete changes to raise the score

**Lighting**
1. Replace the dome or blurred HDRI with a built studio. Use one or two long strip sources with feathered edges for controlled gradient reflections along the plate, plus white cards and black flags with hard edges so the metal reflects readable, deliberate shapes. Set metal roughness close to mirror (0.02-0.05) so reflection softness comes from depth of field, not the shader.
2. Raise contrast in the lighting itself. Use a key-to-fill ratio of 3:1 to 4:1 and add negative fill on the camera side so the strap and stone show form.
3. Add a small hard accent (a pin spot or a bare small source) to give the bezel, plate bevels and cabochon crisp, clipping specular kicks. Let those kicks blow out.
4. Enable caustics or cheat them: warm rose-gold bounce and a few bright kicks on the table next to the bezel and ferrules. Tint the near shadow slightly warm.
5. Add a tight contact-occlusion core under the bezel rim, ferrules and anywhere the cord touches. Let the cord's shadow converge to the cord at the contact points in the top-down.
6. Carry the gobo or window shadow band from shots 3 and 7 into the other shots, or remove it, so the set feels like one place.

**Surface continuity**
7. Use one tabletop for all seven shots, with real displaced pits (lit rim, shadowed interior) at a scale that holds from top-down to macro. Give the macro shots micro-texture such as honed-stone grain, dust and a fibre or two. If the plain sweep in shots 1, 2, 4, 5 is intentional, do not cut to travertine in shot 6.
8. Add micro-scratches, faint polishing direction and a few dust motes to the metal. Add lint and a subtle sheen gradient to the strap. Give the stone a clear-coat with a sharp window highlight plus subsurface depth or nacre banding.

**Lensing**
9. Model a real macro lens:
   - slight longitudinal chromatic aberration (magenta and green fringes on defocused metal edges);
   - mild vignette and corner softness;
   - bokeh discs with a defined edge and a faint bright rim, with a 9-11 blade shape when stopped down and cat-eye toward the corners;
   - a touch of veiling glare and halation around clipped highlights.
10. Shot 4: add focus breathing (2-4 % scale change through the rack), a slightly non-linear pull with a tiny overshoot and settle (2-3 frames), and let the track pause during the rack.
11. Shots 2 and 3: let focus lag the move by a frame or two with a small correction. Stop down the pull-back so depth of field visibly deepens for an optical reason.
12. Shot 6: add slight falloff and vignette, and a 1-2 degree off-axis tilt so it stops reading as a scan.

**Camera moves**
13. Add operator and mechanical texture: sub-pixel high-frequency vibration on the macros (scaled with magnification), ease-in and ease-out with a small settle at the ends, and slight imperfection in the look-at so the pivot is not glued to within 2 px.
14. Slow shot 3 down. Halve the travel or make it a slow jib rise with a gentle pull, and land it before the cut. Do not end shots 1 and 3 at full velocity unless the next shot continues the motion vector.
15. Render with a true 180 degree shutter and verify motion blur is present on the shot 5 track (about 2.5 px at 540p, about 10 px at UHD).

**Grading and finishing**
16. Restore dynamic range. Set shadows to a true near-black in the occlusion core (10-20 rather than 50-140) and let speculars reach 100 % with a soft shoulder and halation. Keep the creamy mids if that is the brand look, but not at the cost of both ends.
17. Replace the uniform luma grain with a sensor-like model: much finer, with slight chroma noise, luminance-dependent (more in shadows, almost none in highlights), and roughly a third of the current amplitude. At 540p the grain should be barely visible.
18. Add shot-to-shot imperfection, such as 1-2 % exposure or white-balance offsets between set-ups, the way real relights behave.
