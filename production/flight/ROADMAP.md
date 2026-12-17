# Tejas Mk1 · From exterior to first flight

**Proposed build order · 17 December 2026**  
[Windows handoff](WINDOWS.md) · [Project guide](../../README.md) · [Accepted exterior](../PROGRESS.md) · [Current aircraft](../../Tejas-Mk1.blend) · [Reuse options](README.md) · [Source walkthrough](SOURCES.md) · [Flight tests](FIRST_FLIGHT.md)

**Build the view from the seat next.** Give the player a clear view through the canopy, a readable instrument panel and two working indications. Prove that a player can control a separate test aircraft in DCS before converting the finished Tejas exterior. This puts the largest visual uncertainty and the largest software uncertainty under review early.

P5-r04 is the accepted exterior. The flight versions below are proposed milestones. The existing model includes the seat and surrounding shapes visible from outside. The first-person cockpit, simulator tests and export have yet to start. The working assumption is a clean, single-player aircraft with no paid dependencies.

## Release plan

| Version | Build | What the reviewer should see |
| --- | --- | --- |
| **v0.1 · First flight** | Original basic cockpit, keyboard and joystick controls, provisional flight behaviour, essential instruments, gear, doors and canopy. | Select the Tejas first after launching DCS, complete a circuit, land and stop. Cockpit and exterior agree. Repeat after reload and restart. |
| **v0.2 · Tejas cockpit** | Refine the panel from matched single-seat references. Add a head-up display, multifunction flight and navigation pages, power, brightness, cautions, radios and selected clickable controls. | A change from a switch or a key produces the same result. Pages remain readable in daylight and shade. Power loss and restart leave the correct indications. |
| **v0.3 · Display integration** | Evaluate permitted simulator data sources separately. Prototype sensor-page presentation with clearly labelled synthetic data first. | A test symbol appears and clears correctly. Invalid or missing data cannot be mistaken for live information. See the [display research](SOURCES.md#sensor-and-targeting-displays). |

Keep the pilot, optional tanks, multiplayer, full systems simulation and further cosmetic detailing outside v0.1. Weapon systems and functional engineering remain outside the project.

## First build · Cockpit review on the Mac

The existing [open cockpit](../evidence/P5-r04/new_highSeat_073.png) and [closed canopy](../evidence/P5-r04/new_skyGlass_001.png) were judged from outside. They constrain the frame and sightlines. They leave the seated eye point and panel depth uncertain.

- [ ] **Establish the view.** Work from an isolated copy of the current root file. Compare the forward view and both shoulders at one recorded field of view. Check the canopy bow, sill, wing roots and seat for obstruction or double surfaces. Mark the eye point as provisional.
- [ ] **Block out the entire panel.** Place the glare shield, main display areas and side consoles together. Reserve space for the essential instruments. Keep switch banks simple until the forward view and reach of the panel read correctly.
- [ ] **Try two indications.** Drive a [vertical-speed needle](SOURCES.md#experiment-1--one-moving-needle) and [digital airspeed readout](SOURCES.md#experiment-2--one-digital-airspeed-readout) from labelled local test values. Show level, climb and descent, then remove the data. The needle must change direction and the readout must distinguish zero from unavailable.
- [ ] **Review the fit.** Supply forward, left, right and panel close-up views, a short sequence of the test states and the same exterior quarter [as P5-r04](../evidence/P5-r04/new_qR_001.png). Check open and closed glass from both sides. Retain the master until review.

**First review decision** — can the player see ahead and read both indications without zooming or clipping? Fix the eye point and panel silhouette first if either fails. The demonstration must say **TEST DATA**. It makes no claim about DCS connectivity.

## Parallel work · Establish a playable test aircraft

The local cockpit review can proceed without Windows. The following tests need an authorised Windows host with DCS. Keep the small test aircraft independent of the Tejas model.

1. [Establish a control case](FIRST_FLIGHT.md#1-establish-a-control-case). Record the installed simulator build and confirm an unmodified free aircraft works. Verify a distinct player slot and input profile in a permitted test package.
2. [Check flight and avionics separately](FIRST_FLIGHT.md#2-decide-what-to-reuse). Test player control with a Standard Flight Model. If that fails, evaluate the external flight plug-in template only after checking its source, dependencies and rights. For avionics, allow up to one hour for a documented, permitted reference to the installed Su-25T. Drop that route if it requires a paid module, copying assets, changing the main installation or loading another cockpit first.
3. Connect the two instruments to live simulator values. Add attitude, altitude, heading, engine power, fuel and gear indication. Check pitch, roll, yaw, throttle, trim, steering and brakes. Record the source, units and unavailable state of each reading.
4. [Test the combination](FIRST_FLIGHT.md#integration-check-before-the-tejas-export) in a single aircraft. Launch it first, change inputs, inspect indications and restart. If the combined test fails, keep debugging the test aircraft. If Windows is unavailable, stop at the local cockpit review and keep flight status **untested**.

## Finish v0.1

- [ ] **Viewer.** After the combined test succeeds, validate the exporter with a sample. On an export copy, isolate the clean aircraft from the studio and construction helpers. Check scale, orientation, glass, markings and independent motion in the viewer.
- [ ] **Simulator.** Compare the [reviewed gear and canopy poses](../evidence/P5-r04/review.html#poses) with both in-game views. The nose gear travels forward and up, the mains aft, inward and up. The nose pair passes through two stepped openings. Each marked main cover follows its leg beside a separate body slot. Check glass and frame movement together while parked. Check tyre contact before revisiting rear stance.
- [ ] **Independent review.** Run the [flight and restart checklist](FIRST_FLIGHT.md#5-accept-or-hold). Record the exact package, dependencies, cockpit and exterior captures, observed failures and the second reviewer's result. Leave handling labelled provisional.

**Keep the two milestones separate.** A successful circuit demonstrates playability. [P6 exterior acceptance](../QUALITY_GATES.md) also needs full component coverage, LOD and optional-state comparisons, measured performance, viewer evidence and simulator reload evidence.

## Who does what

For the first build, one artist can prepare the cockpit layout and a second agent can trace the two instrument data paths and reuse terms. The coordinator owns the shared scene, integration and version promotion. An independent reviewer checks the integrated result and both sides before the next iteration.
