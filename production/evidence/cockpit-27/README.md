# V91 · Dial visibility and pedal shoulders

[Full aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V91.blend) · [Previous aircraft](../cockpit-25/README.md) · [Right seat](../../flight/visual/cockpit-27/README.md) · [Pedals](../../flight/visual/cockpit-28/README.md) · [Windows](../../flight/visual/cockpit-27/WINDOWS.md)

The seat concealed the main dial at the rear of the right deck. The two pedals ended in sharp, bright tabs above otherwise empty sidewalls. This version reshapes the right pad and its binding, then adds a narrow return behind the outside edge of each pedal.

## How much is visible

The [saved aircraft comparison](manifest.json) uses three views from a single eye and a fourth, higher position. In the table each cell shows the number of sample rays that first reached the indicated surface. We sampled one point every two pixels, then repeated the check a pixel across and down. The range spans the two results. The fields of view differ. Compare successive versions **in the same row**. These counts cannot establish a physical eye position, readable lettering or a simulator frame rate.

| View | Main dial on V90 | Main dial on V91 | Outer dial on V91 | Inner dial on V91 |
| --- | ---: | ---: | ---: | ---: |
| Look down | 0 | 794–796 | 38–40 | 0 |
| Look right | 0 | 283–284 | 11–13 | 0 |
| Right bank | 0 | 2,233–2,236 | 101–107 | 0 |

The high camera sees some of the main dial in both versions. Even that view only picks up two to four points on the inner dial in V91. The aim is a plausible sightline around the cloth edge. The dial bank has stayed fixed.

The [2019 vacant seat](https://x.com/delhidefence/status/1088737396886302725) is a high-angle photograph. The older [cockpit photograph](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) shows different trim. The pad profile, colour, material response and the symmetry of the two pedal folds are provisional. The [game images](../dcs-v80-phase7-r3/README.md) show V80 Phase 7 R3.

## Saved aircraft

A tilted pad trial produced two extra contacts at the seam cord. The selected roll keeps the lower seam and drops the upper rings without that tilt. The pedal trials compared both sides and a low light. Only the two pad layers and two footwells change. The two extra shells add 352 triangles in total. The scene mesh sum rises from 1,174,563 to 1,174,915. All 118 images remain packed. The ten extracted images match V90. The [motion record](motion.json) covers all 673 timeline frames. Six screen buffers and the HUD are checked separately from their appearance under light.

The left display upright still masks part of the key group. V91 remains an intermediate study until that obstruction is addressed. The Windows viewer and simulator have not been tested with this artwork.
