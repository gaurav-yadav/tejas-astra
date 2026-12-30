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

## Studio inspection

In [Tejas Cockpit](../../flight/studio/Open%20Tejas%20Cockpit.command) choose **Blender camera**. The Workbench images check the view and pose. Use the Cycles pairs for the final lighting and materials.

| Blender view | Browser | What to look for |
| --- | --- | --- |
| [Dial clearance](studio/dial-clearance.webp) | [Selection](studio/selected-dial-clearance.webp) | Compare the main dial with the upper edge of the right seat pad |
| [Crown seam](studio/crown-seam.webp) | [Selection](studio/selected-crown-seam.webp) | Follow the binding down towards the tray |
| [Left pedal fold](studio/left-pedal-fold.webp) | [Selection](studio/selected-left-pedal-fold.webp) | Check the narrow shoulder behind the left tread |
| [Right pedal fold](studio/right-pedal-fold.webp) | [Selection](studio/selected-right-pedal-fold.webp) | Compare the opposite return in the shadow of the pad |

The [Workbench record](studio/workbench.json) covers 47 inspection positions plus a second pose at full throttle. The [browser record](studio/browser.json) covers 40 choices with matching Blender replies. The isolated V91 test checked 70 cameras, controls, startup and shutdown. [Repeat the checks](../../flight/visual/cockpit-27/README.md#studio-and-browser).

The first Studio close-ups stopped at the pedal tabs. We tried ten framings on both sides, including five wider lenses with the original aim. The selected views use a 22.6 mm virtual lens and look slightly lower and inboard. Both include the upper fold, slotted head and light spacer. The other 46 Workbench images retained identical pixels. These inspection angles are separate from the seated and matched Cycles cameras.

## Review decision

[Compare V90 and V91](review.html#starboardBank/day/split) · [Main dial at night](review.html#starboardBank/night/two) · [Both pedals](review.html#feet/day/two) · [Upper edge](review.html#hoodL/day/split)

Independent reviewers checked the [41 paired views](captures.json) against the two saved aircraft. The seat roll and both outer folds can stay. The [left upright obstruction](../cockpit-19/README.md#review-decision) still needs correction. The nine pale paddle marks on the right look unusually uniform, particularly in low light.

- **Right console** — The [seated view](review.html#starboardBank/day/two) reveals the main pointer and most of its scale. The small caps flanking it belong to the upper plate. Of the two lower dial faces, the outer one barely shows and the inner one stays hidden. The [higher corner](review.html#closeR/day/two) now shows both lower faces. [From above](review.html#rightTop/day/two) both were visible in V90. The binding has a slightly angular dark turn just behind the [tray lip](review.html#edgeBank/day/two).
- **Pedal edges** — The [left](review.html#hoodL/day/two) and [right](review.html#hoodR/day/two) folds sit behind the tread rims. The right bevel catches more light. The [overhead view](review.html#overFeet/day/two) shows the left fold but the striped loop covers most of the right. In [grazing light](review.html#feet/rake/two) the edges stay separate from the rims and the boot still meets its base. The upper corners still look a little faceted. The [grip view](review.html#stick/night/two) catches only thin dark strips at the image edges.
- **Fabric and glass** — From the [right track](review.html#trackR/day/two) both lower dial faces are now visible. Compare the unchanged [left outline](review.html#trackL/day/two). The [upper binding](review.html#form/day/two) follows the lower crown. The cord ends still stop abruptly. The [left sill](review.html#lidL/day/two) shows more of the right console, while the raised rim blocks it [from the right](review.html#lidR/day/two). The change remains faint through the closed glass.

The [high view](review.html#seatGuide/day/two) suggests bulkier, more regular padding and straighter straps than the 2019 photograph. That photo shows more of the lower dial bank. Camera height, perspective and trim vary. The [five fitted Windows angles](review.html#lap/day/game) compare the panel with the earlier R3 game images. They cannot establish a physical eye position or confirm how V91 will appear in DCS.
