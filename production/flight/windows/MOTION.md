# V80 motion in the Windows viewer

Use at [step 5](../../../WINDOWS_START.md#work-down-this-card) on a [separate Tejas copy](../FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior). Run the [stock aircraft](../WINDOWS.md#2-establish-the-windows-control-case) first. Mark the viewer check **BLOCKED** until the independent and combined tests, exporter sample and asymmetric sample with a moving child pass.

**V94 conversion only.** The [six leading-edge slats](../visual/wing-94/WINDOWS.md#conversion-checklist) add two authored actions to the V80/V93 set. Check the mirrored slide and rotation, three painted panels per side, fixed lining and tip lights through the [full sweep](../../evidence/wing-94/README.md). The mapping in DCS remains open. Keep the R3 control case unchanged.

## First checks

Check orientation, scale, materials and glass. Match [parked V80](../../../README.md#open-the-aircraft) with gear down, canopy shut and tanks hidden. Check all four tyre contacts separately. Check [the height and tyre levels](../../evidence/cockpit-07/landmarks/README.md) at the corresponding pose before judging scale. The [Mac pose pairs](../../evidence/mac-live-04/README.md#evidence) use an unloaded stance.

Use the [seven V80 pairs](../../evidence/cockpit-07/landmarks/README.md#matched-camera-views) for stance, doors and both brake recesses. Capture **rest** on load, then **both ends** from the same angle. Rest may match one end. Scrub one group at a time through quarter, half and three-quarter travel and back. Check both sides for clipping or unrelated movement.

### Required for [v0.1](../ROADMAP.md#release-plan)

- [Gear and doors](../../evidence/mac-live-04/review.html#underside/gear100/gear0/pair) · Down at rest. Compare extended and stowed. Check that all wheels disappear and doors close.
  - [Nose](../../evidence/mac-live-04/review.html#bay/gear50/gear0/pair) · The wheel pair folds forward and up. Follow the support, brace, both doors with shared returns and separate leaves.
  - [Mains](../../evidence/mac-live-04/review.html#main/gear50/gear0/pair) · Both supports fold aft, inward and up. Each 97 stays on its plate. Watch both leaves near closure. Compare [the split beside each 97](#main-door-close-up) in transit and at full stow.
- [Canopy](../../evidence/mac-live-04/review.html#canopy/canopy100/canopy0/pair) · Shut at rest. Compare sealed and raised from inside and outside. Rear glass and rim lift together. Windscreen and sill stay fixed.

## Main-door close-up

[Sample 062](../../evidence/mac-live-04/review.html#motion/062) and its return at 130 are **in transit**. Both use 62 of 96 steps between the down and stowed positions, about 64.6% on the preview slider. The nearest [door study](../../evidence/mac-studio-05/06h/doors.html) setting is **65%**. Compare [096](../../evidence/mac-live-04/review.html#motion/096) with **100%** for full stow. These percentages refer to the artwork. They cannot specify viewer arguments.

| Pose | Underside | Port | Starboard |
| --- | --- | --- | --- |
| Closing · 65% | [Both 97s](../../evidence/mac-studio-05/06h/doors/below-far-065.jpg) | [Curved join](../../evidence/mac-studio-05/06h/doors/port-near-065.jpg) | [Curved join](../../evidence/mac-studio-05/06h/doors/starboard-near-065.jpg) |
| Stowed · 100% | [Both 97s](../../evidence/mac-studio-05/06h/doors/below-far-100.jpg) | [Stowed join](../../evidence/mac-studio-05/06h/doors/port-near-100.jpg) | [Stowed join](../../evidence/mac-studio-05/06h/doors/starboard-near-100.jpg) |

The broad dark opening around the outer edge shrinks as the door closes. A thinner dark line follows the curved split beside each 97 at full stow. The [sampled V80 views](../../evidence/cockpit-07/landmarks/README.md#what-lies-behind-the-door-seam) show that some sightlines between those edges reach the strut or well. Compare both lighting directions. Record any new holes, visible wheel parts, flicker or changes in line width at the equivalent pose. The [authored return](../../evidence/cockpit-07/landmarks/README.md#gear-in-both-directions) follows a different path from this reversible slider.

## Later checks if available

You can skip these and mark them **UNVERIFIED**. Steering and contact still need [runway evidence](../FIRST_FLIGHT.md#5-accept-or-hold).

- [Steering](../../evidence/mac-live-04/review.html#nose/steerRight/steerLeft/pair) · Centred with gear down. Fork and both tyres turn together left and right.
- [Upper air brakes](../../evidence/mac-live-04/review.html#brakes/airbrake100/airbrake0/pair) · Flush at rest. Compare shut and raised. Both links follow the plates while surrounds stay fixed.
- [Nose light](../../evidence/mac-live-04/review.html#nose/light/neutral/pair) · Off at rest. Compare both lenses unlit and lit with the surrounding skin.
- [Rudder](../../evidence/mac-live-04/review.html#tail/yawRight/yawLeft/pair) · Centred, then left and right against the fixed fin. The bench supplies only a request.
- [Wing edges](../../evidence/mac-live-04/review.html#trailing/pitchUp/pitchDown/pair) · Neutral, then up and down on each inner and outer panel. [Opposed poses](../../evidence/mac-live-04/review.html#trailing/rollRight/rollLeft/pair) are illustrative.
- [Wheel roll](../live3d/README.md#controls) · Stopped at rest. Check one complete turn in the manual preview. Watch all four hubs and tyres rotate without spinning the supports.
- [Stance](../MAC_MOTION.md#motion-to-complete) · Parked at rest. Compare loaded and unloaded height. Watch for sinking tyres or jumps on return.

## Which objects to follow

Start with a **separate** V80 copy. Inspect an action on its owner and follow the child meshes, modifiers and constraint targets. The [timeline record](../../evidence/cockpit-07/timeline.json) identifies 35 owner bindings for 32 actions. In particular, each nose door shares an action with its return. The other shared action is for the presentation camera.

| Area | What to keep together in the source | What to check in the viewer |
| --- | --- | --- |
| Cockpit opening | `SM_TJ_Body` uses the hidden `SM_TJ_CockpitCut` Boolean operand. | Preserve the evaluated aperture before omitting the cutter. Look down the sill on each side. |
| Nose | `CTRL_TJ_FrontCarrier` has steering rotation and changing translation. The two upper forks and `SM_TJ_V3_NoseStroke` have Hook modifiers targeting `CTRL_TJ_FrontSupport`. | Compare the three shapes at centre, steered and partway through travel. Matching origins alone can miss a detached end. |
| Mains | Each numbered plate follows its support via `CTRL_TJ_MainDoor_L` or `_R`. The separate `MainLeaf` has its own action. | Compare the black gap at each tyre against the leaf edge on the way up and down. |
| Wheels | The `AN_TJ_Roll_Main_L` and `_R` actions include delta rotation during folding as well as wheel spin. | A stationary tyre still needs to turn into the bay. Test spin separately. Frames 1 and 673 agree on stance but the front wheels finish half a turn from their initial orientation. |
| Upper brakes | Each `SM_TJ_AirBrakeDiagonal` uses Stretch To on its side's `REF_TJ_AirBrakeSpot` target. Its parent is the axis, while the target follows the panel. | Watch both ends of each diagonal at intermediate lift and on return. |
| Nose lamps | `AN_TJ_Lens` animates the material node tree shared by both light glass meshes. | Check off and lit independently of gear travel. |

The [surface check](../../evidence/cockpit-07/landmarks/dependencies.json) covers the two Blender files. See [how to repeat it](../visual/cockpit-07/motion/README.md#evaluated-surfaces). It does not establish export support or a simulator argument.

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
