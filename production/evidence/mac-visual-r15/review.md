# Mac visual 15 · Above the main displays

[Inspect the panel](review.html#panel/373) · [Compare 14 and 15](review.html#compare/panel) · [Play the upper instrument study](review.html#film/349) · [Look forward](review.html#forward/373) · [Blender file](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r15/Tejas-Mk1-visual-r15.blend)

**Visual decision.** Keep the existing single-seat panel. Bring the two dark upper faces into the same visual exercise as the three main screens. Look for the five pale caps just below the left instrument. The central keypad carries a static test menu and the paired outboard lenses have subdued markings. The user-selected layout, the main screen shapes and the closed eye position are unchanged.

## What the evidence supports

| Look at | Visible in the source | Choice in the study |
|---|---|---|
| [Frontlines · 2017 · 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) · [marked comparison](review.html#evidence/front) | Coloured upper-left horizon-like disc with green edge marks. Five distinct pale caps below. Green detail on the partly hidden right face. | Use a blue and warm brown left disc with small edge readings. Keep the right face green and subdued. The precise page, legends, cap divisions and function remain uncertain. |
| [IAF · LIMA 2019 · 03:07.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) · [marked comparison](review.html#evidence/lima) | A separate square under the eyebrow above the right main instrument and two windows stacked outboard. The dark face is hard to read. | This flying single-seater remains the layout priority. The [dated comparison and depth check](../../flight/cockpit/RESEARCH.md#layout-choice-for-views-09-and-10) explain the older alternatives. No second layout is mixed into this model. |
| [Data Patterns · slide 27](https://www.datapatternsindia.com/aboutus/AboutDP.pdf#page=27) · [product and approval notes](../../../References/Cockpit-19/README.md#component-records) | Text evidence for standby display work. | Use these as product context. They cannot identify the specific equipment revision in the footage. |
| [Pilot's view](review.html#forward/373) · [subdued light](review.html#panelLow/373) · [level gaze](review.html#level-eye/373) | These are studio tests from the saved eye and related perspectives. | Colour helps distinguish the small faces ahead. Exact upper numerals are best read while looking down. A level gaze loses much of the lower panel. The central text fades in the wide view. |

The [source ledger](../../../References/Cockpit-19/README.md#upper-face-evidence) records attribution and limits. The two reference crops have independent boxes. The shots differ in lens, eye position and framing. The aircraft photographs stay local. From a clone without the local images, the linked footage and the original Blender renders remain available.

## Inspect the movement

- Play the [seated crop](review.html#film/349) at half speed. The left disc turns with the main attitude face. Follow the green bars and readouts at right as the [climbing bank](review.html#panel/373) goes [through north](review.html#panel/397) and into [the opposite bank](review.html#panel/421). The background stays on the studio runway. The numbers describe a synthetic display exercise.
- Compare [rising](review.html#panel/289) and [lowering](review.html#panel/517) on the main panel. The indications still follow the visible leg poses. [14](../mac-visual-r14/review.html#downL/517) provides the corresponding exterior. The flap finishing its movement and the leg reaching a presentation endpoint are different events.
- Move between [left](review.html#leftEye/373), [right](review.html#rightEye/373) and [raised](review.html#high/373) eyes. The front remains readable at those sampled positions. The [left](review.html#console-L/373) and [right](review.html#console-R/373) side banks retain provisional switch groupings. The empty seat and webbing occupy much of the [rearward view](review.html#turn-L/73).
- The two small upper pages, vertical outer windows and centre menu carry original test graphics. The left face reuses synthetic attitude, heading, indicated speed and altitude. The right uses RPM and fuel. Their exact mapping and any interaction remain proposals.

## How it was made

The [source file](../mac-visual-r14/study.json) was reopened in background Blender. All drawing, mesh, UV and material edits used code. The coordinator chose the palette, proportions and evidence by eye. The [mesh edit](../../flight/visual/r15/row.py) repositions the original three dark caps and their housings, reuses a pale finish, and duplicates two pairs within that same mesh. The [surface pass](../../flight/visual/r15/pass_art.py) applies face-specific UVs and object material overrides to five existing housings. Their original mesh positions remain intact.

The [artwork](../../flight/visual/r15/review/art.js) uses the same [sample source](../../flight/cockpit/instruments/samples.js) and the same 235 key instants as 13. The upper-left and upper-right sheets hold 173 and 84 unique drawings. Two smaller sheets are static. The saved [study](study.json) and [reopen record](reopen.json) show four added packed images and two new material actions, for 43 images and 32 actions in total. No animation drivers or external image dependencies were added.

## Verification and limits

- The [display check](display-check.json) re-evaluated the three main, two upper and two static selections for all 673 frames and eight out-of-order jumps. Tile choices matched the recorded inputs. All five pale cap islands remained separate. No intersection surfaced against the 113 other checked cockpit base meshes. This check does not evaluate real hardware, legibility or simulator behaviour.
- The [render record](captures.json) retains four before/after camera matches and 31 new stills. The upper movie has 33 genuine cropped Blender renders. Each is held until the next drawing, yielding 97 frames at 24 fps from 349 to 445. There is no interpolated 2-D motion.
- The [offline test](viewer-check.json) checks 31 views, four wipes, both local reference pairs, frame stepping and playback at desktop and phone widths.

## DCS boundary

The [published examples](../../flight/cockpit/FLIGHT_INSTRUMENT_SOURCES.md) support planning for separate cockpit indicator surfaces. The [offline input lab](../../flight/cockpit/instruments/index.html#close/climb) covers conversion, invalid samples and recovery. The four additional sheets alone would take about 24.4 MiB as flat RGBA8 before mipmaps. They are a preview cost and a poor basis for live readings. Retain the independent face boundaries, artwork and data definitions for later native tests. Exact indicator anchors, render targets, units, cockpit visibility, click actions, texture budget and performance require the [Windows control case](../../flight/WINDOWS.md). Nothing here has run in DCS.

## Independent review

**Pass for the Mac visual study on 19 December 2026.** Euclid checked the selected file digest, matched panel views, the forward eye, both eye offsets, raised and dim views, the two side and console directions and all 33 upper movie poses. At shared frames the small instruments appeared coherent with the larger faces. The 2017 colour cue and the 2019 right-hand arrangement were checked separately. The wide view still makes the upper lettering and centre card hard to read. The seat dominates the shoulder views and the glass reads weakly at the sides. This review covers the appearance of sampled Blender artwork only.
