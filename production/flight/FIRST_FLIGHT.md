# First flyable version · Test plan

**v0.1 test plan.** The [R3 results](windows/phase7/README.md#r3-handling-checks) cover a scripted landing and control checks. For a working installation, use the [player test card](windows/VALIDATION.md#first-session). A pilot-flown circuit, clean reload and [V94 art transfer](visual/wing-94/WINDOWS.md) need separate evidence.

[Build order](ROADMAP.md) · [Reuse decisions](README.md) · [Code and licence references](SOURCES.md) · [V80 handoff](../../WINDOWS_START.md)

The first demonstration should let a player select a clean Tejas from a fresh DCS session, see through a usable cockpit, control the aircraft, complete a circuit, land, stop and reload. A second person should be able to repeat that result using only declared dependencies. Handling is provisional. No pilot model, tank option, targeting, multiplayer or full cockpit simulation is needed for this demonstration.

**Before using this checklist.** The [local cockpit review](ROADMAP.md#first-build--cockpit-review-on-the-mac) can run independently. Its vertical-speed needle and digital airspeed readout use **TEST DATA**. Validate zero, missing data and the direction of the needle there. Use a live simulator for the checks below. The [P6 exterior gate](../QUALITY_GATES.md) separately requires complete coverage, LODs and measured performance.

## 1. Establish a control case

Start with the [DCS-only check](../../WINDOWS_START.md#start-with-dcs-alone). Record the exact DCS version, distribution, Windows host, active profile, input device, installed dependencies and test mission. [2.9.33.31054.1](https://www.digitalcombatsimulator.com/en/news/changelog/release/2.9.33.31054.1/) is the research baseline. Use the actual installed build for the verdict.

- [ ] Verify an unmodified free aircraft works in a simple single-player mission. Check cockpit and outside views, basic inputs and the game log. This separates a host or controller problem from a mod issue.
- [ ] After passing the [stock checks](testbench/WINDOWS-CHECKS.md#stock-control), use a separate, authorised test package with a unique aircraft identity and input profile. The [A-4E-C documentation](https://github.com/Community-A-4E/community-a4e-c/blob/3576a7ed03ddcef80383c2fc4d1b026fc74c603d/README.md#L79-L91) illustrates the per-user `Saved Games → DCS → Mods → aircraft` convention. No core-file changes.
- [ ] Distinguish discovery, availability in the mission editor, successful player-seat entry and working controls. Record the first point of failure. An AI aircraft in the scene does not pass the player test.

The supplied Tejas R3 package is the project aircraft. A separate non-Tejas player module for this independent control is not bundled. Preserve the stock results if that extra example is unavailable. The exporter sample and asymmetric test from [§4](#4-bring-in-the-reviewed-exterior) can proceed separately on the installed tools. Keep this control independent of the Tejas export. If even a known example cannot fly on that build, diagnose the host first.

## 2. Decide what to reuse

Once the control case works, allow **up to one hour** to investigate the installed Su-25T route. The limit applies to that experiment alone.

| Question | Positive evidence | If it fails |
| --- | --- | --- |
| Can we use existing installed avionics? | An allowed, documented dependency on the free Su-25T works in the test aircraft after a fresh launch without another cockpit being loaded first. Player inputs and required indications work. | Skip the dependency. Keep original cockpit art and flight instruments. Do not chase an undocumented link, copy game files or buy a paid module to rescue this test. |
| Can a simple flight model host a player on this version? | A test using the Standard Flight Model (SFM) accepts a player, responds to controls and survives restart without a hidden external flight plug-in. | Evaluate a separately reviewed External Flight Model (EFM) starter. A working AI aircraft, donor cockpit or selection icon cannot answer this question. |
| Is a native plug-in viable? | For the [example project](https://github.com/IGServal/DCS-Basic-EFM-Template/blob/eba9d764d278839f92cbdb0306c2a1f5fc2d1a73/README.md#L24-L34), check source rights and matching API first. Build reviewed source on the target host and verify loading, inputs and reload in isolation. | Record missing headers, permissions, library or interface mismatches. Keep the last known good control. Avoid launching unreviewed binaries. |
| Is an imported cockpit necessary? | Only consider an existing cockpit with explicit rights and a verified fit for the view, controls and required data. | Default to an original simple cockpit. The current seat and canopy are useful visual landmarks. |

Change one dependency at a time. Log the flight provider and avionics provider separately. If both are present, a successful flight alone cannot tell us which one supplied a given indication.

## 3. Build the smallest useful cockpit

- [ ] Establish the seated eye point and a simple original frame, coaming and readable panel. Check forward, side and rear views. Look for duplicate glass, a seat obstructing the eye, clipped wings and a visible exterior cockpit insert at the wrong distance.
- [ ] Start with [one vertical-speed needle](SOURCES.md#experiment-1--one-moving-needle). Verify both directions, centre and reset. Then test [a digital airspeed readout](SOURCES.md#experiment-2--one-digital-airspeed-readout) independently of the complete donor screen.
- [ ] Add attitude, speed, altitude, heading, climb or descent, engine power, fuel and gear status. Label units. Demonstrate changing values and a recognisable indication when data is unavailable. A static number on the panel cannot pass.
- [ ] Check keyboard and joystick input against the same instrument and exterior response. Leave clickable controls for [v0.2](ROADMAP.md#release-plan). Leave unavailable display pages blank or clearly marked.

### Integration check before the Tejas export

Combine the selected flight provider, cockpit devices, input profiles and minimum panel in **one authorised test aircraft** with a simple permitted exterior. Use an original test shell if the control example cannot be modified. Isolated successes are insufficient. For every indication record which component produces the value, its units, which component displays it and what happens if it goes missing.

| Exercise | Required result |
| --- | --- |
| Select this aircraft first from a fresh process | The player controls the intended aircraft. Its panel appears without loading another aircraft first. |
| Change one input at a time | The active flight provider responds. Power changes appear on the power display. Pitch and bank responses agree with the attitude display. The vertical-speed and altitude indications agree about sustained climb or descent. |
| Operate the gear and check the panel | Gear indication agrees with travel and endpoints. Other instruments continue to update. The panel distinguishes an unavailable value from a valid zero. |
| Reload the mission and restart the application | All required devices reconnect once. Inputs still work. Each value starts from the new session state. No unresolved dependency appears in the log. |

For [v0.2](ROADMAP.md#release-plan), also check that display page and brightness changes leave flight state alone. These controls are optional for v0.1.

If the combination fails, keep the simple exterior and isolate the missing source or competing controller. Do not spend time diagnosing it in the production artwork.

## 4. Bring in the reviewed exterior

The independent tool samples may run earlier. Begin the Tejas conversion when both those samples and the combined test above have succeeded.

For new artwork start from a verified copy of [V94](../art/Tejas-Mk1/Tejas-Mk1-V94.blend) and check [the leading-edge slats](visual/wing-94/WINDOWS.md#conversion-checklist). For comparison with R3, keep the root [Tejas-Mk1.blend](../../Tejas-Mk1.blend) pinned to the [V80 record](../evidence/mk1-exterior/log/V80.json). H01 is an earlier aircraft. Use the [presentation timeline](../../README.md#open-the-aircraft) for the actual poses, including frame 673 for the return. Use the V80 images below for the source baseline. The final cockpit link shows the selected Phase 7 finish on the separate assembled copy. The Blender animation has no simulator bindings.

- [ ] **Local authoring.** Plan an isolated export copy. Keep the studio lights, shot camera, floor and construction helper out of the runtime package. Preserve the evaluated cockpit aperture and [moving surface dependencies](windows/MOTION.md#which-objects-to-follow). Check curve conversion, [packed artwork and sampler assignments](../evidence/cockpit-07/mapping/README.md), unique identifiers, transforms and the clean default.
- [ ] **Windows and viewer.** Confirm the [exporter platform check](https://github.com/EagleDynamics/Blender-EDM-Exporter/blob/8562a71d07707a3194ddee4ad1fcf8e4a44ab50b/io_scene_edm/pyedm_platform_selector.py#L7-L20) on the exact tool version. Test its sample and a simple asymmetric object first. Inspect orientation, scale, ground alignment, materials, transparency and a moving child before the Tejas. Keep a viewer capture.
- [ ] **In DCS.** Test cockpit and exterior together. Give each visible action a single state owner and independently verified animation mapping. Do not transplant donor argument numbers or use the 673-frame presentation as a single game animation.

| Check | Existing visual evidence | Runtime failure to catch |
| --- | --- | --- |
| Canopy | [V80 closed](../evidence/cockpit-07/aircraft/frames/parked.source.webp) · [open](../evidence/cockpit-07/aircraft/frames/raised.source.webp) · [matched motion](../evidence/mac-live-04/review.html#canopy/canopy100/canopy0/pair) | A moving outer shell with a stationary inner frame, duplicated reflections or an unreachable control |
| Gear travel | [V80 in transit with tanks](../evidence/cockpit-07/aircraft/frames/doors.source.webp) · [clean underside and return](../evidence/cockpit-07/landmarks/README.md#matched-camera-views) · [both directions](windows/MOTION.md) at 241, 289, 337 and 469, 517, 565 | Nose moving aft, mains moving forward, detached covers or digits, a body slot that never closes |
| Ground contact | [V80 tyre levels and stance](../evidence/cockpit-07/landmarks/README.md) · [parked](../evidence/cockpit-07/aircraft/frames/parked.source.webp) | Floating or buried tyres, a jump on reload or a gear light that disagrees with the visible wheels |
| Shape and visibility | [V80 upper quarter](../evidence/cockpit-07/aircraft/frames/clean.source.webp) · [underside with tanks](../evidence/cockpit-07/aircraft/frames/doors.source.webp) · [V80 cockpit](../evidence/cockpit-07/aircraft/frames/sill.source.webp) · [approved finish](../evidence/cockpit-07/aircraft/frames/sill.saved.webp) | Reversed markings, always-visible optional parts, pilot duplication or missing glass |

## 5. Accept or hold

- [ ] Fresh process, Tejas selected first. No previous donor session required.
- [ ] Start airborne. Show independent control response, readable flight indications, inside and outside views and gear travel.
- [ ] Start on the runway with the aircraft running. Check canopy movement from inside and outside while stopped. Confirm ground contact, steering and braking. Complete a short circuit, land and stop.
- [ ] Repeat after a mission reload, then after a complete DCS restart. Review the log for new errors, unresolved resources, repeated messages or a silently missing device.
- [ ] Confirm the original free aircraft and any declared donor still have their own cockpit, controls and mission-editor identity. With the prototype absent, the original aircraft should behave as it did in the control case.
- [ ] Have a second reviewer reproduce the result from the same package and dependencies. Record any limitation in the demonstration title, especially provisional flight behaviour.

Keep a local record of the package revision, master hash, simulator and tool versions, flight and avionics providers, dependencies, mission, outcome, relevant log excerpt and paired cockpit/exterior captures. Mark each unobserved claim **untested**. If a check fails, hold that claim and identify the first failed step.

A flight demonstration leaves [P6](../QUALITY_GATES.md) open until the full exterior runtime requirements are met, including LOD transitions, state parity, measured performance and viewer, in-game and reload evidence. See [the handoff specification](../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#7--dcs-handoff-and-verification).
