# What can we carry into DCS?

**Scope of this earlier audit.** The Mac proved that controls reach a copy of V80. Windows subsequently added the [R3 single-player build and handling evidence](../windows/phase7/README.md). Use the [V81 transfer notes](../visual/cockpit-08/WINDOWS.md) for the new cockpit controls. The findings below describe the original Mac study.

[Try the six-stop review](TOUR.md) · [Measured source inventory](../../evidence/mac-studio-05/final/inventory.json) · [Input profiles](../module/README.md) · [Windows worksheet](../testbench/WINDOWS-CHECKS.md)

## Where the detail lives

In Blender 5.1.1 the saved first frame produced **1,069,023 evaluated triangles** across 703 visible mesh and curve objects. The check counted the active view layer on an unchanged copy before any preview overlays. This includes the cockpit, 4,474 triangles of presentation scenery and the deployed gear. It excludes hidden surfaces and does not expand instances. The separate P5-r04 count in [the specification](../../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#6--lod-and-performance-trials) covered a different revision and selection.

| Visible artwork | Objects | Evaluated triangles | Share of frame |
| --- | ---: | ---: | ---: |
| H01 display frames | 21 | 351,088 | 32.8% |
| H01 control head | 9 | 161,192 | 15.1% |
| Nose gear and lights | 106 | 99,238 | 9.3% |
| Both main gear groups | 128 | 94,020 | 8.8% |
| Remaining visible surfaces | 439 | 363,485 | 34.0% |

**Keep the full controls.** Together the display frames and control head occupy 47.9% of this count. One bank of 29 keys alone accounts for 65,944 triangles. The [first matched trial](../../evidence/mac-distance-07/README.md) in the [optional gallery](../WINDOWS.md#fresh-checkout) temporarily hid 16 meshes, reducing the evaluated scene by 387,596 triangles. That left blank strips and a visibly bare control head through the canopy. If reduction is needed later, compare a shallow exterior substitute at the same angles. Preserve panel outlines, glints, screen brightness and the detailed seated view. Inspect the gear separately with doors open and shut before reducing wheel or brace detail. Frame-time savings are untested.

![The six displays and their surrounding keys in the Mac preview](../../evidence/mac-studio-05/final/PanelSix.jpg)

## What the source check establishes

| Check | Mac result | What remains open |
| --- | --- | --- |
| File identity | 775 objects, 108 packed images, no loose file images or linked libraries. The launcher checks the original digest before copying and after inspection. | DDS conversion, channel conventions, alpha, paths and livery replacement on the chosen exporter. |
| Visibility and ownership | 17 scene objects disabled for rendering. No visible surface belonged to multiple collections. No collection matched the LOD naming check. | Define dedicated runtime levels and their independent motion parents. Inspect every cross-level dependency. The name check alone cannot identify a working LOD. |
| Presentation | Two cameras, eleven lights and 36 empties need review. Two named actions concern framing and the floor. | Exclude scenery, reference material, test overlays, review cameras and lights. Trace [motion parents and targets](../windows/MOTION.md#which-objects-to-follow) before discarding any empty. |
| Transforms and shading | No visible surface had negative world determinant or non-unit local scale. Five had local rotations. 109 evaluated surfaces lacked a UV layer. The original inventory counted 456 distinct names in evaluated mesh data slots. Use the [face assignments and actual image samplers](../../evidence/cockpit-07/mapping/README.md) to account for object overrides and unused slots. | Check animated transforms, material needs and actual texture use per object. A missing UV layer alone does not prove a visible fault. Materials do not measure draw calls. |
| Motion | All 32 saved action names match the [action inventory](../testbench/motion-map.mjs). The [Mac pose study](../../evidence/mac-live-04/README.md) checks motion separately. | Verify direction, combined inputs, limits, visibility and restoration through actual viewer arguments. None of the 32 has a verified EDM assignment. |
| Cockpit | The [live session](README.md) drives the grips, six display textures, HUD, lamps and optional sound. The nine source files resolve eight local references. | Opening V80 alone plays the authored artwork. DCS must independently supply and validate the controls, cockpit data and graphics. |

The [material worksheets](../../evidence/cockpit-07/mapping/README.md) exclude the eight visible presentation surfaces. On V80 they find 473 face-used materials on 695 surface objects. The optional Phase 7 copy uses 479. Both include 94 packed images in the parked aircraft and reach 97 over the sampled options. Preserve the remaining images until other uses are checked.

For a direct comparison with the installed Blender, use the [Python check](../WINDOWS.md#check-v80-in-the-installed-blender) on the Windows checkout. It calls the same inspection script without launching Studio.

## Reproduce on Mac

Run at the repository root. The inventory command opens a byte-identical temporary copy in background Blender with automatic scripts disabled. It does not start a server, save a scene, export a model or require the EDM add-on.

```sh
node production/flight/studio/doctor.mjs
node production/flight/live3d/run.mjs --studio --inventory
node production/flight/studio/test-handoff.mjs
node production/flight/testbench/check.mjs --json --v80
```

See the [prerequisites](README.md#local-verification) and [sample report](../../evidence/mac-studio-05/final/doctor.json). The doctor exits with an error for a missing core Studio requirement. It lists optional test dependencies separately. Only an actual run establishes that an executable works. The [test cases](test-handoff.mjs) reject changed action names, inconsistent counts, missing dependencies and reused screenshots. Use the [real controller checklist](../testbench/CONTROLLER.md) when hardware is available. Controller tests to date use a mock.

## Windows and viewer checklist

The [Eagle Dynamics exporter guide](https://github.com/EagleDynamics/Blender-EDM-Exporter#readme) lists the Blender 5.1 family among supported versions. The [platform selector](https://github.com/EagleDynamics/Blender-EDM-Exporter/blob/8562a71d07707a3194ddee4ad1fcf8e4a44ab50b/io_scene_edm/pyedm_platform_selector.py#L7-L20) uses native bindings on supported Windows builds and the [export guard](https://github.com/EagleDynamics/Blender-EDM-Exporter/blob/8562a71d07707a3194ddee4ad1fcf8e4a44ab50b/io_scene_edm/__init__.py#L540-L546) requires those bindings. Record the release tested on Windows. At the time of this Mac audit the Windows tests were pending. The subsequent [Windows R3 record](../windows/phase7/README.md) documents the earlier aircraft in DCS. The V81 cockpit still needs its own export, viewer checks and game captures.

1. **Control case** · Record the actual host, game version, distribution and controller. Test an unmodified free aircraft first, then a separate permitted test package. Confirm player entry, inputs, indications, reload and restart. Use the [first-flight plan](../FIRST_FLIGHT.md).
2. **Exporter and viewer** · Independently of the player package, verify the matching exporter sample and an asymmetric test object with transparency and one moving child. Record orientation, dimensions, ground reference, materials and motion. Keep the original separate.
3. **Exterior copy** · Begin Tejas conversion after the [combined test](../FIRST_FLIGHT.md#integration-check-before-the-tejas-export) and both tool samples pass. Compare adjacent levels at matched camera settings, then approach and retreat. The [trial sizes](../../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#6--lod-and-performance-trials) are review suggestions. Check the wing, cockpit glints, markings, gear, shadows and transparency. Check each motion and a combined pose before and after reload.
4. **In simulator** · Verify registration, live instrument source, external and cockpit agreement, physical input release and re-entry. Measure actual frame times and texture residency with single and multiple aircraft. Save build details and dated observations in the [worksheet](../testbench/WINDOWS-CHECKS.md).

[Runtime gate P6](../../QUALITY_GATES.md) remains open. No Mac test in this report changes the production gate.
