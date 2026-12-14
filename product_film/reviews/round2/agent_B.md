# Independent realism review — middle third (10–20 s)

Reviewer B. Basis: the 11 listed frames only (1920x1080 JPEG stills, 24 fps by frame number/time stamp).
I made enlarged crops and pixel measurements from those 11 frames (saved in `out_B/crops/`, scripts `an*.py` beside this file). I opened no other files or directories.

Limits of this review: 11 stills cover 240 frames, with one consecutive pair (0420/0421). Flicker and motion statements are firm for that pair and only indicative for the rest. The stills are JPEG re-encodes, so grain figures are approximate.

## What is in the segment

Three shots, cuts at about 12.0 s and 16.0 s.

| Shot | Frames | Content |
|---|---|---|
| A | 0250, 0284 | Wide three-quarter view: rose-gold bar with pearl cabochon, taupe cord, two-cap slider clasp, on honed travertine. Slow pull-back (product shrinks about 10 % in 1.4 s). |
| B | 0292, 0320, 0350, 0380 | Extreme macro of the clasp, rack focus from far cap rim (0292/0320) to near cap rim (0350/0380). |
| C | 0388, 0420, 0421, 0450, 0478 | Extreme macro lateral slide along the bar towards the cord, easing out. |

## Verdict in one paragraph

These frames pass as live-action macro cinematography. I could not find one hard artefact that proves artificial production. Every physical test I could run on the stills came out consistent with real capture, or with a physically based path-traced render finished to the same standard. It is not generative-AI video (micro-detail is rigidly stable, no morphing) and it is not a 2D product cut-out on a plate (true parallax, coherent shadows). My lean is roughly 70/30 towards real capture on a motion-control slider, but I cannot settle that from these frames. What holds the score down is not broken physics. It is cleanliness, razor-thin focus placed on the wrong things, blown highlight blobs, and a couple of framings that make the piece look less real than it is.

## 1. First glance: photograph or render?

Photograph. Shot A (0250, 0284) reads as a tabletop still-life in hard directional light on real stone. Shots B and C read as 1:2-class macro with a fast lens. The only first-glance "render" flavour comes from shot A: the bar's front face is a featureless peach gradient and the cord is a uniform matte taupe band, so the product is noticeably cleaner than the stone it sits on.

## 2. Details that could give away artificial production

None is conclusive. In order of weight:

1. **Too little dirt for this magnification (0420, 0450, 0478).** The silicone cord shows exactly two lint fibres, one mould parting line and one white speck. Otherwise it is a featureless satin surface with no mould micro-texture and no sheen variation, even in the sharp zone beside the bar. A real silicone cord under raking back-light at this scale normally shows dozens of specks. Two tastefully placed fibres is what a retoucher leaves, and also what a CG "imperfection pass" adds.
2. **Shot A bar face (0250, 0284).** Smooth gradient with no readable environment and no visible wear, while the same face in 0478 carries hairline scratches and orange-peel ripple. Scale explains the scratches disappearing. It does not explain the lack of any reflection structure.
3. **Motion profile (0388 to 0478).** Dead-constant lateral speed, then a clean ease-out, with zero vibration. That is motion control or a CG camera. Not wrong, but machine-made.
4. **No lens signature.** Blown highlight edges in 0350 fall off symmetrically warm (R, then G, then B on both sides), so there is no green/magenta longitudinal colour fringing, and I see no vignette. An apochromatic macro lens does this. So does an ideal thin-lens render camera.
5. **Shadows are warmer than the lit stone** in 0250 (roughly R/B 1.3 in shadow against 1.2 in light, coarse patch samples). That is a studio bounce-fill look, not daylight. It only matters if the shot is meant to read as sunlight.

Evidence against artificial production, which I weigh more heavily:

- Lint fibres, parting line and metal scratches stay locked to the surface through 0388, 0420, 0421, 0450 and 0478 while the reflection moves over them.
- The cord-to-metal joint in 0478 is not CAD-perfect: rounded metal lip with a bright edge line, a small dark notch at the top corner, a faint shadow step where the silicone meets the metal.
- 0320 shows a tiny dark pit and a faint straight scratch on the cap; 0350 shows loose flakes and a fibre lying on the stone with their own light and shadow sides.
- Grain is frame-to-frame uncorrelated (r = 0.07 between 0420 and 0421 in a flat area) and rises as tone falls: sigma about 1.0 levels in highlights, 1.2 to 1.4 in lower mid-tones, about 2.0 in near-black. That is sensor-like behaviour, not a flat overlay.

## 3. Do the metal reflections obey real optics?

