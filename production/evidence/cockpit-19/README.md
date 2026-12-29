# V87 · The gap below the sills

[Whole aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V87.blend) · [V86 parent](../cockpit-17/README.md) · [Geometry and sources](../../flight/visual/cockpit-19/README.md) · [Paint](../../flight/visual/cockpit-20/README.md) · [Windows handoff](../../flight/visual/cockpit-19/WINDOWS.md)

The outer display ends and upper sills still left a long dark recess in V86. The new copy adds a folded liner and a short overlapping plate on each side, a small step below each outer display corner and a pale upright on the left. The approved front panel, six displays, grip travel, seat, exterior and saved action remain as before.

## Visual evidence

The [2019 vacant cockpit](https://x.com/delhidefence/status/1088737396886302725) shows a more pronounced fold and a clearer left upright than the first study. The lower part is hard to separate from the neighbouring equipment. The high camera, strong left-side glare and different grip position affect the comparison. The [other photographs](../../flight/visual/cockpit-19/README.md#what-to-compare) offer context from different angles and potentially different aircraft. Infer the visual grouping only. The upright's mounting, surface wear and proportions are estimates.

The first pale liner trial drew a bright line along both walls. The revised satin finish has a darker bend and a shorter highlight. A reviewer compared nine early views of this saved copy with eight earlier images, including seven views with matched poses. The foreground throttle hides part of the stem. The photograph and the early idle and full views use different cameras. Use the matched left-wall pair to judge the change with travel. The [actual simulator evidence](../dcs-v80-phase7-r3/README.md#from-the-pilot-seat) is still V80 Phase 7 R3.

## What changed in the saved file

| Surface | V87 triangles | Visible change |
| --- | ---: | --- |
| Left rail insert | 3,406 | Fold, separate overlap and short line of fasteners |
| Right rail insert | 3,372 | Similar profile with its own scuffs and interruptions |
| Left console | 11,108 | Short display step and pale upright with a rounded end |
| Right console | 8,932 | Short step behind the indicator panel |

The [manifest](manifest.json) records a scene mesh sum of 1,167,369 triangles, an increase of 7,306. All 118 images are packed. Only three pages changed. The extractor listed 50 cockpit meshes in a CSV inventory and wrote ten maps with verified hashes. Two tapered seat curves remain in the complete aircraft outside this inventory. Each of the 160 compressed blocks was decoded and compared against the original save before the file was reopened.

The [motion check](motion.json) compared all 673 frames with V80. The Mac replay checked 33 input cases, all six screen buffers, the HUD and five lamp regions. The same control poses and fixed neighbours passed the repeated geometry checks. The canopy sweep compared 97 poses against all four revised parts and the grip at idle, then checked the grip at full travel. The projected rocker and shelf gaps were unchanged in five views from one fitted eye point. These are camera and mesh checks on the Mac artwork. A new conversion still needs a Windows viewer check, matched game images and a reload.

## Studio inspection

In [Tejas Cockpit](../../flight/studio/Open%20Tejas%20Cockpit.command) choose **Blender camera**. The Workbench images check the view and pose. Use the Cycles pairs for the final lighting and materials.

| Blender view | Browser | What to look for |
| --- | --- | --- |
| [Left liner](studio/left-liner.webp) | [Selection](studio/selected-left-liner.webp) | Follow the wall behind the throttle and the base of the pale upright |
| [Right liner](studio/right-liner.webp) | [Selection](studio/selected-right-liner.webp) | Follow the folded strip and fasteners past the bank of toggles |
| [Left corner](studio/left-corner.webp) | [Selection](studio/selected-left-corner.webp) | Check the upright against the left display edge and the six keys |
| [Right corner](studio/right-corner.webp) | [Selection](studio/selected-right-corner.webp) | Check the ledge between the indicator panel and the lower rocker |

The [Workbench record](studio/workbench.json) covers 31 inspection positions plus a second pose at full throttle. The [browser record](studio/browser.json) covers 24 choices with matching Blender replies. The isolated V87 test checked 54 cameras, controls, startup and shutdown. [Repeat the checks](../../flight/visual/cockpit-19/README.md#studio-and-browser).
