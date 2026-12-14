# Material-realism review: jewellery product film (10 frames)

Scope: material realism only (polished metal, matte rubber/silicone band, white inlay, stone surface).
Basis: the ten stills listed in the brief, viewed once each at full frame. No other files were opened.
Limits: ten stills cannot prove or disprove frame-to-frame flicker, and I could not pixel-peep noise structure. Temporal remarks rest on three near-adjacent pairs (5.38/7.79 s, 12.12/13.29 s, 17.46/19.88 s).

## Scores

| Item | Score (0-100) |
|---|---|
| Polished metal (rose-gold parts) | 70 |
| Matte rubber/silicone band | 77 |
| White inlay in the round setting | 46 |
| Stone surface | 55 |
| **Overall visual realism** | **63** |

Overall is weighted toward the weakest hero material: the inlay sits dead centre of the product in four of ten frames, and the stone fills most of the widest two.

## Verdict in one paragraph

My judgement is that this is a 3D CG render (path-traced, with depth of field and grade added or enhanced in post), not photography and not generative video. Confidence about 70 percent. The geometry is rigidly consistent from shot to shot, reflections slide correctly with camera movement, and somebody added deliberate imperfections (lint, a mould parting line, a smudge). Those are the marks of a competent 3D artist. The mid-film macros (15.79 s, 17.46 s, 19.88 s) could pass as photography to most viewers. The top-down (21.62 s), the inlay close-ups (5.38 s, 7.79 s) and the end frame (27.46 s) do not.

## Answers to the ten questions

### 1. First glance: photography or CG?

Mixed, and that inconsistency is itself the problem.

- Reads as photography: frame_0380 (15.79 s), frame_0420 (17.46 s), frame_0478 (19.88 s). Shallow macro focus, grit on the stone, lint on the band.
- Reads as CG immediately: frame_0520 (21.62 s). The band looks like an unshaded clay tube, the stone pits look painted on, and the bracelet outline is a mathematically perfect rounded square.
- Reads as CG after two seconds: frame_0130 (5.38 s), frame_0188 (7.79 s), frame_0660 (27.46 s), because of the inlay and the featureless metal bar.

### 2. Details that give away artificial production

1. **Inlay is a texture under a glossy dome, not shell** (frame_0060, frame_0130, frame_0188). In frame_0060 the pattern looks like crumpled cellophane. In frame_0130 and frame_0188 the lower half shows a fine swirling, fingerprint-like pattern that is flat and grey. There is no colour play at all: no pink/green shift, no bands that brighten and darken with angle. In frame_0660 it collapses to a flat milky disc.
2. **Stone pits in the top-down are flat dark marks** (frame_0520). The holes are uniformly dark brown-black streaks with no lit far rim and no shadowed near wall, although the bracelet in the same frame throws a hard directional shadow. Under that light every pit should show a bright edge on one side.
3. **The stone changes identity between shots.** Heavily pitted travertine in frame_0520; smooth plaster-like surface with loose crumbs in frame_0130, frame_0188, frame_0380; wavy sand-ripple veining with almost no pits in frame_0660. At the pit density shown in frame_0520 the macro frames should be full of open cavities several millimetres wide next to the product. They are not.
4. **Band is clay-like in the wide shots** (frame_0520, frame_0292, frame_0320). Uniform taupe, no sheen, no dust, no surface texture, perfectly constant tube thickness.
5. **Metal is too clean.** No hairline scratches, polishing marks, fingerprints or dust on any metal face in any frame, at magnifications where real plated jewellery always shows them (frame_0292, frame_0320, frame_0380, frame_0130).
6. **Depth-of-field edges have halos** (frame_0130 left edge of the bezel bleeding into the bar; frame_0188 soft ghost edge on the right of the bezel; frame_0420 doubled rim on the blurred bezel). This is typical of blur applied from a depth map, where sharp foreground and blurred background are mixed at the edge.
7. **No lens signature.** No colour fringing on the very high-contrast metal edges, no visible grain, and blurred highlights are soft airbrushed blobs rather than defined discs (frame_0292, frame_0320, frame_0380, background of frame_0420).
8. **Top face of the bar and setting reads as dark brown lacquer** in frame_0520, with no reflection of a camera, lens or rig directly overhead.

