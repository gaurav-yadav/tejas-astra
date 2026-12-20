# Mac visual 14 · Gear, roll and return

[Retract](review.html#downR/289) · [Extend](review.html#downL/517) · [Near closure](review.html#wellR306) · [Port tread](review.html#apronL/601) · [Tank pair](review.html#detail/floorPair/289) · [Blender file](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r14/Tejas-Mk1-visual-r14.blend)

**Decision for the Mac study.** Retain the front group, the main-wheel sizes and the established endpoint poses. The revision narrows a conspicuous dark slit around the marked main covers as they come home. It also makes the wheel roll and return of the lamps visible. The gap still opens during transit. The same frame at rest looks unchanged. The test surface appears in review captures only.

## What to watch

| Review | What it shows | What remains uncertain |
|---|---|---|
| [Departure](review.html#T99) · [arrival](review.html#L495) | Six takeoff and five approach frames paired with separate-camera renders. Mint marks the nose and nozzle. Warm rings are independent estimates of visible wheel centres. | Zoom, perspective, bank, load, exact moment and aircraft identity. Wheel picks do not enter the camera solution. |
| [Frame 306](review.html#wellR306) · [opposite side](review.html#wellL306) · [return at 500](review.html#wellR500) | The separate flap and marked leg cover are closer to the fuselage for the same in-between frame. The cover marked 97 stays attached to the leg. | The black seam remains visible while the surfaces are travelling. A hidden hinge or seal cannot be read from these views. |
| [Forward wells](review.html#detail/frontWell/289) · [nose roll](review.html#rollerL/181) | Two tyres turn within the moving carrier. The nose group still folds forward and up. Main wheels tuck aft, in and up. | No change to the established nose geometry, precise timing or tyre dimensions. |
| [Ground line](review.html#detail/ground/601) · [starboard](review.html#spin/601) · [port](review.html#apronL/601) | Sidewall dots, rotating hubs, separate supports and a moving test surface in the port close view. The dark material makes spin subtle at a distance. | The studio strip follows main-wheel rotation only. The smaller front-wheel rate is an approximation. No independent displacement, speed, tyre loading or touchdown model. |
| [Underneath](review.html#detail/floorPair/289) · [rear](review.html#detail/rearFloorPair/517) | The doors stay between the two optional tanks. Compare the less conclusive [right side](review.html#detail/underRPair/517). | Both tanks are shown only in marked captures. The saved file opens clean. |

## Evidence and limits

- The [Franklin departure](https://www.youtube.com/watch?v=4y6Wn_BEPbA&t=7s) shows LA-5019 earlier in the sequence. The description uses SP-23. Keep the two identifiers separate. In the first three [PF views](../../../References/Gear-17/README.md) one projected main centre sits about 20–25 pixels farther right in the art on the 860 × 356 comparison grid. The more distant wheel is closer in horizontal projection. In the 9.0 s sample both mains also hang about 13–14 pixels lower. Separation is sensitive to the span estimate, foreshortening and animation phase. The reference silhouettes differ in load. Reducing both tyre diameters would not correct a centre-position disagreement.
- The [FlyOne404 LIMA sequence](https://www.youtube.com/watch?v=ZffbHuBxDnM&t=491s) supports the broad emerging silhouettes. The 8:15 and 8:15.5 crops are 240 × 144. The model nose pair sits roughly 5–6 source pixels lower at these selected poses. At 8:18 one main sits about 12 pixels farther left on a 416 × 230 crop. The upper landmarks can miss by comparable amounts. Lens, airframe and recording speed remain uncertain. Additional [LIMA and Dubai frames](../../../References/Motion-19/README.md#gear-extension) support the broad change in appearance. No exact leg order is inferred.
- Each [camera](../../flight/visual/r14/review/landmarks.py) uses an approximate orthographic fit to the fixed aircraft. Departure uses the tip-to-nozzle vector and apparent span. Approach adds the fin, far wing and canopy. The links pair similar poses by eye. They establish neither timing nor dimensions. The viewer references original local photographs without redistributing them.

## How the file changed

A background Blender script started from [13](../mac-visual-r13/study.json) directly. All edits were made [through code](../../flight/visual/r14/pass_art.py). No hand edits to the live scene. The artist-selected timing moves some intermediate main-support and main-leaf keys up to 2.45 frames earlier on the way up and up to 1.65 frames later on the return. Lights brighten again at frames 554–564 and fade by 653. Each of the illustrative rolls at 145–233 and 577–657 adds two main-wheel rotations and three nose-wheel rotations. The lamps look clipped at their brightest in the front close view. Colour and appearance under simulator lighting remain open.

The [saved differences](study.json) cover nine actions and two marker names. The inherited meshes, curves, existing material slots, packed sheets, cameras and all other animation channels remained unchanged in the recorded comparisons. The [reopened file](reopen.json) retains 673 frames at 24 fps. The accepted P5-r04 and 13 are untouched.

## Checks

- [Leg and display check](link-check.json) sampled every presentation frame. The three synthetic leg states agreed with the visible support poses during travel. The endpoints represent leg poses only. Door completion and lock state are separate questions. Sampled tread-to-ground offsets stayed below 0.00042 model units.
- [Clean](surface-check.json) and [paired](tank-check.json) runs each sampled 399 poses including half frames in both strokes. The paired test included the six tank pieces. Their bounds did not introduce further narrow intersection tests. Each run examined 221,701 overlapping bounding-box candidates across independent moving groups and nearby surfaces. No triangle overlap was reported in this test. Members of one assembly are allowed to touch. Sampling cannot prove continuous clearance.
- The [render record](captures.json) identifies the source and captures used for five 24 fps films, 14 comparisons at matched views and additional stills. Each film frame is a separate Blender render. The [offline viewer test](viewer-check.json) checks images, direct links, seek and playback at wide and narrow widths.

## Independent review

**Pass for this visual study, 19 December 2026.** Euclid inspected the complete two gear strokes at contact-sheet scale, larger key poses, both near-closure sequences, the visible rolling hubs and the optional tanks. The side projections alone left tank separation open. Views from below and behind cleared the visible overlap concern. A first ground test gave the tyre a broad flat patch. Its temporary floor had been attached to the settling aircraft. I fixed the test surface at world height zero, rerendered the views from the same aircraft file and replaced the affected film. The reviewer checked all 81 corrected port roll frames at sheet scale, larger samples, starboard stills and the wider ground sequence. The flat patch is gone. No hold remains on the reviewed gear artwork. The [camera script](../../flight/visual/r14/review/track.py) records the ground height alongside the angle and displacement.

The accepted aircraft, exact real-world timing, independent wheel travel, simulator state, LOD and export remain outside this review.
