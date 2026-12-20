# Tejas Mk1 · Intake shoulders

[Saved 39](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r39/Tejas-Mk1-visual-r39.blend) · [Port](review.html#meena/three/marks) · [Starboard](review.html#taxi/three/marks) · [V08](review.html#v08/three/marks) · [Head on](review.html#both/change) · [Low join](tip.html#R/low/blend)

**Retain the lower, narrower opening on both sides. Correct the exposed shading strip in a following copy.** There is now a continuous band under the wing before the skin rolls into the intake. It reads more clearly in oblique views. The photographs still suggest more separation than this model shows. I kept the wing outline and body vent in place.

## How to read the comparisons

Open [the port match](review.html#meena/three/marks) and follow the three points downwards. The tips of the short lines identify the first two landmarks. Use Full frame to see the residual camera drift at the canopy, tail and nose. Try Wipe on the close crop to isolate the shape change. The [profile](review.html#v08/three/marks) and [forward quarter](review.html#v07/three/marks) use three separate visual landmarks. The [left](review.html#crossL/change) and [right](review.html#crossR/change) grazing views and [top view](review.html#top/change) are additional inspection angles.

* **Port.** The [07:30 view](https://www.youtube.com/watch?v=DehzNw_W7CA&t=450s) and [06:30 detail](https://www.youtube.com/watch?v=DehzNw_W7CA&t=390s) come from the same Ankit Meena sequence associated with LA-5014. The [Ministry of Defence release](https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=1797867&lang=2&reg=48) identifies the Singapore display type as Mk-I. Its [photograph](https://static.pib.gov.in/WriteReadData/userfiles/image/Photo%283%29ANBY.jpeg) offers another port angle but the mouth is small. Tank configurations and probe fit differ. [Source record](../../../References/Intakes-20/README.md).
* **Starboard.** The [14 s](https://www.youtube.com/watch?v=og2wUpurALo&t=14s), [25 s](https://www.youtube.com/watch?v=og2wUpurALo&t=25s), [30 s](https://www.youtube.com/watch?v=og2wUpurALo&t=30s) and [34 s](https://www.youtube.com/watch?v=og2wUpurALo&t=34s) Aviation Wall frames give several views from one sequence, apparently LA-5021. The [earlier aircraft](https://www.youtube.com/watch?v=4ss01xKvDYQ&t=15s), apparently LA-5004, has a different fit. [Parked LA-5022](https://commons.wikimedia.org/wiki/File:Air_Marshal_AP_SIngh_posing_with_HAL_Tejas_%28LA5022%29_of_18_squadron_during_Ex_Tarangshakti_2024.jpg) has the canopy raised and some obscured landmarks. See [37](../mac-visual-r37/review.md) for the preceding divider study.
* **Panel behind the lettering.** The dark upright mark on the warning triangle narrows as the view turns towards the side. A grey rectangle and continuous yellow artwork are visible at 34 s. The earlier and later examples support a panel boundary. A solid black stripe would be misleading in profile. Position and contrast are still open in this copy.

## Apparent proportions

The [camera estimates](poses.json) use the body, canopy, insignia and other external cues. The intake, divider and wing root were excluded from the fit. The six obliques are perspective matches. For V07 and V08, [the existing estimate](../P5-r04/registration.json) is a parallel projection, extended here to show the whole photograph. Distortion, focal length, equipment, ground attitude, crop and lighting remain uncertain.

Each number below is a dimensionless **image ratio**. Divide the vertical distance from the visible wing underside to the upper lip by the apparent height between upper and lower lip. Photo points are manual estimates. Model points use a projected vertical through the crown of the forward rim, with a ray to locate the wing. The old and new rims each get their own column. The test in 37 picked the bright inner edge manually, so its model figures are not directly comparable. Rounding to hundredths helps compare these samples. It says nothing about measurement accuracy.

| View | Photo estimate | 38 | 39 | Main uncertainty |
| --- | ---: | ---: | ---: | --- |
| Port approach | 0.30 | 0.05 | 0.20 | Crown fades under wing shadow |
| Singapore | 0.34 | 0.04 | 0.20 | Small source and different tanks |
| Taxi 25 s | 0.38 | 0.04 | 0.20 | Shadow boundary and scale |
| Taxi 14 s | 0.38 | 0.06 | 0.20 | Bright divider and shallow angle |
| Earlier aircraft | 0.31 | 0.08 | 0.20 | Oblique light and equipment |
| Parked LA-5022 | 0.43 | 0.01 | 0.19 | Low viewpoint and small photographed lip |

[38 ray samples](band-38.json) · [39 ray samples](band-39.json) · [Photo picks and paired renders](captures.json) · [Projection method](../../flight/visual/r39/review/band.py)

A [higher](review.html#up/change) or [lower](review.html#down/change) port camera with a two-degree displacement and the other terms refitted gives a similar revised ratio. Both worsen the fit of the surrounding landmarks, from about 11 to 36 source pixels RMS. The model appears too full outboard in that comparison. The foot is now close to the photographed belly. Pushing the whole intake further down to force a ratio would spoil that relationship. Check the upper arc separately before making another change. These views supply no surveyed local dimensions.

## What changed

The [edit script](../../flight/visual/r39/pass_art.py) worked on [38](../mac-visual-r38/study.json) in background Blender. I chose contours and registered sources manually. All geometry and UV edits were made in code. A separate arched filler obscured the lettering or looked stuck on. An extended dark return showed as a triangular patch from below. Neither alternative was retained.

* Reshaped the existing front cheek rings, rolled the rim more tightly, narrowed the opening and lowered its crown and floor. Kept the rim and mouth attached along both joining rings. Repositioned the dark backing and inset. The skin tapers back into its previous shape.
* Adjusted the divider contacts, foot and the four small cross marks on each side. Matched 13 pairs of inherited points of slightly different lateral widths on the front rings. Existing aft cutouts stay intact.
* Remapped the original warning layer on each cheek so that the upper letters follow the new contour. The wing, fuselage, body grilles, underlying artwork, other UV layers, display cards, poses, camera, keys and packed assets carry over. All offsets are art choices.

## Review and residual defect

An independent reviewer inspected all 35 matched render pairs at reduced scale, enlarged the fitted, side and underside views and checked the photographs. The saved digest and all 70 PNG records matched. The revised upper band reads better on both sides. No reversed text or obvious broken warning was found. The reviewer flagged a short dark slash near each lower join. Cross marks still read strongly in some low angles.

[Switch the light and inspect the surfaces](tip.html#R/low/blend). The thin dark line remains visible with both light directions. On each side, 91 of 76,800 local rays first meet the shading strip in 39, compared with zero in 38. The adjacent rays meet the divider. None of these sampled rays escapes the local assembly. The test identifies a strip crossing the visible plate, with no evidence of an open hole at this sampling density. It cannot exclude sub-grid cracks. A first diagnostic from the distant camera encountered the hidden review ground. The retained [local trace](../../flight/visual/r39/review/trace.py) starts 1.8 artwork units from the focus, along the same parallel rays. Move only the recessed strip in the next exterior study.

## Saved-copy checks

[Study](study.json) · [Reopen](reopen.json) · [Rim and attachments](root-check.json) · [Viewer](viewer-check.json) · [Local surface viewer](tip-check.json)

The reopened copy has 639 objects, 48 packed images and 32 actions over 673 frames. [The paired join checks](../../flight/visual/r39/review/joins.py) cover both lips, first eight cheek rings and immediate neighbours. The former mouth contact with the rear shadow patch cleared. The checked crosspieces meet both target surfaces. Intentional joins involve local overlap. The dark strip illustrates why these checks alone do not judge appearance.

The [displays](display-check.json), [upper paint](paint-check.json), [linkage](link-check.json), [door edges](join-check.json), [supports](brace-check.json), [canopy](canopy-check.json), [brakes](motion-check.json), [wing](wing-check.json), [mixed poses](mixed-check.json), [clean](surface-check.json) and [paired](tank-check.json) surfaces passed the repeated checks. The saved copy also completed integer scrubs in both directions [clean](scrub-clean.json) and [with tanks](scrub-pair.json). The four-camera moving review is on 36 and predates these intakes. No DCS test or export was performed.
