# Mac visual 13 · Three displays in motion

[Panel](review.html#panel/373) · [Play the 28-second sequence](review.html#film/1) · [Check the legs](review.html#gear/517) · [Compare 12 and 13](review.html#compare/373) · [Blender file](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r13/Tejas-Mk1-visual-r13.blend) · [Change the test inputs](../../flight/cockpit/instruments/index.html#close/climb)

**Visual decision.** Keep the three existing front-panel faces and the stepped display study in this Mac branch. The attitude and large numerals read at a glance when looking down. From the forward eye the lower labels are small and the grip overlaps the centre face. Player-eye position, clipping and the available pixel count require a simulator check. The two small standby faces and the key unit are still dark in 13.

## What to inspect

| View | What changes | Limit |
|---|---|---|
| [Starting panel](review.html#panel/1) and [climbing turn](review.html#close/373) | Left attitude disc, airspeed and barometric altitude. Centre heading and three gear indications. Right vertical speed, RPM and fuel. | Original game artwork and invented readings. The page layout and symbology are proposals. |
| [Across north](review.html#film/397) | The heading continues from 359° towards 006° through the wrap. The bank angle eases into a descent. | Short synthetic test sequence. The runway stays fixed to check sightlines. |
| [Extension](review.html#gear/491) | Nose and main positions change separately. Compare the underside and the centre screen at successive frames. | Tiny first or last motion can be invisible at this scale. The cues describe leg poses. They do not sense locks, door states, ground contact or safety. |
| [Left lean](review.html#leftEye/373), [right lean](review.html#rightEye/373), [raised eye](review.html#high/373) | All three faces are visible, with unequal bezel foreshortening. | The displacements and angles are review choices. The [forward view](review.html#forward/373) sacrifices readability for field of view. |
| [Panel light check](review.html#panel/373) | Choose **Subdued**. Only the disposable environment is dimmed. | Screen output stays fixed to expose contrast and spill. The separate browser study can dim the graphics. |
| [Glass left](review.html#hingeL/373) and [glass right](review.html#hingeR/373) | The three surfaces remain behind the closed glass. The right reflection makes them harder to see. | Glass, reflections and emission depend on this renderer. |

The real single-seat panel and its variants are discussed in the [installed evidence](../../flight/cockpit/RESEARCH.md) and [layout comparison](../../flight/cockpit/footage.html#variants). Those sources support the mounting arrangement. They do not establish the graphics shown here.

## How it was built

The coordinator ran Blender Python on a direct copy of [12](../mac-visual-r12/study.json). The edits are code-authored. Manual work consisted of choosing the framing and reviewing renders. No object transforms, geometry, existing actions, cameras or lighting changed in the saved file. The approved root file remains untouched.

The [original drawing program](../../flight/cockpit/instruments/faces.js) and [test samples](../../flight/cockpit/instruments/samples.js) feed [local canvas capture](../../flight/visual/r13/review/print.mjs) and [sheet packing](../../flight/visual/r13/review/pack.py). Eight pixels of repeated border surround every tile. [The Blender edit](../../flight/visual/r13/pass_art.py) reuses the Face UVs, preserves each earlier image node and keys two offset inputs per material with constant interpolation. The three sheets are packed into the copy. It needs no network, image sequence, Python playback driver, auto-execution or live device.

| Face | Unique drawings | Tile, px | Sheet, px |
|---|---:|---:|---:|
| Left | 175 | 272 × 272 | 4032 × 3744 |
| Centre | 41 | 384 × 384 | 2800 × 2400 |
| Right | 165 | 296 × 296 | 4056 × 4056 |

The full sequence uses 235 samples over 673 frames at 24 fps. Most readings update every third frame. Extra samples capture each gear transition. Matching drawings reuse tiles. The [movie](views/screens.mp4) holds each real Blender render until the next sample. This is a stepped playback review, including the rest of the scene. No intermediary image has been interpolated. Scrub the saved file to inspect the animated airframe between these samples.

The three sheets total about 146 MiB if all are expanded to RGBA8 without mips. This deliberately self-contained proof is expensive for a runtime asset. Keep the flat display surfaces and input definitions. Budget a separate rendering path on Windows.

## What was checked

- [Study](study.json) and [reopen](reopen.json) identify the parent, file and packed images. [Manifest](manifest.json) and [inputs](inputs.json) record every sample and drawing hash.
- The [display audit](display-check.json) evaluated 673 frames and seven non-sequential repeats. Each selected tile matched, with a maximum offset discrepancy below 0.001 sheet pixel. The three support transforms matched the indicated endpoint or transit class through 241–565. The comparisons use both location and rotation. A rotation-only check broke near the end of the mains' upward travel.
- [Renders](captures.json) include 18 paired gear moments. Retraction begins for the mains at 251 and nose at 265, ending at 314 and 316 respectively. Return begins for the nose at 491 and mains at 493, ending at 542 and 556. The intervening doors may still be moving. Frame labels here are local artwork cues.
- The original raised-eye test accidentally selected a reserved overhead orthographic view. The [recapture](../../flight/visual/r13/review/eyeline.py) removes that naming collision and asserts the perspective type, field of view and eye transform. The incorrect picture stays in scratch. The [viewer test](viewer-check.json) exercised 22 image states, 18 pairs, 30 movie stops and playback at each of two widths.

## Independent review

**Pass as a visual study on 19 December 2026.** Euclid initially held the raised-eye capture. The replacement and views through both sides cleared the hold. The reviewer verified all 235 film image records against the saved binary, examined the matched positions including both transitions, and sampled the sequence through 673. The close, offset and subdued views were legible. The centre labels in the wide forward view remain a concern. This was a sampled visual review.

## DCS boundary

The [published examples and source notes](../../flight/cockpit/FLIGHT_INSTRUMENT_SOURCES.md), [offline adapter](../../flight/cockpit/instruments/readings.lua) and [Windows checklist](../../flight/WINDOWS.md) provide a direction for integration. The Blender sheet animation is disposable presentation art. No simulator input, cockpit view, indicator rendering, click interaction or export has been validated. Run those tests on Windows before treating any of this as an installed module.
