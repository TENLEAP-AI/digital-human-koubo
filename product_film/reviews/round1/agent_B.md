# Agent B review: seconds 10-20, jewellery product film

**Verdict: 60 / 100.** It passes a casual first glance as soft, filmic macro photography, but a professional reads it as a competent CG render under a film-emulation grade. I put the odds of CG origin at roughly 75-80%.

## Basis and limits

- I viewed all 11 listed frames at full proxy size, plus enlarged crops of six of them (240, 286, 292, 350, 388, 433).
- I also ran pixel measurements on the same 11 files: grain statistics, frame-to-frame shift, tonal percentiles and an edge profile.
- The frames are 960x540 JPEG proxies. Fine surface detail, true grain structure and sub-pixel motion cannot be judged at this size; where a conclusion depends on the master, I say so.
- Only one run of consecutive frames (432-434) was supplied, so temporal conclusions rest on three frames plus the sampled progression.

Shots, as far as the samples show:

| Shot | Frames | Content |
|---|---|---|
| A | 240 | Wide front view, last frame before the 10.0 s cut |
| B | 286 | Wide, higher and further back |
| C | 292, 325 | Macro of the two end caps, focus on the left cap |
| D | 350, 382 | Macro of the end caps, focus on the right cap and cord |
| E | 388, 432-434, 478 | Macro lateral slide across disc, plate and strap |

## 1. First glance: photography or CG?

It reads as photography for about a second, then as CG.

- The first impression of photography comes almost entirely from post: heavy grain, lifted blacks, a warm low-contrast grade and very shallow depth of field.
- Shot D (350, 382) is the most convincing: small dark specks on the ground plane, a believable focus plane and a tight cord-to-cap junction.
- Shot E (388, 432-434, 478) is the least convincing: a featureless white disc, a spotless mirror plate and a strap that looks like modelling clay.
- The wide frames (240, 286) look like a soft, flat phone photograph rather than a lit studio shot. That is "real" in a way that does not help a luxury product.

## 2. Details that give away artificial production

1. **Sterile surfaces at macro scale (292-478).** Mirror-polished rose gold shot this close always shows polishing swirls, dust, lint or a fingerprint unless it is heavily retouched. Here the plate and caps are perfectly clean in every frame. The only blemish I can find is one faint dark speck on the plate in 286.
2. **The cord and strap have no material identity (292, 350, 432-434, 478).** They are a uniform matte beige with no weave, grain, sheen, seam or lint. The flat strap meets the metal plate along a perfectly clean line (433) with no crimp, glue line, gap or shadow line, which looks like two meshes butted together.
3. **The white disc is a flat diffuse fill (388, 432).** It shows no specular reflection of the key light, although the mirror bezel one millimetre away does. It also has no nacre figure, no dome and no visible gap to the bezel.
4. **Defocused highlights are soft blobs (292, 325, 350, 382).** The out-of-focus specular on the cap corner fades out gradually like a Gaussian. A real lens gives a disc with a defined edge, often with blade shape, cat's-eye clipping or colour fringing.
5. **No lens signature anywhere.** I see no longitudinal colour fringing on the defocused high-contrast metal edges (292-382), no visible vignette and no distortion. A real macro lens near wide open shows green and magenta fringing on exactly this kind of edge.
6. **The grain behaves like an overlay.** Measured in smooth areas:
   - Luma residual is about 4.5-4.7 levels in every frame; chroma residual is about 0.43-0.47, a tenth of that. Chroma subsampling in the proxy explains part of this gap, so it is suggestive, not proof.
   - Strength is almost identical across four different shots (4.49-4.71) and varies only mildly with brightness (about 4.4 at luma 180, 5.4-6.3 at luma 120).
   - It is spatially uncorrelated per pixel (lag-1 autocorrelation about -0.07) at proxy size. If the master is 1080p or larger, grain this strong after downscaling means it is either enormous in the master or was applied near delivery size. Check the master.
   - It is uncorrelated between frames 432, 433 and 434 (correlation 0.00-0.01), so it is animated, which is correct.
