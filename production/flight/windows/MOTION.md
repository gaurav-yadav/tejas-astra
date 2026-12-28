# V80 motion in the Windows viewer

Use at [step 5](../../../WINDOWS_START.md#work-down-this-card) on a [separate Tejas copy](../FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior). Run the [stock aircraft](../WINDOWS.md#2-establish-the-windows-control-case) first. Mark the viewer check **BLOCKED** until the independent and combined tests, exporter sample and asymmetric sample with a moving child pass.

## First checks

Check orientation, scale, materials and glass. Match [parked V80](../../../README.md#open-the-aircraft) with gear down, canopy shut and tanks hidden. Check all four tyre contacts separately. Check [the height and tyre levels](../../evidence/cockpit-07/landmarks/README.md) at the corresponding pose before judging scale. The [Mac pose pairs](../../evidence/mac-live-04/README.md#evidence) use an unloaded stance.

Capture **rest** on load, then **both ends** from the same angle. Rest may match one end. Scrub one group at a time through quarter, half and three-quarter travel and back. Check both sides for clipping or unrelated movement.

### Required for [v0.1](../ROADMAP.md#release-plan)

- [Gear and doors](../../evidence/mac-live-04/review.html#underside/gear100/gear0/pair) · Down at rest. Compare extended and stowed. Check that all wheels disappear and doors close.
  - [Nose](../../evidence/mac-live-04/review.html#bay/gear50/gear0/pair) · The wheel pair folds forward and up. Follow the support, brace, both doors with shared returns and separate leaves.
  - [Mains](../../evidence/mac-live-04/review.html#main/gear50/gear0/pair) · Both supports fold aft, inward and up. Each 97 stays on its plate. Watch both leaves near closure.
- [Canopy](../../evidence/mac-live-04/review.html#canopy/canopy100/canopy0/pair) · Shut at rest. Compare sealed and raised from inside and outside. Rear glass and rim lift together. Windscreen and sill stay fixed.

## Later checks if available

You can skip these and mark them **UNVERIFIED**. Steering and contact still need [runway evidence](../FIRST_FLIGHT.md#5-accept-or-hold).

- [Steering](../../evidence/mac-live-04/review.html#nose/steerRight/steerLeft/pair) · Centred with gear down. Fork and both tyres turn together left and right.
- [Upper air brakes](../../evidence/mac-live-04/review.html#brakes/airbrake100/airbrake0/pair) · Flush at rest. Compare shut and raised. Both links follow the plates while surrounds stay fixed.
- [Nose light](../../evidence/mac-live-04/review.html#nose/light/neutral/pair) · Off at rest. Compare both lenses unlit and lit with the surrounding skin.
- [Rudder](../../evidence/mac-live-04/review.html#tail/yawRight/yawLeft/pair) · Centred, then left and right against the fixed fin. The bench supplies only a request.
- [Wing edges](../../evidence/mac-live-04/review.html#trailing/pitchUp/pitchDown/pair) · Neutral, then up and down on each inner and outer panel. [Opposed poses](../../evidence/mac-live-04/review.html#trailing/rollRight/rollLeft/pair) are illustrative.
- [Wheel roll](../live3d/README.md#controls) · Stopped at rest. Compare loop start and finish. Watch all four hubs and tyres rotate between matching ends without spinning the supports.
- [Stance](../MAC_MOTION.md#motion-to-complete) · Parked at rest. Compare loaded and unloaded height. Watch for sinking tyres or jumps on return.

## Windows evidence

The [map](../testbench/motion-map.mjs) links 16 of [32 actions](../../evidence/mac-studio-05/final/inventory.json) to bench signals. Four wing panels, four wheel spins and root settle lack entries tied to a bench output in that table. The [Mac preview](../live3d/rig.py) separately mixes illustrative pitch, trim and roll requests for the four wing panels. Five synthetic display actions are preview only. Exclude framing and floor motion. **All EDM arguments are unassigned.** Leave unknowns blank.

The [673-frame comparison](../../evidence/cockpit-07/ASSEMBLY.md#what-survived-the-save) covers authored Blender keys and their evaluated results on a saved copy. Keep the frame number, bench signal and observed viewer argument in separate fields.

Recheck rest and a [combined pose](../../evidence/mac-live-04/review.html#exterior/combined/neutral/pair) after viewer reload and across available LODs. [P6](../../QUALITY_GATES.md) remains open.

Append one block per family to local `RESULTS.md`. Put capture IDs in [Tejas in viewer](../testbench/WINDOWS-CHECKS.md#first-flight-evidence). Keep source and derivative hashes and tool versions with the run.

```text
Family / side ____   Visible parent ____   Date, time and viewer build ____
Verified EDM argument ____   Evidence source ____   Range ____   Direction ____
Rest ____   End A ____   End B ____   Travel and return ____
Combined ____   Viewer reload ____   LOD pair ____
Result ____   Capture IDs ____   First mismatch or blocker and repeat steps ____
```
