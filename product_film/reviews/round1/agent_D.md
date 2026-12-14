# Agent D: material realism review (metal / silicone / mother-of-pearl / stone)

**Overall visual-realism score: 46 / 100**

**Verdict:** this reads as a physically based CG render with a film-emulation finish (grain, lifted blacks, shallow depth of field), not as camera footage. The geometry and design stay stable from frame to frame, so I do not think it is generative-AI video. The metal is competent, the silicone is passable, and the mother-of-pearl and the travertine are what give it away.

## How I looked

- I viewed all nine listed frames at full proxy size, then made enlarged crops of six of them and measured pixel statistics (mean colour, low-frequency tone and hue variation, luminance range) on material patches.
- The frames are 960x540 proxies with heavy grain (about 6-7 levels standard deviation on flat mid-grey). That hides micro-scratches and fine dust, so I do not lean on their absence alone. Travertine pores, nacre colour play and contact shadows are all large enough to survive this proxy, so those judgements are firm.
- One measurement pass accidentally iterated over every file in the frames directory and printed luminance percentiles for the unlisted frames too. I did not view those frames and nothing below uses them.

Scale used below: the ring spans about 315 px in frame 0530, so roughly 5 px/mm there; the bezel spans about 325 px in frame 0145, so roughly 21 px/mm in the macro shots.

---

## 1. First glance: photograph or render?

Render. The split is by shot:

| Frame | First read | Why |
|---|---|---|
| 0382 (sleeve macro) | Most photographic frame in the set | Sharp mirror reflection with a hard dark band, believable defocused second sleeve, thin contact line |
| 0432 (plate macro) | Passable | Reflections correctly defocused, plausible edge highlight |
| 0325, 0478 | Neutral to weak | Featureless ground, silicone with no surface character |
| 0066, 0145, 0190 (inlay macro) | CG | The inlay is a blank white dome and the ground is blank |
| 0530 (top-down) | CG | Pores are flat dark marks, perfect circle, shadow detached from band |
| 0690 (hero with title) | CG | White "button" inlay, stone with no pores, very weak shadow |

## 2. Material details that give away artificial production

1. **The mother-of-pearl has no nacre behaviour at all** (0066, 0145, 0190, 0432, 0690). After blurring out the grain, hue variation across the inlay is essentially zero: the green-magenta axis varies by under 1 level and the red-blue offset stays at 7-8 levels in every frame. That is the same chroma flatness as the bare stone. Real nacre swings pink/green by tens of levels across a 15 mm cabochon.
2. **The inlay does not change between 0145 and 0190** although the camera has moved. Mean colour is identical to one decimal place (206.5/203.1/199.1 against 206.4/203.0/199.0). Nacre is the one material in this product that must change with angle.
3. **The travertine has no pores in any macro frame** (0066, 0145, 0190, 0432, 0478). At about 21 px/mm, the 0.6-2 mm pores visible in 0530 would be 12-40 px cavities here. There are none; 0325 and 0382 show only a handful of specks about 4 px across.
4. **The pores in 0530 are flat marks, not cavities.** They are uniformly dark dashes with one shared orientation. Under a hard low light that throws crisp shadows, each cavity should show a shadowed wall on the light side and a lit rim on the far side. None does.
5. **The stone changes identity between 0530 and 0690.** At the hero-shot scale (about 5 px/mm near the bracelet) the pores from 0530 would be 3-10 px and clearly visible on the in-focus ground. The slab in 0690 has soft veining only.
6. **No reflected light patches from the polished parts onto the stone** (0530, 0690). A hard key on mirror-polished sleeves, bezel wall and plate throws bright caustic patches on a pale surface. There are none.
7. **The silicone is too clean and too rigid** (0382, 0478, 0530). No lint or dust, no moulding line, no compression where the sleeves grip it, and in 0530 the cord is a geometrically perfect circle.
8. **The plate-to-silicone junction has no seam** (0432, 0478). The silicone paddle meets the plate flush with no gap, lip, shadow line or adhesive edge, which reads as two meshes placed against each other.

## 3. Do the metal reflections obey real optics?

Mostly yes. This is the strongest material.

**What is right**
- **Defocused reflections on a sharp surface** (0432): the plate's edges are in focus while the reflected shapes are soft. That is correct, because a reflection focuses at the distance of the reflected object, not the mirror. It points to true ray-traced depth of field or a real lens.
- **Edge behaviour** (0145 bezel, 0432 plate top edge): the chamfers carry a thin bright line and the bezel shows a double highlight from its inner step. Roll-off into the highlight is smooth, without banding.
- **Tint**: reflections are tinted copper-pink throughout, including the darks (0432 dark band measures 104/73/56). That is correct for a coloured metal, where the specular itself is coloured.
- **Ground reflection**: the lower half of the plate (0432) and the lower part of the sleeve (0382) are lighter and warmer, consistent with reflecting the pale stone.
- **Bounce onto the stone**: the shadow under the plate in 0145 and 0190 is measurably warmer than open stone (red/blue ratio about 1.19-1.21 against 1.085). That is plausible metal-to-stone colour bleed, although my sample patch may include some defocused plate edge.

