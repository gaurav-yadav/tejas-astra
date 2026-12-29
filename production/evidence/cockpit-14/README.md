# V85 · The pilot station

[Full aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V85.blend) · [V84 comparison](../cockpit-12/README.md) · [Build](../../flight/visual/cockpit-14/README.md) · [Materials and fit](../../flight/visual/cockpit-15/README.md) · [Windows handoff](../../flight/visual/cockpit-14/WINDOWS.md)

The V85 Blender source keeps the V80 exterior and Phase 7 front-panel finish. It revises the lower controls, both side consoles, the footwells and the seat front in a copy of V84. The [R3 game captures](../dcs-v80-phase7-r3/README.md#from-the-pilot-seat) still show the earlier Windows package.

## What the images establish

The [2019 vacant cockpit](https://x.com/delhidefence/status/1088737396886302725) shows tall dark pads with rounded lower corners, a distinct floor on each side of the stick, a pale break across the right deck and a dark cluster of dials beside the seat. The left guide is only partly visible. Earlier [images and notes](../../flight/visual/cockpit-13/README.md#what-we-could-see) support shallow side runs and raised controls. There is no common calibrated eye, exposure or confirmed identical aircraft across those sources.

The V85 insert under the right display is lower so the rocker below the bezel stays visible. The new dial faces, toggle counts, small indices, guide cover, cloth grain and scuff paths are artist interpretations. The pads and side controls remain fixed. No new command or simulated indication follows from these details.

## Checks on the saved source

- [Aircraft and artwork record](manifest.json) · Thirteen replacement meshes share the same object identities. The local artwork dropped from 67,488 to 59,776 triangles, mainly through simpler rails. The recorded mesh sum is 1,158,135 for the full scene. This is an inventory for the Mac scene.
- **Projection.** At 3440 × 1440 the closest rocker-to-panel gaps in the five fitted eyes are 10.93 px on the left and 12.75 px on the right. The separate shelf detail still overlaps in projection by up to 1.67 px on the left. The smallest right shelf gap is 1.03 px. Small changes in zoom, eye or sampling can erase that margin. The views do not establish physical clearance on an aircraft.
- **Surface and fit.** The checks follow 436 individual solid pieces to their supports. They compare the remaining geometry and shader graphs and protect unrelated atlas pixels. The [extraction](../../flight/visual/cockpit-14/transfer_station.py) verified the 50-part inventory and ten sheets twice. Five image files changed under their earlier names.
- **Movement.** The [motion comparison](motion.json) covers 673 frames. The separate input replay sampled 33 cases, six screens plus HUD and five lamp regions. Additional checks sampled 225 centre positions, 111 throttle positions and 97 canopy poses. The documented Mac procedure reproduced both JSON records byte for byte.

The art still needs conversion, viewing, simulator captures, a reload and a runtime test on Windows. These checks cannot establish DCS compatibility, performance or visual fidelity on their own.

## Studio inspection

From Finder, use [Open Tejas Cockpit](../../flight/studio/Open%20Tejas%20Cockpit.command) to launch V85. [Open Tejas V84](../../flight/studio/Open%20Tejas%20V84.command) keeps the previous pilot station. Choose **Blender camera** in the [Mac walkthrough](../../flight/studio/TOUR.md).

| Blender inspection | Browser selection | Look for |
| --- | --- | --- |
| [Throttle shell](studio/throttle-shell.webp) | [Select](studio/selected-throttle-shell.webp) | Mould split, thumb wheel and red switch |
| [Right dials](studio/right-dials.webp) | [Select](studio/selected-right-dials.webp) | Tapered plate edge and index direction |
| [Right pedal](studio/right-pedal.webp) | [Select](studio/selected-right-pedal.webp) | Recessed face and collars below the display |
| [Boot folds](studio/boot-folds.webp) | [Select](studio/selected-boot-folds.webp) | Gathered folds beneath the stick collar |

The [Workbench record](studio/workbench.json) covers 23 inspection positions and a separate full-travel pose at the throttle slot camera. The [browser record](studio/browser.json) verifies 16 selections against actual Blender replies. The local V85 run exercised 46 camera presets, stick movement and return, display changes, power and shutdown. Workbench establishes framing. Use Cycles for the surface comparison. [Repeat these checks](../../flight/visual/cockpit-14/README.md#studio-and-browser).