7. **Templated camera moves.** Shot C drifts by (-17, -8) px over 33 frames and shot D by (-13, -7) px over 32 frames: the same direction at nearly the same rate in two consecutive shots.
8. **Cuts on an exact 2-second grid.** Cuts fall between 240 and 286 (10 s), 286 and 292 (12 s), 382 and 388 (16 s), and after 478 (20 s). The sampling brackets each of these to within a few frames. Shots C and D also differ in angle and focus between 325 and 350, which suggests a cut near 14 s, but that is unsampled.
9. **The ground has no glancing-angle response (388-478).** It reads as veined marble in the wide frames, yet at the very low camera angle of shot E it shows no reflection of the plate at all. Polished stone would show one; this behaves like a pure matte shader.

## 3. Do the metal reflections obey real optics?

Mostly yes. This is the strongest part of the work.

- **Correct:** the dark, soft-edged blobs on the flat plate (388, 432-434) are what a defocused reflection of a dark camera or flag looks like when focus is on the metal surface.
- **Correct:** the reflection changes with camera position, from one blob in 388 to two blobs split by a bright vertical streak in 432-434. That is proper reflection parallax, not a baked texture.
- **Correct:** the bezel wall beside the plate goes more saturated orange (388, 433), as multi-bounce reflection between two gold surfaces should.
- **Correct:** the bevel edges catch thin bright lines (433 top edge, 350 cap rim).
- **Wrong:** the environment being reflected is featureless. No softbox edge, stand, card boundary or horizon line is identifiable on any cap or on the plate.
- **Wrong:** the plate is a mathematically perfect plane. Real sheet metal has slight waviness that bends reflections.
- **Wrong:** highlights lack punch. Outside tiny specular points, the 99th-percentile luma is only 200-208. Polished gold should give clipped kicks with a little bloom.

## 4. Does the product float?

There is no gross floating, but the contact reads weak.

- In 240 and 286 the bangle is anchored by a coherent ring-shaped shadow to the right and a dark line under the disc bezel.
- In 388 and 432-434 the plate's bottom edge sits above a soft shadow with a light gap between them. This is defensible, because the disc bezel hangs lower than the plate and would carry the weight.
- The film never shows that contact point in focus, and the shadow is thin and lifted, so the plate reads as hovering 1-2 mm.
- The end caps (292-382) do sit on the surface, with a darker occlusion directly beneath them.

## 5. Shadows and contact relationships

- Shadow direction is consistent within the wide frames (240, 286): a single soft key from the front left.
- Shadow softness is nearly uniform. I do not see it clearly tighten near the contact point and widen with distance, although the overall softness of the proxy limits this judgement.
- Shadow density is too low. In the wide frames the 1st-percentile luma is 136-142 out of 255, so shadows are barely darker than the ground. In the macro shots it is 45-60. That is the grade, not the lighting.
- There is no visible pink bounce from the gold onto the ground next to the plate or caps, and no reflection of the object in the stone.

## 6. Depth of field and focus

- The amount of blur is plausible in every shot. In the wide frames the far caps soften while the plate holds; in the macro shots the focus plane is a millimetre or two deep.
- Blur grows smoothly with distance along the cord in 350, 382 and 478.
- The character of the blur is wrong: soft Gaussian-like highlight blobs, no fringing, no cat's-eye, no blade shape (see section 2, items 4 and 5).
- No focus pull is captured in the samples. The focus change between 325 and 350 comes with a change of angle and is probably a cut, so I cannot judge rack-focus behaviour or breathing.

## 7. Do any materials look plastic?

- **Cord and flat strap: yes.** This is the worst offender (432-434, 478, 350). It looks like silicone or clay.
- **White disc: yes** (388). It looks like matte plastic or painted enamel, not shell, stone or glazed ceramic.
- **Rose gold: no.** It reads as metal, but over-saturated and uniformly coppery, closer to anodised or PVD-coated metal than to solid gold.
- **Ground:** plaster or paper in the macro shots, soft marble in the wide ones.

