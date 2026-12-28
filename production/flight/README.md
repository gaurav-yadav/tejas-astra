# Tejas Mk1 · Cockpit and flight model reuse

**Feasibility notes from 17 December 2026.** For the current work order start with [the Windows session card](../../WINDOWS_START.md).

[Windows handoff](WINDOWS.md) · [Build order and release plan](ROADMAP.md) · [Source walkthrough and reuse terms](SOURCES.md) · [First-flight checklist](FIRST_FLIGHT.md) · [Existing exterior](../../README.md)

**Recommendation.** Keep the Tejas exterior. Give the player a small original cockpit, a clear forward view and working flight instruments. Assume single-player use and no paid modules. After the Windows control case works, spend at most an hour on the installed Su-25T avionics route if there is a documented, permitted way to use it. Separately check whether a Standard Flight Model (SFM) can support player control on the target build. If it cannot, the IGServal External Flight Model (EFM) template is a candidate fallback pending source, licence, build and runtime checks.

The projects below demonstrate ways to reuse **one layer at a time**. None establishes both the rights and compatibility needed to transplant a complete modern fighter cockpit and flight module for this project. Start with the few instruments needed for a circuit. Each one still needs a compatible source of live data.

## What can we borrow?

| Candidate | What the evidence supports | Decision for this aircraft |
| --- | --- | --- |
| **Existing JF-17 cockpit and avionics** | The [Community J-10](https://github.com/whisky-actual/Community-J-10/blob/6568a550168375a870c2b487240b36cf3176a779/README.md#L1-L4) reports using both. The separate [JF-39](https://github.com/whisky-actual/JAS-39-C-by-Whisky-Acutal/blob/2753de663cdabef742c6536868cf82486ca2ef0e/README.md#L3-L5) requires JF-17 ownership. Both document [changes to the main installation](SOURCES.md#what-a-full-cockpit-swap-costs). | Closest precedents for a whole cockpit swap. Skip this route for the first build because it can displace an existing aircraft and complicate updates. |
| Installed **Su-25T** | The [free DCS installation](https://www.digitalcombatsimulator.com/en/downloads/world/stable/) includes this aircraft. The [Community Gripen](https://github.com/whisky-actual/Community-JAS-39-C/blob/662166e106e82a0434445c41b7835ddbe092ca3d/README.md#L124-L127) uses its avionics in one variant while naming its [own cockpit model](https://github.com/whisky-actual/Community-JAS-39-C/blob/be0739d9c7d3905306b92551bc68dccd5d509552/Mods/aircraft/JAS39/Cockpit/Scripts/mainpanel_init.lua#L1-L4). | First dependency to investigate if permitted. Test for player control and usable indications. A working avionics reference would still leave the Tejas cockpit art and flight behaviour to us. |
| Installed **F-15C or Su-33** | Other Gripen variants depend on these [paid Flaming Cliffs aircraft](https://www.digitalcombatsimulator.com/en/shop/bundles/flaming_cliffs_2024/). The project records a [session loading issue](https://github.com/whisky-actual/Community-JAS-39-C/blob/662166e106e82a0434445c41b7835ddbe092ca3d/README.md#L56-L59). | Consider only if there is a specific need and the intended players already own the dependency. No purchase recommended for this prototype. |
| **A-29B** display software | The [authors allow Lua aircraft systems in unpaid DCS modules](https://github.com/luizrenault/a-29b-community/blob/1f632f004e28ef13a5f3404528de4c3fc982a0e2/README.md#L3-L8). C++ has separate conditions. Its [displays depend on custom classes and cockpit points](https://github.com/luizrenault/a-29b-community/blob/1f632f004e28ef13a5f3404528de4c3fc982a0e2/Cockpit/Scripts/device_init.lua#L30-L64). | Best software reference for a glass cockpit. Evaluate a small piece after checking its imports and terms. Make our own panel, fonts and artwork or use separately cleared assets. |
| **IGServal Basic EFM** | A [licensed example](https://github.com/IGServal/DCS-Basic-EFM-Template/blob/eba9d764d278839f92cbdb0306c2a1f5fc2d1a73/LICENSE#L1-L19) that starts as a [two-engine subsonic trainer](https://github.com/IGServal/DCS-Basic-EFM-Template/blob/eba9d764d278839f92cbdb0306c2a1f5fc2d1a73/README.md#L7-L21). It needs an aircraft package and a Windows build. | Candidate for testing the plug-in interface. Its stock handling and engine assumptions would be wrong for a Tejas. Label any early handling as provisional. |
| **Community A-4E-C** | A mature example of separate [cockpit, input and flight registration](https://github.com/Community-A-4E/community-a4e-c/blob/3576a7ed03ddcef80383c2fc4d1b026fc74c603d/A-4E-C/entry.lua#L51-L105). Its [flight-code licence reserves all rights](https://github.com/Community-A-4E/community-a4e-c/blob/3576a7ed03ddcef80383c2fc4d1b026fc74c603d/A-4E-C/ExternalFM/LICENSE#L1-L3). | Study the organisation and testing. Leave the aircraft, flight code and artwork with the original project. |

**Reuse boundary.** An installed dependency stays in the player's licensed installation. Copying a cockpit, plug-in or associated scripts into our package raises separate rights issues. A community example demonstrates a technique, without guaranteeing permission or ongoing support. Check [the terms and evidence](SOURCES.md#reuse-and-distribution) before implementing any dependency.

## What makes a DCS aircraft flyable?

DCS can draw an aircraft without giving the player control. A flyable mod also needs a player registration, controls, flight behaviour, a first-person view and enough instrument state to fly. [Eagle Dynamics describes flight and cockpit fidelity separately](https://www.digitalcombatsimulator.com/en/support/faq/general/). A non-clickable panel is a legitimate early milestone.

```text
Aircraft registration and resource paths
    ├─ Exterior model, textures, views and animation arguments
    ├─ Player slot, input profiles and flight model
    └─ Cockpit model, eye position, controls and displays

Player input  →  flight model  →  simulated aircraft state
       └─────→  cockpit devices  ←  available simulator data
                      ├─→ gauges, head-up display and screen pages
                      └─→ exterior animation state where assigned
```

This is a map of responsibilities. A particular aircraft may distribute them differently between the simulator, Lua and native code.

| System | First flyable version | Later refinement |
| --- | --- | --- |
| Flight and controls | Start airborne with the engine already running. Control pitch, roll, yaw and power. Check trim, gear, brakes and ground handling before calling it flyable. | Tune a separately owned game flight model. Document any assumptions and avoid claims of real aircraft accuracy. |
| Cockpit | Original frame, glare shield, simple panel and correct eye position. Keyboard and joystick first. | Improve only the visible geometry. Add clickable controls that operate the same state as their key bindings. |
| Instruments and avionics | Attitude, indicated airspeed, altitude, heading, climb or descent, power, fuel and gear indication. One source for each value. | Power and brightness, navigation, basic cautions, radios, additional display pages and a legible HUD. |
| Sensor and targeting displays | Leave unavailable pages off or clearly labelled. No targeting dependency for flight. | Study display integration separately. An available simulator data source, device state and display are three distinct requirements. [See the examples](SOURCES.md#sensor-and-targeting-displays). |
| Exterior motion | Gear, doors and canopy agree with actual game state from both views. Retain the reviewed nose and main gear travel. | Add lamps, wing edges, fin and optional visual states. Recheck after reload and across LODs. |

## First decision on a test machine

The [Mac finish study](MAC_TODO.md#review-log) builds on the [r04 cockpit](../evidence/mac-cockpit-r04/review.md). Its [panel layout](cockpit/footage.html#variants) and [projecting keypad](cockpit/footage.html#depth) follow the same IAF reference. The two instruments use labelled **TEST DATA**. The tests below require a Windows host and live values.

The proposed reproducible baseline is **[DCS 2.9.33.31054.1, 9 December 2026](https://www.digitalcombatsimulator.com/en/news/changelog/release/2.9.33.31054.1/)**. Record the actual version before testing. The current project is on macOS. The [inspected exporter](https://github.com/EagleDynamics/Blender-EDM-Exporter/blob/8562a71d07707a3194ddee4ad1fcf8e4a44ab50b/io_scene_edm/pyedm_platform_selector.py#L7-L20) selects native bindings on Windows and [rejects export without them](https://github.com/EagleDynamics/Blender-EDM-Exporter/blob/8562a71d07707a3194ddee4ad1fcf8e4a44ab50b/io_scene_edm/__init__.py#L540-L546). A Windows export and DCS test host is still needed. No installation or transfer was performed.

1. Establish the [stock control](testbench/WINDOWS-CHECKS.md#stock-control) first. Then prove that a permitted, separate test aircraft can be selected and controlled from a fresh launch. Test the installed free avionics route only if it has a documented and permitted integration path.
2. If it needs a paid module, copied files, a main-install change or a warm-up flight in another plane, drop that dependency. Try the original minimal panel with a separately verified flight provider.
3. Prove the chosen flight provider, controls and instruments together in [one test aircraft after a restart](FIRST_FLIGHT.md#integration-check-before-the-tejas-export). Only then bring in the clean Tejas exterior on an export copy and run the ground, circuit and reload checks. Preserve the only editable [master](../../Tejas-Mk1.blend).

**Status.** The master is [V80](../../Tejas-Mk1.blend). Its [Phase 7 preview](../evidence/cockpit-07/ASSEMBLY.md) keeps the approved cockpit separate from the stock control test. P5-r04 is the recorded exterior pass. The first-flight tests are unrun. A flyable demonstration and the [P6 runtime review](../QUALITY_GATES.md) have different acceptance criteria.
