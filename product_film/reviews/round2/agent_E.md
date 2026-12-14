# Review E — cinematography, camera movement and lighting

**Verdict: 58 / 100.** This reads as a competent offline CG render with a physically based camera, not as photography. I put that at roughly 85–90 % confidence. It is not live action, and the strict geometric consistency across seven shots argues against generative video.

## Method and limits

- I opened all 15 listed frames at full size.
- I also made magnified crops and pixel measurements (edge widths, histograms, noise statistics, channel registration) from those same 15 frames. No other file or directory was read.
- I have two or three stills per shot, 1.25–3.7 s apart. I cannot see frame-to-frame behaviour: flicker, jitter, focus breathing and easing curves are inferred from start and end states only.
- The frames are JPEGs of 4:2:0 video, so chroma-noise conclusions are weak and I flag them as such.

Shots, as I read them:

| Shot | Time | Frames | Camera |
|---|---|---|---|
| 1 | 0–4 s | 0006, 0090 | Low macro, push-in (about 1.45x) with focus pull onto the cabochon |
| 2 | 4–8 s | 0100, 0188 | Macro three-quarter, small orbit (about 10°) plus 8 % push |
| 3 | 8–12 s | 0196, 0284 | Frontal macro pulling back and craning up (about 2.7x) |
| 4 | 12–16 s | 0292, 0350, 0380 | Clasp macro, rack focus rear sleeve to front sleeve, slow sideways creep |
| 5 | 16–20 s | 0388, 0478 | Lateral track along the band, focus on the silicone/metal junction |
| 6 | 20–24 s | 0484, 0574 | Top-down, about 10 % push-in with slight drift |
| 7 | 24–30 s | 0580, 0700 | Three-quarter hero, push-in with slight orbit, title on |

## 1. First glance: photograph or render?

Render.

- **Frames that could pass at phone size:** the hero and wide frames (0284, 0580, 0700) and the junction macro (0388, 0478).
- **Frames that give it away within a second or two:** shot 2 (0100, 0188) and shot 6 (0484, 0574). The gold bar is a flat peach slab with nothing reflected in it, the pearl looks like pearloid plastic, and the stone pits are black ink flecks.
- **What is right:** depth of field, parallax and shadow direction are all physically coherent. That is why it reads as a good render and not a bad one.

## 2. Details that give away artificial production

In order of how loudly they speak:

1. **Empty reflection environment.**
   - Upward-facing metal reflects a uniform near-black void: bezel wall in 0100 and 0188, bar top in 0090, sleeve tops in 0484.
   - Camera-facing metal reflects a uniform warm wash. The bar in 0196 is a flat mirror square-on to the lens and shows no lens, camera, stand, flag edge or softbox shape.
   - On a real set that bar shows the lens as a dark blob, or you see the tent and cards used to hide it.
2. **A lens with no faults.**
   - Red/green and blue/green registration in all four corners of 0484 is 0.00 px, so there is no lateral chromatic aberration.
   - No magenta or green fringing on out-of-focus high-contrast edges (0292, 0350, 0006), which fast macro work on polished metal nearly always shows.
   - No cat's-eye bokeh toward the frame edge (discs at left of 0388), no aperture-blade shape, no bright bokeh rim, no flare, no veiling glare, no bloom around clipped highlights (0292, 0006).
   - Edge darkening in 0484 and 0574 is asymmetric (left column and top-right corner about 10–15 % down), so it is light falloff or a grade, not optical vignetting.
3. **Synthetic grain.**
   - Residual noise is about 1.0 level RMS in every shot, macro or wide (0.85–1.07 from mid-tones to highlights).
   - It is single-pixel (lag-1 autocorrelation about 0.1) and re-seeded each frame (fixed-pixel correlation 0.03–0.09 between frames of a shot).
   - Sensor noise changes with exposure and shot, and has structure after debayering and scaling. This is a constant overlay, too weak to hide the denoised look underneath.
   - Channels correlate at 0.9+, but 4:2:0 encoding would produce that anyway, so I do not lean on it.