Yes, as far as stills can show.

- **Reflection slides, surface marks do not (0388, 0420, 0450, 0478).** Between 0388 and 0420 the bar travels 289 px across frame. The low-frequency reflection pattern shifts about 35 to 48 px relative to the bar (correlation 0.96 to 0.98). By 0478 the bar has travelled 645 px and the pattern has shifted about 83 to 98 px. The scratch pattern stays registered to the bar (0420/0421: best match at 1 px offset). So the reflection is a real view-dependent reflection, not a painted texture.
- **The slide is small, about 13 to 15 % of the bar's travel.** That is correct for a gently convex bar: a mirror curved around the wrist pulls all virtual images in close behind its surface. Shot A confirms the bar is curved. The vertical-streak look of the reflection in 0420 and 0478 is the matching horizontal compression.
- **Content is plausible.** Lower half of the face is bright and warm (stone in front of it). Upper half is darker with blurred dark shapes (camera side of the set). Bar top face and bezel rim catch the back-light. Cap tops in 0292/0350 reflect a dark overhead; their sides reflect warm stone.
- **Highlights are metal-coloured.** They stay rose-tinted until they clip, then go white (0350: 255/255/247).
- **Light source agrees between highlight and shadow.** The rounded-rectangle highlight on the near cap (0292, 0320) is a moderately defocused image of a rectangular source, and the shadow edges in 0250 are crisp but not razor-sharp, which fits the same medium-sized source.

Reservation: in shot A the face reflects nothing identifiable. That is a lighting weakness, not a physics error.

## 4. Does the product appear to float?

- **Shot A (0250, 0284): no.** The bezel sits on the stone with a tight dark contact line. The bar ends hover a millimetre or two because the bezel is deeper than the bar, and the shadow under them agrees.
- **Shot B (0292 to 0380): no.** The clasp sits in its own contact shadow.
- **Shot C early (0388, 0420, 0421): no.** The bezel's contact with the stone is in frame at right.
- **Shot C late (0450, 0478): yes, it reads as hovering.** The bezel has left frame. Bar and cord hang above a detached shadow band with a strip of lit stone between object and shadow. That is physically correct for a raised, back-lit object, but the viewer sees no support. It is a framing fault, not a physics fault.

## 5. Shadows and contact relationships

Natural and mutually consistent.

- Light comes from back-left in all three shots. Shadows fall front-right in 0250/0284 and towards camera in 0292 to 0478.
- 0250: the left cord shows a lit outer face and shaded inner face; the right cord throws a loop-shaped shadow to the right; the bar throws a shadow band with a lit window between it and the right cord's shadow.
- 0388 to 0478: the shadow under the cord closes up where the cord comes down to the stone (left of 0450) and where the bezel touches (right of 0420).
- Shadows keep stone texture and a warm tint; they are not flat black. Blacks crush only in the deepest crevices of shot B (about 0.1 % of pixels at luma 5 or below).

Criticisms: the shadows are quite open (about 2:1 against lit stone in 0250), so the "sun" look is softer than the crisp shadow edges promise. And shot A has no faint caustic or glint from the polished bar onto the stone, which hard light on polished metal usually gives.

## 6. Depth of field and focus changes

They match a real fast macro lens.

- The sharp zone is a plane that cuts the stone as a horizontal band. In 0292/0320 that band lies about two-thirds down the left of frame; after the rack in 0350/0380 it has dropped to the bottom fifth, as it must when focus moves nearer.
- Blur grows continuously on both sides of the plane. Near objects blur over what is behind them (near cap over cord in 0292). Sharp near edges stay clean against blurred backgrounds (near cap rim in 0350).
- The rim highlight on the far cap is a thin crisp line in focus (0320) and becomes a soft oval out of focus (0350, 0380).
- Background highlights from the clasp render as large discs with defined edges (0388, 0420, 0450).
- Depth of field of well under 2 mm is what f/2.8 to f/4 gives at this magnification.
- Motion blur scales with speed. At 9 to 10 px/frame (0388, 0420, 0421) the vertical lint fibre and metal scratches are smeared horizontally. At about 3 px/frame (0478) they are crisp.

Criticism is about choices, not physics. Less than a tenth of each macro frame is sharp. In 0292/0320 focus sits on the far cap's rim while a blurred near cap fills the centre. In 0388 to 0421 the pearl is the brightest object in frame and is never sharp; focus rides the cord joint, the least attractive detail on the piece. Wide-open macro with silky blur is also the look viewers associate with renders.

## 7. Do any materials look plastic?