### 3. Do the metal reflections obey real optics?

Largely yes. This is the best-executed part.

- Highlights carry the rose-gold tint, as they must on metal (frame_0292, frame_0380).
- The clips reflect bright warm stone on their lower faces and dark studio on their upper faces (frame_0292, frame_0320). Correct.
- The flat bar reflects the stone in front of it, and the mottled pattern in that reflection moves relative to the bar between frame_0420 and frame_0478 (the dark patch sits roughly 340 px from the bar's left end in the first and roughly 260 px in the second). That is a real reflection, not a stuck texture.
- Warm light bounced from the metal onto the stone appears under the bar in frame_0660 and inside the loop in frame_0520. Correct and a good touch.

Faults:

- The reflection in frame_0478 breaks into small squiggly cells. It looks like a denoising or low-resolution artefact rather than orange-peel in plating.
- The bar face is a nearly uniform peach slab in frame_0130, frame_0188 and frame_0660. The stone it reflects has hard shadows and veining in those same frames, so the reflection should show more structure. As rendered it reads as metallic paint.
- No reflection of the neighbouring band or of loose grit in any clip (frame_0292, frame_0320).
- No overhead rig in the top-down reflections (frame_0520).

### 4. Does the product float?

No. Contact is convincing in most frames.

- The bezel rim sits on the stone with a tight dark contact line and crumbs right at the contact point (frame_0130, frame_0188).
- The bar lifting clear of the surface with a sunlit strip beneath it (frame_0060, frame_0420, frame_0478) is physically right for a bangle resting on its setting and clasp.

Two reservations:

- In frame_0520 the shadow offset looks about the same all the way round the loop. If the band rises off the stone between the setting and the clasp, as the macro frames show, the shadow should separate further from the band at mid-span. I could not confirm this from one still, so treat it as a likely rather than proven fault.
- The loop holds a perfect rounded-square shape with no sag from the weight of the metal head (frame_0520). A real silicone cord would deform slightly. It looks rigid, which removes the sense of weight.

### 5. Are shadows and contact relationships natural?

Mostly, with a density problem.

- Direction is consistent within each shot, and hard-edged product shadows alongside soft dappled background shadows (frame_0660) are compatible with one hard source and a distant gobo.
- Shadows are too dark for the setting. The surface is a pale, high-reflectance stone filling the frame, which should bounce a lot of light back into the shadows. In frame_0292 and frame_0320 the shadow behind the clasp falls to near-black brown; in frame_0520 the shadows are almost as dark as the pits.
- The dark debris under the front clip in frame_0292 and frame_0320 reads as a stone cavity texture sliding under the product, not as grit resting against it.
- Penumbra does not visibly widen with distance from the object in frame_0520 or frame_0660.

### 6. Do depth of field and focus changes match real lenses?

Plausible in amount, unconvincing in character.

- The depth of focus is right for macro at this magnification, and the sharp zone on the stone lines up with the sharp part of the product in frame_0380 and frame_0478.
- The focus pull from the rear clip (frame_0320) to the front tip (frame_0380) is a credible move.
- Character faults are listed under question 2, items 6 and 7: edge halos, no colour fringing, no grain, blob-like blurred highlights.
- In frame_0292 and frame_0320 nothing is critically sharp for over a second. Acceptable mid-pull, weak if it is a held shot.
- The foreground in frame_0060 is smeared to a featureless cream with no texture surviving. It looks blurred in post rather than defocused.

### 7. Do any materials look plastic?

Yes, three of four at some point.

- **Inlay**: the worst. White plastic or opal glass in frame_0660; printed film under resin in frame_0130 and frame_0188.
- **Metal bar**: metallic-painted plastic in frame_0130, frame_0188 and frame_0660 because the reflection is so uniform. The clips in frame_0292, frame_0320 and frame_0380 do read as real polished metal.
- **Band**: modelling clay in frame_0520 and frame_0292. It reads as genuine matte silicone in frame_0380, frame_0420 and frame_0478, where the parting line, lint fibres and smudge do the work.
- **Stone**: not plastic, but printed laminate or painted board in frame_0520 and frame_0660.

### 8. Flicker, jumping or mechanical motion?

Nothing visible in the frames supplied, with the stated limits.

- In all three near-adjacent pairs, geometry, reflections, lint positions and inlay pattern stay consistent and shift coherently. No morphing, popping or texture swimming.
- Camera movement inferred from those pairs is very small over one to two seconds, which implies slow, constant-speed slides. That is what a motion-control slider gives too, but with zero vibration, zero focus breathing and identical speed it will feel mechanical. I cannot confirm easing or its absence from stills.
- Flicker in fine stone grit and in the bar reflection (the cellular pattern in frame_0478) is the most likely place for temporal noise. Check those areas in the moving film.

### 9. Visual-realism score

**63 / 100.**

- Metal 70
- Silicone band 77
- White inlay 46
- Stone surface 55

A photographer or retoucher will identify it as CG. A general viewer will accept the mid-film macros and doubt the top-down and the end frame.

### 10. Concrete changes that would raise the score

Ordered by expected gain.

1. **Rebuild the inlay.** Use a layered shell material: thin-film colour shift (pink/green, angle dependent), directional banding that brightens and darkens as the camera moves, and depth beneath a thin clear coat. Remove the swirling fingerprint pattern and the crumpled-film pattern. Light it with a narrow strip source so a band of colour travels across it during the move at 2-8 s. Check it still shows colour at the end-frame size (frame_0660).
2. **Make the stone one material in every shot.** Use real displacement for the pits so they receive the key light: lit far rim, shadowed near wall, visible depth. Match pit size and density between frame_0520 and the macro frames, which means open cavities must appear near the product in frame_0130, frame_0380 and frame_0420. Replace the wood-grain-like veining in frame_0520 and frame_0660 with scanned travertine.
3. **Lift the shadows.** Add bounce from the pale stone so shadows sit clearly above black, with warm colour in them (frame_0292, frame_0320, frame_0520). Let the penumbra widen with distance from the object.
4. **Dirty the metal slightly.** Add fine random polishing scratches visible only in the highlight, a faint fingerprint on the bar, a few dust specks, and very slight edge rounding. Apply to frame_0130, frame_0292, frame_0380 and frame_0660 especially.
5. **Give the bar something to reflect.** Put a dark flag and a bright card in the environment so the flat face shows a clear edge that slides across it during the move (frame_0130, frame_0660). Fix the cellular reflection artefact in frame_0478 with more samples or less denoising on the reflection pass.
6. **Fix the band in wide shots.** Add a fine moulded surface texture, a soft broad sheen, lint and dust at every scale (not only the two macro frames), and a slight sag and irregularity in the loop so it shows weight (frame_0520, frame_0292).
7. **Fix the top-down metal.** Add something overhead for the top faces to reflect, such as a soft source with a dark lens shape in it, so they read as polished metal and not brown lacquer (frame_0520).
8. **Render depth of field in camera, not from a depth map,** or repair the edge halos (frame_0130, frame_0188, frame_0420). Add disc-shaped blurred highlights with a defined edge, slight colour fringing on high-contrast metal edges, and fine grain over the whole frame.
9. **Check the shadow offset in the top-down** against the band's height off the surface (frame_0520), and vary it where the band lifts.
10. **Humanise the camera.** Ease in and out of each move, add a trace of vibration and slight focus breathing on the pull at about 13-16 s, and make sure something is critically sharp in the held part of frame_0292/frame_0320.
