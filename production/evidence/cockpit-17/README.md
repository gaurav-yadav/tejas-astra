# V86 · Seat, switches and the right tray

[Full aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V86.blend) · [V85 review](../cockpit-14/README.md) · [Build and checks](../../flight/visual/cockpit-17/README.md) · [Details and references](../../flight/visual/cockpit-18/README.md) · [Windows](../../flight/visual/cockpit-17/WINDOWS.md)

This revision starts with the full V85. The two main questions are whether the right-hand tray reads cleanly where its support meets the lid and whether the seat leaves enough of both consoles in view. The [actual simulator captures](../dcs-v80-phase7-r3/README.md#from-the-pilot-seat) still show V80 Phase 7 R3.

## Where to look

| Area | Change | Limit of the evidence |
| --- | --- | --- |
| Right tray | The inner support steps behind the plate. This addresses the dark wedge in the [V85 end view](../cockpit-14/review.html#edgeBank/day/split) and [underside](../cockpit-14/review.html#skirtR/day/split). | The original faces shared a plane. A geometric overlap check alone cannot establish the appearance of an edge. |
| Two lower display corners | The left insert slopes down and both returns have a recessed edge. | The [2019 vacant view](https://x.com/delhidefence/status/1088737396886302725) shows a stepped transition. The precise fold, depth and positions are estimates. |
| Cushion and webbing | The forward side rolls taper earlier on the right and later on the left. The upholstery is darker, the lap webbing lighter and the side highlights less streaky. | The empty seat in the photo is seen from above, and its compression, exposure and harness layout differ. |
| Seat sides | Overlapping covers and shorter fastener groups break the outer profile. The thin piping narrows at its midpoint. | The opposite side is less well supported. Crew, other equipment and glass reflections hide parts of the reference. |
| Dials and trim | Small dial indices use brighter pigment. A satin change across the sill uses roughness only. | The marks are decorative. No command, light or active indicator was added. |

## Saved aircraft checks

The [record of the saved file](manifest.json) covers nine revised meshes, two revised curves and four changed maps. It records 118 packed images and a scene mesh sum of 1,160,063 triangles, up 1,928 from V85. Thirty-three Mac input cases exercise motion. The display buffers and lamp regions have separate checks. The geometry checks sampled 225 centre-grip positions and 111 throttle positions. The canopy sweep tested 97 poses against the nine fixed meshes, then the same poses against the grip at full travel. The grip at idle was last checked against the canopy on V85. The [authored motion comparison](motion.json) covers 673 frames. A fresh recheck reproduced both reports byte for byte.

At 3440 × 1440 the smallest projected gaps below the left and right rockers are 12.50 and 12.75 pixels over the five fitted views. The left shelf goes from 1.67 pixels of overlap to 1.17 pixels of clearance. The right shelf retains just 1.03 pixels. Changing the camera, zoom or anti-aliasing can erase these narrow margins.

To check the seat profile, the same camera rays were sampled every six pixels. Each sample is counted when it first hits the target bank. The skirt can block the view but does not count towards the visible bank.

| Camera | Target | V85 first hits | V86 first hits | Rays towards target |
| --- | --- | ---: | ---: | ---: |
| Throttle at idle | Left | 674 | 928 | 2,674 |
| Throttle forward | Left | 560 | 1,053 | 2,674 |
| Seated, looking right | Right | 895 | 1,402 | 3,253 |
| Vacant photo study | Left | 407 | 539 | 2,325 |
| Vacant photo study | Right | 280 | 610 | 2,591 |

The projection and visibility checks describe this artwork. Visual acceptance needs the images. Performance, simulator fit and the actual control bindings still need Windows evidence.

## Studio inspection

Open [Tejas Cockpit](../../flight/studio/Open%20Tejas%20Cockpit.command) and use **Blender camera** in the [walkthrough](../../flight/studio/TOUR.md). The Workbench images below check framing and pose. The adjacent browser screenshots document the selected camera.

| Blender view | Browser | What to look for |
| --- | --- | --- |
| [Tray edge](studio/tray-edge.webp) | [Selection](studio/selected-tray-edge.webp) | Recess under the upper lip, beyond the switches |
| [Left shelf](studio/left-shelf.webp) | [Selection](studio/selected-left-shelf.webp) | The narrow space beneath the rocker |
| [Left bolster](studio/left-bolster.webp) | [Selection](studio/selected-left-bolster.webp) | Exposed control row alongside the cushion |
| [Right bolster](studio/right-bolster.webp) | [Selection](studio/selected-right-bolster.webp) | Taper below the inner console edge |

The [Workbench record](studio/workbench.json) covers 27 inspection positions and a second pose at full throttle. The [browser record](studio/browser.json) covers 20 selections with Blender readback. The Mac launch checked all 50 camera presets, input replay, display surfaces, start, shutdown and return to idle. The walkthrough and browser checks also passed on V80 through V85. [Repeat the checks](../../flight/visual/cockpit-17/README.md#studio-and-browser).
