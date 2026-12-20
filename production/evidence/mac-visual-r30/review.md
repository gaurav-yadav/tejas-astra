# 30 · Short joins on the underside

[Compare 29 and 30](review.html#detail-0337/change) · [Wipe](review.html#detail-0337/wipe) · [Whole underside](review.html#plan-0337/change) · [Blender file](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r30/Tejas-Mk1-visual-r30.blend) · [Motion overview](../../flight/MAC_MOTION.md)

The paired lines either side of the short centre split are thinner. The change is clear in [close view](review.html#under-0337/change) and subtle on the [whole aircraft](review.html#plan-0337/change). The older seam down the centre and the transverse join are unchanged. In particular, the long centre seam still has small interruptions. The lower edges and dark interior are easiest to see during the [fold](review.html#edgeL-0309/change) and [return](review.html#edgeR-0497/change).

## Why change a detail that passed the wide check?

The first [28 review](../mac-visual-r28/review.md#independent-review) flagged two short divisions as much heavier than nearby edges. Wider views cleared the original hold. They still drew attention in the detail view. The previous [29 study](../mac-visual-r29/review.md) changed the cockpit only. This pass tests whether an adjustment to just the edges improves the close view without making the moving surfaces intersect.

The [28 photo comparison](../mac-visual-r28/review.html#runL/three/marks) supports the shorter visible face behind the upright. It cannot determine the split on the hidden underside or the width of a closed gap. Treat the short return, its shape in flight and the seam spacing as artist estimates. This is a **model-to-model comparison**. There is no measured Tejas dimension for either gap here.

## What changed

The coordinator made [targeted edits with Blender Python](../../flight/visual/r30/pass_art.py) on a new copy of 29. The outer edge and two adjacent loops moved on each shallow return and matching fixed shoulder. The new positions follow the surface between the old lips. The transverse separation on the closed model falls from 0.012 to 0.004 scene units at the join. The outer boundary, centre gap, pivots, timing, tyres, cockpit and optional tank state remain as before. The cockpit remains empty.

[Change record](study.json) · [Reopened file](reopen.json) · [Camera and render hashes](captures.json) · [Browser checks](viewer-check.json). The direct child has four changed meshes, 634 scene objects, 32 actions and 46 packed images. No new maps, controllers or parts. The coordinator made the comparison and selected the trial by eye. The accepted root aircraft was never opened for editing.

## Visual and motion evidence

- Compare [left grazing](review.html#joinedLRake-0337/change) and [right grazing](review.html#joinedRRake-0337/change) at the same stowed frame. Two initial camera aliases resolved to interior views. Those files were excluded. All 12 published pairs use matched exterior orthographic cameras and the same light and pose within each pair. The 24 WebP images preserve the original render pixels. Both desktop and phone checks exercised 48 layouts each.
- Follow the near lip at [1](review.html#edgeL-0001/change), [289](review.html#edgeR-0289/change), [309](review.html#edgeL-0309/change), [324](review.html#edgeL-0324/change), [482](review.html#edgeR-0482/change) and [497](review.html#edgeR-0497/change). The opposing angles help separate the short panels from the upright. The recesses and their shadows remain visible. These samples do not establish continuous visual clearance.
- [Quarter-frame edge check](join-check.json) and [its scope](../../flight/visual/r30/review/edge.py) cover 772 poses on 30. At each pose the adjusted strips are checked against one another, their corresponding shoulders, both forward faces and the visible diagonal. No intersecting triangles were reported in 6,948 group comparisons. The reported edge distances sample evaluated vertices. They are neither global minima nor real clearances.
- [Clean](surface-check.json) and [tank pair](tank-check.json) cover 491 poses each across gear, doors, support motion and neighbours. [Diagonal](brace-check.json), [wheel turn and gear indication](link-check.json), [canopy](canopy-check.json), [air brakes](motion-check.json), [rudder and wing](wing-check.json), [combined poses](mixed-check.json), [display playback](display-check.json) and [right paint](paint-check.json) were repeated on the current file. The [clean scrub](scrub-clean.json) and [paired scrub](scrub-pair.json) compare the evaluated poses in both frame orders. Small positional differences, internal overlaps and hidden areas can escape these tests.

## Independent review

The reviewer verified the selected Blender digest and all 24 corresponding render hashes. They preferred the finer divisions in both close views and the two grazing views. The difference is subtle at normal distance. They saw no new conflict in the six moving and parked samples. The darker spaces at intermediate poses remain in both versions. This decision concerns the seam treatment only. Preserve the [29 cockpit review](../mac-visual-r29/review.html#rim/three/marks), [28 side profiles](../mac-visual-r28/review.html#runR/three/marks) and separate moving evidence when judging the rest of the aircraft.
