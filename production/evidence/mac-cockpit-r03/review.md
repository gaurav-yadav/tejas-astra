# Tejas Mk1 · View from the seat · Mac r03

18 December 2026 · **Independent visual check complete · Awaiting user review** · The accepted [P5-r04 exterior](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) remains the sole master.

[Open the comparison viewer](review.html) · [Open the local Blender study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-cockpit-r03/Tejas-Mk1-cockpit-r03.blend) · [Try the instruments](../../flight/cockpit/displays/index.html) · [Annotated photographs](../../flight/cockpit/references.html) · [Mac checklist](../../flight/MAC_TODO.md)

**The main decision is the viewing angle.** The [proposed view](review.html#forward) fits the runway centreline, horizon and both test instruments at once. The camera looks down 17° with a 92° horizontal field of view. From the same position [looking level](review.html#level-eye), the readings fall below the frame. Retain the downward view for this first review. Confirm the default view before putting more work into the panel.

## What to try

1. In **Daylight → Level**, drag **Split view**. The left half shows the original exterior model from the same eye. The study retains the head-up display glass, with no symbols on it. Judge the large readings here before opening [Panel](review.html#panel), which uses a narrower lens.
2. Select a preset and switch between **Daylight** and **Shade**. The same readings should remain legible. [Lost](review.html#forward-lost) clears the left value and right needle. The lower centre always says PAGE UNAVAILABLE. The stills show different display images on the same parked model. The [interactive demo](../../flight/cockpit/displays/index.html) is separate.
3. Compare the [left](review.html#left) and [right](review.html#right) shoulders, [lap](review.html#lap) and [rear left](review.html#turn-L) and [rear right](review.html#turn-R) turns. At 99° the outside remains visible past the harness. At 144° the headrest takes up much of the view. There is no sideways head motion. The seat and straps came from the exterior and look angular up close.
4. In [Shade → Level](review.html#forward-shade) and the [left](review.html#console-L) and [right](review.html#console-R) console views, split against r02. Inspect the edge below the moving rim. In **Exterior**, compare against P5-r04 at frames 1, 49 and 73. Check both sides and the [whole aircraft](review.html#quarter).
5. In the Blender study, render frame 1 with **F12** for the parked level preset. The three level images are packed. Changing browser presets has no effect on Blender. The extra artwork is under **11 | Cockpit study**. The **Review • Horizon and fill** collection holds the eye camera, two fill lights and a synthetic runway and skyline. The review world, lights, backdrop and camera are viewing aids.

## Review result

**PASS for the seated visual question.** Zeno independently checked the saved r03 file hash and its actual images. No blocking visual issues were observed. The review covers the interior, glass, test states and continuity of the clean exterior. It leaves the accepted exterior and production gates unchanged.

- **From the seat** the reviewer could see the horizon and read the values below in all twelve day and shade images, including the distinction between zero and unavailable. Both readings fall outside the level-gaze image. The closer panel view was excluded from the readability decision.
- **Left** — the [new liner](console-L.png) covers the background seen beside the [previous console](../mac-cockpit-r02/console-L.png). The [shoulder view](left.png) retains a broad view outside. The [closed](review.html#ext-L), [part-open](review.html#ext-L-mid) and [open](review.html#ext-L-open) comparisons show a consistent sill and shell outline.
- **Right** — the [liner beside the pad](console-R.png) also covers the [previous gap](../mac-cockpit-r02/console-R.png) without visibly interfering with the controls. The [shoulder view](right.png) retains an outside view. The [closed](review.html#ext-R), [part-open](review.html#ext-R-mid) and [open](review.html#ext-R-open) comparisons show no apparent protrusion.
- The [r03 quarter](quarter.png) is visually consistent with the [accepted quarter](../P5-r04/new_qR_001.png). The overly light exterior glass from r01 is no longer apparent in the inspected projections. Both deeper shoulder turns retain substantial headrest obstruction. Fine control labels, console details, continuous clearance and real occupant fit remain open.

| Demo key and state | Indicated airspeed | Vertical speed | Matched 1920 × 1080 stills |
| --- | --- | --- | --- |
| 1 · Level | 245 KT | 0 FT/MIN | [Day](forward.png) · [Shade](forward-shade.png) |
| 2 · Climb | 286 KT | +1500 FT/MIN | [Day](forward-climb.png) · [Shade](forward-climb-shade.png) |
| 3 · Descent | 312 KT | −1000 FT/MIN | [Day](forward-descent.png) · [Shade](forward-descent-shade.png) |
| 4 · Valid zero | 0 KT | 0 FT/MIN | [Day](forward-zero.png) · [Shade](forward-zero-shade.png) |
| 5 · Disconnected | DATA LOST | DATA LOST, no needle | [Day](forward-lost.png) · [Shade](forward-lost-shade.png) |
| 6 · Restored | 268 KT | +500 FT/MIN | [Day](forward-restored.png) · [Shade](forward-restored-shade.png) |

The demo uses **P** or either **PAGE** bezel for the same page command. **− / +** changes the brightness of the screens. The shaded Blender views instead reduce the cabin illumination while keeping the same screen artwork. The scenery is a sightline aid and the test readings deliberately differ from the parked pose.

## What changed and why

- **[r01](../mac-cockpit-r01/review.md) · Interior.** The coordinator branched from the hash-verified exterior, then built a hood, display surrounds, two inactive upper instrument faces, keypad, centre grip, left throttle proxy, side banks, two foot recesses and trim. The vacant seat, original glass surfaces, bow and existing motion were retained. The [layout brief](../../flight/cockpit/LAYOUT.md) separates the photographed arrangement from the proposed controls and screen assignments. A clearer inward material improved visibility, but the dark crown was also lighter from outside.
- **[r02](../mac-cockpit-r02/review.md) · Glass.** Starting directly from r01, the coordinator confined the reduced inward reflection to the area near the study eye. Compare [r01](../mac-cockpit-r01/ext-R.png), [r02](../mac-cockpit-r02/ext-R.png) and [P5-r04](before-ext-R.png). The outer shading returns while the runway remains visible from the seat. This Blender shader varies with viewer position relative to the pane. The raised canopy moves away from the eye. Its response during continuous movement, head tracking and simulator rendering is unverified.
- **r03 · Sills.** A pale line along both closed rims in the [r02 shade render](../mac-cockpit-r02/forward-shade.png) was a view through to the background. The coordinator opened r02 directly, added two dark fixed liners to the study collection and fitted the right one around a small existing pad. [New shade view](forward-shade.png). The sills, canopy and original actions were left intact. The strip profiles are inferred artwork.

The coordinator used [Blender Python](../../flight/cockpit/study.py) for the geometry, [material change](../../flight/cockpit/glass.py) and [liners](../../flight/cockpit/sills.py) in isolated background sessions. No hand mesh edits or writes to a live scene. Source choice, photo landmarks, camera judgement and visual comparisons were made by inspection. Godel checked reference coverage, Carver made the offline demo and Schrodinger mapped [future software responsibilities](../../flight/cockpit/CONNECTIONS.md).

## Evidence and limits

- [Study record](study.json) · Blender 5.1.1. The proposed eye is (2.913, 0, 2.681) in aircraft-root art coordinates with X forward, Y left and Z up. The master and its direct descendants are identified by SHA-256. [Cameras](../../flight/cockpit/views.py) match the before and after projections within each comparison. Photo viewpoints, field of view, equipment and occlusion differ. No single interior picture confirms an operational Mk1 batch, eye position, panel depth or the complete console arrangement. A seat-type reference does not verify the geometry of this existing seat. See [photo credits and limits](../../../References/Cockpit-18/README.md).
- [Reopen check](reopen.json) · The study opens on the clean frame with 8 existing images and 3 packed screen faces. No external file dependencies were detected. The original geometry checks and transforms at 18 sampled poses agree with the master. No new fixed-to-moving surface crossings were detected at integer frames 25–73. The three single display planes are intentional. The 44 added cockpit objects evaluate to 142,212 triangles with modifiers. This is a review mesh. Runtime cost, material conversion, LOD and simulator performance remain open.
- [Prior seam samples](../mac-cockpit-r02/sill-check.json) · [Retest](sill-check.json) · [Method](../../flight/cockpit/seamprobe.py). All six selected rays formerly reached the runway. Each now meets a liner. A broader sample along both rims also found no direct background hits. Some samples land on the seat. The checks cover a fixed eye and omit the ends of the paths. They cannot establish occupant clearance or fidelity to the aircraft.
- [Browser checks](browser.json) · [Viewer checks](viewer.json) · [Image record](captures.json). The browser supplied the display artwork. The [offline checks](../../flight/cockpit/capture.mjs) compared image hashes across key and button selection, loss, recovery, brightness and page changes. The local viewer passed 33 image selections and 12 split comparisons. The [renderer](../../flight/cockpit/render.py) checked the preset image hashes and loaded non-level variants only in memory. Original captures came from P5-r04 and were reused. An additional direct frame-1 render without that script showed the same sightline and readings.

## What stays open

The [Windows control case](../../flight/FIRST_FLIGHT.md#1-establish-a-control-case), [flight and avionics choices](../../flight/FIRST_FLIGHT.md#2-decide-what-to-reuse) and [restart check](../../flight/FIRST_FLIGHT.md#integration-check-before-the-tejas-export) still require a simulator. The two indications remain synthetic. All controls in the mesh are static. No pilot, live avionics, flight behaviour, export or runtime acceptance has been added. The Mac pass took about 45 minutes including research, rendering and independent review. The project stops here for user review before promotion or expansion.
