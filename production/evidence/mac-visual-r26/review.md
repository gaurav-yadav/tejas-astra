# Mac visual 26 · Upper-right display

[Open the aircraft](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r26/Tejas-Mk1-visual-r26.blend) · [Compare the faces](review.html#face/change) · [Play all three cards](cards.html#373) · [Inspect the forward view](review.html#forward/26) · [Mac motion](../../flight/MAC_MOTION.md)

**Use the quieter test card.** The two larger numbers now sit beside slim pointers on dark glass. The earlier drawing repeated both numbers, filled two bright bars and added a third segmented bar. Removing the repeated information gives the three main displays more visual emphasis. At wide angles the scale marks, pointers and small captions are harder to pick out. Use the [panel](review.html#panel/change) and [actual-size source cards](cards.html#373) to judge that tradeoff.

## Evidence and limits

| Source | What it supports |
| --- | --- |
| [Indian Air Force, LIMA at 03:07.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) · [Comparison](review.html#A2/pair/marks) | The upper square sits under the right shoulder above the main bezel. The upper and lower screens both appear very dark against the sunlit panel. |
| [Same recording at 03:36](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) · [Comparison](review.html#A3/pair/marks) | A second lighting condition in the same sortie. The face remains quiet. A small bright circle is ambiguous. |
| [Frontlines at 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) · [Comparison](review.html#front/pair/marks) | In this earlier published footage the central keypad obscures most of the upper face. Some pale green detail is visible on dark glass. The model shows more of the face. |

These views support a relative difference in visual weight. Sunlight, exposure, reflected light, display refresh and camera angle all affect the imagery. The installed 2019 LIMA aircraft is the preferred single-seat source here. I cannot confirm the later FOC fit from this footage. The page, type, colours, unit positions, values and timing remain original synthetic art. See the [research notes](../../flight/cockpit/RESEARCH.md) and [connection plan](../../flight/cockpit/CONNECTIONS.md).

## What changed in the aircraft

I chose the layout and visual weighting manually and wrote the [drawing](../../flight/visual/r26/review/art.js) in JavaScript. A local offline pass drew 235 samples from the existing time series and packed 84 distinct upper-right images into the previous 10-column grid. The [Blender Python edit](../../flight/visual/r26/pass_art.py) began with [the saved 25](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r25/Tejas-Mk1-visual-r25.blend). It replaced one packed sheet and adjusted the base colour and emission of its dedicated material. The upper-left face, three main displays, side strips, static menu, seat, glare shield, exterior and all motion keys are unchanged. No manual mesh edits or live scene changes were made.

The [study](study.json) and [reopen record](reopen.json) cover 627 objects, 45 packed images and 32 actions. The [display check](display-check.json) compared all seven image selections through 673 frames and eight shuffled reads. It checked the revised slot against the original at every sample. The [leg check](link-check.json) repeated the visual leg and indication comparison. The synthetic fixture holds values between sample times. No aircraft data or simulated flight behaviour is implied.

### What the player shows

The [card player](cards.html#373) reads the same bytes as the [25](cards/packed-25.json) and [26](cards/packed-26.json) image sheets. It compares the two upper designs with the identical lower-right image in both files. These are the drawings before lighting. For a view of the surfaces in Blender use the [daylight](review.html#face/change) or [dim](review.html#dim/change) pair. The [frame table](atlas-check.json) checks the sample times, rounded values and all three tile schedules. The [browser exercise](cards-check.json) runs forward and backward, verifies the rectangles used to draw each image, then tests playback and direct links at two widths. It does not read numbers from rendered pixels.

## Camera correction and review

I found a naming collision in the older [24 camera record](../mac-visual-r24/captures.json). The angle called **high** chose an exterior orthographic camera. Disregard that one view when judging the earlier elevated sightline. I preserved the old evidence. The same error in the first 26 comparison led me to render a new [higher-eye pair](review.html#high/change) with an explicit perspective camera, a 66° horizontal field, 33° down and a 0.048 model-unit rise. These are test choices. The [camera record](captures.json) now checks perspective on all 20 pairs. Each photo has its own manual landmarks and crop. Perspective, eye position, distortion and depth differ.

The [viewer exercise](viewer-check.json) covers both widths, the three photo crops, pins, full frames and all 20 wipes. The [canopy](canopy-check.json), [brakes](motion-check.json), [rear surfaces](wing-check.json), [gear](surface-check.json) and [two-tank check](tank-check.json) were repeated on 26. No new sampled crossing was reported within their tested sets. The [long combined study](../mac-combined-21/poses.md) starts with 21. It cannot establish how the new upper face reads in motion.

## Independent review

Euclid checked the 20 preliminary pairs and all three source crops, then confirmed the parent, packed artwork, model and render hashes. The larger numbers and darker surrounds passed the sample review. The smaller scales and pointers lose contrast from wide, offset and dim views. The review establishes no authentic aircraft page or brightness. The initial set included the incorrectly named high view described above.

The reviewer then inspected the two replacement high renders against the normal panel. Both camera records and the original and packed image hashes matched. The two numbers remained discernible at full resolution in the corrected higher-eye view. Fine scales remain difficult at reduced sizes. The second check completed by 02:22 IST. Final legibility in the intended DCS view still needs simulator testing.

## Repeating the checks

Use [render.mjs](../../flight/visual/r26/review/render.mjs) with the offline drawing lab, then [pack.py](../../flight/visual/r26/review/pack.py) for the texture sheet. [compare.py](../../flight/visual/r26/review/compare.py) prepares the separate rendered comparisons. Both scripts were initially filed as pack.py. I restored the texture packer from its generation steps and gave the comparison script its own name. The files now match the recorded [drawing](manifest.json) and [comparison](captures.json) hashes. I repeated the [display test](../../flight/visual/r26/review/display.py) on the saved 26 and compared its full result with the archived [record](display-check.json). They matched. The stored aircraft and renders were untouched.
