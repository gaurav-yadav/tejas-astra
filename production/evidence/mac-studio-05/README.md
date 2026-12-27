# Phase 5 · Mac studio checkpoint record

[Launcher and verification steps](../../flight/studio/README.md)

## 02h · Cockpit and cameras

The browser drives the live V80 copy. Choose a camera without leaving the browser. The images below are actual local captures from the reviewed revision. The master is protected by the recorded V80 SHA-256 and a separate-file check. Each checkpoint records source digests and the read-only bench check.

| Test | Captures |
| --- | --- |
| Camera and browser layout | [Desktop](02h/camera.jpg) · [Narrow](02h/narrow.jpg) |
| Stick and flight display | [Pilot](02h/Pilot.jpg) · [Panel](02h/Panel.jpg) · [Right roll](02h/Roll.jpg) |
| Power cycle of the three main displays | [Dark](02h/Cold.jpg) · [Restored](02h/Restart.jpg) |
| Exterior framing | [Chase](02h/Chase.jpg) · [Port wing](02h/Port-wing.jpg) · [Starboard wing](02h/Starboard-wing.jpg) · [Exterior](02h/Exterior.jpg) |

Independent visual review passed all 11 captures for this Mac preview. The upper centre square, patterned upper side panels and empty HUD glass remain open. The review covers the displayed images only. No physical controller or DCS session was tested.

The first check caught a visible lag after power-off despite correct texture packets. The revised viewport invalidates the affected mesh and material and refreshes the textures. The screenshot test samples the three main screens after settling. See [pixel checks](02h/pixels.txt).

The [108-minute run](02h/endurance.json) completed 1,296 headless Chrome cycles against the Blender background session. Each cycle changed a camera, applied a key, checked the linked grip, surface and texture, then checked the return. Every 15th cycle exercised the display restart. The [matrix test](02h/matrix.json) compared 5,800 rounds of 15 poses. It preserved the initial digest of each pose and checked every subsequent round against it. The saved logs are summaries, not 87,000 individual frame captures.

A separate review found that an already open second tab could acquire only part of the preview. Studio now reserves all channels for the owning connection. The final HTTP test passed independent tabs, a delayed upload across handover, invalid requests, a new owner and the ordinary preview. The long tests predate the final ownership guard. A short Chrome and Blender integration run passed after that change.

## 04h · Power, starts and warnings

| Check | Evidence |
| --- | --- |
| Synthetic dashboard and labelled scale | [Desktop](04h/systems.jpg) · [Narrow](04h/systems-narrow.jpg) |
| Five actual viewport windows and three display faces | [Battery off](04h/PowerOff.jpg) · [Lamp test](04h/LampTest.jpg) · [Full throttle](04h/FullPower.jpg) |
| Browser-time fuel depletion | [Low warning](04h/low-fuel.jpg) · [Empty and stopped](04h/empty-fuel.jpg) |
| Integration checks | [Chrome, Lua and Blender](04h/power.json) · [Accelerated two-hour profile](04h/profile.json) |

The browser changes an independent, fictional Lua state machine. The five Blender cells show battery, caution, starter, running and low fuel from left to right. The panel display sequence remains separate. The manual RPM and fuel readings follow the power study. The demo scales 100% to the original 1,636 kg fixture. This is an arbitrary UI convention.

Independent visual review passed all seven captures for this preview. They are separate instants. Fuel differs slightly between frames. The depletion captures came from the longer test before the scale note changed. The final integration check also verified that recording, replay and starting or ending the 673-frame cycle preserve a cold power state. Only an explicit Reset or a power preset refills the study.

Both Lua runtimes passed 476 field comparisons after adding manual pacing and a stationary ramp fixture. The accelerated profile compares 172,800 replies per runtime across all six states, including interrupted start, low fuel and depletion. The first comparison showed that default numeric text precision differed across interpreters. The driver now serializes with 17 significant digits. The final digests match after rounding readbacks to six decimal places.

### Research revision

[Interactive camera comparison](04h/sightlines.html) · [Grid preview](04h/survey.jpg) · [Pixel verification](04h/pixels.txt)

The [comparative study](../../flight/studio/RESEARCH.md) led to a separate [start review](04h/review.jpg) and [Blender link check](04h/check-complete.jpg). The [final viewport run](04h/startup.json) held a partial start beyond the three-second shortcut, continued with the throttle raised, returned to idle and received a new reply from the Blender copy. The HTTP harness also rejected stale counts from an older check and detected a missing texture in a synthetic reply. The launcher verifies the original file again on exit.

An independent reviewer inspected the updated desktop and narrow views, the three power captures, both new startup captures and the two full-forward views. The seated [Pilot](04h/PilotForward.jpg) grip can hide some lower centre indications. [Panel](04h/PanelForward.jpg) shows them. A [before](04h/sightlines-before.json) and [after](04h/sightlines-after.json) camera survey counted grip obstruction across 81 positions. The revised nominal Panel lost no samples to the grip. It remains an inspection view. HUD marks and the upper centre display in the 3D view are still open at 04h.

### Independent clock observation

During a 3,050-second section of the first fuel test, a separate poller sampled the Lua state file and Blender lamp report 52,718 times. All 26 observed lamp patterns, including the initial sample and later repeats, had a matching readback in the same or next poll. The largest recorded gap was 60.4 ms. A zero means both files agreed in the same poll. The [observation](04h/observation.json) contains four quick starts measuring 2.962 to 3.017 seconds from first observed Starting to first observed Idle. Polling can miss very brief states. These observations cover software readbacks only, with no measurement of presentation latency or real aircraft timing.

[The poller](../../flight/studio/observe.py) accepts a live test session folder as its argument. Run it while the browser fuel test is active. It writes a summary under the local research directory. The published version adds command-line validation and an optional duration to the original collector.

The [108-minute fuel run](04h/fuel.json) completed nine full drain and refill cycles in 5,800 browser samples. It used the earlier timed starter. The [13-minute repeat](04h/fuel-recheck.json) explicitly selected Quick test in the updated interface, completed one full cycle and observed part of a second over 700 samples. The normal cockpit regression passed 135 screen, page and data combinations. The offline sightline viewer passed its two-camera test on desktop and narrow displays.
