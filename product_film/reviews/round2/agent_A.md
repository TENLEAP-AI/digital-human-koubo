# Visual-realism review, 0–10 s (first third of the film)

Reviewer brief: independent judgement from the 11 supplied frames only. All 11 were viewed at full size; I also made enlarged crops of them and ran simple pixel measurements (feature tracking, luminance, grain, edge profiles). Nothing else was read.

**Score: 71 / 100.** Passes a first glance as real macro photography; does not survive a second look on the pearl inlay, the strap and the "too clean" metal.

Shot structure in this range (24 fps): shot 1 = 0006–0090 (rack focus, then orbit), shot 2 = 0100–0188 (macro close-up, slow push), shot 3 = 0196–0225 (frontal, wider).

---

## 1. First glance: photograph or render?

At first glance it reads as **real macro photography**: warm hard backlight, travertine-type surface with pits and crumbs, shallow depth of field, a rack focus (0006 → 0030).

After inspection my estimate is: **path-traced CG (or heavily CG-assisted) about 65 %, real footage with heavy noise reduction and retouch about 30 %, generative video about 5 %.** I cannot settle it from these frames. What I can say is that the scene behaves like one rigid 3D object in front of one real or simulated lens (see 6 and 8), so it is not a 2D pan over a still and it does not show the shape drift typical of generated video.

## 2. Details that give away artificial production

Ranked by how much they cost.

1. **Pearl inlay looks like a printed or resin insert** (0100, 0130, 0131, 0160, 0188). Only the top third carries nacre structure; the lower two thirds are a flat milky grey with faint worm-like contour lines, which is a denoiser, upscaler or low-resolution-texture signature, not nacre. There is no pink/green orient anywhere; the inlay is neutral grey-white in all 11 frames. Shot 2 holds on this for 3.7 s, so it is the most exposed weakness in the range.
2. **Strap has no material** (0030, 0060, 0090, 0196, 0225). Uniform matte taupe with no grain, weave, stitching, edge finish or sheen variation. It meets the metal bar on a perfect flush line with no ferrule, gap or shadow (enlarged crop of 0030, x≈1310). It reads as modelling clay or default silicone.
3. **Metal is too perfect.** Bezel rings are perfectly concentric with identical bevel highlights (0090, 0131, 0196). No solder line or seam where the bezel drum meets the bar, no hallmark, no polishing swirl, no fingerprints. The only imperfections are a few bright specks and ripples on the bar in 0030, which do help.
4. **Nothing recognisable is reflected.** In the frontal shot (0196, 0225) a flat metal bar faces the lens and shows no lens, camera or rig, only soft smears. The flat bezel rim in 0131 is a featureless pink gradient. Real sets leave a trace unless fully tented, and a tent would not coexist with this hard sun.
5. **No sparkle.** Hard sun-like light on polished metal and a domed inlay, yet no pinpoint specular anywhere in shot 2 or 3. Measured clipped pixels (≥254): 0.03–0.05 % in shot 2, 0.0005 % in shot 3. Highlights top out around 222–234.
6. **No lens signature.** No colour fringing on out-of-focus metal edges, no aperture-blade shape or hard-edged bokeh discs in 0006 (highlights are soft blobs), no visible vignette. Mild sharpening undershoot is measurable at the bar end in 0196 (112 → 96 → 131 → 159).
7. **Bezel side wall is a near-black blob** in shot 2 (0100–0188, top of the bezel; 1st-percentile luminance of the frame is 7–9). A polished cylinder should show streaked reflections there.

## 3. Do the metal reflections obey real optics?

**Mostly yes in behaviour, no in content.**

