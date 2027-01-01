# Tejas Mk1 · From exterior to first flight

**Build order · Mac handoff updated 30 December 2026**

[First Windows session](../../WINDOWS_START.md) · [Windows checkout](WINDOWS.md) · [Project guide](../../README.md) · [Accepted exterior](../PROGRESS.md) · [V80 master](../../Tejas-Mk1.blend) · [Reuse options](README.md) · [Source walkthrough](SOURCES.md) · [Flight tests](FIRST_FLIGHT.md)

**Read the [research brief](studio/RESEARCH.md)** for the timing evidence, international cockpit comparison, sources and annotated findings from the Mac preview. The [evidence map](studio/EVIDENCE.md) separates observations from the authored parts of the demo.

**Current Windows position.** Start with the [stock control case](testbench/WINDOWS-CHECKS.md#stock-control). Use the [existing R3 aircraft and three missions](windows/phase7/README.md) for the [player test](windows/VALIDATION.md). A manual circuit and game tests of a [V94 cockpit and wing transfer](visual/wing-94/WINDOWS.md) remain open. See [the current settings and research](../../WINDOWS_START.md#flight-research-and-tests) before investigating handling.

See the [Mac verification record](MAC_CLOSEOUT.md) and [V94 art guide](../evidence/wing-94/README.md). The [authored presentation](../evidence/cockpit-07/ASSEMBLY.md#what-survived-the-save) and [interactive preview](studio/TOUR.md) have different inputs. The following feasibility plan predates the Windows module.

The [V80 file](../../Tejas-Mk1.blend) carries the P5-derived exterior and [H01 cockpit](../evidence/hardware-h01/README.md) with synthetic graphics. The flight versions below were proposed before the first simulator tests and export. The working assumption is a clean, single-player aircraft with no paid dependencies.

## Phase 1 · Mac validation

See the [Mac review and screenshots](../evidence/mac-input-01/README.md). Open the [Mac input bench](testbench/README.md) or run `node production/flight/testbench/check.mjs` from the project root. Phase 1A covers the local runner. [1B and 1C](module/README.md) cover the candidate registration, cockpit callback and input profiles. [1D](testbench/motion-map.mjs) records preview signals and gaps. The [1E browser](testbench/README.md#controls-and-archive) exercises the same Lua callbacks with synthetic inputs. Player controls and simulator behaviour still need the [Windows control case](FIRST_FLIGHT.md#1-establish-a-control-case).

## Phase 2 · Interactive Mac cockpit

Open the [cockpit](testbench/README.md#interactive-cockpit) to exercise the Lua controls, HUD, five multifunction pages, lighting, power and signal-loss indications. The [checkpoint record](../evidence/mac-cockpit-02/README.md) includes screenshots, test logs and review limits. The H01 panel and r44 runway are static views. This local work does not establish any of the simulator milestones below.

## Phase 3 · Mac integration preparation

Start with the [Mac launcher](testbench/README.md#open-the-bench). In **Cockpit**, choose **Sessions ↓**, then **Load JSON**. Open the [captured session](../evidence/mac-integration-03/review-08h/session.json) and select **Replay**. The expected result is **84 packets matched**. Open the [integration record](../evidence/mac-integration-03/README.md) for screenshots, checkpoint archives and limitations.

| Work | Mac result | Evidence or next check |
| --- | --- | --- |
| 3A · Shared state | The mock and browser call the same Lua panel code. | [Module and callback](module/README.md) |
| 3B · Clickable areas | Thirty H01 panel areas map to 29 private commands. | [Keys and mapping](testbench/README.md#cockpit-keys-and-button-mapping) |
| 3C · Panel restart | A synthetic display test covers startup, shutdown and interruption. | [Display test](testbench/README.md#try-a-display-restart) |
| 3D · Controls | Keyboard and simulated controller tests cover calibration, mapping and disconnect. | [Try a physical device](testbench/CONTROLLER.md) |
| 3E · Recordings | Browser and command-line playback compare device outputs. | [Replay a saved file](testbench/REPLAY.md) |
| 3F · Package checks | The nine-file source inventory passes. The Mac study has no player package. | [Windows worksheet](testbench/WINDOWS-CHECKS.md) |
| 3G · Integration | The offline tests compare browser sessions and separate Lua processes. | [Reproduce the checks](testbench/README.md#run-the-checks) |

Phase 3 ended before the [Windows control case](FIRST_FLIGHT.md#1-establish-a-control-case). Its checks cover the Mac experiment only. The [later Windows results](windows/WINDOWS_LESSONS.md) apply to the separate R3 module. The V80 master stays separate from these tests.

## Phase 4 · Live V80 control preview on Mac

Open the [3D launcher](live3d/README.md) to drive a temporary V80 copy from the browser. Choose **Trailing edges** in Blender, then return to the browser and hold the pitch and roll keys. Review the [ten matched camera views](../evidence/mac-live-04/review.html), [synchronized motion](../evidence/mac-live-04/recheck/motion.mp4) and [test results](../evidence/mac-live-04/README.md). Inputs move the 3D artwork. Aircraft handling, live instrument data, viewer validation and DCS integration remain open.

## Phase 5 · Mac cockpit studio

Try the [six-stop walkthrough](studio/TOUR.md) in [Tejas Studio](studio/README.md) to check the 3D surfaces, user-paced start, six displays, HUD, lights and optional sound. The [Mac inventory and Windows checklist](studio/HANDOFF.md) identifies the largest collections and the evidence needed before conversion. The [checkpoint record](../evidence/mac-studio-05/README.md) separates Mac observations from work that still needs an export and a Windows simulator run.

## Phase 6 · Cockpit material studies

The [material review](../evidence/cockpit-06/README.md) compares the daylight palette, keypad wear, edge highlights and warning borders. The selected lighter wear and yellow-black border carry into Phase 7.

## Phase 7 · Approved cockpit

Keep the [selected appearance](../evidence/cockpit-07/README.md) at `6f1636a3`. The [assembled preview](../evidence/cockpit-07/ASSEMBLY.md) shows the selected finish on a complete copy. The [trimmed study](../evidence/cockpit-07/SPLIT.md) supports seated inspection. V80 remains the master for the exterior and Studio. These Mac phases and the exterior [P6 runtime gate](../QUALITY_GATES.md) have different criteria.

## Release plan

| Version | Build | What the reviewer should see |
| --- | --- | --- |
| **v0.1 · First flight** | Original basic cockpit, keyboard and joystick controls, provisional flight behaviour, essential instruments, gear, doors and canopy. | Select the Tejas first after launching DCS, complete a circuit, land and stop. Cockpit and exterior agree. Repeat after reload and restart. |
| **v0.2 · Tejas cockpit** | Refine the panel from matched single-seat references. Add a head-up display, multifunction flight and navigation pages, power, brightness, cautions, radios and selected clickable controls. | A change from a switch or a key produces the same result. Pages remain readable in daylight and shade. Power loss and restart leave the correct indications. |
| **v0.3 · Display integration** | Evaluate permitted simulator data sources separately. Prototype sensor-page presentation with clearly labelled synthetic data first. | A test symbol appears and clears correctly. Invalid or missing data cannot be mistaken for live information. See the [display research](SOURCES.md#sensor-and-targeting-displays). |

Keep the pilot, optional tanks, multiplayer, full systems simulation and further cosmetic detailing outside v0.1. Weapon systems and functional engineering remain outside the project.

## First build · Cockpit review on the Mac

The [Mac art checklist](MAC_TODO.md) records the earlier studies. The browser controls are a local design exercise. Their DCS integration remains a later milestone.

The earlier P5 [open cockpit](../evidence/P5-r04/new_highSeat_073.png) and [closed canopy](../evidence/P5-r04/new_skyGlass_001.png) were judged from outside. They constrain the frame and sightlines. They leave the seated eye point and panel depth uncertain.

The [first photo sheet](cockpit/references.html) and [layout brief](cockpit/LAYOUT.md) guided r01–r03. The [r04 branch](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-cockpit-r04/Tejas-Mk1-cockpit-r04.blend) applies the [assembly research](cockpit/RESEARCH.md). [09 · Chosen panel](cockpit/footage.html#variants) and [10 · Panel depth](cockpit/footage.html#depth) show the same design. The 2019 IAF view resolves the right edge. The left side and housing depth remain provisional. Check the [before and after](../evidence/mac-cockpit-r04/review.html#mount/mix) and [independent findings](../evidence/mac-cockpit-r04/review.md#review-result).

**Earlier r04 eye test.** The [seated view](../evidence/mac-cockpit-r04/review.html#forward) includes the centreline and both indications at 17° down. Looking [straight ahead](../evidence/mac-cockpit-r04/review.html#level-eye) crops the readings. The [lower viewpoint](../evidence/mac-cockpit-r04/review.html#forward/lower) shows the effect on grip overlap. The [offline instrument demo](cockpit/displays/index.html) supplied the **TEST DATA**. The [connection map](cockpit/CONNECTIONS.md) records subsequent display milestones and the separate Windows work.

## Parallel work · Establish a playable test aircraft

Keep the [Phase 7 appearance](../evidence/cockpit-07/ASSEMBLY.md) fixed during the Windows handoff. Check the seated eye in the actual player cockpit. The following tests need a Windows host with DCS. Keep the small test aircraft independent of the Tejas model.

1. [Establish a control case](FIRST_FLIGHT.md#1-establish-a-control-case). Record the installed simulator build and confirm an unmodified free aircraft works. Verify a distinct player slot and input profile in a permitted test package.
2. [Check flight and avionics separately](FIRST_FLIGHT.md#2-decide-what-to-reuse). Test player control with a Standard Flight Model. If that fails, evaluate the external flight plug-in template only after checking its source, dependencies and rights. For avionics, allow up to one hour for a documented, permitted reference to the installed Su-25T. Drop that route if it requires a paid module, copying assets, changing the main installation or loading another cockpit first.
3. Connect the [vertical-speed needle and digital airspeed readout](FIRST_FLIGHT.md#3-build-the-smallest-useful-cockpit) to live simulator values. Add attitude, altitude, heading, engine power, fuel and gear indication. Check pitch, roll, yaw, throttle, trim, steering and brakes. Record the source, units and unavailable state of each reading.
4. [Test the combination](FIRST_FLIGHT.md#integration-check-before-the-tejas-export) in a single aircraft. Launch it first, change inputs, inspect indications and restart. If the combined test fails, keep debugging the test aircraft. If Windows is unavailable, keep flight status **untested**. The [Mac checks](MAC_CLOSEOUT.md#recheck-the-handoff) can run independently.

## Finish v0.1

- [ ] **Viewer.** Test the exporter sample and an asymmetric shape independently. Once those and the combined test pass, make a separate Tejas conversion copy. On that copy, isolate the clean aircraft from the studio and construction helpers. Check scale, orientation, glass, markings and independent motion in the viewer.
- [ ] **Simulator.** Compare the [V80 gear and canopy poses](../../README.md#open-the-aircraft) with both in-game views. The nose gear travels forward and up, the mains aft, inward and up. The nose pair passes through two stepped openings. Each marked main cover follows its leg beside a separate body slot. Check glass and frame movement together while parked. Check tyre contact before revisiting rear stance.
- [ ] **Independent review.** Run the [flight and restart checklist](FIRST_FLIGHT.md#5-accept-or-hold). Record the exact package, dependencies, cockpit and exterior captures, observed failures and the second reviewer's result. Leave handling labelled provisional.

**Keep the two milestones separate.** A successful circuit demonstrates playability. [P6 exterior acceptance](../QUALITY_GATES.md) also needs full component coverage, LOD and optional-state comparisons, measured performance, viewer evidence and simulator reload evidence.

## Who does what

On Windows, record the stock and player tests independently of the exporter tool check. Keep the cockpit finish fixed. Trace the live data sources on the simple test aircraft first. The coordinator owns the shared scene, integration and version promotion. An independent reviewer checks the integrated result and both sides before the next iteration.