4. **Denoiser smear.** Blotchy, painterly patches on the bar face (0188 left bar, 0090 right bar) and mushy low-contrast areas of the pearl (0100, 0188), sitting next to razor-sharp bezel edges at the same depth.
5. **Procedural textures.**
   - The pearl is a crinkled-foil highlight pattern over a contour-line swirl (0188 lower half, 0090), with no pink/green play.
   - The bar scratches in 0100 are sparse dashes of similar length, all exactly horizontal.
   - The stone has pits aligned on one diagonal while the colour swirls run in unrelated directions (0484, 0574).
6. **Painted-looking pits.** In 0484 and 0574 the pits sit at luminance 19–30, while the bracelet's open cast shadow sits at 90–110. A 1–3 mm cavity in pale stone does not go two stops darker than a cast shadow.
7. **No measurable motion blur.** In 0478 the vertical junction edge is as sharp as the horizontal bar edges (both about 4–6 px). The track averages about 7 px per frame, so a 180° shutter should smear vertical edges by 3–4 px. Caveat: the move may have eased to a stop by 19.88 s.
8. **Metronomic edit.** Cuts fall exactly every 96 frames. Every shot is one monotonic, target-locked move.
9. **Camera height.** In shots 1 and 3 (0090, 0196) the optical axis sits about 10–20 mm above the stone with shallow macro depth of field and blurred stone in the foreground. A 100 mm macro barrel only fits there if the slab is on a riser with the lens off its edge. A probe lens would fit but could not give that depth of field.

## 3. Do the metal reflections obey real optics?

The ray optics are right. What is being reflected is wrong.

- **Correct:**
  - Reflections change with viewpoint (bar pattern 0388 to 0478, sleeve highlight 0350 to 0380, pearl highlights 0100 to 0188).
  - Highlights carry the rose-gold tint and only go white where clipped (0292).
  - Inter-reflections are present: the bezel glows into the bar beside it (0090), and the sleeve and bezel undersides pick up the warm ground (0380, 0188).
  - Gold bounces warm light onto the stone inside the loop (0484, 0700).
  - The ripple in the bar reflection in 0388 and 0478 is convincing plated metal.
- **Wrong:**
  - The environment is a void (see item 1 above). There are no hard-edged light shapes, no dark core lines, no horizon, no camera.
  - The key is nearly a point source: shadow edges in 0484 resolve in 4 px or less, about 0.2–0.4 mm of penumbra at 10 mm height. Yet no curved gold surface or the glossy dome carries a pin-sharp, blown glint with glare. All highlights are broad and creamy (0292, 0350, 0006, 0196).
  - Shadow hardness and highlight softness do not describe the same light.

## 4. Does the product appear to float?

No.

- The bezel is larger than the band height, so the bracelet rests on the bezel and the clasp sleeves, and the bar clears the stone by a millimetre or two.
- The lit gap under the bar and its detached shadow in 0100, 0388 and 0478 are consistent with that.
- Contact is tight under the bezel (0100, 0196) and under the sleeves (0292, 0380).
- One thing to check: in 0100 and 0188 the bezel's bottom rim appears slightly clipped by the stone relief at the contact point. That is either foreground blur or a fraction of a millimetre of interpenetration with the displaced surface.

## 5. Are shadows and contact relationships natural?

Mostly yes. This is the film's strongest area.

