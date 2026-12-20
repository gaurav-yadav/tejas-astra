# Visual 41 · Lower intake divider

[Right before and after](review.html#Rlow/pair) · [Left under the opposite light](review.html#Lhigh/pair) · [Identify the visible surfaces](tip.html#R/low/blend) · [Blender copy](Tejas-Mk1-visual-r41.blend)

**The thin dark stroke on each lower divider has gone.** The wide shadow from the curved lip is still there. Compare the line close to the middle of the curl with the separate diagonal seam farther out on the body. The thin edge at the bottom and the slightly pointed end remain visible.

## What changed

The [previous intake study](../mac-visual-r39/review.md) left the foot of an old shading curve just in front of the newly shaped plate. [The centre display update](../mac-visual-r40/review.md) preserved that condition. From the low camera this read like a slit in the metal. The [original surface comparison](../mac-visual-r39/tip.html#R/low/blend) and the [new diagnostic](tip.html#R/low/blend) isolate what was showing.

The [Blender Python edit](../../flight/visual/r41/pass_art.py) moves four of nine control points on each of two curves. The placement follows the lower rows of the existing divider and tucks the end just inside it. These offsets are asset-space decisions. The selected file comes directly from 40. All mesh vertices, UVs, images, paint, lighting, eye positions, controls and actions were preserved. No manual mesh edit or live scene write was used.

## Evidence and limits

* **Read the light first.** Compare [right](review.html#Rlow/wipe) and [left](review.html#Llow/wipe) from below. Check [right](review.html#Rhigh/pair) and [left](review.html#Lhigh/pair) with light from above. A line that stays in the same place when the light moves is worth investigating.
* **Identify it.** In [the surface view](tip.html#L/low/id) pink identifies the shading strip. Move or tap to inspect the first surface. On 40 the camera rays encountered the old strip at 91 of 76,800 sampled positions per side. On 41 neither grid encountered it. Both lighting states use the same camera and therefore the same grid. This samples one local angle at half the linear render resolution. The test cannot detect every subpixel feature.
* **Pull back.** The [lower right](review.html#lowerR/pair), [lower left](review.html#lowerL/pair), [grazing pair](review.html#crossR/pair) and [both openings](review.html#both/pair) show little difference at wider angles. The lip and the opening keep their shape. All 14 saved pairs share their camera and lighting settings across the two versions. [Capture inventory](captures.json) · [Page checks](viewer-check.json) · [Surface page checks](tip-check.json).
* **Check against photographs.** [Port](review.html#meena/three), [starboard](review.html#v06/three) and [earlier head-on example](review.html#aw04/three) reuse the [39 camera estimates](../mac-visual-r39/poses.json). The optional photograph is cropped in the browser from the local reference directory. See the [sources, landmark fits and uncertainty](../mac-visual-r39/review.md#how-to-read-the-comparisons). These views support the larger opening and shoulder relationship only. Lighting, lens, local perspective and changes in installation preclude a measured section or an exact colour match.
* **Check the saved shape.** The [attachment check](root-check.json) sampled 40 evaluated vertices near each edited end between the inner and outer surfaces along local Y. All lay inside. The retained portions of the curves still overlap the plates. The test also checks the mouth, web joins, leading rim and opposing-side shapes. [Study](study.json) · [Reopen](reopen.json) · [Centre playback](display-check.json) · [Clean scrub](scrub-clean.json) · [Paired scrub](scrub-pair.json).

An independent reviewer confirmed the identity of 41, compared all four trace pairs plus the ten wider pairs and found no obvious new break, floating end or paint patch. The lower toe still reads a little angular. The upright detail behind the intake warning is much more distinct in some obliques than on the model. Its angle dependence needs checking before any finish change. No change to the accepted aircraft or export status follows from these stills.
