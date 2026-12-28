# What stays visible through the canopy

[Inspect the 36 images offline](index.html#canopy.closed/Reduced/split/detail) · [Assembled aircraft](../cockpit-07/aircraft/index.html) · [Reproduce the study](../../flight/visual/cockpit-07/distance/README.md) · [Measurements](frames/data.js)

**Keep the full controls.** Simply hiding the 16 meshes strips the illuminated perimeter from the keypad, leaves a grid of empty recesses and turns the outer rows of small display keys into pale bars. The screens still work as visual landmarks. The control head looks unfinished. That difference survives the closed canopy.

Use **Full detail** as the baseline. **16 hidden** removes only the named control meshes. **Repeat** keeps the full controls and changes the sampling seed. Select **Split** to put the full render on the left. Choose **Detail crop** to enlarge the same pixels. Check the unzoomed frame before judging how visible a change is. The brighter display artwork is synthetic.

## What to look for

| View | Port | Starboard |
| --- | --- | --- |
| Close | [Open](index.html#canopy.open/Reduced/split/detail) gives the clearest view of the missing rows. [Closed](index.html#canopy.closed/Reduced/split/detail) darkens them but the keypad still loses its border. | [Closed](index.html#canopyR.closed/Reduced/split/detail) has a broad reflection across the lower displays. [Open](index.html#canopyR.open/Reduced/split/detail) exposes more of the right display, though the raised glass still crosses the sight line. Check the outer vertical bars. |
| Nose | [Open](index.html#nose.open/Reduced/split) loses the bright central rectangle and edge highlights. [Closed](index.html#nose.closed/Reduced/split) still shows a change in contrast. | Reflections obscure the centre in both [closed](index.html#noseR.closed/Reduced/split) and [open](index.html#noseR.open/Reduced/split) views. The outer strips are easier to compare. |
| Whole aircraft | Individual keys are hard to distinguish. Toggling the [open](index.html#full.open/Reduced) view changes a small group of highlights. The [closed](index.html#full.closed/Reduced) difference is weaker. | Small, partially obscured differences in [open](index.html#opposite.open/Reduced) and [closed](index.html#opposite.closed/Reduced) views. Reflections and sampling variation limit confidence here. |

Independent review also rejected hiding these controls at close range. A pale mottled band crosses the starboard open image even in the full and repeat renders. Those views cannot separate reflections, occlusion and sampling effects. The close crops cannot verify the shape of the raised lid.

This rules out a simple visibility switch for the near views. If a later export needs cheaper exterior controls, test a shallow substitute that keeps the border lights, dark recesses, individual breaks in the side strips and the contrast against the screen. Keep the seated cockpit separate. Inspect several angles in motion on approach and retreat, then measure frame time in the chosen Windows viewer and simulator before selecting any switch distance. The present study makes no change to the master or the [approved copy](../cockpit-07/ASSEMBLY.md).

## Matched captures

The input is a byte-identical V80 working copy with the approved Phase 7 finish applied in memory. Blender 5.1.1 used Cycles CPU, up to 96 adaptive samples, denoising and 1920 × 1080 RGB. The three perspective cameras on each side use a 72 mm lens and 36 mm horizontal sensor. The parked aircraft uses frame 1 with the canopy closed and 73 with it open. The close cameras intentionally crop the aircraft and parts of the raised lid. Each triplet has the same pose, lights, colour settings and framing. The two full renders use seeds 45 and 139. The visibility trial uses 45.

The panel rectangle encloses the projected bounds of the 16 evaluated objects. It includes occluded parts and background. For each pixel, compare the largest absolute red, green or blue change from the first full render. Count it only when the change exceeds **both** the other full render’s change at the same pixel and the 99th percentile of that control difference across the rectangle. Each entry gives that count and the peak trial difference on a 0–255 scale. The peak is over the full rectangle.

| Panel region | Port closed | Port open | Starboard closed | Starboard open |
| --- | ---: | ---: | ---: | ---: |
| Close · 337 × 269 | 4,000 · 142 | 5,091 · 181 | 2,335 · 124 | 3,008 · 144 |
| Nose · 91 × 75 | 249 · 79 | 349 · 125 | 128 · 44 | 134 · 65 |
| Whole · 48 × 36 | 52 · 54 | 95 · 94 | 21 · 28 | 5 · 49 |

The repeat supplies one example of variation. These counts locate differences for inspection. They cannot show perceptibility, statistical significance or a frame rate. Different crops have different areas and noise floors. The [frame data](frames/data.js) also carries the wider canopy rectangle, the region outside it, signed 3 × 3 results, source hashes, camera records and restoration audits. The gallery uses lossless WebP, checked against the decoded RGB of every local PNG.

In all 12 trials the evaluated scene went from 703 visible surfaces and 1,069,023 triangles to 687 and 681,427. The reduction of 387,596 triangles includes no change to the airframe or screens. The count includes presentation scenery. After each trial the visibility flags and checked scene state matched the starting snapshot, with 32 actions still present. This leaves [P6](../../QUALITY_GATES.md) open.