**What is wrong**
- **Shadows and reflections describe different lights.** The shadow in 0530 is crisp, so the key is small and hard. Nowhere on the metal is there a matching small, intense glint or star; every highlight is broad and soft.
- **The big plate never gets hot.** In 0432 the in-focus plate peaks at 218 of 255, and in 0690 the whole product peaks at 220. Polished metal sells on its range from near-black to clipped; the hero shot has neither end.
- **What is reflected is anonymous.** The plate shows two soft dark blobs and a pale vertical band (0432, 0478). There is no readable card edge, strip light, lens or horizon line. It looks like a low-detail environment map rather than a lit set.
- **The reflected ground has no texture**, which follows from the blank stone in the macro shots.
- **Surface is flawless.** No polishing lay, no hairlines, no handling marks. Two small dark dots on the left of the plate in 0690 are the only irregularity I can find, and I cannot tell if they are dirt or reflected pores.

## 4. Does the product float?

Partly, and it reads that way in two frames.

- **0530**: along the left arc there is a lit strip between the band and its own shadow (gap measures 185 against 150 in the shadow and 201 on open stone). The shadow band is also about three times the width of the cord. In a top-down view that reads as a ring hovering above the slab.
- **0690**: the rear arc of the band is clearly separated from its shadow, and the shadow is only about 7% darker than the lit stone (178 against 192). The bracelet has no weight.
- **0145, 0190**: the plate sits about 2 mm clear of the ground and the only contact is a single dark speck under the bezel rim.

The geometry is self-consistent: the bezel is wider than the plate, so a rigid hoop would rest on the bezel rim and the sleeves and bridge the rest. The problem is material, not geometry. A silicone cord would sag to the surface under its own weight and the weight of the plate. It does not, so it behaves like a rigid ring.

## 5. Shadows and contact relationships

- **Sleeves** (0382): good. Thin dark contact line under the in-focus sleeve, soft shadow behind.
- **Bezel** (0145, 0190): weak. Contact is a point with one dark speck; there is no tight occlusion gradient spreading from it, and the left side of the rim has none at all.
- **Band** (0478, 0530): the paddle and cord cast a soft shadow that never closes up to a contact line anywhere in frame.
- **Shadow density is inconsistent**: about 25% darker than lit stone in 0530, about 7% in 0690, about 20% in 0432. The hero shot has the weakest shadow of the set.
- **Hard-edged but shallow** shadow in 0530: achievable with a hard key and heavy fill, but combined with soft metal highlights it looks like a lighting rig that was never physically built.
- **Pores do not interact with the shadow** in 0530: the cast shadow lies across them with no change, as it would across a printed surface.

## 6. Depth of field and focus

Largely believable for a macro lens around f/2.8-f/4.

- **Right**: focus falls off progressively along the curved plate (0145, 0190); the far sleeve in 0382 blurs into a roundish highlight with a defined edge; reflections defocus independently of the surface (0432).
- **Suspect**: the left end of the plate in 0066 smears directionally, which looks like motion blur mixed with defocus rather than pure defocus. Out-of-focus highlights on the plate end in 0145 and 0190 are soft smudges with no disc shape, no cat's-eye and no colour fringing.
- **Missing lens character**: no longitudinal colour fringing on the high-contrast metal edges, no bloom or halation around the brightest speculars, no focus breathing I can detect between 0145 and 0190.
- **Grain** is equally strong on sharp and blurred areas. That is true of a real sensor as well, so it proves nothing, but at this strength it is heavier than a base-ISO studio product shoot would produce and it is masking surface detail.

## 7. Does anything look plastic? Sub-scores

| Material | Score | Looks plastic? | Basis |
|---|---|---|---|
| Metal | **64** | No, but reads as plated and brand new | Correct tint, edge highlights and defocused reflections (0382, 0432); no hot speculars, anonymous reflections, flawless surface (0432, 0690) |
| Silicone | **52** | Reads as matte clay or painted resin | Correct broad matte falloff (0382, 0478); no lint, no moulding line, no sheen at grazing angle, no compression at sleeves, rigid perfect circle (0530) |
| Mother-of-pearl | **24** | Yes: white opal acrylic or enamel | Zero hue variation, no change with angle, one broad satin highlight, no depth (0145, 0190, 0690) |
| Stone | **33** | Reads as smooth plaster or printed laminate | No pores in macro, flat pore marks in 0530, pores gone in 0690 |

Notes per material:

