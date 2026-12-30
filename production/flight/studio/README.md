# Tejas Mk1 · Mac cockpit studio

**Start with the [six-stop walkthrough](TOUR.md)** for a control check, a user-paced start, the link test and a comparison of the HUD, lighting and sounds. The [handoff audit](HANDOFF.md) explains what the Mac can verify before simulator testing.

**Double-click [Open Tejas Cockpit.command](Open%20Tejas%20Cockpit.command) for V93.** The launcher checks the source, opens an isolated copy in `.research/phase5` and uses the existing Node, Lua or LuaJIT and Blender installation. Leave Terminal open.

## Choose a version

Each newer aircraft includes the earlier inspection cameras. Pick a previous launcher to see that exact study.

| Open in Finder | Visual evidence | Added camera positions |
| --- | --- | --- |
| [V93](Open%20Tejas%20Cockpit.command) | [Fixed ends and full aircraft](../../evidence/cockpit-31/README.md#studio-inspection) | Left sill end, Right sill end |
| [V92](Open%20Tejas%20V92.command) | [Left display keys and right toggles](../../evidence/cockpit-29/README.md#studio-inspection) | Key clearance, Left end, Front inserts, Rear inserts |
| [V91](Open%20Tejas%20V91.command) | [Right pad and pedal shoulders](../../evidence/cockpit-27/README.md#studio-inspection) | Dial clearance, Crown seam, Left pedal fold, Right pedal fold |
| [V90](Open%20Tejas%20V90.command) | [Right canopy lining](../../evidence/cockpit-25/README.md#studio-inspection) | Right fitting, Upper return, Below mirror, Across frame |
| [V89](Open%20Tejas%20V89.command) | [Right controls and floor pans](../../evidence/cockpit-23/README.md#studio-inspection) | Tray return, Right plates, Left joint, Right joint |
| [V88](Open%20Tejas%20V88.command) | [Lap webbing, cushion and footwells](../../evidence/cockpit-21/README.md#studio-inspection) | Low strap, Over keeper, Pan cover, Heel plates |
| [V87](Open%20Tejas%20V87.command) | [Sidewalls and display corners](../../evidence/cockpit-19/README.md#studio-inspection) | Left liner, Right liner, Left corner, Right corner |
| [V86](Open%20Tejas%20V86.command) | [Seat and consoles](../../evidence/cockpit-17/README.md#studio-inspection) | Tray edge, Left shelf, Left bolster, Right bolster |
| [V85](Open%20Tejas%20V85.command) | [Throttle and fabric](../../evidence/cockpit-14/README.md#studio-inspection) | Throttle shell, Right dials, Right pedal, Boot folds |
| [V84](Open%20Tejas%20V84.command) | [Pilot station](../../evidence/cockpit-12/README.md#studio-inspection) | Pedal face, Left keys, Right lenses, Grip back |
| [V83](Open%20Tejas%20V83.command) | [Harness and ledges](../../evidence/cockpit-10/README.md#studio-inspection) | Head pad, Shoulder web, Left ledge, Right ledge |
| [V82](Open%20Tejas%20V82.command) | [Seat and stick](../../evidence/cockpit-09/README.md) | Centre grip, Stick travel, Lap straps, Vacant seat |
| [V81](Open%20Tejas%20V81.command) | [Cockpit controls](../../evidence/cockpit-08/README.md) | Look down, Throttle grip, Throttle slot, Footwells, Left console, Right console, Right rail |
| [V80](Open%20Tejas%20Studio.command) | [Original walkthrough](../../evidence/mac-studio-05/README.md) | 23 standard views |

[Control list](../live3d/README.md#controls) · [Stick travel](../../evidence/cockpit-09/travel.html) · [Sources](EVIDENCE.md)

## Use the preview

1. Arrange both windows so the 3D view is visible. Use the **Cockpit** tab in the browser for input. If the browser does not open automatically, follow the local address printed in Terminal.
2. Choose **Pilot** or **Panel**. With the browser focused, hold an arrow key. Watch the stick and attitude display. Choose **Trailing edges** and repeat to see the wings. The throttle slider moves the left power grip.
3. Choose a camera with the selector. For V93, look under **Sills and canopy** for **Left sill end** and **Right sill end**. For the display keys use **Key clearance** or **Left end**. Option + 1 through 5 select Pilot, Panel, Chase, Port wing and Starboard wing outside text and form controls. After orbiting manually, switch cameras and back.
4. Use the browser cockpit to change the display pages or brightness. **Cold** in the display test darkens the six screens. **Start** or **Restart** plays the panel test and restores the readings. The browser supplies synthetic data. Choose **Upper panel** to inspect the smaller displays. Select **HUD** to see the marks against the runway.
5. Close the isolated Blender window when finished and discard the temporary changes. Close the browser tab too. The launcher deletes only a byte-identical session copy and its known temporary files. It checks the original again on exit.

Keep a single tab open. The first tab owns the scene. An idle but responsive tab sends a heartbeat. On closure or after a lost heartbeat for more than six seconds, the link returns to neutral. Reopen the local address for a fresh connection. A switch away from the browser releases held keys and disables a connected controller. See [calibration](../testbench/CONTROLLER.md).

## Local verification

Run from the project root. The [prerequisite report](doctor.mjs) lists missing tools by workflow. Studio uses Node.js, Lua or LuaJIT and Blender. Browser automation uses Chrome. Set `TEJAS_BLENDER` or `TEJAS_CHROME` to an alternate executable if needed. The full offline bench also uses Luacheck and zstd. The commands below use Node 24 on this Mac.

Leave the isolated Blender window visible during each viewport check. The `--verify-pixels` option saves new screenshots in a separate `.research/phase5/pixels-*` folder and runs the matching comparison with `.venv/bin/python` or `TEJAS_PYTHON`. It needs Pillow and, for HUD comparisons, NumPy. After a clean exit and master check, the launcher writes a `report.json` with hashes and measurements. Check the command's exit status too. Standalone pixel scripts without a folder argument read earlier captures and cannot establish a new run.

```sh
node production/flight/live3d/run.mjs --studio --v81 --test --browser
node production/flight/live3d/run.mjs --studio --v81 --test --browser --tour-test
node production/flight/live3d/run.mjs --studio --v82 --test --browser
node production/flight/live3d/run.mjs --studio --v82 --test --browser --tour-test
node production/flight/live3d/run.mjs --studio --v83 --test --browser
node production/flight/live3d/run.mjs --studio --v83 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V83
node production/flight/live3d/run.mjs --studio --v84 --test --browser
node production/flight/live3d/run.mjs --studio --v84 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V84
node production/flight/live3d/run.mjs --studio --v85 --test --browser
node production/flight/live3d/run.mjs --studio --v85 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V85
node production/flight/live3d/run.mjs --studio --v86 --test --browser
node production/flight/live3d/run.mjs --studio --v86 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V86
node production/flight/live3d/run.mjs --studio --v87 --test --browser
node production/flight/live3d/run.mjs --studio --v87 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V87
node production/flight/live3d/run.mjs --studio --v88 --test --browser
node production/flight/live3d/run.mjs --studio --v88 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V88
node production/flight/live3d/run.mjs --studio --v89 --test --browser
node production/flight/live3d/run.mjs --studio --v89 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V89
node production/flight/live3d/run.mjs --studio --v90 --test --browser
node production/flight/live3d/run.mjs --studio --v90 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V90
node production/flight/live3d/run.mjs --studio --v91 --test --browser
node production/flight/live3d/run.mjs --studio --v91 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V91
node production/flight/live3d/run.mjs --studio --v92 --test --browser
node production/flight/live3d/run.mjs --studio --v92 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V92
node production/flight/live3d/run.mjs --studio --v93 --test --browser
node production/flight/live3d/run.mjs --studio --v93 --test --browser --tour-test
.venv/bin/python -B production/flight/studio/check_selection.py V93
node production/flight/studio/doctor.mjs
node production/flight/studio/test-handoff.mjs
node production/flight/live3d/run.mjs --studio --inventory
node production/flight/live3d/run.mjs --studio --test --browser --tour-test
node production/flight/studio/test-views.mjs
node production/flight/testbench/test-browser.mjs --sightlines
node production/flight/studio/test-bridge.mjs
node production/flight/live3d/run.mjs --studio --viewport-test --browser --verify-pixels
node production/flight/live3d/run.mjs --studio --test --browser --minutes=5
```

The 24 Hz input bench sends mechanical poses through the existing local relay. The cockpit mirrors six canvas faces and the transparent HUD at up to eight updates per second. Blender updates UV-mapped image textures on the copied screen meshes. The studio stores the most recent fixed-size RGBA frame only when it changes. The local relay accepts a fixed list of camera names and rejects uploads from other sessions. Camera switching and texture mirroring are preview features. The session does not write new actions into the aircraft file.

All grip travel, panel behaviour and instrument data are illustrative. This is a Mac artwork preview. It does not establish aerodynamic behaviour, physical hardware compatibility, EDM export or simulator integration.

## Power study

The top **Power** row opens with the Parked preset. To inspect a start on the demo, use **Cold**, **Battery**, then **Starter** in this row. The five lamps briefly illuminate together. The default **Review at your pace** holds the starter illustration until you move it. Release the slider to inspect a point or choose **Finish start**. The throttle takes over immediately, including any setting left from a previous test.

Use **Check Blender link** after the animation to check the live preview copy. The browser asks the Blender session to count the six linked display textures, six grip parts and five lamp materials. A new request number prevents a previous response from satisfying the check. A missing reply after five seconds is shown separately from a mismatch. Read the result in the top row and the small upper centre window in the browser's Lua view. **Close check** returns that window to the page list. The receipt describes the bindings at that instant. Actual light output and screen pixels need separate inspection. This is a software check, with no implication of flight readiness.

Choose **Quick test · 3 s** before a start for a repeatable automated sweep. The [research brief](RESEARCH.md) explains why the manual review has no prescribed duration. All numbers here describe the animation, including the one-second lamp sweep, the 55 to 100 RPM scale and the two-second **Stop** fade. Stop leaves the battery on. **Power down** turns it off. The three presets refill the fuel bar. On the Lua inputs page a cold start keeps speed, altitude and vertical speed at zero on a simulated ramp. Choose the Airborne preset to restore airborne test readings. The artificial horizon still follows the test stick on either preset.

The five cells above the left screen read, from left to right, **battery**, **caution**, **starter**, **running** and **low fuel**. These are illustrative assignments. The fuel warning turns on at 15%. An empty bar stops the animation and blocks another start until a preset refills it. The dashboard uses percent. For the manual cockpit source the demo treats 100% as the existing 1,636 kg test fixture. This arbitrary scale and consumption rate describe only the animation.

The panel's own **Display test** remains independent. Both the battery and panel have to be on to see the screens. With the battery off, the panel sequence buttons are unavailable. The **Lua inputs** source uses the power study for RPM and fuel. Other test fixtures and the 673-frame cycle retain their own readings, including missing values. The separate Displays tab remains a fixture viewer. The runway is a fixed backdrop in every state, even with airborne test readings.

The power clock stops issuing ticks during pause, cycle playback, recording and replay. One update already in transit can still arrive. An explicit **Reset** also restores the power preset. The bench recorder saves its existing device commands and readbacks. Camera changes and the independent power sequence are outside the tape. Keep the cockpit tab visible for the power clock. A hidden or stalled tab cannot advance more than a quarter simulated second in a single update.

```sh
lua production/flight/studio/test-systems.lua
node production/flight/studio/test-profile.mjs lua
node production/flight/live3d/run.mjs --studio --test --browser --fuel-test --minutes=8
```

The fuel run must finish at least one depletion, shutdown and restart. A final partial cycle can extend coverage, and a run with only a partial cycle is inconclusive. These timings describe the preview script only.

The two commands naming `lua` assume that executable is on PATH. With LuaJIT alone use `luajit -joff production/flight/studio/test-systems.lua` and `node production/flight/studio/test-profile.mjs luajit`. Use a longer duration to observe multiple depletion cycles. The fuel run uses a background Blender copy and checks the lamp assignments on the scene along with the browser indicators.

## Exterior study

The camera selector includes close views of the two wing lights, fin, paired nose lenses, rear rim and main door edges. The effects row belongs to the owning browser tab. Reset restores Day and cancels the comparisons. The recorder excludes these visual options.

- **Nav** illustrates the red port, green starboard and white fin colours. The two small fin details are provisional. **Beacon sample** gently fades a pair of dots in the browser button. It stays steady with reduced motion enabled. The Mk1 mounting points remain unknown.
- **Taxi** selects the lower white level on both nose lamps. Press **L** or use the existing **Landing light** switch for the brighter level. Turning Landing off restores Taxi if selected. These are independent appearance tests. The power row only controls the separate cockpit study.
- **Wheel loop** repeats a fixed animation while the gear is down. Hold **W** to freeze the wheels. Pause also stops the loop. Retracting the gear returns the wheels to the reference orientation. The speed of the loop has no ground speed input.
- **Rim study** compares two hand-authored shapes. **Rear glow** adds a warm centre independently. Neither derives from engine state. The [reference notes](RESEARCH.md#viewpoint-and-lighting) explain what the footage supports.
- **Day**, **Dusk** and **Night** compare viewport material colours. They do not model the sun, projected light beams or exposure. Check the [captured examples](../../evidence/mac-studio-05/README.md#06h--exterior-and-ground-visuals) before evaluating colours.

Run the following local checks from the repository root. The pixel test expects screenshots from the viewport run. The longer test uses a separate background copy.

```sh
node production/flight/live3d/run.mjs --studio --viewport-test --browser --effects-test --verify-pixels
node production/flight/live3d/run.mjs --studio --test --browser --effects-test --minutes=5
node production/flight/testbench/test-browser.mjs --doors
```

The [liner check](test-liner.py) and [door study](door-study.py) are background Blender scripts for a verified V80-live.blend copy only. Both use the rig's master-file guard. The latter renders 108 local frames and can take several minutes.

## Reading the upper instruments

Open the [camera comparison](../../evidence/mac-studio-05/08h/compare.html) locally to switch between captures. Select any two states, then **Compare** to alternate. For a live check, leave the browser cockpit on Panel and change the **Blender camera** to HUD. Switch the **HUD** button under Lighting off and on. Hold each roll key, then try Zero and Signal loss in the data source selector. Numeric zeros should remain distinct from missing values.

The upper windows show standby attitude, the active pages or link check, and numeric readings. **Displays** brightness affects all six screens. The independent **HUD** slider fades only the forward marks. The browser sends a 256 × 1,280 RGBA image containing three 256-pixel main faces, three 128-pixel upper faces and the 256-pixel HUD. Changes are sampled at up to 8 Hz. Unchanged images skip transmission. This local imagery stays on the Mac.

The camera view draws the HUD over the H01 opening with a transparent background. It reuses the painted runway, hills and buildings in V80. The runway stays stationary as the synthetic readings change. The stock browser HUD uses its existing static runway photograph of the model. The two views share data and drawing code. They are separate compositions. No collimation, head tracking, outside flight motion or exact Tejas marks are claimed.

```sh
node production/flight/live3d/run.mjs --studio --viewport-test --browser --glass-test --verify-pixels
node production/flight/testbench/test-browser.mjs --compare-glass
node production/flight/live3d/run.mjs --studio --test --browser --glass-test --minutes=5
```

## Optional sound effects

**Sound effects** starts off. Set the volume low and choose **On** in the Cockpit tab. The browser creates the sound locally. The engine sound follows the RPM bar in the top Power row, even when you select a different fixture for the instruments. Choose **Cold** to isolate the sounds of the canopy, gear or air brakes. Each has a switch click, movement noise and a short stop sound. The low fuel indication also produces one brief sound when it first appears. The lamp test stays independent.

**Auto** follows the selected Blender camera. Pilot, Panel, Upper panel, HUD and all cockpit detail cameras use the quieter seat mix. The remaining cameras use the outside mix. Choose **Seat** or **Outside** to keep a fixed listening position. Manual orbiting in Blender does not change it.

Pause or hide the browser tab to mute temporarily. Switch **Off** to close the audio session. Reloading starts with sound off again. Replay regenerates motion sounds from the recorded controls. Power, listening preferences and audio are outside the recording. The sounds are original approximations made from oscillators and filtered noise. No recordings from an aircraft, microphone input or DCS sound files are involved.

```sh
node production/flight/studio/test-cues.mjs
node production/flight/live3d/run.mjs --studio --test --browser --sound-test
node production/flight/live3d/run.mjs --studio --test --browser --sound-test --fuel-test --minutes=5
```

The tests mute the temporary Chrome process. The first browser run measures both offline samples and the live audio graph before Chrome output. The longer fuel exercise samples the level, warning lamp and sound trigger count together. It checks for one trigger per low-fuel warning and none during the lamp test. A gap of 15 seconds without an observed fall in the level fails the check. Allow at least four minutes for the first full depletion. A successful run includes a completed shutdown and restart, even if the time expires during a second cycle. The test does not measure sound through speakers or headphones.