- Correct: top faces reflect a dark overhead and front faces a bright warm field, consistently across all three shots. The bar in 0030 shows a wobbly, speckled reflection and a vertical highlight band that looks like slightly wavy plated metal. Reflections change with the orbit between 0030, 0060 and 0090 instead of being stuck to the surface.
- Wrong or missing: the environment is empty (finding 2.4). The lower part of the bar never mirrors the sunlit, pitted table directly in front of it (0100, 0188, 0196). No sharp reflected light patches ("kicks") from the bar or bezel land on the table; only a soft warm glow inside the loop (0196, 0225). The inlay responds weakly to viewing angle: across the roughly 19° orbit of shot 1 the bright flakes stay in nearly the same places (0030 vs 0090).
- The bar reads close to mirror-polished in 0030 and satin in 0100–0225. Glancing angle explains part of that, not all.

## 4. Does the product float?

**The bezel is grounded; the rest of the piece looks weightless.**

- Grounded: 0196 shows a thin dark contact line under the bezel on the in-focus strip of table. Shadow and object stay locked together through the camera moves.
- Hovering impression: the bar sits several pixels above its own shadow with a lit strip visible beneath its right half (0196, 0225). That is geometrically right, because the bezel is about 1.6× the bar height and props it up, but nothing in the frame explains it to a viewer.
- The strap holds bar height around the whole loop with no sag and no visible touchdown (0090, 0225). A flexible strap would rest on the table; a rigid cuff would not look like matte rubber. Either way it reads as weightless.
- In shot 2 the one contact point is hidden in defocus haze (enlarged crop of 0100), so the tightest shot gives no proof of contact.

## 5. Shadows and contact relationships

**Direction and geometry are natural; the finish is not.**

- Coherent: light is from back-left and high in all three shots. The loop casts a ring-shaped shadow with a lit interior (0090, 0196, 0225). The shadow under the left half of the bar and the lit strip under the right half in 0196 agree with that single source.
- Hard edges are uniform along the whole shadow, which is right for a sun-like source at these heights.
- Weak points: no tight darkening at the bezel's tangent point on the lit side in shot 2; no rose-gold colour bleed onto the stone beside the metal; the shadow outline has straight segments and sharp corners at the right (0196 x≈1820, 0225 x≈1610), which makes the strap look like bent sheet.
- Black level is inconsistent between shots: 1st-percentile luminance 7–9 in shot 2 against 38–55 in shot 3, so shadows are dense in one shot and milky in the next.

## 6. Depth of field and focus changes

**Physically plausible. This is the strongest part of the range.**

- The blur is depth-dependent, not a flat overlay. In 0006 the bar end nearest the camera (the strap joint) is the least blurred part of the object while the focus sits on the table in front.
- The plane of focus is tilted correctly for a camera looking slightly down: in 0100 the top of the bezel and the table in front of it are sharp while the bottom of the bezel is soft.
- The amount of blur is consistent with a macro lens stopped well down at roughly 0.5–1× magnification (my estimate, not a measurement).
- What is missing is lens character, not correctness (finding 2.6). I could not check focus breathing because the camera is already moving during the rack.

## 7. Do any materials look plastic?

**Yes, three.**

- Strap: worst offender in every frame where it appears (0030, 0090, 0196, 0225).
- Pearl inlay: reads as pearlescent acrylic in shot 2 (0100–0188). It is more convincing in 0090 and 0196, where the flakes have contrast and small glints.
- Bezel rim and bar face in shot 2: flat salmon tone with no reflected structure reads as anodised or painted (0131, 0188). The rose gold is also more orange in shot 2 than in shot 3 (mean red minus blue 45 against 37).

The stone surface is the most believable material in the film.

## 8. Flicker, jumping or mechanical motion

**No flicker and no jump; the motion is very smooth and reads as programmed.**

