# V81 · Pilot controls

[Complete aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V81.blend) · [Mac launcher](../../flight/studio/Open%20Tejas%20V81.command) · [Original Windows captures](../dcs-v80-phase7-r3/README.md) · [Verified assembly](manifest.json)

[![V81, looking down at the panel and seat](frames/lap.day.after.webp)](frames/lap.day.after.webp)

V81 puts the rounded throttle, fixed switch banks and recessed footwells on the complete V80 exterior with the selected Phase 7 panel. The aircraft is a fictional Mk1, LA-5097. The front panel appearance comes from `6f1636a3`. The Windows game package is still [V80 Phase 7 R3](../../flight/windows/phase7/README.md). The renders here show the new Blender source.

| Inspect | Original DCS R3 | V80 with selected Phase 7 finish | V81 |
| --- | --- | --- | --- |
| Look down | [Game](../dcs-v80-phase7-r3/cockpit/05-stick.jpg) | [Before](frames/lap.day.before.webp) | [After](frames/lap.day.after.webp) |
| Forward | [Game](../dcs-v80-phase7-r3/cockpit/01-forward.jpg) | [Before](frames/pilot.day.before.webp) | [After](frames/pilot.day.after.webp) |
| Look left | [Game](../dcs-v80-phase7-r3/cockpit/02-left.jpg) | [Before](frames/left.day.before.webp) | [After](frames/left.day.after.webp) |
| Look right | [Game](../dcs-v80-phase7-r3/cockpit/03-right.jpg) | [Before](frames/right.day.before.webp) | [After](frames/right.day.after.webp) |
| Front display bank | [Game](../dcs-v80-phase7-r3/cockpit/04-instruments.jpg) | [Before](frames/instruments.day.before.webp) | [After](frames/instruments.day.after.webp) |
| Throttle | | [Before](frames/grip.day.before.webp) | [After](frames/grip.day.after.webp) |
| Right console | | [Before](frames/bank.day.before.webp) | [After](frames/bank.day.after.webp) |
| Toe pads and heel trays | | [Before](frames/feet.day.before.webp) | [After](frames/feet.day.after.webp) |

## What changed

- **Throttle.** A continuous grip with an inset thumb cup, ribbed roller, restrained red button and small fasteners replaces the flat top. The stem and shoe travel with the grip. Witness marks, guide and adjacent panel stay fixed. The [pilot interview](https://www.sfte-india.in/flying-fighting-in-hal-tejas-interview-with-test-pilot-rajeev-joshi/) supports an adjacent control panel. [Mason Controls](https://www.masoncontrols.com/products/controls/throttle-grip/) informed moulded surface treatment. Cap shapes, count and exact positions remain estimates.
- **Footwells.** The [2016 Udayblr photograph](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) suggests rounded, relatively smooth faces and short transverse glints. This study uses option A with rolled outer edges, inset faces, end fittings, a darker rear recess and restrained wear on the trays. The 276 mm centre spacing and 19° lean belong to the existing model. Tread, support details and installed variant remain uncertain. The faces stay fixed.
- **Consoles and rails.** The [Delhi Defence Review image](https://x.com/delhidefence/status/1088737396886302725) supports separated dark plates, exposed structural edges and varied control heights. The airframe and exposure date are unclear. [Korry](https://www.korryelectronics.com/Products/Switches) and [OEP](https://oep.com/Products/ControlKnobs/controlknobs2.aspx) informed switch and dial finishes only. The labels, colour choices and groupings are illustrative. No supplier identity or switch function is inferred.

The artists built this geometry and its four packed maps in code. The visual decisions came from human review of the design mockups and repeated inspection of the renders. The comparison uses no photographic texture patches or other aircraft's game assets.

## Mac Studio

Double-click [Open Tejas V81.command](../../flight/studio/Open%20Tejas%20V81.command). Choose a view in the browser's **Blender camera** menu. Watch the grip in Blender while moving the throttle. The browser overlays six live local display images on a [still V81 background](studio/pilot.off.webp). The [original launcher](../../flight/studio/Open%20Tejas%20Studio.command) remains available for V80.

The following [Workbench stills](studio/workbench.json) reproduce camera placement in background Blender at frame 241. They show the solid texture preview with cold displays. The close inspection positions can sit outside the pilot viewpoint.

[Look down](studio/look-down.webp) · [Throttle grip](studio/throttle-grip.webp) · [Slot at idle](studio/throttle-slot.webp) · [Slot at full travel](studio/throttle-slot-full.webp) · [Footwells](studio/footwells.webp) · [Left console](studio/left-console.webp) · [Right console](studio/right-console.webp) · [Right rail](studio/right-rail.webp)

## Evidence and limits

The five 3440 × 1440 game frames arrived at `f18694de` and show the module built at `d7c93b67`. [The fitted angles](../../flight/visual/cockpit-08/cameras.py) use one fixed eye and ten manually picked display corners per image. Residuals on those same points range from 4.62 to 10.67 px RMS, peaking at 17.30 px. They describe the fit to the display corners only. Lighting, perspective, screen content, canopy reflections and background differ. The diagnostic close-ups use independent cameras.

The [reopen report](manifest.json) covers the V81 hash, protected geometry, existing material graphs, 32 inherited actions and the 11 replaced meshes. The lever shoe initially intersected the old return halfway through its travel. After the guide was raised, 111 sampled positions along the illustrative 55 mm stroke had no detected triangle intersections with the checked neighbours. That sampled result establishes neither continuous clearance nor real travel.

The [full presentation check](motion.json) compared V80 and V81 at all 673 integer frames. The 775 world transforms, visibility, active camera and bound values matched numerically at each sample. The two raw frame digests differ because 193 values changed the sign of zero. Between-frame motion and runtime performance are outside that check.

Studio's control test used 33 synthetic cases from the [actual R3 Lua scripts](../../flight/visual/cockpit-08/r3_probe.lua), six moving grip parts, ten fixed control objects, six display buffers, HUD and five lamp windows. The browser test exercised 30 cameras. Repeat the [Windows viewer and game checks](../../flight/visual/cockpit-08/WINDOWS.md) on a separate export before drawing conclusions about DCS.
