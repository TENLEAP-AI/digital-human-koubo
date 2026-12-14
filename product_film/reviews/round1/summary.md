# Round 1 — blind review summary

Material shown: 28 half-resolution stills (960×540) of the first complete build,
neutral file names, no production information. Six independent reviewers, each
with a fresh context, the same ten questions (see `../README.md`).

| Reviewer | Scope | Verdict | Score |
|---|---|---|---|
| A | 0–10 s | computer generated | 62 |
| B | 10–20 s | computer generated | 60 |
| C | 20–30 s | computer generated | 63 |
| D | materials | computer generated | 46 (metal 64, silicone 52, pearl 24, stone 33) |
| E | cinematography / lighting | computer generated | 63 |
| F | fidelity to the reference sheet | — | 58 |

**Acceptance (every segment judged photographic, ≥ 95): not met.**

## Findings the reviewers agreed on

* Pearl: a blank white plastic dome — no hue variation, no response to angle, no seat line.
* Metal: no surface history; reflections are featureless blobs with no recognisable
  light shapes; no clipped speculars; nothing thrown back onto the stone.
* Stone: no pores in the macro frames, pits are flat dark dashes without lit / shadowed
  walls, no sheen; looks different from shot to shot.
* Silicone: too clean (no lint, no pinch at the keepers, no gap at the metal joint);
  the ring is a rigid hoop that never sags onto the table and therefore reads as floating.
* Tonal range compressed (blacks ≈ 135, peaks ≈ 218), fill ratio about 1.3 : 1.
* Grain is a uniform luma overlay, too coarse, not luminance dependent.
* Camera moves have perfectly constant velocity, no settle; S3 is still moving at the
  cut; the 4.0 s cut is a same-axis punch-in.
* Fidelity (F): bar too thin and too wide, housing a plain drum, pearl flat, keepers
  too small and reading as folded clips, cord too thin, ring too round, lower
  double cord not readable.

No reviewer found flicker, jitter or frame-to-frame instability.

## What was changed for round 2 (root causes, not cosmetics)

* **Geometry rebuilt from pixel measurements of the reference sheet** (`src/product.py`):
  super-elliptic ring 68 × 57 mm, 4.2 mm cord, 7.7 × 4.4 mm pillow-edged bar, turned
  housing sunk through the bar with stepped lip and wrist-side boss, domed cabochon,
  closed stadium keepers 4.8 mm long, one continuous band plus the short outer cord.
* **Resting pose is simulated instead of assumed**: rigid module rests on the bezel wall
  with a 3.2° tilt, keepers lie flat, the silicone is blended from the module pose
  down onto the table; rubber is pinched inside the keepers and bulges beside them.
* **Mother-of-pearl shader rewritten**: polished coat over tilted platelet layer
  (view-dependent lustre patches) with interference colour driven by platelet tilt
  and view angle, translucent body.
* **Metal**: handling film / wipe marks in the micro-roughness, random hairline
  scratches, polishing waviness; colour pulled towards the reference.
* **Sun → metal → stone light path** (which a unidirectional path tracer cannot
  resolve) integrated by forward photon tracing (`src/caustics.py`).
* **Stone**: denser bowl-shaped pores and a few large vugs, 0.11 mm displaced mesh
  under the product, darker albedo, semi-gloss honed finish, pin-holes in macro.
* **Lint and dust as real geometry** on stone, silicone, metal and pearl.
* **Lighting**: fill reduced to roughly 3–4 : 1, darker room, narrow strip box and a
  black card lying on the stone to draw shapes into the metal; the strip is slid by
  hand during the opening shot.
* **Camera**: moves ramp and settle, residual rig vibration, focus pull with a small
  overshoot, true lateral slider for the junction shot, 4.0 s cut now crosses the axis.
* **Grade / grain**: high-contrast base look, fixed levels with a soft shoulder, finer
  luminance-dependent grain with a little chroma.