## 8. Flicker, jumping or mechanical motion

- **Flicker: none.** Mean frame luma over 432, 433, 434 is 166.87, 167.13, 167.40. A fixed top-left background patch reads 162.75, 162.68, 162.61.
- **Jumping: none.** The plate's left edge sits at x = 477, 482, 487 in the three consecutive frames: exactly 5 px per frame with 0 px vertical movement.
- **Mechanical: yes.** Across the whole of shot E the slide runs at about 4.0, then 5.0, then 4.4 px per frame (388 to 432, 432 to 434, 434 to 478), with a slight push-in. It is a smooth, near-constant move with no measurable vibration or operator correction. That matches a motion-control rig or a keyframed virtual camera. Three frames at proxy size cannot rule out small jitter in the master.
- **Motion blur: inconclusive.** At 5 px per frame a 180-degree shutter gives about 2.5 px of blur at proxy size, which I cannot separate from the general softness of the edge. Check the master.
- **Brightness drift:** the background patch brightens from about 159 (388) to 172 (478) within shot E. This is probably the pan revealing a brighter part of the set, but confirm it is not an exposure ramp.

## 9. Score

| Shot | Frames | Score |
|---|---|---|
| A / B wide | 240, 286 | 62 |
| C end caps | 292, 325 | 60 |
| D end caps | 350, 382 | 70 |
| E plate, disc, strap | 388, 432-434, 478 | 52 |
| **Overall** | | **60** |

Lighting, reflections and blur amount are physically sound. The score is held down by the strap and disc materials, the sterile metal, the blur character, the overlay-style grain and the templated motion.

## 10. Changes that would raise the score

In order of expected gain:

1. **Rebuild the cord and strap material.** Add a weave, leather grain or silicone micro-texture with a faint sheen, a little subsurface softness, a moulding seam, lint, and a slightly irregular cross-section. Put a physical joint where it meets the plate and caps: a crimp lip, a glue line, a small gap with a shadow.
2. **Give the disc a real surface.** Add a glossy top layer that reflects the key light, a slight dome so the highlight travels during the slide in shot E, nacre figure or faint iridescence if it is meant to be shell, and a dark seating gap inside the bezel.
3. **Dirty the metal slightly.** Add fine directional polishing swirls, a roughness variation map, a few dust specks, one faint smudge, and slight waviness on the plate so reflections bend. Add a hallmark or engraving for scale. Pull the gold hue toward a less saturated, slightly yellower rose.
4. **Light it with an environment that has structure.** Use a softbox with visible edges, a black flag, a white card and a lens-shaped dark patch, so the caps and plate reflect recognisable studio shapes. Let the specular kicks clip and add a little bloom.
5. **Use a real lens model.** Render depth of field in the renderer with a bladed aperture and hard-edged highlight discs, cat's-eye clipping toward the corners, colour fringing on defocused edges, a mild vignette and focus breathing. Do not blur in post.
6. **Humanise the camera.** Add ease-in and ease-out, a slow irregular drift, and micro-vibration of roughly 0.1-0.3 px at master resolution. Use a 180-degree shutter. Vary move direction and speed from shot to shot; shots C and D currently share one drift vector. Move the cuts off the exact 2-second marks.
7. **Redo grain and grade.** Bring blacks down to about 5-10 and restore mid contrast so shadows anchor the object. Apply grain at master resolution with a grain size of about 1.5-2 px, stronger in mid-tones and shadows than in highlights, with a small chroma component, before the final encode.
8. **Fix the ground and the contact.** Add micro-detail that resolves at the focus plane in the wide shot, a faint glancing-angle reflection of the product, tighter and darker shadow at the contact points, and a subtle pink bounce beside the gold. Include at least one moment where the focus plane passes through the point where the disc bezel or a cap touches the surface.
