# Phase 5 · Mac studio checkpoint record

[Phone review with motion clip](MOBILE.md) · [Walkthrough](../../flight/studio/TOUR.md) · [Launcher and verification steps](../../flight/studio/README.md) · [Research](../../flight/studio/RESEARCH.md) · [Windows handoff and scene counts](../../flight/studio/HANDOFF.md) · [Final checks](#final-checks)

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

## 06h · Exterior and ground visuals

[Controls](06h/effects.jpg) · [Narrow layout](06h/effects-narrow.jpg) · [Source notes](../../flight/studio/RESEARCH.md#viewpoint-and-lighting) · [Viewport run](06h/exterior.json)

| Visual comparison | Captured appearance |
| --- | --- |
| Scene colours | [Day](06h/Sunny.jpg) · [Dusk](06h/Dusk.jpg) · [Night](06h/Night.jpg) |
| Position lights | [Off](06h/PortDark.jpg) · [Port](06h/PortLit.jpg) · [Starboard](06h/StarboardLit.jpg) · [Fin](06h/FinLit.jpg) |
| Both nose lamps | [Dark](06h/NoseDark.jpg) · [Taxi](06h/Taxi.jpg) · [Landing](06h/Landing.jpg) |
| Rear appearance | [Starting shape](06h/RingRest.jpg) · [Second shape](06h/RingStudy.jpg) · [Warm centre](06h/Warm.jpg) · [Return](06h/RingReturn.jpg) |
| Door edges | [Open](06h/DoorOpen.jpg) · [Closed](06h/DoorClosed.jpg) · [108-frame comparison](06h/doors.html) |

The independent review found the revised nose light levels distinct. The fin and tip assignments remain illustrative. The graded material faces have visible steps at close range and no projected spill in Workbench. The anti-collision sample stays in the browser. The wheel loop stopped on the brake key and on pause, then resumed. No speed or engine schedule is inferred.

### Rim return

The initial blend let patches of the backing appear through the folded liner. Applying a shared linear offset along the artwork fixed this. The [radial check](06h/liner.json) found both faces and no exposed backing on 23,400 rays per pose across 21 samples, including the return. All six mesh vertex arrays returned to their original values exactly.

The [pixel test](06h/pixels.json) checks all six endpoint captures. A single repeated frame can differ across the viewport. In the final run the largest mean residual in the rim crop was 1.344 on a 255 scale, also seen between untouched repeated captures. The deliberate shape change measured 17.72. [A starting repeat](06h/RestRepeat.jpg) and [a return repeat](06h/ReturnThird.jpg) match pixel for pixel. The log reports all matching pairs in the original PNGs. The linked JPEGs are smaller viewing copies.

### Main covers

[The earlier V61 comparison](../mk1-exterior/log/V61.md) identifies the joint using two banks from one video and a different aircraft in the ground sequence. This new study uses the V80 copy. [401 samples in each direction](06h/sweep.json) returned identical matrices for twelve components at matching travel fractions. The edges move apart in transit and the line narrows towards closure. It is visible under both fill directions. The paired endpoint measurements are distances between corresponding artwork points. They cannot establish the closest gap between surfaces or identify a real seal. No geometry, motion curve or paint correction was made to the covers.

Review across the three angles at 60%, 65%, 70% and 100% found an open band by the joint in the first two views of travel and a thin line by 70%. The closed line has a slightly heavier inner tip under both lights. The earlier V61 study linked a similar mark to a side wall and an interruption in the paint. We have not isolated the contributors in this version. [Viewer preview](06h/door-viewer.jpg)

### Endurance

The [initial 108-minute test](06h/endurance-first.json) completed 995 cycles. This ran before the liner fix and the lamp shading changes. It checked the switching and return of appearance values, so it could not detect the exposed liner. The [97-minute repeat](06h/endurance-graded.json) completed 893 cycles on the updated version with the pause test. Each cycle changed scene colour and the nose, navigation, glow and rim options while the wheels were moving, then checked restoration. The [combined regression](06h/combined.json) exercised all 21 cameras, power, the Blender check, replay and the three main screens.

## 08h · Six displays and transparent HUD

[Interactive comparison](08h/compare.html) · [Preview](08h/compare-glass.jpg) · [Seated view](08h/SeatLit.jpg) · [Six faces](08h/PanelSix.jpg) · [Link check](08h/UpperCheck.jpg) · [Browser controls](08h/check-complete.jpg) · [Narrow](08h/systems-narrow.jpg)

The [Blender HUD](08h/ClearHUD.jpg) and [same opening with no marks](08h/Outside.jpg) show the runway, centreline and hills. The first preview exposed raw texture masks as a coloured border and white keycaps. The final version draws directly over the open supports, suppresses the single edge mask and uses the H01 glyph channel on the central keys. The preview starts parked. Airborne is a separate data fixture. The runway stays still.

The [viewport test](08h/glass.json) kept the browser on Panel throughout and switched the Blender camera independently. The three main and three upper screens all darkened and recovered. The two brightness controls also operated separately. The [pixel check](08h/pixels.json) found the six display samples brighter by day than in the dim view, with both above the battery-off baseline. In the HUD crop, 88.3% of pixels changed by at most four levels per RGB channel when the marks appeared. The amber sample count went from zero in the zero-data case to 6,149 in the lost-data case. This tests the captured illustration only.

Independent review passed the 16 states after an enlarged inspection confirmed the complete positive bank value. The seated view makes small marks difficult to read. Use HUD and Upper panel for close inspection. [The new browser test](../../flight/testbench/test-browser.mjs) opened all 16 images and exercised the comparison on desktop and narrow screens. The [combined run](08h/combined.json) also exercised the 23 cameras, power and tape controls. Both Lua runtimes passed 484 field comparisons and matched over [172,800 accelerated steps](08h/profile.json). The ordinary cockpit passed 135 screen comparisons.

The first [108-minute run](08h/endurance-first.json) completed 2,023 preset comparisons. The [60-minute repeat](08h/endurance-parked.json) completed 1,123 after the parked default, keycap and glass changes. Both alternated the Pilot and HUD cameras and compared the main, upper and HUD image digests to the initial reading for each of seven fixtures. These background sessions verify consistency of the image data. They do not test the drawing speed of a visible GPU overlay. The actual viewport images above cover that separate path at selected instants.

## 10h · Optional sound effects

[Try the controls](../../flight/studio/README.md#optional-sound-effects) · [Desktop](10h/sound.jpg) · [Narrow](10h/sound-narrow.jpg) · [Signal test](10h/sound.json) · [Camera and cue mapping](10h/cues.txt)

The browser starts with sound off. Chrome rendered 12 cases at each of 44.1 and 48 kHz. Cold and muted signals measured below the silence threshold. The largest sample magnitude in those cases was 0.3423 on a scale with 1.0 at full scale. Raising the default level from 25% to 100% quadrupled the steady signal. This measures generated samples. Aircraft acoustics and speaker output remain unverified.

The muted browser test observed brake travel during recording and replay, checked that pause and simulated tab hiding silenced the output, and verified closure after 12 on/off cycles and a simulated disconnect. It also exercised a failed audio request followed by a successful retry. The [combined preview regression](10h/combined.json) and [ordinary cockpit](10h/cockpit.txt) passed with the audio option left alone.

In the [107-minute run](10h/endurance.json), 701 round trips cycled through the air brakes, canopy and gear. Each round also exercised a half start, idle, stop and silence. A [parallel 105-minute run](10h/alerts.json) sampled 5,021 fuel readings, including nine complete depletions and a partial tenth. Each complete depletion triggered one sound envelope from [low fuel](10h/low-fuel.jpg) through [empty](10h/empty-fuel.jpg). Lighting every lamp generated no low-fuel alert.

## 12h and 14h · Repeat validation

| Recorded UTC | Source inventory and V80 | Offline bench |
| --- | --- | --- |
| 27 December 20:02 | [10h](10h/manifest.json) | [Passed](10h/checks.json) |
| 27 December 22:02 | [12h](12h/manifest.json) | [Passed](12h/checks.json) |
| 28 December 00:02 | [14h](14h/manifest.json) | [Passed](14h/checks.json) |

The three scheduled local checks covered the same 133 files. A pending source lookup delayed publication. The results are grouped in one subsequent commit. These are three checks of one revision.

## Final checks

**28 December 2026** · [Mac dependencies](final/doctor.json) · [Blender inventory](final/inventory.json) · [Handoff test](final/test-handoff.txt) · [Sound regression](final/sound.json)

The [scene audit](../../flight/studio/HANDOFF.md) measured the saved frame separately from the live preview. All 32 action names matched. Display frames and the control head made up 47.9% of the visible triangle count. This points to a potential simplification trial on a future exterior copy. No export, reduction or edit to V80 was made.

### Viewport comparisons

Each command created a fresh directory, waited for the Blender copy to exit cleanly and rechecked V80 before publishing the pixel result. The reports include hashes of the original PNGs and the checker. The images below are JPEG viewing copies. The three runs produced 50 captures. Each comparison samples specific regions and states.

| [14 panel and control captures](final/panel.json) | [20 exterior captures](final/effects.json) |
| --- | --- |
| ![Roll input seen in the preview cockpit](final/Roll.jpg) | ![Paired nose lights at landing brightness](final/Landing.jpg) |
| [16 display and HUD captures](final/glass.json) · Valid zero | Same view with lost data |
| ![Zero values on the HUD](final/ZeroHUD.jpg) | ![Amber dashes on the HUD](final/LossHUD.jpg) |

Independent inspection of the original [six-face view](final/PanelSix.jpg), both HUD states and paired lamps confirmed the intended differences at these camera settings. Stepped shading remains visible on the nose lenses in close-up. The comparison does not establish readability from every seat position, dynamic transitions or real light output.

### Clean snapshot

A local Git archive of [3b185fa4](https://github.com/gaurav-yadav/tejas-astra/commit/3b185fa406baacc3263591fc3897192becdcc06a) supplied the saved blend, flight sources, V80 log and four r45 JSON fixtures. An initial subset omitted the wing fixture and correctly failed the action check. Adding the tracked `wing-check.json` to `canopy-check.json`, `scrub-clean.json` and `link-check.json` resolved that dependency. The [offline run](final/archive.json) passed 18 checks and skipped standalone LuaJIT on the normal PATH. The scheduled checks used a local adapter for an existing LuaJIT library as well as stock Lua. The adapter is local to this machine. The subset exercise covers the offline bench, excluding UI media and the uncommitted local workspace.

### Closing verification

The overnight pause interrupted the longer tour runs and the ten-minute starter hold. Those runs have no final verdict. After the pause a [fresh six-stop run](final/tour.json) passed, including all four wing transforms, the seat and outside sound levels, canopy motion and reset. The [accelerated profile](final/profile.json) matched over 172,800 ticks per runtime. The [closing bench check](final/checks.json) and [source manifest](final/manifest.json) were recorded on resumption. V80 retained its original digest.

[Watch the earlier four-view control demonstration on mobile](final/controls.gif) · [Original MP4](../mac-live-04/motion.mp4) · [Rechecked playback and limits](../mac-live-04/recheck/README.md)
