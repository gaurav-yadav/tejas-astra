# Where the Mac preview gets its details

[Open the photo guide](../../../Tejas-Mk1-photo-guide.html) · [Cockpit comparisons](../cockpit/footage.html#variants) · [Phase 5 captures](../../evidence/mac-studio-05/README.md) · [Comparative design study](RESEARCH.md)

The visual target is a single-seat IAF Mk1 of the FOC era. LA-5022 is an exterior reference. The artwork carries fictional LA-5097 markings. No interior photograph in the [cockpit research](../cockpit/RESEARCH.md) establishes the exact panel installed in LA-5022.

## How to read the evidence

**Observed** means a feature is visible in an identified local reference. **Inferred** means the artist used additional views, an exhibit or symmetry to fill a gap. **Authored** means the timing, value or mapping was chosen for the demo. **Verified on Mac** describes a software check. Passing that check cannot change the strength of the aircraft evidence.

| Feature | Evidence and confidence | Decision for the player |
| --- | --- | --- |
| Overall proportions | The [visual specification, section 2](../../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#2--scale-proportions-and-shape-approval) treats the published HAL envelope as provisional. Endpoints, gear condition and variant limit its precision. | Use the [reviewed V80 shape](../../evidence/mk1-exterior/log/V80.md) on a copy. Keep its proportions while changing cameras. |
| Main panel and upper instruments | **Observed** on the right in the [IAF LIMA19 A2 and A3 frames](../../../References/Cockpit-19/README.md). **Inferred** on the left using the HAL exhibit. The [layout comparison](../cockpit/RESEARCH.md#layout-choice-for-views-09-and-10) distinguishes single-seat, tandem and exhibition evidence. | Keep the high pair and lower central display. Allow a closer view for reading. The preview leaves the opening around the HUD visible in Pilot. The [Mk1 HUD illustration](https://www.csio.res.in/upload/PDF/hud-lca.pdf#page=1) supports green marks over an outside view. The artwork uses an independent overlay. |
| Switches and legends | The [H01 hardware review](../../evidence/hardware-h01/README.md) records which supplier views support the keypad and bezel shapes. A visible button does not establish what pressing it does. | Keep browser controls named and visibly selected. Keep the three V80 main faces and add the three smaller readouts at their existing windows on the copy. |
| Surface motion | **Observed** visible changes in [local landing footage](../../../References/Motion-19/README.md). [V72](../../PROGRESS.md) records conflicting airbrake views. Video edits and perspective limit angle and time estimates. | Reuse the artist's [motion curves](../MAC_MOTION.md). The [pose mixer](../live3d/rig.py), grip movement, trim weight and camera positions are authored. None establish the real control law. |
| Power and instruments | **Authored** in [systems.lua](systems.lua). The 1 s lamp check, 3 s quick test, 2 s fade, 55–100% RPM sweep, 15% fuel warning and consumption are arbitrary. The full bar reuses the existing [panel fixture](../module/Tejas-Mk1/Cockpit/Scripts/panel_state.lua) of 1,636 kg for continuity. | The default is user-paced. The separate link check counts actual artwork bindings. The [timing evidence](RESEARCH.md#what-the-clock-measures) gives no Mk1 startup duration. The five [lamp assignments](lights.py) are for the demo. |
| Optional audio | **Authored** in [the browser](../testbench/web/sound.mjs). No identified Mk1 reference establishes the levels, pitches or alert patterns. | Sound is off by default. Timing follows the preview's actual readback. Visible labels and lamps carry the information independently. |
| DCS architecture | [Prior DCS source notes](../SOURCES.md) distinguish publisher material from community registration examples, including the Gripen and J-10 projects. These examples concern mod structure. | Keep aircraft artwork, input profiles and the test harness separable. Other aircraft provide no Tejas performance data or copied cockpit assets. |
| What actually runs | **Verified on Mac** by the [checkpoint reports](../../evidence/mac-studio-05/README.md). | Compare input, Lua response, evaluated Blender transforms and captured pixels. A real controller, exported model and in-simulator response require separate evidence. See the [Windows checks](../WINDOWS.md). |

## Design choices

A pilot should be able to answer three questions from the preview. Which control did I use? What changed on the aircraft? Can I see that change from the seat or from an exterior camera? For example, hold right roll in Panel, check the stick and horizon, then repeat in Trailing edges to see the opposed movement. The two views exercise the same input.

The lighting and display design keeps missing data visibly missing, separates a deliberate lamp test from a real status indication in the demo, and uses written labels with colour. This is the design rationale for the game artwork. The project has no verified basis for attributing that reasoning to the aircraft designers. Add a dated, variant-specific source before reclassifying any authored value as observed.
