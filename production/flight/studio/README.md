# Tejas Mk1 · Mac cockpit studio

[Open Tejas Studio.command](Open%20Tejas%20Studio.command) · [Checkpoint evidence](../../evidence/mac-studio-05/README.md) · [Control list](../live3d/README.md#controls) · [Sources and design decisions](EVIDENCE.md)

Double-click the launcher in Finder and leave Terminal open. The launcher uses the existing Node, Lua or LuaJIT, and Blender installation. It checks the recorded V80 hash, creates a new temporary copy under `.research/phase5`, and opens a browser and Blender. No add-on is required.

1. Arrange both windows so the 3D view is visible. Use the **Cockpit** tab in the browser for input. If the browser does not open automatically, follow the local address printed in Terminal.
2. Choose **Pilot** or **Panel**. With the browser focused, hold an arrow key. Watch the stick and attitude display. Choose **Trailing edges** and repeat to see the wings. The throttle slider moves the left power grip.
3. Choose any of the 21 camera positions with the selector. Option + 1 through 5 select Pilot, Panel, Chase, Port wing and Starboard wing outside text and form controls. After orbiting manually, switch to another camera and back to restore the view.
4. Use the browser cockpit to change the display pages or brightness. **Cold** in the display test darkens the three main screens. **Start** or **Restart** plays the panel test and restores the readings. The browser supplies synthetic data. The initial Blender upper displays and combiner are static.
5. Close the isolated Blender window when finished and discard the temporary changes. Close the browser tab too. The launcher deletes only a byte-identical session copy and its known temporary files. It checks the original again on exit.

Keep a single tab open. The first tab owns the scene. An idle but responsive tab sends a heartbeat. On closure or after a lost heartbeat for more than six seconds, the link returns to neutral. Reopen the local address for a fresh connection. A switch away from the browser releases held keys and disables a connected controller. See [calibration](../testbench/CONTROLLER.md).

## Local verification

Run from the project root. The viewport check opens an isolated Blender window and uses a temporary Chrome profile. Leave the window visible. It writes screenshots to `.research/phase5`. The pixel test uses the project Python environment and the captured Panel, Cold and Restart images.

```sh
node production/flight/studio/test-views.mjs
node production/flight/testbench/test-browser.mjs --sightlines
node production/flight/studio/test-bridge.mjs
node production/flight/live3d/run.mjs --studio --viewport-test --browser
.venv/bin/python -B production/flight/studio/test-pixels.py
node production/flight/live3d/run.mjs --studio --test --browser --minutes=5
```

The 24 Hz input bench sends mechanical poses through the existing local relay. The cockpit mirrors the three main canvas faces at up to eight updates per second. Blender updates UV-mapped image textures on the copied screen meshes. The studio stores the most recent fixed-size RGBA frame only when it changes. The local relay accepts a fixed list of camera names and rejects uploads from other sessions. Camera switching and texture mirroring are preview features. The session does not write new actions into the aircraft file.

All grip travel, panel behaviour and instrument data are illustrative. This is a Mac artwork preview. It does not establish aerodynamic behaviour, physical hardware compatibility, EDM export or simulator integration.

## Power study

The top **Power** row opens with the Running preset. To inspect a start on the demo, use **Cold**, **Battery**, then **Starter** in this row. The five lamps briefly illuminate together. The default **Review at your pace** holds the starter illustration until you move it. Release the slider to inspect a point or choose **Finish start**. The throttle takes over immediately, including any setting left from a previous test.

Use **Check Blender link** after the animation to check the live preview copy. The browser asks the Blender session to count the three linked main display textures, six grip parts and five lamp materials. A new request number prevents a previous response from satisfying the check. A missing reply after five seconds is shown separately from a mismatch. Read the result in the top row and the small upper centre window in the browser's Lua view. **Close check** returns that window to the page list. The receipt describes the bindings at that instant. Actual light output and screen pixels need separate inspection. This is a software check, with no implication of flight readiness.

Choose **Quick test · 3 s** before a start for a repeatable automated sweep. The [research brief](RESEARCH.md) explains why the manual review has no prescribed duration. All numbers here describe the animation, including the one-second lamp sweep, the 55 to 100 RPM scale and the two-second **Stop** fade. Stop leaves the battery on. **Power down** turns it off. Both presets refill the fuel bar. On the Lua inputs page a cold start keeps speed, altitude and vertical speed at zero on a simulated ramp. Choose the Running preset to restore airborne test readings. The artificial horizon still follows the test stick on either preset.

The five cells above the left screen read, from left to right, **battery**, **caution**, **starter**, **running** and **low fuel**. These are illustrative assignments. The fuel warning turns on at 15%. An empty bar stops the animation and blocks another start until a preset refills it. The dashboard uses percent. For the manual cockpit source the demo treats 100% as the existing 1,636 kg test fixture. This arbitrary scale and consumption rate describe only the animation.

The panel's own **Display test** remains independent. Both the battery and panel have to be on to see the screens. With the battery off, the panel sequence buttons are unavailable. The **Lua inputs** source uses the power study for RPM and fuel. Other test fixtures and the 673-frame cycle retain their own readings, including missing values. The separate Displays tab remains a fixture viewer.

The power clock stops issuing ticks during pause, cycle playback, recording and replay. One update already in transit can still arrive. An explicit **Reset** also restores the power preset. The bench recorder saves its existing device commands and readbacks. Camera changes and the independent power sequence are outside the tape. Keep the cockpit tab visible for the power clock. A hidden or stalled tab cannot advance more than a quarter simulated second in a single update.

```sh
lua production/flight/studio/test-systems.lua
node production/flight/studio/test-profile.mjs lua
node production/flight/live3d/run.mjs --studio --test --browser --fuel-test --minutes=8
```

Use a longer duration to observe multiple depletion cycles. The fuel run uses a background Blender copy and checks the lamp assignments on the scene along with the browser indicators.

## Exterior study

The camera selector includes close views of the two wing lights, fin, paired nose lenses, rear rim and main door edges. The effects row belongs to the owning browser tab. Reset restores Day and cancels the comparisons. The recorder excludes these visual options.

- **Nav** illustrates the red port, green starboard and white fin colours. The two small fin details are provisional. **Beacon sample** gently fades a pair of dots in the browser button. It stays steady with reduced motion enabled. The Mk1 mounting points remain unknown.
- **Taxi** selects the lower white level on both nose lamps. Press **L** or use the existing **Landing light** switch for the brighter level. Turning Landing off restores Taxi if selected. These are independent appearance tests. The power row only controls the separate cockpit study.
- **Wheel loop** repeats a fixed animation while the gear is down. Hold **W** to freeze the wheels. Pause also stops the loop. Retracting the gear returns the wheels to the reference orientation. The speed of the loop has no ground speed input.
- **Rim study** compares two hand-authored shapes. **Rear glow** adds a warm centre independently. Neither derives from engine state. The [reference notes](RESEARCH.md#viewpoint-and-lighting) explain what the footage supports.
- **Day**, **Dusk** and **Night** compare viewport material colours. They do not model the sun, projected light beams or exposure. Check the [captured examples](../../evidence/mac-studio-05/README.md#06h--exterior-and-ground-visuals) before evaluating colours.

Run the following local checks from the repository root. The pixel test expects screenshots from the viewport run. The longer test uses a separate background copy.

```sh
node production/flight/live3d/run.mjs --studio --viewport-test --browser --effects-test
.venv/bin/python -B production/flight/studio/test-exterior-pixels.py
node production/flight/live3d/run.mjs --studio --test --browser --effects-test --minutes=5
node production/flight/testbench/test-browser.mjs --doors
```

The [liner check](test-liner.py) and [door study](door-study.py) are background Blender scripts for a verified V80-live.blend copy only. Both use the rig's master-file guard. The latter renders 108 local frames and can take several minutes.