- **Direction is consistent across shots.** Shadows fall to the lower right in the top-down frames (0484, 0574) and to camera right in the low-angle frames (0196, 0284, 0580), which agrees with the camera positions.
- **Density is plausible.** In 0484 lit stone is about (214, 197, 173) and open shadow about (104–119, 92–108, 77–93), roughly 2.4 stops in linear terms. Contact shadow under the metal drops to 10–30.
- **Weak points:**
  - Shadows are as warm as the lit stone, or warmer (red/blue 1.28–1.35 in shadow against 1.24 lit). A daylight look wants cooler fill.
  - Penumbra is uniformly razor-thin everywhere in 0484, with nothing softening it.
  - The pits are darker than the cast shadow (section 2, item 6).
  - Side-on, the stone looks like smooth plaster: the darkest 1 % of the in-focus ground is 142 in 0284 and 164 in 0100, against 30 in 0484. Grazing-angle occlusion explains some of that. Pit count and contrast near the product in 0284 and 0700 still look thinner than 0484 predicts, so check that texture scale and displacement are identical in every shot.

## 6. Do depth of field and focus changes match real lenses?

Depth of field does. The lens "character" does not.

- **Consistent with one lens.** In the wide end of shot 3 (0284, frame about 210 mm across) the clasp 60 mm behind focus is 10–15 px soft. In the macro start (0196, about 78 mm across) it is a blob of about 100 px. Both fit roughly a 100 mm lens at f/4–5.6 on full frame.
- **Correct occlusion.** Out-of-focus foreground edges are semi-transparent over sharp background (0292 front sleeve, 0388 cabochon). That is true lens sampling, not a depth-map blur.
- **Correct focal plane.** Focus is a thin strip across the ground in every low-angle frame (0090, 0100, 0196, 0350).
- **One oddity, in 0006.**
  - Focus sits on the ground in front of the product (shadow edge about 9 px wide at y≈780).
  - Blur on the product is flat with depth or slightly decreasing: bar centre about 35 px, bar end about 31 px, far strap about 25–30 px (10–90 % edge widths).
  - A thin lens focused in front should make the farthest part softest. This is weak-to-moderate evidence from one still and needs checking in motion.
- **Missing.** Focus breathing, colour fringing through the racks, and any focus overshoot or settle. In 0292 and 0350 the bokeh has no disc shape at all, because there are no point highlights to form one.

## 7. Do any materials look plastic?

- **Pearl: yes.** It reads as pearloid acrylic (0090, 0100, 0188, 0196): neutral grey-white, crinkled-foil sparkle, no depth, no iridescent colour shift.
- **Silicone: yes.** It looks like matte modelling clay (0484, 0380, 0700): no satin sheen even under the hard key in 0484, and no micro-texture. The parting line and two lint fibres in 0478 are good touches but too few.
- **Gold bar: sometimes.** In 0100, 0188 and 0284 it looks like copper-anodised plastic, because it has nothing contrasty to reflect. In 0388 and 0478, where the reflection has a dark gradient and ripple, it reads as real metal.
- **Sleeves:** fine (0350, 0380).

## 8. Flicker, jumping or mechanical motion?

- **Flicker and jumps:** none detectable, but I can only compare two or three frames per shot.
  - Median luminance is stable within shots (shot 4: 182, 180, 179; shot 6: 195, 193; shot 7: 179, 178).
  - Geometry, texture features and lighting are identical across each pair.
- **Mechanical motion: yes, by inference.**
  - Every shot is one monotonic move with the subject target-locked. In shot 3 the cabochon centre drifts only about 30 px while magnification changes 2.7x.
  - Shot 4 creeps about 20 px over 30 frames between 0350 and 0380, a constant slow drift.
  - There is no sign of operator correction, head vibration or settle.
  - A 2.7x pull-back in 3.7 s (shot 3) is an unmotivated, virtual-camera move.
  - Cuts land on exact 4.00 s multiples.
- **Exposure between shots:** shot 6 is about a third of a stop brighter than the rest (median 195 against 148–182).

## 9. Score

**58 / 100** overall.

| Area | Score |
|---|---|
| Depth of field and focal-plane behaviour | 75 |
| Framing and composition | 70 |
| Shadows and contact | 70 |
| Tonal range and grade | 65 |
| Key light direction and quality | 62 |
| Camera motion | 55 |
| Reflection content | 40 |
| Grain and lens artefacts | 35 |

