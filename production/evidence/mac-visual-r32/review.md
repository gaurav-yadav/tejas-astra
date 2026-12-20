# Mac visual 32 · Two canopy rims

[Open 32](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r32/Tejas-Mk1-visual-r32.blend) · [Compare LIMA](review.html#A2-0001/three/marks) · [Open canopy](review.html#W-0073/three/marks) · [From the seat](review.html#forward-0001/change) · [During the lift](review.html#hold-0049/wipe)

**Keep the finish for the next study.** The small dark row now follows the highlight above the inserts. The fixed forward frame has a finer outer row. The markings are deliberately subtle from the normal seated view. The open port edge still looks too solid under the raised end.

## Evidence and decisions

| Observation | Interpretation in the artwork | Limits |
| --- | --- | --- |
| [IAF, LIMA at 187 s](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s), [216 s](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) and [12 s](https://www.youtube.com/watch?v=osG6GuHuBPg&t=12s) show a dark repeated row high on the curve. | Rid the outer highlight of its unbroken plastic appearance. Darken the lower metal heads and retain the three glossy inserts. | These frames belong to a single sequence. The left side is mostly occluded and this aircraft appears to differ in probe fit. The little red shape on the right insert remains ambiguous and is omitted. |
| The [WAC photograph](https://pbs.twimg.com/media/F2BENK3aMAMLVd-?format=jpg&name=4096x4096) separates the raised edge, dark liner and marked windscreen strip. [LA-5014 footage at 340 s](https://www.youtube.com/watch?v=DehzNw_W7CA&t=340s) gives the opposite view. | Give the forward flange a separate, paler row. Keep the back of that part plain. The shoulder, lower fittings and reflections travel with the raised glass. | WAC serial unknown. Glare hides detail, and the rail, opening and short loop in the source remain simplified in this version. |

The [reference notes](../../flight/cockpit/RESEARCH.md#windscreen-and-canopy-rim-finish--20-december-2026) record the source picks. The review has five marked fits from four local images, nine seated angles, nine stages of travel and six exterior angles. Open a frame for the original render. References stay on the research machine. Other checkouts show the models and links to the public sources.

The LIMA poses use earlier offset perspective estimates. The WAC poses use the same photograph twice, once with a perspective estimate and once with parallel projection. The latter exaggerates the visual effects of a distant camera and is a sensitivity check. The estimates rely on frame and cockpit landmarks. They leave residuals at the top edge, leg of the windscreen and seat. [Cameras, source hashes and manual picks](captures.json) include the full frames. Each photograph and render has separate marker positions. Only the two versions of the model share the same projection and lighting within a pair.

## Making and checking the copy

I applied the [Blender Python edit](../../flight/visual/r32/pass_art.py) to the saved [31 aircraft](../mac-visual-r31/study.json). The coordinator chose the spacing, strength and viewer landmarks by eye. All edits were scripted in a background process. The working aircraft and earlier copies remain intact.

- The [study](study.json) and [reopen](reopen.json) identify 634 objects, 48 packed images and 32 actions. The moving curve uses its evaluated coordinates. The fixed mesh has a new arc map, with plain paint retained on the generated back and edges. One 2048 × 128 packed mask controls pigment and light relief. The 38 and 46 repetitions are choices in the artwork. Real count, placement, shape and material are unknown.
- [Material and surface checks](bow-check.json) verify that the mask is used twice and the two surfaces retain the appropriate assignments. The shape and action records match 31. [Canopy checks](canopy-check.json) cover 248 sampled poses. No crossing was found among the tested moving and fixed surfaces. Intentional joins within the assembly and the appearance of a continuous seal need separate visual judgement.
- [Display playback](display-check.json), [gear](surface-check.json), [tanks](tank-check.json), [steering](link-check.json), [front joins](join-check.json), [main supports](brace-check.json), [air brakes](motion-check.json), [paint](paint-check.json), [wing and rudder](wing-check.json), [combined cases](mixed-check.json) and both [clean](scrub-clean.json) and [paired](scrub-pair.json) timeline checks completed. Those checks establish continuity of selected data and poses. They cannot establish visual fidelity.

## Independent review

Euclid passed the finish on the actual 32 stills. All 29 pairs, the local photos and the five marked fits were inspected. The reviewer checked all 58 packaged hashes, six original renders and the saved file against its reopening record. No new visible reversal or clipping was found in these views. The repeats look more regular and somewhat stronger than in the photos. The open end is too solid in both WAC views. An ambiguous liner pin in the parallel projection was moved inward and the perspective pick checked at the same time. [Viewer checks](viewer-check.json) cover both desktop and phone widths.

The saved file remains a Blender visual study. The eye, reflection strength, action timing and fit are provisional. The material graph, curve UVs, layered maps, clipping and drive of both views still need a Windows DCS test. The accepted exterior remains P5-r04.

## Inside and outside in motion

[Play both views](travel.html#25/all/forward) · [Look up from the seat](travel.html#49/seat/forward) · [Exterior, raised](travel.html#73/outside/forward) · [Reverse playback](travel.html#145/all/reverse)

The two views come from **32**, before the next study of the moving port edge. They share a frame number in a single video. The seated camera on the left looks 32° right and 20° up relative to the aircraft with an estimated 102° horizontal view. The exterior on the right is a parallel projection from starboard. The two environments and reflections differ. The player can enlarge either half independently. For the lettering and the fine repeated marks, use the linked lossless stills.

| Artist timeline | Look for |
| --- | --- |
| [25–49](travel.html#25/all/forward) | The narrow shoulder and the inserts lift together while the windscreen remains fixed. The centre insert catches the sky. |
| [50–73](travel.html#50/all/forward) | The trace moves across the upper field of view. The pale reflections on the inserts and the bright reflected band on the glass are especially apparent here. |
| [73–97](travel.html#73/all/forward) | Both views hold. The broad port return in this earlier copy can be seen over the seat. |
| [98–145](travel.html#98/all/forward) | The moving rim passes back over the screen. The far junction stays partly hidden. A visual return leaves the real seal and operating limit unknown. |

The [frame record](film-frames.json) identifies 121 renders at 1088 × 612 from each camera, inclusive of frames 25 and 145. Each [movie](film.json) is 2176 × 612 at 24 fps. Both directions are assembled from the same original images. There is no interpolated motion. The [decode comparison](decode.json) checked the time stamps and compared both tiles in both encodes with the original frames at half size. The [offline test](travel-check.json) checked the two focus choices, 20 seeks and both ends, as well as labels at 390 and 1470 pixels. Both playback directions reported zero dropped frames on the test browser. Actual playback depends on the machine.

**Independent motion review.** Euclid passed the change after reading all seven paired sheets and checking the original pairs at 25, 35, 39, 48, 49, 60, 73, 97, 109, 121, 133 and 145. The source records and 24 original hashes matched, as did both MP4 hashes. The reviewer found no definite loss of surface or discontinuity in those images. Reflection changes make individual points hard to follow. The reviewer used the sheets and original images. The coordinator ran the separate encoded playback and decoder tests. Fleeting flicker, hidden contacts and the opposite exterior angle remain outside this paired verdict. Earlier [opposite-side movement](../mac-visual-r12/review.html#motion/A/25) uses a different aircraft revision.