- **Cord: yes, and it is the weakest material.** In 0250/0284 it is a flat, sheen-less taupe band. In 0450/0478 it is smooth satin with no micro-texture. It reads as silicone tubing, believable but cheap.
- **Pearl: borderline.** In 0250/0284 it is near-neutral white (about 207/194/179) with cloudy swirls and no pink/green iridescence. It reads as white mother-of-pearl to a jeweller and as pearlescent resin to everyone else. It is never in focus in shots B or C.
- **Rose gold: no.** Coloured highlights, hairline scratches and orange-peel ripple in 0420/0478 read as plated metal. Only the blank gradient in shot A lets it down.
- **Travertine: no.** Pits, veining, loose flakes (0250, 0350). The most convincing surface in the film.

## 8. Flicker, jumping or mechanical motion

- **Flicker: none detected.** 0420 to 0421 mean luma 156.44 to 156.46, mean RGB identical to one decimal. Within shots, mean luma drifts smoothly: A 167.7 to 168.7; B 157.5, 156.0, 154.0, 152.5; C 159.3, 156.4, 156.5, 157.2, 158.4. These follow framing and focus, not exposure pumping.
- **Jumping: none.** The joint moves 10 px between 0420 and 0421, against a 9.0 px/frame average over the previous 32 frames. Fibres, parting line and bezel shift coherently in the difference image; no geometry popping or texture swimming.
- **Mechanical: yes, in shot C.** About 9 px/frame from 0388 to 0421, still about 8.8 average to 0450, then about 3.2 average to 0478. Perfectly smooth, no micro-shake, a fairly late and firm ease-out. Shot A's pull-back is equally smooth. Acceptable for product film, but it adds to the synthetic feel.
- **Cut at about 16 s** goes from one extreme macro to another of the same scale and blur (0380 to 0388). I cannot judge it properly from stills; it is likely to feel like a jump.

## 9. Visual-realism score

**87 / 100**

| Aspect | Score |
|---|---|
| Optics: depth of field, bokeh, motion blur, grain | 94 |
| Reflections | 90 |
| Shadows and contact | 90 |
| Materials | 80 (stone 95, metal 88, pearl 75, cord 68) |
| Motion | 82 |
| Framing and focus choices that affect believability | 78 |

Nothing in the supplied frames breaks physics. The 13 lost points are for over-clean surfaces, the blank bar face in the wide shot, the hovering framing at the end of shot C, clipped highlight blobs, and machine-perfect motion.

## 10. Concrete changes that would raise the score

1. **Cord surface (0420 to 0478).** Reveal or add fine mould texture and slight roughness variation. Use 6 to 10 dust specks of mixed size rather than two fibres. In a shoot, add a low raking kicker from camera-left. In a render, add a fine matte bump plus a roughness break-up map.
2. **Give the bar something to reflect in shot A (0250, 0284).** Put a white card with a hard black edge, or a narrow dark flag, in front so the face carries one defined reflection break instead of a flat peach gradient.
3. **Light the pearl and focus on it.** Add a small hard kicker at a glancing angle to bring out pink/green iridescence. Start shot C sharp on the pearl and rack to the joint, or stop down so the bezel rim is sharp in 0388.
4. **Stop down 1.5 to 2 stops in shots B and C** (or focus-stack) so one whole cap is sharp in 0292 to 0380 and both the bar end and the first centimetre of cord are sharp in 0450/0478.
5. **Tame the blown highlights (0292, 0320, 0350, 0380).** The clipped blob, about 70 x 110 px, sits mid-frame for four seconds. Flag or dim the key on the clasp by 1 to 1.5 stops, or shift the camera a few degrees to move it onto the rim, and add a soft highlight roll-off.
6. **Fix the hovering end frame (0450, 0478).** Stop the move 150 to 200 px earlier so the bezel's contact stays in frame, or tilt down 2 to 3 degrees so the cord's touchdown at left is visible, or lower the light so the shadow rejoins the object.
7. **Humanise the move in shot C.** Begin the ease-out about a second earlier with a longer curve, and add a very small low-frequency drift (0.3 to 0.5 px) or a trace of focus breathing.
8. **Separate product from set.** Cord, stone and background share one hue band. Use a slightly darker or cooler stone, or cool the fill by about 500 K. If the look is meant to be sunlight, cool the shadows as well; at present they are warmer than the lit stone.
9. **Add a faint glint or caustic from the bar onto the stone in shot A**, and deepen the shadows by about half a stop, so the hard-light look is carried through.
10. **Leave the grain alone.** It is correct. If a lens signature is wanted, add a trace of colour fringing on defocused highlights and a slight vignette.
