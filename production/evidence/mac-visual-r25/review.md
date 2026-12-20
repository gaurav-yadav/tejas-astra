# Mac visual 25 · Exhaust finish

[Open the saved aircraft](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r25/Tejas-Mk1-visual-r25.blend) · [Three-way comparison](review.html#P-0337/three) · [Lighting wipe](review.html#grazeR-0349/wipe) · [Cockpit](../mac-visual-r24/review.html#upper/24) · [Motion notes](../../flight/MAC_MOTION.md)

**Keep the two local finishes.** Starting from [24](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r24/Tejas-Mk1-visual-r24.blend), I made the thin rear edge a little brighter and the adjoining forward band less reflective. The two surfaces are easier to separate near the exhaust. The change is slight at the scale of the [whole aircraft](review.html#landL-0601/change). The brake doors, skin markings, exhaust shape and petal finish keep their previous positions and appearance.

## What I could see

| Matched crop | Visual evidence and limits |
| --- | --- |
| [LA-5020](review.html#P-0337/three) · [Air Force Day](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5020%29_of_SQ18_Flying_Bullets_during_Air_Force_Day_2021.jpg) | A pale edge and a much darker forward return separate the petals from the skin. The model leaves a larger painted margin near the red marking. |
| [Video](review.html#V-0001/three) · [Aviation Wall at 00:39](https://www.youtube.com/watch?v=og2wUpurALo&t=39s) | The two bands read separately in soft light. The footage is cool and blurry with uncertain exposure and aircraft identity. |
| [LA-5021 right](review.html#R-0601/three) · [press image](https://www.scmp.com/week-asia/politics/article/3360123/why-india-turning-retired-jets-sustain-its-depleted-air-force) | The bright sliver appears next to the deployed brake. The band in the model still looks wider. The chute and the carried load in this photo are outside this study. |
| [LA-5021 left](review.html#L-0001/three) · [press image](https://news.careers360.com/afcat-2025-registration-from-june-2-afcat-cdac-in-for-284-flying-ground-staff-posts) | Small check from the opposite side. The edge is only a few pixels wide and the brake is shut. |
| [LA-5018 left](review.html#M-0337/three) · [Squadron 18](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5018%29_of_Squadron_18_Flying_Bullets.jpg) | The same area in deep shade looks much darker. Exact colour, roughness and width cannot be read reliably here. |

The [cameras](captures.json) reuse the earlier approximate [brake projections](../mac-visual-r23/captures.json). I reframed each crop and checked its aspect ratio. The reference fits use an orthographic approximation. Perspective, aircraft finish, individual configuration, pose and the studio sky all affect the comparison. The five original images remain local. The viewer links to their sources if the originals are missing.

## How I made and checked it

I chose the finishes and camera crops by eye. [Blender Python](../../flight/visual/r25/pass_art.py) copied the materials for the collar and edge before changing their colour, roughness range and metal response. I left the originals on the shared rim. These are art choices, with no measured material values. There were no hand edits to the mesh, texture sheets, keys or scene lighting.

The [study](study.json), [reopen record](reopen.json) and [material comparison](finish-check.json) track the saved copy. Only two object material assignments changed. The original shader connections, 45 packed images and 32 actions survive. A [browser check](viewer-check.json) exercised 14 paired angles, five local comparison crops and every wipe at desktop and phone widths.

- The [brakes](motion-check.json) cover 218 timeline poses and four temporary combinations. The [combined rear check](wing-check.json) covers 620 poses.
- The [canopy](canopy-check.json) covers 248 samples. [Gear surfaces](surface-check.json) and the [two-tank repeat](tank-check.json) cover 491 poses each.
- [Display selection](display-check.json) and the [visible leg indications](link-check.json) agree across 673 frames of synthetic test data.

These checks exercise selected parts, sample times and known game-art overlaps. Hidden motion, contact between samples, exact aircraft appearance and simulator behaviour remain open. The full-length combined recordings are from [21](../mac-combined-21/poses.md).

## Independent review

Euclid reviewed all 14 pairs on both sides, the five local crops, parent and selected hashes and all 28 packed images. The separation improved in daylight and the raised panels retained their appearance. The edge becomes bright and uniform in [right grazing light](review.html#grazeR-0349/change) and the [video comparison](review.html#V-0001/change). Keep that as a minor concern. This was a still review, completed by 02:01 IST on 20 December.
