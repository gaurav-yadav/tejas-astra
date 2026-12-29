# V86 · Seat, switches and the right tray

[Full aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V86.blend) · [V85 review](../cockpit-14/README.md) · [Build and checks](../../flight/visual/cockpit-17/README.md) · [Details and references](../../flight/visual/cockpit-18/README.md) · [Windows](../../flight/visual/cockpit-17/WINDOWS.md)

This revision starts with the full V85. The two main questions are whether the right-hand tray reads cleanly where its support meets the lid and whether the seat leaves enough of both consoles in view. The [actual simulator captures](../dcs-v80-phase7-r3/README.md#from-the-pilot-seat) still show V80 Phase 7 R3.

[**Compare V85 with V86**](review.html#lap/day/split) · [Matched pair records](captures.json) · [R3 beside V86](review.html#instruments/day/game) · [Earlier Phase 7 panel](review.html#pilot/day/start)

[![Seated view of the V86 flight deck, both consoles, pedal wells and cushion](frames/lap.day.after.webp)](review.html#lap/day/two)

## Review decision

**The two V85 concerns cleared in targeted review.** The [right tray](review.html#edgeBank/day/split) no longer produces the triangular black wedge. The [lower view](review.html#skirtR/day/split) and [grazing reflection](review.html#bank/rake/split) corroborate the change. [Bolsters and pan](review.html#pad/day/split) show quieter bands at normal viewing distance. The central cushion still looks coarser than the photograph around and above the buckle.

Independent reviewers inspected all 63 pairs. Fifty-one reuse the preceding gallery’s full-size V85 preview directly. Twelve use new V85 and V86 captures. Reviewers checked the original Cycles PNGs and their separate records. Camera, lighting, input, seed, device and samples match within each pair. The five seated comparisons to R3 use one estimated eye position with different orientations and fields of view. Their display-fit errors range from about 5 to 11 pixels. The forward bow in the Mac rendering sits roughly 20 pixels higher. The Phase 7 Mac comparison retains a different fill light placement in the footwells.

| Check | Evidence and limits |
| --- | --- |
| [Front panel](review.html#instruments/day/split) · [View over the lap](review.html#lap/day/two) | Review found no visible shift in the approved display frames. Both rocker margins remain narrow. The shoulder web still shows two tiny bright gaps in the lateral views. |
| [Left throttle](review.html#portIdle/day/split) · [Forward limit](review.html#portFull/night/split) | More shoe, slot markings and adjacent keys read around the seat. Full travel hides part of a dial. A few slivers of highlight remain near the ends of the guide. |
| [Switches](review.html#starboardBank/night/split) · [Dials](review.html#keyRows/night/split) | Both switch ranks and nine bases are visible. The fine marks on the rear dials are easier to read at close range. Far switch legends and the upper indicators remain faint at night. |
| [Left shelf](review.html#shelfL/day/split) · [Right at night](review.html#shelfR/night/split) | The lowered return reveals the fixing edge. Six left keys and both rockers stay clear. The right fixing seam is narrow and both tips catch small glints. The upper markings on the right are still faint. |
| [Recess on the left](review.html#cutL/day/split) · [Right](review.html#cutR/day/split) | The end seams close against the surrounding trim. Some flat highlights remain, more strongly on the left. |
| [Seat profile](review.html#seatGuide/day/two) · [Right seat edge](review.html#trackR/day/split) | Both sides show more controls, though the right bolster still hides more of the aft dials than the high-angle photograph. Lens, fit and glare differ. |
| [Open](review.html#lidL/day/two) · [Closed](review.html#glassR/day/two) · [Covers](review.html#caseR/day/two) | The visible harness, canopy rim and exterior markings stay consistent. Reflections obscure parts of the harness, especially on the right. |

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
