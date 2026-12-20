# Tejas Mk1 · Outer display corners

[Open 38](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r38/Tejas-Mk1-visual-r38.blend) · [Left upper corner](review.html#port/three/upper) · [Right lower corner](review.html#star/three/lower) · [Sun on the edge](review.html#starFaceSun/wipe) · [Panel](review.html#panel/38) · [Lower eye](review.html#low/38)

**Keep the darker, slightly deeper of two edge treatments.** At close range, the inside corner of each outer surround curves towards the active image. In the [oblique view](review.html#acrossR/change) the thin turn picks up light without a second bright line at the bottom. From a [normal forward glance](review.html#forward/38) the main values draw the eye. The new corners are small. The three central gear cues remain vulnerable to obstruction by the grip at lower eye positions.

## Evidence and visual choices

* The [Frontlines view at 208.6 s](https://www.youtube.com/watch?v=aneh4XkzOgY&t=208s) shows soft transitions on both main openings. Patches of glare and dark reflections obscure the glazing. The left and right crops are from one image. The [vacant DDR photograph](https://x.com/delhidefence/status/1088737396886302725) offers a second angle on the curve and depth. The aircraft and original capture date are uncertain. The right screen of the earlier [IAF LIMA aircraft at 198 s](https://www.youtube.com/watch?v=osG6GuHuBPg&t=198s) is in deep shade. It is a useful layout reference and a weak radius reference.
* The lower-centre aperture remains square. The grip and centre housing cover important corners in the installed footage. The [research note](../../flight/cockpit/RESEARCH.md#main-display-inside-corners-and-centre-return--20-december-2026) separates a possible lighter return above that display from the question of matching its radius to the outer pair. Switch identities on the side consoles are still provisional.
* The [camera estimates](../../flight/visual/r34/review/register.py) from 34 use the surrounding controls. Lens centre, distortion, panel depths, lighting and aircraft standard are uncertain. I picked points in the references by eye. [Model markers](../../flight/visual/r38/review/compare.py) project the outer corners of the plane in 37 and the diagonal of each new inside radius in 38. The middle lower key remains fixed. The magnifiers keep both models centred on the original corner to preserve the visible change. The small photo crop cannot establish a dimension.

## Implementation

The [38 copy](study.json) comes directly from [37](../mac-visual-r37/study.json). I made the geometry through [Blender Python](../../flight/visual/r38/pass_art.py). I chose the edge profiles and inspected the lighting manually. The first test used a narrow black insert. The second used a lighter material, a broader roll and less depth. It left a more obvious double edge under the screens and covered more of the blank border. I retained the first version. Two removable closed meshes, `SM_TJ_In_GlassEdge_L` and `SM_TJ_In_GlassEdge_R`, use the existing dark material. They meet their surrounding frames and stand clear of the keys and screen quads.

The [saved and reopened scene](reopen.json) has 639 objects, 48 packed images, 32 actions and 673 frames. Existing vertices, UV coordinates, image bytes, time selections, parents, lighting and eye position are unchanged. The original synthetic displays can still be replaced independently. No DCS binding, export or in-simulator test was performed.

## Two different visibility questions

**Does the new trim hide the outer artwork?** I checked the centre of every source pixel on both outer faces from seven provisional eyes. The [aperture test](aperture-check.json) collects all pixels that differ from the corner colour in any of 175 left and 165 right drawings. Compared with the previous frames, the insert masks an additional 926–1,208 blank samples out of 73,984 on the left and 736–1,342 out of 87,616 on the right. None of those sampled centres carries drawn content at the stated threshold. This excludes filtering, sub-pixel coverage, unrelated blockers and camera cropping. The effect remains visible at the corners of otherwise blank glass.

**Can the grip obstruct the lower face?** Yes. The [readout test](readout-check.json) checks the actual printed samples in the three bottom words and their icons and labels against the scene. It separates occlusion from leaving the picture. The following figures count covered texture sample centres. They are independent of the number of pixels finally displayed on a screen.

| Synthetic card | Default eye, all three words | Slightly lower, centre word | Slightly lower, right word |
| --- | ---: | ---: | ---: |
| 1 · DOWN | 0 | 173 of 902 | 324 of 902 |
| 289 · TRANSIT | 0 | 288 of 1,286 | 457 of 1,286 |
| 373 · UP | 0 | 50 of 400 | 147 of 400 |

The smaller displacement repeats the lower test from [cockpit 04](../../flight/cockpit/eyecheck.py), 0.028 below the original eye in local artwork units. This is a sensitivity test. At 0.052 below, both centre and right DOWN words disappear behind the grip. At a horizontal offset the blocked column changes. [The lower render](review.html#low/38) illustrates the larger displacement with UP. The [in-transit render](review.html#retract/38) is a panel glance from the original position. The [36 eye study](../mac-eye-36/review.html#forward/day/1280/centre/marks) shows the native-pixel limitation of the wide field. Try a more compact placement of these original test graphics before moving the grip or changing the default eye. No claim is made about Tejas avionics, an installed eye height or the eventual DCS camera.

## Checks on the selected copy

The [seven display surfaces](display-check.json), [upper paint](paint-check.json), [canopy](canopy-check.json), [brakes](motion-check.json), [trailing edges](wing-check.json), [front linkage](link-check.json), [door edges](join-check.json), [main supports](brace-check.json), [clean](surface-check.json) and [paired](tank-check.json) surfaces and [mixed poses](mixed-check.json) passed the repeated checks. The integer-frame checks cover forward and reverse traversal [clean](scrub-clean.json) and [with tanks](scrub-pair.json). The separate four-track film uses 36. Its images predate the 37 dividers and 38 corners.

An independent visual reviewer checked all 26 matched pairs, the five linked reference crops, camera pairs and hashes. The side views in sun and across the panel showed a continuous edge without an obvious gap, bright sliver, left–right mismatch or clipped ink. The reviewer also confirmed the separate grip obstruction. The [offline browser test](viewer-check.json) exercised the paired images, photo crops, magnifiers, wipes and narrow layout. This checks the review presentation only.
