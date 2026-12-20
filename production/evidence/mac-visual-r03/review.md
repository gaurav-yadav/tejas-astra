# Visual 03 · Materials across the aircraft

[Whole-aircraft sheet](overview.png) · [67 views](review.html) · [Blender study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r03/Tejas-Mk1-visual-r03.blend) · [Parent 02](../mac-visual-r02/review.md) · [Mac checklist](../../flight/MAC_TODO.md#03--6-h--cover-the-whole-aircraft)

**19 December 2026 · Single-seat IAF Mk1 · Fictional LA-5097.** Start with the [left](review.html#wholeL/day/wipe) and [right](review.html#wholeR/day/wipe) quarters. The paint on the wing and fixed body now responds more evenly to light. The cooler metal band separates the rear opening from the airframe. In the [seated view](review.html#pilot/day/pair), the pale fascia frames the test readings while the upper shelf stays dark. Small contrasts disappear under the [shade light](review.html#pilot/shade/pair).

## What changed

| Area | Treatment | Evidence and limits |
| --- | --- | --- |
| Cockpit | Separated panel faces, rims, coaming, floor, tub, rear deck, lining, inner trim and outer frame. Differentiated cloth, webbing, metal fittings and painted supports. | [Upper stack](review.html#panel/day/three), [left](review.html#console-L/day/pair) and [right](review.html#console-R/day/pair) shelves, [empty seat](review.html#openSeat/day/pair), [rear arc](review.html#rearArc/day/three). [A2, B1 and H1](../../../References/Cockpit-19/README.md) give partial shapes, lighting and contrasts. The occupant hides most of the real seat. The side switch functions and exact colours remain unresolved. |
| Undercarriage | Continued paint over the legs, rims, fittings, door returns and recesses. Isolated the nose inset and two hardware treatments so the same edits would leave adjacent parts alone. | [Nose](review.html#nose/day/three), [left main](review.html#mainL/day/three), [right main](review.html#mainR/day/three) and [inside hub](review.html#innerHubL/day/pair). The [photographs](../../../References/Gear-17/README.md) distinguish broad paint and polished areas. Exact boundaries remain provisional. No fixed shadows were drawn across moving parts. |
| Skin and optional pair | Carried the satin paint to both wings and the fin. Split off a cooler metal band, adjusted the rear, belly and tank surfaces and kept nose materials distinct. Added two packed, independently editable roughness maps. | [H and M](../../../References/Finish-19/README.md) support the general grey relationship. Compare [apron](review.html#hal/day/overlay), [bank](review.html#bank/day/overlay), [rear](review.html#tail/rake/pair), [clean](review.html#flight/day/pair) and [paired tanks](review.html#tankFlight/day/pair). Lens, sky and compression prevent colour calibration. The left slanted fin accent is buried on this build. |

All model edits were scripted in [background Blender](../../flight/visual/finish_branch.py). The coordinator selected and compared photographs by eye, authored the cockpit and shared roughness work, then integrated the two bounded [gear](../../flight/visual/r03/gear_coverage.py) and [exterior](../../flight/visual/r03/exterior_coverage.py) contributions. The model inherits the actual 02 geometry, UVs, curves, animation, eye and scene lights. The [change record](study.json) lists the 185 objects whose material assignments changed. The new masks use the earlier panel coordinates. No image sampling from photographs or changes to the accepted exterior.

## Inspection in shadow

Additional direct illumination lets the viewer distinguish missing paint from a dark recess. These are disposable close cameras with a lamp at the lens. They do not describe normal viewing or change the saved scene.

- **Floor and doors.** [Left](review.html#footL/day/after) and [right](review.html#footR/day/after) footwells show a dark floor, distinct inset and surround. Compare both [body](review.html#leafL/day/after) [doors](review.html#leafR/day/after), [plate](review.html#insetL/day/after) [backs](review.html#insetR/day/after), [front](review.html#noseInsetL/day/after) [insets](review.html#noseInsetR/day/after) and the [ordinary view](review.html#wellL/day/pair). The back of the main leg shows a stepped join between the cuff and support. The triangle below the door in [this view](review.html#backDoorL/day/after) is a white patch on the runway behind the jet.
- **Main bay.** The [left](review.html#upperL/day/after) and [right](review.html#upperR/day/after) roofs show a dark piece of the wing inside the recess. The [wide grid](bay-rays.json) also picked up the outer skin, so a [second test](bay-strip.json) restricted the sample to the inner roof. None of those 118 points on either side were reached from the walkaround or near-horizontal number-plate directions. Some are exposed looking up as the doors open, particularly near frame 274. One or two edge samples remain reachable near the closed pose. This is a visibility warning for 07. The tests establish neither real structure nor mechanical clearance.
- **Shoulder straps.** Compare the [saved shade view](v03/webbing-shade.png) with a [temporary lighter webbing test](web-sample/webbing-shade.png) and its [daylight result](web-sample/webbing-day.png). The lighter trial separates the upper bends better. The bottom still falls into shadow. It exists only as a [test render](../../flight/visual/web_sample.py). Reconsider it with the fabric and lap tabs in 05.

## Where the paint can safely go

The [UV report](uv.json) counts texel centres on raw triangles. The base test uses a nominal 4096 square. Colour and roughness sheets use actual packed sizes. Ratios are on the artist model, with no real-world dimension claim. These tests cannot prove filtering, gutters, or visual quality.

| Area | Observation | Consequence |
| --- | --- | --- |
| Airframe base | 7,994,823 occupied samples, none shared | Keep the existing base. Local overlays have their own coordinates. |
| Side, deck and cheek art | 123,309 painted samples shared in the side projection, 172,268 on the deck. No shared cheek ink. Some leading returns stretch strongly. | Watch the spine and base of the fin. Keep small type off the curved lip. |
| Wings and fin | Typical wing colour density near 482–483 pixels per model unit. Some 1,465,508 painted samples and 595,481 sheen samples repeat across the wings. Fin colour and sheen have no sampled overlaps. | Mirroring suits paired tonal fields. The [left](../mac-visual-r04/v03/edgeL-day.png) and [right](../mac-visual-r04/v03/edgeR-day.png) marks are still placeholder strokes in 03. Give legible words their own directions. |
| Covers, wheel and metal sheets | Front and back cover coordinates share 32,085 painted samples. The visible face carries the number material. Wheel and metal elements repeat. | Confirm the back is blank under the inspection light. Reserve distinct text for dedicated areas. |
| [Optional pair](tank-uv.json) | The two tanks share the base layout. Six meshes, no image bindings. Shell median about 706 pixels per model unit and 90th percentile stretch 1.37. Fairing stretch reaches 18.28 at the same percentile, with a small self-overlap. | The shell and graphic geometry can repeat. Keep type and directional wear off the mirrored fairing without a separate layout. |

## Build and review

[Reopen result](reopen.json) · [Paired image hashes](pictures.json) · [Offline viewer check](viewer-check.json)

- Direct parent **19d67bde6bbd**. Reopened **eb49712046d8**, 628 objects, 25 actions and 17 packed images. The tank pair opens disabled.
- 65 matched pairs, 16 lamp checks and 13 photographic comparisons. The overlay cameras are approximate. Geometry in the comparison photographs stayed fixed throughout this material pass.
- **Elapsed since the 02 decision** · 29 min 10 s, 11:57:51–12:27:01 UTC. Preparation overlapped 02. The first integrated material trial was at 11:48:28 and the selected branch reopened at 11:58:08. Lettering trials ran during the 03 render queue. Times are wall time across parallel work.

## Independent decision

**HOLD, then PASS for coverage.** Euclid inspected the saved file’s hash, matched views and photo comparisons. The initial set left the footwells, main bays and door backs too dark to read. The additional sixteen direct views resolved the coverage question on both sides. The reviewer also checked the tank note and colour trial. The cuff join and the strip at the top of the recess remain open geometry observations. Carry the slightly lighter webbing into a trial in 05.

The user liked the front panel of this exact build. Keep its layout and retain the original study here for comparison. Defer side-switch functions and further switch layout work until a useful installed reference is available. Continue with legible faces and markings. The [accepted exterior](../../PROGRESS.md) and Windows review status are unchanged.