- Consecutive pair 0130 → 0131: all ten tracked features (bezel rim at four points, inlay highlight, three crumbs on the table, both bar ends) move by 0 or 1 px. Mean luminance changes by −0.03 on a 0–255 scale.
- Shot 2 speed of the inlay highlight: about 0.5 px/frame (0100 → 0130), 0.8 (0131 → 0160), 0.3 (0160 → 0188). That is an ease-in/ease-out curve with no irregularity. The total travel is about 45 px in 3.7 s, so the shot is nearly a still.
- Shot 1: the bezel moves about 118 px between 0030 and 0060 and about 46 px between 0060 and 0090, a smooth deceleration. The bezel outline widens from roughly 0.80 to 0.95 of its height while the bar lengthens in proportion, which is what a real orbit around a rigid object does.
- Table crumbs and the bezel move by different amounts in a consistent pattern (push-in plus slight orbit), so parallax is real.
- Mechanical feel: three moves in a row with the same perfect easing and no micro-drift. A motion-control rig does this too, but together with the clean image it pushes the read toward CG.
- One thing to check on playback: fine detail in a flat background patch is about 15 % higher on 0100 and 0130 than on 0131, 0160 and 0188 (1.42 against 1.24). With one consecutive pair I cannot tell whether that is a periodic keyframe "pop" or coincidence.

Limits: I had only one truly consecutive pair, so per-frame claims rest on it; the other speeds are averages over 28–30 frames. Feature tracking was done by block matching and is good to about 1 px.

## 9. Score

**71 / 100.**

| Aspect | Score |
|---|---|
| Lighting and shadow coherence | 85 |
| Depth of field and focus | 85 |
| Motion stability | 80 |
| Contact and weight | 65 |
| Metal | 65 |
| Pearl inlay | 50 |
| Strap | 40 |
| Lens and sensor character | 55 |

## 10. Changes that would raise the score

In order of return. Where the fix differs for CG and for a real shoot, both are given.

1. **Rebuild the inlay.** CG: layered nacre with thin-film colour (faint pink/green, low saturation), a flake normal map that shifts with view angle, a clear dome coat, and a texture of at least 4K for a stone that fills 550 px. Real: turn the stone until the orient shows and flag the table reflection that washes out its lower half. Either way, put one crisp light-source reflection on the dome.
2. **Give the strap a material.** Grain or micro-texture, edge finish, a visible ferrule or a 0.05 mm shadow gap at the metal joint, uneven sheen, a few fibres. Let it sag and touch the table at one or two points with its own contact shadow.
3. **Add sparkle.** One small hard source aimed at the bezel bevels so 2–4 pinpoint highlights clip to white, with slight bloom. Let them travel during the move. Raise the highlight ceiling above the current 222–234.
4. **Put something in the reflections.** Strip lights with defined edges and black flags so the bar shows light–dark–light banding with crisp transitions. Let the lower third of the bar mirror the textured table. In the frontal shot allow a soft, believable set reflection instead of a blank field. Lift the bezel side wall in shot 2 so it shows streaks instead of black.
5. **Break the perfection of the metal.** Fine polishing lines that follow the part, 3–6 dust specks, slightly uneven bevel width, a hairline seam where the bezel meets the bar, a small hallmark. The specks on the bar in 0030 are the right idea; carry them into shots 2 and 3.
6. **Add lens character and remove processing.** Hard-edged bokeh with a blade shape for highlights, 0.3–0.5 px green/magenta fringing on defocused metal edges, slight vignette, 2–3 % breathing on the rack focus. Back off sharpening and noise reduction; keep fine luminance grain.
7. **Make the contact legible in shot 2.** Keep the bezel's tangent point inside the focus zone, add a tight contact shadow and a little rose-gold bounce on the stone next to it.
8. **Loosen the motion.** Add 0.3–0.5 px of slow drift and vary the easing between shots. Either shorten shot 2 or give it a real move; a slow light sweep across metal and inlay would sell it better than a camera move.
9. **Match the grade across shots.** Bring black levels together (7–9 in shot 2 against 38–55 in shot 3) and match the rose-gold hue between shots 2 and 3.
10. **Verify the keyframe detail step** noted in section 8 on the full-rate file; if it is periodic, raise the bitrate or change the encoder's keyframe settings.