- **Metal**: the colour is a believable 18k rose gold. It is the uniformity that hurts; every surface has the same perfect polish.
- **Silicone**: in 0690 it measures 200/189/178 against stone at 192/184/175, so it nearly disappears into the ground. In 0066 the out-of-focus band to the right of the plate is easy to mistake for a shadow.
- **Mother-of-pearl**: the highlight in 0145 is wide and fuzzy, which means the surface is set to satin. Polished nacre has a hard glossy top reflection with a crisp edge and a separate silky glow beneath it. Faint horizontal cloud bands are present but they are grey-on-grey and static.
- **Stone**: the soft veining in 0690 is pleasant but it is the only stone-like feature in that frame.

## 8. Frame-to-frame inconsistencies in light response

1. **Stone**: blank in 0066-0478, pitted in 0530, veined without pits in 0690. These cannot be the same slab under the same shader.
2. **Mother-of-pearl**: identical in 0145 and 0190 despite the camera move. The inconsistency here is that it is too consistent.
3. **Light quality**: crisp shadow in 0530, soft broad shadows in the macro shots, very weak shadow in 0690.
4. **Silicone colour**: 137/117/100 in 0325, 153/133/116 in 0382, 182/165/152 in 0478, 200/189/178 in 0690. Some of that is exposure, but the warmth also drops (red-blue offset from about 37 to about 21), so it goes from warm taupe to near-white greige.
5. **Metal range**: sleeves in 0382 and plate edge in 0478 reach 251-255; the plate in 0432 and the hero in 0690 stop at about 220. The same metal looks polished in one shot and satin in the next.
6. **Reflections are consistent** between 0432 and 0478: the dark shapes shift plausibly with the camera. Credit where due.

## 9. Overall score

**46 / 100.** A general audience scrolling past would accept 0382 and 0432. Anyone who has shot jewellery will reject every frame containing the inlay, and the top-down and hero frames fail on the stone and the shadow.

## 10. Concrete changes, by material

**Mother-of-pearl (largest gain, do first)**
- Build it as two layers: a clear glossy top coat at roughness about 0.03-0.06 with index 1.53-1.68, over a base with thin-film interference or an angle-dependent pink/green/aqua colour ramp.
- Drive the base with a stretched, anisotropic noise for nacre banding and rotate the anisotropy direction along the bands so the sheen travels as the camera moves.
- Add shallow subsurface scattering (radius about 0.3-0.5 mm, slightly warm) so the dome has depth at the rim.
- Light it with a strip source that gives a crisp reflected edge on the dome, and let the dome reflect the bezel's inner wall.
- Check: the inlay in 0145 and 0190 must look visibly different from each other.

**Stone (second largest gain)**
- Use one travertine material in every shot, with real displacement for the pores rather than colour only. Pores need depth, lit and shadowed walls, and a mix of open and resin-filled cavities.
- Set world scale so pores are 0.5-3 mm; in the macro shots they must appear as out-of-focus cavities 10-60 px wide.
- Vary roughness: honed faces slightly glossier at grazing angles, pore interiors fully matte, filled pores a little glossier than the stone.
- Break the single orientation of the pore marks, and add fine dust and a few loose grains near the product.
- Check: pore count and size must match between 0530 and 0690.

**Metal**
- Add a micro-scratch normal and roughness map (roughness 0.03-0.08 with variation), faint polishing lay along the plate's length, and softened wear on the sleeve rims.
- Replace the anonymous environment with built lights: one long strip for a clean graduated highlight along the plate, black flags for defined dark edges, and a white card for the lower fill.
- Add one small hard source so the sleeves and bezel carry a tight hot glint that matches the crisp shadow in 0530, and let a few pixels clip with mild bloom.
- Enable caustics or place reflected-light patches on the stone next to the sleeves and plate.
- Restore highlight range in the hero grade so the plate in 0690 reaches clip somewhere and holds a real dark.

**Silicone**
- Add fine matte micro-texture, a faint moulding line along the cord, and a small amount of lint and dust; silicone attracts it and its absence is noticeable.
- Raise sheen at grazing angles and add light subsurface scattering (radius about 1 mm) so thin edges of the paddle glow slightly.
- Model the sleeves pinching the cord: a slight bulge either side and a dark line at the metal edge.
- Give the plate junction a real seam: a 0.1-0.2 mm recess or lip with its own shadow.
- Let the cord sag and rest on the stone under gravity, slightly out of round, with a tight contact shadow.
- Shift its colour away from the stone by a few points of value or warmth so it separates in 0478 and 0690.

**Shadows and contact (applies to all four)**
- Add tight contact occlusion under the bezel rim, sleeves and wherever the cord touches.
- Hold one key direction and one shadow density across shots; the hero shadow in 0690 needs to be about three times stronger than it is.
