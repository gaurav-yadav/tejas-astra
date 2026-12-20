# Tejas Mk1 · Mac visual 11 · Air brakes in motion

[Play the three views](review.html) · [Open in Blender](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r11/Tejas-Mk1-visual-r11.blend) · [Try the parallel instrument study](../../flight/cockpit/instruments/index.html#close/climb) · [Motion plan](../../flight/MAC_MOTION.md) · [References](../../../References/Motion-19/README.md) · [Study 10](../mac-visual-r10/review.md)

**19 December 2026.** This copy was made directly from the selected 10 file. The accepted P5-r04 exterior and every previous study are unchanged. The new work is two editable, independently keyed air brakes. F12 still shows the earlier static instrument cards from the saved seat, with tanks hidden, wheels down, canopy and air brakes shut. Use the three exterior films for a quicker look. In Blender, orbit to the upper rear quarter and play 565–673.

## What moves

| Frame at 24 fps | Visible state | Artist setting |
| --- | --- | --- |
| 565 / 577 | Extended gear, plates flush. Settling begins at 577. | 0° |
| 589 | Plates rise past their intermediate comparison pose. | 24° |
| 601–625 | The leg settle is complete. Both perforated faces stay up, dark beds exposed. | 50° |
| 641 | Plates come back past the intermediate pose. | 24° |
| 657–673 | The plates return to their original outline. The body stays parked. | 0° |

Each side uses its own curve on local X. The smaller diagonal follows the pre-existing target beneath that panel. Light strips, markings and the lined openings stay on the body. The [Python edit](../../flight/visual/r11/pass_art.py) added two actions, set continuous handles through the intermediate poses and extended the timeline by 72 frames. All 25 inherited actions, all meshes, original curves, materials assigned to geometry, UVs, frame-one camera, lighting and the 36 packed images matched the parent checks. No manual mesh edits, scripts running in the file or live Blender session were used.

The [Dubai sequence](https://www.youtube.com/watch?v=4owkriuLwHg&t=389s) supports a quick opening near main-wheel contact. The [user's short](https://www.youtube.com/shorts/7BURXIhxDmM) shows the other side from profile through aft quarter. The motion here is a presentation. The aircraft remains level during settle. There is no reconstruction of the nose-high flight path. The simultaneous opening, time taken, stop and return are estimates. The prior [three-way photo review](../mac-visual-r10/brakes/review.html#pass19/day/three) still applies to these same plates.

## What was checked

- [Reopened selection](reopen.json) and [parent and action comparison](study.json). The selected binary was reopened separately from the trial, and the hashes match the version used for all motion images.
- [Sweep](motion-check.json) · one parked sample plus every half frame from 565 through 673, followed by four disposable combined or asymmetric poses. Both panels were also raised with the edge panels displaced at frames 373 and 421. At 601 each side was raised alone. No overlaps were found with the tested fixed surfaces apart from the intentional decorative contact inside the recess. The checks do not establish continuous physical clearance.
- [Three clips](review.html) · [rear](motion/axis.mp4), [port](motion/lateL.mp4), [starboard](motion/plateR.mp4). Each clip is 109 consecutive original Blender frames at 24 fps. The camera follows the airframe. The [record](captures.json) retains the selected source, image hashes and encoded frame counts. The 18 larger stills include raking light and the optional tank pair. Shadows under the panels, fine edge thickness and closed border contrast remain provisional.
- [Instrument lab](../../flight/cockpit/instruments/README.md) · a separate offline presentation uses the actual 11 cockpit as two fixed foregrounds. The synthetic drawings change behind them. This checkpoint contains no working simulator connection. See [input sources](../../flight/cockpit/FLIGHT_INSTRUMENT_SOURCES.md) and [browser test](deck-check.json).

## Scope

The next visual checks are the open canopy and the moving gear doors. The accepted aircraft remains the root file. DCS display drawing, simulator controls, export, LOD transitions and runtime acceptance are still open.

## Independent review

On 19 December the reviewer checked the selected SHA and the rendered images of the rear and port views, both raking-light endpoint pairs, then the starboard frames 565, 577, 583, 589, 601, 625, 641, 649, 653 and 657. Both moving faces read as lifting together, holding and returning flush. No obvious new clipping was visible in these samples. Recess treatment and strip spacing remain approximate. The reviewer checked samples, not every frame of the clips. The coordinator decoded all three complete movies, tested seeking at eight stops and checked playback at two display widths in the [browser check](movie-check.json).

For the separate flight-display study the reviewer inspected the three projections at desktop and phone sizes and the 24 fixture faces. Zero, loss and a partly missing input set read distinctly. The grip covers a sliver of the centre screen. The gear labels sit above it. The review identified poor legibility in the small forward view. A direct enlargement control and a clear fixed-view reminder are now present. The reviewer confirmed the revised screenshot. The coordinator exercised the actual button transition in the offline browser. Use **Displays** for fine reading on a phone.

**Decision.** Retain 11 as the direct parent of the next visual copy. Pass for the sampled motion and the separate synthetic viewing study. This does not promote the accepted exterior or close a simulator gate.