| Shot | Score |
|---|---|
| 1 | 60 |
| 2 | 45 |
| 3 | 60 |
| 4 | 70 |
| 5 | 75 |
| 6 | 45 |
| 7 | 65 |

## 10. Changes that would raise the score

Ordered by gain per unit of effort.

1. **Build a real studio for the reflections.**
   - Add an overhead soft panel with a gradient, two strip lights to draw edge lines along the bar and sleeves, and black flags to give a black-white-black read on the flat bar.
   - Add a warm bounce card and a dark lens-and-camera proxy visible to reflections only.
   - Relight per shot, as a product DP would. The flat peach bar in shots 2, 3 and 7 must go.
2. **Make the key visible in the speculars.**
   - Let the hard key or a small kicker produce pin glints on the bezel rim, sleeve bevels and pearl dome.
   - Let them clip, then add a small-radius bloom (about 2–4 % of frame width, low gain).
   - Give the pearl a clean, shaped highlight.
3. **Add a lens model in the comp.**
   - Lateral chromatic aberration of 0.3–0.6 px at the corners.
   - Magenta-in-front and green-behind fringing on defocused edges.
   - A 7–9 blade aperture with a slightly bright rim, and cat's-eye bokeh toward the edges.
   - A radial vignette of 0.3–0.5 stop.
   - About 0.5 % barrel distortion.
   - Focus breathing of 3–6 % on the racks in shots 1 and 4.
4. **Render true motion blur** at a 180° shutter (1/48 s). Check shots 3 and 5 frame by frame.
5. **Rework the camera animation.**
   - Use motion-control style curves with a small overshoot and settle.
   - Add very low-amplitude head noise (0.02–0.05°, 2–6 Hz).
   - Add a one- or two-frame focus overshoot on the racks.
   - Cut the shot 3 pull-back to about 1.5x or split it into two shots.
   - Break the target lock so the subject drifts in frame.
6. **Re-cut off the grid.** Vary shot lengths (for example 3.2, 4.6, 2.9, 4.2 s) and cut on movement.
7. **Replace the grain and reduce the denoise.**
   - Use more samples and mix 20–30 % of the noisy pass back in, or apply a lighter denoise to the bar and pearl.
   - Use luminance-dependent grain: 2.5–4 levels RMS in mid-tones and shadows, less in highlights, 1.5–2 px grain size, a slight chroma component.
   - Apply it before the final encode.
8. **Fix the shot 1 opening.** Render the defocus in-camera with one focal plane so the far strap is softest, or start the rack from behind the product.
9. **Fix the stone.**
   - Use one world-locked texture scale across all shots.
   - Give the pits real displacement 0.5–2 mm deep with ochre interiors, a lit far wall and a shadowed near wall.
   - Raise the pit floor from 19–30 to about 50–80 so pits are not darker than the cast shadow.
   - Replace the watercolour swirls with parallel travertine banding aligned to the pit direction.
   - Make sure 1–3 mm pits appear at the right size (40–130 px) in the shot 2 macro.
10. **Fix the materials.**
    - Pearl: thin-film iridescence with an angle-dependent pink/green shift, soft banding, subsurface depth. Remove the crinkle normal map.
    - Silicone: satin sheen (roughness about 0.45–0.55), micro-texture, more dust and lint, a slightly asymmetric loop.
    - Metal: scratches in random directions, faint smudges, slight bevel irregularity.
11. **Adjust the light and grade.**
    - Add a cool, low-level ambient fill so shadows are bluer than the key.
    - Add a gobo or dapple in shot 6 and a lower sun (25–35°) for longer shadows.
    - Bring shot 6 down about a third of a stop to match the rest.
12. **Raise the camera or stage the slab.** Either lift the lens axis in shots 1 and 3 to a height a real macro barrel could occupy, or show the slab edge so the low angle is believable.
