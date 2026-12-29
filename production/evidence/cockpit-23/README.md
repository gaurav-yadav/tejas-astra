# V89 · The edge of the right tray

[Complete aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V89.blend) · [V88](../cockpit-21/README.md) · [Build and check this copy](../../flight/visual/cockpit-23/README.md) · [Right console](../../flight/visual/cockpit-24/README.md) · [Windows](../../flight/visual/cockpit-23/WINDOWS.md)

Look along the right console toward the front panel. The pale strip beside the switches changes direction at the end of the tray. The dials sit on two plates with dark, angled margins. Down by the pedals a thin seam crosses each floor. The highest contrast features remain the grip, tread rims and switch tips.

## Reading the photographs

The [overhead view from 2019](https://x.com/delhidefence/status/1088737396886302725) shows a pale inner return beside the switches and an irregular sequence of panel joints. Farther forward the floor shows faint crosswise marks and dark dots. The [2016 photograph](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) helps locate the angled plates below the right display. It resolves little of the floor or tray edge. The aircraft fit, lens and lighting can differ. Placement of the two heads on each floor, plate outline and short overlap remain visual estimates.

The third tray trial retains a light folded top and a dark vertical plate. Earlier versions made the facing compete with the switch tips. An independent review of four trial angles and a further eleven early views of the combined aircraft supported the smaller return. Its end still looks angular in close-up. The [R3 game photographs](../dcs-v80-phase7-r3/README.md#from-the-pilot-seat) show the earlier V80 Phase 7 installation.

## What the saved file contains

| Fixed C08 mesh | V88 triangles | V89 triangles | Difference |
| --- | ---: | ---: | --- |
| Left footwell | 2,560 | 2,688 | Shallow joint and pair of heads |
| Right footwell | 2,560 | 2,688 | Corresponding detail opposite the stick |
| Right switch bank | 8,236 | 8,752 | Inner trim, rolled upper edge and recessed heads |
| Right side panel | 8,932 | 9,624 | Stepped margins and short dark recesses |

The [reopened file](manifest.json) retains all 118 packed images. The 50-row Windows inventory gains 1,464 source triangles across four rows. All ten extracted textures match V88 byte for byte. The rest of the aircraft, including the front panel, keeps its previous mesh and appearance records.

The grip check used 225 positions, the throttle 111, and the canopy 97 opening positions with a separate check at full throttle. The Mac replay included 33 input cases. Two extra samples hit the right bank in the Right rail view. That count only identifies a small shift in the outline. The [673-frame check](motion.json) compares the authored animation with the V80 source. A new Windows conversion, viewer inspection, in-game captures and reload remain open.

**Carry-over.** V89 still has the [V87 fitting over the left keys](../cockpit-19/README.md#review-decision). Keep this version as an intermediate art study.

## Studio inspection

In [Tejas Cockpit](../../flight/studio/Open%20Tejas%20Cockpit.command) choose **Blender camera**. The Workbench images check the view and pose. Use the Cycles pairs for the final lighting and materials.

| Blender view | Browser | What to look for |
| --- | --- | --- |
| [Tray return](studio/tray-return.webp) | [Selection](studio/selected-tray-return.webp) | Inspect the pale folded edge and both dark heads |
| [Right plates](studio/right-plates.webp) | [Selection](studio/selected-right-plates.webp) | Inspect the broken edges around the rotary controls |
| [Left joint](studio/left-joint.webp) | [Selection](studio/selected-left-joint.webp) | Check the left pan seam and dark heads beside the heel insert |
| [Right joint](studio/right-joint.webp) | [Selection](studio/selected-right-joint.webp) | Compare the opposite pan beside the right pedal |

The [Workbench record](studio/workbench.json) covers 39 inspection positions plus a second pose at full throttle. The [browser record](studio/browser.json) covers 32 choices with matching Blender replies. The isolated V89 test checked 62 cameras, controls, startup and shutdown. [Repeat the checks](../../flight/visual/cockpit-23/README.md#studio-and-browser).

During the V88 replay the automated tour timed out at **Close check**. A delayed response reproduced the problem. The success label can appear while the previous command still holds the button disabled. [The tour test](../../flight/studio/test-tour.mjs) now checks the label and enabled state before each press, then confirms that the link result remains visible. Both six-stop tours passed with the existing time limits. The control itself is unchanged.
