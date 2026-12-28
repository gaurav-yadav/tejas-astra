# 44 · The outer wing in motion

[Moving edge comparison](review.html#highR/pair) · [Starboard reference](review.html#bankR/three/marks) · [Port reference](review.html#bankL/three/marks) · [Blender copy](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r44/Tejas-Mk1-visual-r44.blend) · [Previous](../mac-visual-r43/review.md)

[Play the matched wingtip comparison](tips.html) · [Forward](forward.mp4) · [Reverse](reverse.mp4) · [Frame 410](stills/0410.webp) · [Decode check](decode.json)

Compare r43 on the left with r44 on the right. Watch the starboard edge from above and the port edge from below through frames 349–445. Pause at 410 to see where the fixed sliver used to extend below the moving edge. This is an archived Blender comparison. For the current aircraft, use the [V80 review](../mk1-exterior/log/V80.md).

## Why this changed

The [36 flight study](../mac-flight-36/opening.md) showed a narrow stationary projection when the outer edge moved. It persisted through [43](../mac-visual-r43/study.json). Near the tip, a thin part of the fixed wing extended all the way to the aft corner and the moving edge stopped inboard of it. A narrow bevel followed that extension. The earlier coloured lenses also looked like tiny slivers rather than broad panels wrapping the leading corner.

The selected I trial came directly from the saved 43. I edited the existing sections and motion frames with Blender Python in background mode. There were no hand edits in the live scene. The [script](../../flight/visual/r44/pass_art.py) records the visual choices in model coordinates.

- **Fixed wing.** Six outboard sections per side now turn into a short rounded front corner and a compact return at the aft joint. The cap follows the new end ring. The nominal mesh span is still 8.20 in the artwork. This is the span of the two base wing meshes, excluding trim.
- **Moving edge.** The last four sections per side reach 4.099 from the centre in the neutral pose, previously 4.043. The neutral joint is straighter. The small edge return follows that joint. The two rotation frames now follow the revised seams. The stored actions, time markers and controller keys are unchanged. Their motion in space changes with the frames. Compare [349](review.html#highR349/wipe), [373](review.html#highR373/wipe) and [421](review.html#highR/wipe).
- **Colour.** Tapered dark green right and red left surfaces now run around the leading corners. Each has a pale rim and a darker inner edge. The old leading lines end short of the glass. The existing wing and moving surface retain their texture coordinates. Only the two replacement lens meshes have new UVs. These are static colours. Highlights come from the lighting.

## Reading the photographs

[Crop locations, sources and identification limits](../../../References/Finish-19/README.md#wingtip-landmarks--20-december-2026) · [Bank camera](../mac-visual-r10/v10/day-bank.json) · [Frontal fit](../mac-visual-r37/front-poses.json) · [Capture script](../../flight/visual/r44/review/angles.py)

The [full banked frame](review.html#bank/three) uses the original 4096 × 2731 MoD upload of LA-5018. Check the residual mismatch at both ends. Each local crop keeps the same orthographic rotation and scale but centres the same **nominal** aft corner in 43 and 44 on a rough photo pick. The unshifted projection minus the photo pick was (+44.5, +46.0) pixels at the right tip and (+3.5, −41.8) at the left. A local match cannot validate span, wing sweep or depth. The photo shows a sharp triangular dark green area and a red area, thin bright edges and a dark break. The exact outline, paint, highlight and thickness remain approximate.

The [higher frontal photo](review.html#aw/three) is from an earlier aircraft with 04 visible on the door. The camera fit uses several outboard points. Its [right](review.html#awR/three/marks) and [left](review.html#awL/three/marks) crops are useful for the colour wrap and dark joint. The fit cannot independently establish the wing extent. Apparent thickness depends on camera position, glare, shadows and the airframe. Separate hand-placed markers identify each visible feature on each image. Local photos stay out of the published files.

## Checks and reservations

An independent reviewer inspected all 31 matched pairs, including both sides, upper and lower views, motion extremes, the wider aircraft and the four local crops. The old projection is much less conspicuous. No clear penetration appeared in the sampled views. The red has a brighter, smoother highlight than in the photo. The green face remains rounder at the tip. [End views](review.html#edgeL/pair) expose a short grey piece and a sharp dark step beside the pale rim. The neutral arrangement is an estimate. Watch that corner in motion. Repeat the colour check in the intended renderer before committing a finish.

The [wingtip check](tip-check.json) compares source points to 43 at neutral, including the unedited portions. Each side changed 96 wing points and 16 moving edge points. Each cap's 17 centreline points follow the wing. At 385 quarter-frame samples from 349 to 445 per side, the evaluated moving edge registered no triangle overlaps with the wing, cap, lens, return or two leading lines. The trim and lenses intentionally overlap their supporting skin. Three open bevel curves per side retain their split end caps and touching triangles. These tests neither determine a minimum gap nor prove temporal stability, visual fidelity or real motion.

[Study](study.json) · [Reopen](reopen.json) · [Paired images and cameras](captures.json) · [Viewer](viewer-check.json) · [Motion](motion-check.json) · [Wing and fin](wing-check.json) · [Gear](surface-check.json) · [Combinations](mixed-check.json) · [Clean](scrub-clean.json) · [With tanks](scrub-pair.json) · [Canopy](canopy-check.json) · [Display cards](display-check.json)

The viewer uses 62 lossless renders, 1056 pixels wide at nine samples. Each pair has identical camera, light and frame records, with RGB checked against the source renders. The flight film of 36 keeps its earlier tips. The 44 comparisons above are separate stills. The accepted P5-r04, previous copies, review stages and Windows work remain unchanged.
