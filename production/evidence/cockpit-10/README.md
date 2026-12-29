# V83 · Seat, harness and cockpit edges

[Complete aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V83.blend) · [Seat artwork](../../flight/visual/cockpit-10/README.md) · [Build and verify](../../flight/visual/cockpit-11/README.md) · [Windows transfer](../../flight/visual/cockpit-11/WINDOWS.md) · [V82 parent](../cockpit-09/README.md)

[**Open the V82 to V83 comparison**](review.html#seat/day/two) · [Seated view against R3](review.html#lap/day/game) · [Camera and image records](captures.json)

[![V83 vacant seat with folded strap ends and dark head pad](frames/seat.day.after.webp)](review.html#seat/day/split)

The artwork in this checkpoint is the complete aircraft. The playable Windows version remains [V80 Phase 7 R3](../../flight/windows/phase7/README.md). The [V82 grip highlight](../cockpit-09/README.md#review-decision) is still present on this version. Keep this comparison as the record of the seat and sill changes.

## Inspect the changes

| Question | Compare V82 and V83 |
| --- | --- |
| How does the web sit? | [Shoulder](review.html#web/day/two) · [Upper fittings](review.html#hardware/day/two) · [Slider](review.html#slider/day/split) · [At the hip](review.html#hip/day/two) |
| What happens at the ends? | [Low left](review.html#lowL/day/split) · [Low right](review.html#lowR/day/split) · [Upholstery](review.html#pad/day/two) |
| Do both ledges read from the seat? | [Idle](review.html#portIdle/day/two) · [Full](review.html#portFull/day/two) · [Right controls](review.html#starboardBank/day/split) |
| Which highlights depend on the light? | [Left in shade](review.html#softL/day/split) · [Right in shade](review.html#softR/day/split) · [Upholstery](review.html#softSeat/day/two) |
| Can you see it through the canopy? | [Closed left](review.html#capL/day/two) · [Closed right](review.html#capR/day/two) · [Raised](review.html#crewR/day/two) · [Whole aircraft](review.html#parked/day/split) |

The 39 pairs use the same camera, pose, device and lighting within a pair. **Game** places a V80 R3 screenshot beside the newer Blender render at four fitted daylight angles. Display content, optics and backgrounds differ. These are visual landmarks. There is no new game capture here. The [night view from the seat](review.html#lap/night/two) keeps the ordinary exposure. The [left](review.html#linerL/night/two) and [right](review.html#linerR/night/two) liner checks add 1.5 stops. [Seat at night](review.html#seat/night/two) adds three stops. Compare the two sides of a pair at the same exposure.

## Review decision

**Follow-up.** Independent review cleared the earlier grip highlight on [V84](../cockpit-12/README.md#review-decision). The notes below describe this historical revision.

Independent reviewers inspected the seat, lap ends, instrument sightlines, liners and exterior glass on this saved revision. The fixed lips follow the lower seals and the new shapes clear the display faces. A narrow strip of daylight under the hanging shoulder web remains in the [oblique view](review.html#diagonal/day/two). The folded lap ends still have a small angular notch in the low views. The two strap edges also turn quite abruptly under the [left](review.html#upperL/day/two) and [right](review.html#upperR/day/two) upper buckles. The rollers and end collars read as connected in the fitting close-ups. The upper throttle contour merges into the ledge shadow near the top of the full-travel crop. The right buckle loses some separation from the head pad in the lifted night exposure. The upholstery has an even mottled finish. In shade the left and right ledge joints still separate from the side walls. The fasteners remain simpler than the adjacent controls. These are open polish notes. The earlier reverse grip issue still prevents selecting V83 as the final source.

## What changed

- **Seat.** Follow the darker centre of the backrest into the smaller side pads. The head pad has a bound edge, separate surround and shallow creases. The shoulder fittings catch softer highlights. The headrest warning plates and original instrument panel remain in place.
- **Straps.** The pilot’s left lap end meets the round fitting and the right meets the open tab. Both cloth tips now curl down into their keepers. The three cushion and bolster regions have a short, irregular nap in place of the regular V82 pattern. Other parts of the V82 grip and seat sheets keep their original pixels.
- **Sills.** Narrow painted returns follow the fixed inner seals on both sides. The two panel breaks differ between left and right. A small row of exposed heads gives the forward cheek a highlight. The upper crown follows the existing station points. The left grab travels with the canopy and the lower trim stays with the cockpit.

## How much to trust the references

[Martin-Baker notice 7719](https://martin-baker.com/notice/7719/) identifies an IN16G in an Indian Air Force Tejas. The [IAF shoulder view at 00:32.8](https://www.youtube.com/watch?v=J8nTa081Ot8&t=32s) supports the raked head pad, dark side case and overlapping web and metal at the shoulder. The pilot obscures much of the seat. A vacant seat has different drape and compression.

The [vacant cockpit photo published in 2019](https://x.com/delhidefence/status/1088737396886302725) shows loose web ends, a dark cushion, small projecting cheeks, bright fixing heads and a break in the sidewall. It does not identify the exact airframe, fit or exposure date. The [2016 Udayblr view](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) gives another view of the surrounding edges on an uncertain fit. [LIMA footage at 03:36](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) offers a partial interior view near the bow. See the [local source index](../../../References/Cockpit-19/README.md) and numbered photo 17 in the [research guide](../../../Tejas-Mk1-photo-guide.html) for the raised canopy.

The precise web path, crease shape, lip depth, seam positions, fastener spacing, sheen and colour are artistic estimates. No image has been used as a texture. The photos cannot settle a precise variant match.

## Checks on the saved file

The [manifest](manifest.json) identifies the 103,800,782-byte aircraft by SHA-256 `8e5bc74389cab8ff5dce7edcaed2b9d28ecde004bc029c252285a43133f112e2`. Its parent is the saved V82. The [timeline check](motion.json) compared the original V80 presentation and all 673 authored frames after reopening.

| Check | Result and limits |
| --- | --- |
| Inherited scene | 775 objects, 32 actions and 118 packed images. The audit checks outside geometry and UVs, shader graphs, sampled poses, anchors and source textures. |
| Edited meshes | 15 upper seat parts, two lap ends and two fixed sill liners. All 75 new or retained solid shells in these objects connect to the checked support surfaces. Deliberate overlaps join separate shells. |
| Painted areas | Two upper seat maps, two inner trim maps and three revised swatches in the paired V82 maps. Each V82 map retains 2,878,032 pixels outside the upholstery and its padding. |
| Clearance | Across 97 sampled canopy poses from frame 25 to 73 the 14 visible moving descendants showed no triangle crossings with the 19 edited meshes. The centre grip ran through 225 sampled inputs, the throttle through 111 and the local input replay through 33 cases. Sampling leaves gaps between poses. |
| Art cost | The evaluated scene mesh sum rose from 1,129,943 to 1,164,097 triangles. The 19 edited objects account for 48,264 triangles, previously 14,110. These totals include hidden authoring content. |
| Windows | Local extraction checked 50 cockpit objects and ten image files. EDM material conversion, live connectors, game lighting, runtime cost, LODs, reload and the pilot-flown circuit require Windows evidence. |

These checks establish which file was tested and which data survived. Judge the proportions, highlights, overlap and sightlines from the pictures.

## Studio inspection

Run [Open Tejas V83.command](../../flight/studio/Open%20Tejas%20V83.command) in Finder on the Mac. Choose a **Blender camera** from the browser. The selector changes the 3D view in Blender. The browser keeps a [fixed background](studio/pilot.off.webp) underneath the live displays. These images show whether the chosen camera reaches the expected part. Workbench lighting does not reproduce the full Cycles finish.

| Browser selection | Workbench capture | Check |
| --- | --- | --- |
| [Head pad](studio/selected-head-pad.webp) | [Headrest and case](studio/head-pad.webp) | Edge binding, dark shoulder and case clearance |
| [Shoulder web](studio/selected-shoulder-web.webp) | [Strap and adjusters](studio/shoulder-web.webp) | Both fittings in the frame |
| [Left ledge](studio/selected-left-ledge.webp) | [Left trim](studio/left-ledge.webp) | Inner roll beside the throttle |
| [Right ledge](studio/selected-right-ledge.webp) | [Right trim](studio/right-ledge.webp) | Panel breaks beside the right bank |

The launcher exposes 38 cameras. The [viewport record](studio/workbench.json) samples 15 distinct camera positions and a second throttle pose at frame 241. The [browser record](studio/browser.json) checks all eight seat and trim camera selections against their returned eye, lens and clipping distance. See the [walkthrough](../../flight/studio/TOUR.md) for the earlier views and the [capture instructions](../../flight/visual/cockpit-11/README.md#studio-captures) for reproduction.

**Mac test record, 30 December IST.** The first V83 walkthrough lost the local browser session while several renders were active. The failure occurred at the Pilot selection during the listening check. A fresh retry passed. A second sequence ran both the camera test and six-stop walkthrough on V80, V81, V82 and V83, and all eight runs passed with the original timeout. The cause of the disconnect is unresolved. These tests use isolated background Blender and a muted browser. They cannot establish DCS camera behaviour.
