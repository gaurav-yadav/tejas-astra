# V85 · The pilot station

[Full aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V85.blend) · [V84 comparison](../cockpit-12/README.md) · [Build](../../flight/visual/cockpit-14/README.md) · [Materials and fit](../../flight/visual/cockpit-15/README.md) · [Windows handoff](../../flight/visual/cockpit-14/WINDOWS.md)

**Follow-up.** [V86](../cockpit-17/README.md#review-decision) revisits both problems. The hold below belongs to this saved V85 study.

**Held for correction.** The [matched gallery](review.html#lap/day/split) shows an unintended black wedge under the right tray. See the [tray edge](review.html#edgeBank/day/split) and [underside](review.html#skirtR/day/split). The tray and its skirt share part of a plane. Two visual reviews independently flagged the same defect. A separate review flagged exaggerated fabric ripples on the [seat](review.html#pad/day/split) and [inner bolsters](review.html#trackR/day/split). V85 stays available for comparison. Use V84 until a checked successor is available.

The V85 Blender source keeps the V80 exterior and Phase 7 front-panel finish. It revises the lower controls, both side consoles, the footwells and the seat front in a copy of V84. The [R3 game captures](../dcs-v80-phase7-r3/README.md#from-the-pilot-seat) still show the earlier Windows package.

## What the images establish

The [2019 vacant cockpit](https://x.com/delhidefence/status/1088737396886302725) shows tall dark pads with rounded lower corners, a distinct floor on each side of the stick, a pale break across the right deck and a dark cluster of dials beside the seat. The left guide is only partly visible. Earlier [images and notes](../../flight/visual/cockpit-13/README.md#what-we-could-see) support shallow side runs and raised controls. There is no common calibrated eye, exposure or confirmed identical aircraft across those sources.

The V85 insert under the right display is lower so the rocker below the bezel stays visible. The new dial faces, toggle counts, small indices, guide cover, cloth grain and scuff paths are artist interpretations. The pads and side controls remain fixed. No new command or simulated indication follows from these details.

## Read the comparisons

The [capture record](captures.json) identifies both sources, all 72 matched pairs and the five Windows comparisons. Use **Split** and drag across a feature. **Two-up** keeps the complete silhouettes visible. For each of the five wide daytime shots, **Phase 7** compares the starting cockpit with V85 and **R3** substitutes the Windows screenshot. The game camera and lighting are approximate. Night and grazing light are Mac studies. The offline browser check exercised every pair, all five R3 and Phase 7 overlays, the split, keyboard controls, zoom and narrow layouts.

| Matched angles | What to check |
| --- | --- |
| [Look down](review.html#lap/day/game) · [Right in R3](review.html#right/day/game) · [Vacant seat](review.html#seatGuide/day/two) | The rocker below the right display is clearer. The seated view still loses part of each bank behind the cushion. The vacant photo looks down from farther above and uses a different lens. |
| [Throttle shell](review.html#mould/day/split) · [Idle](review.html#idle/day/split) · [Half](review.html#mid/day/split) · [Full](review.html#slot/day/split) | The new split follows the grip. The moving shoe stays between the guides. There is a small offset from the painted idle index and some faceting on the rib. |
| [Toe pad](review.html#frontToe/day/split) · [Opposite side](review.html#frontOther/day/split) · [Grazing light](review.html#feet/rake/split) | Both pads have deeper edges, collars and a visible gap over the trays. Their tone still looks lighter than the vacant cockpit reference. The tight toe crops miss part of each lower rim. |
| [Dials](review.html#keyRows/day/split) · [Night](review.html#keyRows/night/two) · [Left rail](review.html#linL/day/split) · [Right rail](review.html#linR/day/split) | The lower right insert clears the rocker. Passive indices lose contrast at night. Small triangular highlights under the rails also appear on V84. |
| [Front fold](review.html#boot/day/split) · [Behind the grip](review.html#rearBoot/day/split) · [Pull and roll left](review.html#rollL/day/split) · [Pull and roll right](review.html#rollR/day/split) | The sharp pinch below the grip is softer. The fabric still looks rounder than the photograph. The two roll poses include rear travel. |
| [Seat](review.html#seat/day/split) · [Front roll](review.html#pad/day/split) · [Strap edge](review.html#hip/day/split) | Broad horizontal ripples and directional streaks show up across the darker cushion. The photographed textile reads finer. The lap fittings remain separated. |
| [Open left](review.html#lidL/day/split) · [Open right](review.html#lidR/day/split) · [Closed left](review.html#glassL/day/split) · [Closed right](review.html#glassR/day/split) | Frames 73 and 1 give corresponding open and closed views. Glare still limits visibility on the right. |
| [Night at idle](review.html#portIdle/night/split) · [Full travel](review.html#portFull/night/split) · [Right bank](review.html#starboardBank/night/split) | Compare the lit marks with the passive details. The grip hides some of the upper controls when advanced. |
| [Pilot-only study](../cockpit-16/README.md) | An optional smaller copy, with the same right-tray issue. Its matched views test isolation, independent of the review against V84. |

## Checks on the saved source

- [Aircraft and artwork record](manifest.json) · Thirteen replacement meshes share the same object identities. The local artwork dropped from 67,488 to 59,776 triangles, mainly through simpler rails. The recorded mesh sum is 1,158,135 for the full scene. This is an inventory for the Mac scene.
- **Projection.** At 3440 × 1440 the closest rocker-to-panel gaps in the five fitted eyes are 10.93 px on the left and 12.75 px on the right. The separate shelf detail still overlaps in projection by up to 1.67 px on the left. The smallest right shelf gap is 1.03 px. Small changes in zoom, eye or sampling can erase that margin. The views do not establish physical clearance on an aircraft.
- **Surface and fit.** The checks follow 436 individual solid pieces to their supports. They compare the remaining geometry and shader graphs and protect unrelated atlas pixels. The [extraction](../../flight/visual/cockpit-14/transfer_station.py) verified the 50-part inventory and ten sheets twice. Five image files changed under their earlier names.
- **Movement.** The [motion comparison](motion.json) covers 673 frames. The separate input replay sampled 33 cases, six screens plus HUD and five lamp regions. Additional checks sampled 225 centre positions, 111 throttle positions and 97 canopy poses. The documented Mac procedure reproduced both JSON records byte for byte.

The art still needs conversion, viewing, simulator captures, a reload and a runtime test on Windows. These checks cannot establish DCS compatibility, performance or visual fidelity on their own.

## Studio inspection

From Finder, use [Open Tejas V85](../../flight/studio/Open%20Tejas%20V85.command) to launch V85. [Open Tejas V84](../../flight/studio/Open%20Tejas%20V84.command) keeps the previous pilot station. Choose **Blender camera** in the [Mac walkthrough](../../flight/studio/TOUR.md).

| Blender inspection | Browser selection | Look for |
| --- | --- | --- |
| [Throttle shell](studio/throttle-shell.webp) | [Select](studio/selected-throttle-shell.webp) | Mould split, thumb wheel and red switch |
| [Right dials](studio/right-dials.webp) | [Select](studio/selected-right-dials.webp) | Tapered plate edge and index direction |
| [Right pedal](studio/right-pedal.webp) | [Select](studio/selected-right-pedal.webp) | Recessed face and collars below the display |
| [Boot folds](studio/boot-folds.webp) | [Select](studio/selected-boot-folds.webp) | Gathered folds beneath the stick collar |

The [Workbench record](studio/workbench.json) covers 23 inspection positions and a separate full-travel pose at the throttle slot camera. The [browser record](studio/browser.json) verifies 16 selections against actual Blender replies. The local V85 run exercised 46 camera presets, stick movement and return, display changes, power and shutdown. Workbench establishes framing. Use Cycles for the surface comparison. [Repeat these checks](../../flight/visual/cockpit-14/README.md#studio-and-browser).
