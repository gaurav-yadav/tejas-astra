# Visual 45 · Shroud below the HUD glass

[Flatter centre](review.html#brow/pair) · [Low eye and visibility](sight.html#low/edge/marks) · [LIMA](review.html#a3Sun/three/marks) · [Vacant cockpit](review.html#vacantSun/three/marks) · [Archived r45 file](https://github.com/gaurav-yadav/tejas-astra/blob/7c5f028fcdb93625bd0c1e638cced18bea993146/Tejas-Mk1.blend)

**Keep trial F for visual review.** The low, wide shoulders and flatter centre look closer to the available photographs. The small round return behind the crest is visible from above. The change costs a narrow band at the bottom of the glass, most apparent in the [lower eye](sight.html#low/full/marks). Leave the keypad, glass and eye positions in place until the actual in-game views are available.

## Evidence and camera fit

The [reference note](../../flight/cockpit/RESEARCH.md#upper-centre-shroud--20-december-2026) links the [IAF flight sequence](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) and the [vacant DDR installation](https://x.com/delhidefence/status/1088737396886302725). LIMA [A1](review.html#a1/three/marks), [A2](review.html#a2/three/marks) and [A3](review.html#a3/three/marks) are three views from one recording. The pilot obscures the left side, particularly in A1 and A2. DDR shows a second curved profile behind the front edge. The exposure, exact installation, depth of that return and even the apparent width of the highlight vary. Bright versions of A3 and DDR add fill and directional light to both models.

[Camera estimates](../../flight/visual/r45/review/locate.py) use visible top and bottom key centres with restrained adjustments from the earlier mounts. The shroud and supports are outside the fit. Selected other keypad points differ by 0.27–6.03 original pixels. The near-planar key grid constrains depth poorly. The three-view markers use approximate photo picks and the projected model ring and key positions. Compare the edges with the guides off too.

| Local frame | Visible crest and full shoulder width by eye | 44 projected turns / shoulders | 45 projected turns / shoulders |
| --- | --- | --- | --- |
| A3 | Roughly 50 / 190 pixels | 32 / 177 | 43 / 177 |
| DDR | Roughly 45–50 / 200 pixels | 37 / 193 | 48 / 193 |

The projections use the transition points where the crest rounds down, in native photograph pixels. The flatter patch between the inner two vertices projects to about 37 pixels in A3 and 41 in DDR. Which edge catches the light affects the comparison. Even with similar widths, the model shows more dark surface beyond the crest than the LIMA footage. The background, registration and real deck profile are unresolved. No photo dimension here is a measured aircraft dimension.

## Changes and visible cost

The coordinator used [background Blender Python](../../flight/visual/r45/pass_art.py) on a direct copy of [44](../mac-visual-r44/review.md). Only the existing lip and rounded crest meshes changed. No hand edits or saved camera changes. The lip has the same overall height and width. Widening the near-cap span from 0.0184 to about 0.0291 and trimming 0.007 off its rear depth left room for the short return. The largest lift of that second piece was 0.00412. All figures are design values in artwork coordinates. A local fold in the original return showed three pairs of touching or crossing non-adjacent triangles. The revised lip showed none in that check. The two pieces meet intentionally.

[Glass overlay](sight.html#centre) · [Sample records](shroud-check.json) · [Sampling script](../../flight/visual/r45/review/check.py)

| Provisional eye | Hidden samples in 44 | Hidden samples in 45 | Additional |
| --- | ---: | ---: | ---: |
| [Centre](sight.html#centre) | 115 | 202 | 87 |
| [Low](sight.html#low) | 342 | 440 | 98 |
| [High](sight.html#high) | 0 | 42 | 42 |
| [Left](sight.html#left) | 75 | 151 | 76 |
| [Right](sight.html#right) | 75 | 151 | 76 |

For each eye, 85 × 89 uniformly spaced locations cover an interior strip of the glass. A hit counts only the two shroud parts between the eye and the sample. The overlay projects affected cells into the corresponding frame 373 camera. Other surfaces such as the dark lower support can already obscure the same points. These counts cannot tell us how many display pixels or symbols are lost. All nine nominal top-row key centres cleared both pieces from each of the five eyes. Real optics, tracked head travel, runtime display layers, field of view and readability still require Windows checks.

## Independent review and verification

The reviewer inspected all 25 pairs and the four photo crops. They preferred the flatter profile, found the highlights continuous on [port](review.html#portSun/pair) and [starboard](review.html#starSun/pair) and saw no clear fold or break in the new form. The arc depth is uncertain. The close-up is still quite smooth and regular. Keep it as a visual study.

The first high-angle job picked up a pre-existing overhead camera name. That pair is excluded. The [corrected higher eye](../../flight/visual/r45/review/raised.py) uses the intended perspective position in each aircraft. The [50 lossless render copies](captures.json) were checked for matching view, light and frame, and decoded RGB equality with the source PNGs. Both the [comparison](viewer-check.json) and [overlay](sight-check.json) were exercised at desktop and phone widths. Local photographs stay outside the shared files.

[Study](study.json) · [Reopen](reopen.json) · [Canopy](canopy-check.json) · [Screens](display-check.json) · [Motion](motion-check.json) · [Wing and fin](wing-check.json) · [Gear](surface-check.json) · [Mixed poses](mixed-check.json) · [Clean scrub](scrub-clean.json) · [Tank scrub](scrub-pair.json)

No action keys, packed images, parent files or accepted exterior changed. No export or game validation took place.
