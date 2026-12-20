# 16 · Rear edges in motion

[Photo alignment](review.html#finR/1/three) · [Left side](review.html#finL/1/three) · [Keyed sweep](review.html#sweep/349) · [Combined challenge](review.html#combo/373) · [Blender study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r16/Tejas-Mk1-visual-r16.blend) · [Motion checklist](../../flight/MAC_MOTION.md)

**Scope.** The coordinator edited the selected [15](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r15/Tejas-Mk1-visual-r15.blend) directly with [Blender Python](../../flight/visual/r16/pass_art.py) in an offline background process. The work involved human-guided photo reading and coded mesh, curve and UV edits. There was no hand sculpting, regeneration from an old build or change to the live scene. The [reopened file](reopen.json) has 624 objects, the 32 inherited actions, 43 packed images and 673 frames. The [record](study.json) preserves the parent and accepted master hashes. The pilot eye, panel, displays, gear, tanks, animation keys and opening pose carry forward.

## Read the tail first

The [AFP right profile](https://www.scmp.com/week-asia/politics/article/3360123/why-india-turning-retired-jets-sustain-its-depleted-air-force) and [left profile](https://news.careers360.com/afcat-2025-registration-from-june-2-afcat-cdac-in-for-284-flying-ground-staff-posts) both show LA-5021. Their different backgrounds, views and brake positions help distinguish edges from shadows. [V01](https://www.youtube.com/watch?v=og2wUpurALo&t=214s) is a third view of the same serial. These sources support a wide upper rudder. The earlier panel was a steep wedge.

The [internal division](../../flight/visual/r16/fin_face.py) moved 0.166 model units aft at the bottom and 0.255 forward at the top. The trim, backing, UV placement and visual rotation axis follow it. The exterior boundary, crown and standing height were left alone. A first wider trial caught the fixed fin with the moving trim. I adjusted the internal lip and end trim before selecting this copy. The [older standing-height comparison](../mac-visual-r09/height.html) still shows a low-looking crown and possible stance error. Shifting the whole fin to fit a single crop would conflate posture, exposure above the body, perspective and shape.

| Approximate projection | Photo | 15 | 16 |
|---|---:|---:|---:|
| [Right](review.html#finR/1/three) · forward seam drift ÷ exposed height | 25% | 58% | 27% |
| Right · upper ÷ lower visible width | 84% | 39% | 90% |
| [Left](review.html#finL/1/three) · forward seam drift ÷ exposed height | 20% | 56% | 25% |
| Left · upper ÷ lower visible width | 92% | 38% | 92% |

Read the [grid picks](projections.json) with **Landmarks** on, then turn them off. These are rough image ratios. The cap shadow, step at the bottom and 382 × 296 left crop make a few percentage points of difference easy to introduce. Independent readings put drift around 21–27% and the width ratio around 81–90%. Neither set measures the real panel. The fin still reads shorter in both crops, the forward seam stronger and the small top projection flatter.

### Light at the tail

The [two pale strips](review.html#broadL/1/change) lay too far aft. I moved their centres and outlines forward by 0.205 model units, reprojected them onto the actual fixed skin and kept the same separation from the skin. Both remain fixed as the plates open. That amount is a visual choice. I kept the brake shape, marking, collar and opening keys.

| Approximate strip offset past the rear corner | Photo | 15 | 16 |
|---|---:|---:|---:|
| [M · LA-5018](review.html#M/337/three) · [Ministry of Defence](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5018%29_of_Squadron_18_Flying_Bullets.jpg) | −0.02 | +0.28 | −0.01 |
| [P · LA-5020](review.html#P/337/three) · [Ministry of Defence](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5020%29_of_SQ18_Flying_Bullets_during_Air_Force_Day_2021.jpg) | +0.11 | +0.40 | +0.12 |
| [V09 · right](review.html#V/1/three) · [Aviation Wall](https://www.youtube.com/watch?v=og2wUpurALo&t=39s) | +0.10 | +0.39 | +0.11 |

One unit is the projected lower edge. Positive is farther aft. [10's two-axis method](../mac-visual-r10/brakes/spacing.json) handles slanted edges. The V09 inset cuts off the front corner, so its two local pins use the detailed view and the ratio uses the wider grid. See the [new readings](projections.json) for corner sensitivity. The shape is curved and appears at different depths. Registration, parallax and hand picks are larger sources of uncertainty than the apparent last-digit agreement. The collar spacing, closed border, faint right print trace and simplified cavity still differ. The earlier [landing clip](https://www.youtube.com/shorts/7BURXIhxDmM) is shown at [19.4 s](review.html#A/601/three) and [21.4 s](review.html#B/601/three) against the keyed model at 601. The serial, actual limits and exact timing in that shot remain uncertain.

## Motion and limits

- [Straight rear film](views/sweep.mp4) and [raised quarter film](views/combo.mp4) each use 97 consecutive rendered frames at 24 fps, from 349 through 445. The [first](sweep.json) uses the actual keys. In the [second](combo.json) both brakes are held at the artist's +50° setting only for the test. During the first trial the render reapplied the closed keys. I rejected those pictures, [detached only the two keyed actions in memory](../../flight/visual/r16/review/challenge.py), checked the evaluated transforms around every render, and inspected the new images. No coupled action was saved. The rear-edge relationships are illustrative.
- Inspect [left at 373](review.html#riseL/373/change) and [right at 421](review.html#riseR/421/change) against the four backgrounds. At 397 the two fixed lower mask windows went from 198 and 194 samples below half coverage to zero. At the more exposed extreme the respective counts fell from 463 and 456 to 164 and 165. Some light remains. The opposite top corner shows a tradeoff, with 79 and 84 partially covered samples below half in place of 21 each. No completely clear pixel appeared in those upper windows. [Coverage](coverage.json) records screen pixels at one resolution and camera. These counts do not prove visual fidelity or physical closure.
- In the [underside](review.html#belowR/421) there is a fine daylight slit between panels and a dark leading seam. The [root and brake](review.html#rootLPlus/373) can overlap in projection. Review [both sides](review.html#rootRPlus/421) and the [view from above](review.html#upperPlus/397). The two separate moving panels on each side keep their existing geometry and local controls.
- The [fin check](edge-check.json) exercised 385 poses. The [brake check](motion-check.json) retested 218 poses and four challenges, including individual sides. Its decorative diagonal still meets the inner lining at the base. The [combined check](wing-check.json) sampled the four wing panels and rudder against the fixed surfaces, optional tanks, each other and brake groups at 620 poses. It included quarter frames, a temporary raised repeat, isolated movement and 32 endpoint combinations. It reported no surface crossings among those tested pairs. Internal joins, unsampled poses, whole-aircraft combinations, real timing and simulator behaviour remain open.
- [Camera records](captures.json) cover 147 study images. Both versions share the same cameras for 43 comparisons. World-space orthographic estimates reuse the earlier registrations. No photography is packed into the study or viewer. A local checkout without the private references still shows the renders. The [offline browser check](viewer-check.json) exercised all 104 views and both films at desktop and phone widths.

## Independent review

**Euclid passed the sampled visual study on 19 December 2026.** The independent reviewer checked the selected SHA-256 `25c2fb82710c707f4b2519e90227a8667f367064dd5f55e1cf92e1051b6621c9`, the corrected stress images and both movie manifests. The review covered all 97 frames per film at contact-sheet scale and larger key frames. He found the revised seam and strip placement closer to the opposite LA-5021 views and M, P and V09. Both opened sides and the wing and rudder combinations showed no obvious large conflict. The small foot line and speckling beneath the cap remain visible in close-up. Hidden clearance, the whole-aircraft review, P6 and DCS remain open.
