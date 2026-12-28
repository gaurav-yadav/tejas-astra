# Tejas Mk1 · Mac input bench

[Module source and limits](../module/README.md) · [First-flight plan](../ROADMAP.md) · [Windows control case](../FIRST_FLIGHT.md#1-establish-a-control-case)

For live exterior movement, use the [Phase 4 Blender launcher](../live3d/README.md). It opens this bench with an isolated 3D copy. The standard launcher below keeps the archived views and needs no Blender process.

## Open the bench

In Finder, double-click **[Open Tejas Bench.command](Open%20Tejas%20Bench.command)**. Keep its Terminal window open and press **Control+C** there when finished. Alternatively run this from the project root and open the printed loopback URL.

```sh
node production/flight/testbench/serve.mjs
```

The bench uses Node.js and either Lua or LuaJIT. There are no npm downloads. The server binds to `127.0.0.1` on a free port, with a separate Lua process for each tab. It serves the bench and its local study media. After a half hour without device requests, an idle session can expire. Reconnect starts a fresh device. Opening the raw HTML file cannot start Lua.

[Phase 2 cockpit checks](../../evidence/mac-cockpit-02/README.md) · [Phase 3 integration](../../evidence/mac-integration-03/README.md)

### Interactive cockpit

The Finder launcher opens **Cockpit**. For the same view from Terminal, choose that tab or add `/#cockpit` to the printed address. This is a local instrument study on the existing [H01 plate](../../evidence/hardware-h01/frames/pilot.off.webp). The instrument corners and clickable areas are estimates for this one view. The plate is a still image. The displays, readouts and controls are live.

1. Keep **Lua inputs** selected. Drag the stick to bank and pitch the horizon. Move the throttle to sweep airspeed and RPM. Hold **Z** or **X** to check heading wrap and **J** or **K** for a small pitch offset. The sweeps exercise display ranges independent of airframe behaviour.
2. Select **Show controls** to find active areas. Choose a main screen to enlarge it. Use **Panel** or Escape to return. Gear, canopy, air brakes and landing light share the device on **Controls**. Press **G** and watch the centre display during travel.
3. Drag the two upper knobs on the left console vertically, scroll on them or use the lighting sliders. The lower left knob controls HUD brightness. The two switches on the right console duplicate **Night** and **Power**. Power leaves Lua input positions intact. **Reset** restores the initial session.
4. Change the data source to compare fixed cases with the same Lua gear positions. Masked readings stay blank or show dashes. **Run cycle** temporarily replaces the selected readings with the recorded exercise. Switches and axes lock during playback.

### HUD and display pages

- **HUD** opens a close view of the glass in the [r44 camera study](../../evidence/mac-visual-r45/views/44-forward.webp). The runway image stays fixed. The heading tape, pitch ladder, bank, airspeed, altitude and vertical speed follow the selected source. HUD power and brightness work independently of the three main display levels. Main power cuts all screens.
- **Left**, **Centre** and **Right** each have five selectable pages. The buttons above each screen on the panel follow the same order, from Flight to Route. The upper centre readout shows all three assignments. Changing a page or zoom leaves the device inputs alone.
- **Route** displays five fictional test points. Select **WP** on the panel keypad for the centre Route page. Use keypad **1** through **5**, the left and right keypad arrows, or **Prev** and **Next**. All open Route pages share one selection. The drawing stays fixed during signal loss because it contains no live data. It has no position, map or guidance function.
- Page choices and the point selection survive display power loss. **Reset** restores Flight on the left, Heading in the centre and Engine on the right. The point selector starts at APRON. Page changes also work while the review clock is paused.

The [panel commands](../module/Tejas-Mk1/Cockpit/Scripts/panel_commands.lua) use the same [Lua callback](../module/Tejas-Mk1/Cockpit/Scripts/controls.lua) as the main device. The server exposes their readback only to sessions that request the panel catalog. They are separate from DCS profiles. All values, switch assignments and lighting responses are illustrative. The bench does not simulate a flight model, aircraft procedures or physical systems.

### Cockpit keys and button mapping

Open **Bindings → Cockpit shortcuts** for the commands and private IDs. These keys apply to the **Cockpit** tab when focus is outside text, select and slider controls.

| Keys | Effect |
| --- | --- |
| P, U, N | Toggle display power, HUD power and night lighting respectively |
| T | Hold to test the indicator lamps |
| R | Show the Route page on the centre screen |
| 1–5 | Select a test point and open the centre Route page if no Route page is visible |
| [ and ] | Previous and next point, with wraparound |

[Panel definitions](../module/Tejas-Mk1/Cockpit/Scripts/panel_commands.lua) map each panel command to its H01 image bounds. The centre Route bezel button and WP share one command. Page and point selection continue to work when the clock is paused. The separate selection request rejects other input types and does not advance travel or throttle. The zoom controls, view selectors, test source and ACK button are local preview features. The pixel bounds do not describe simulator connectors.

### Try a display restart

The **Display test** strip is a fictional sequence for inspecting the artwork. Its timings and controls are local test choices. It does not reproduce an aircraft startup procedure.

1. Select **Cold panel** to blank the displays and clear page choices. Axis and exterior preview requests remain intact.
2. Choose **Start**. All six screens show a colour and grey-scale pattern for 72 review ticks (three seconds at normal speed). The lamps run in sequence, the HUD stays dark and the numeric readbacks show dashes. **Pause** and **+1 frame** let you inspect individual ticks.
3. When the state reaches **Ready**, select **Restart** to repeat the test. **Shut down** shows a two-second closing pattern, then the panel goes cold. Starting during shutdown runs a fresh start.
4. Toggle **Power** during a transition to interrupt it immediately. From cold, Power begins the check. During ordinary ready-state use it still works as an instant blackout and restore, preserving pages. The separate **Reset** action restores the entire bench to its initial ready state.

### Indications and power recovery

Hold **Hold to test** or the TEST switch below the keypad. All five indicator lamps and the red button light up until release. Leaving the window releases the test. The movement lights describe the recorded artwork. When a leg is moving and another has no data, the strip reports both conditions. The status strip names the actual state even during the lamp test.

1. Choose **Partial loss**. The red light indicates missing vertical speed, fuel and the right gear reading. Press **ACK** or the red button beside the small engine display. Amber means the loss is still present and acknowledged.
2. Switch to **Signal loss**. A new red light identifies the changed condition. Select **Restored** to return to normal. Valid zeros never cause a signal fault.
3. Turn off **Power**. The six screen overlays, HUD, light strip and numeric readbacks go dark. The labels on the test controls remain visible. Move the throttle or operate the gear, then restore power. The current state returns, with a fresh alert for any outstanding signal loss.
4. Turn on **Night** to dim the plate and screens. **Panel light** adjusts the plate. The two other sliders control the six displays and HUD separately. A zero display level hides the readings while the independent lamp strip still operates.

### Controls and archive

1. Open **Controls** and press **G**. The preview switches to the gear shot. Watch the main legs leave DOWN before the nose. Press **Pause** during travel and **+1 frame** to inspect the three indications. Resume and press **G** again to reverse.
2. Press **C** to lift the canopy, **B** for air brakes or **L** for the lamp request. The three view buttons select an archived shot without sending a command. The footage shows one recorded movement at a time. Independent Lua requests can overlap.
3. Drag the stick. It returns to centre on release. Hold **W** for wheel brakes. Use **Z/X** for rudder, **A/D** for steering, **Page Up/Down** for throttle and **K/J/H** to increase, decrease or centre pitch trim. On a Mac keyboard the page keys may require Fn. The axis sliders hold their positions. Click outside a slider or select box to resume keyboard shortcuts.
4. Open **Displays**. Compare Zero, Signal loss, Restored and Partial loss. The three displays use synthetic data. Gear follows Lua except for legs masked by a missing signal. The flight readings do not depend on stick or throttle input.
5. Choose **Run cycle** to reset and replay the 673-frame study at a target 24 updates per second. Each step checks the three leg states, four requests and selected movement endpoints. The first mismatch stays visible. A slow browser may take longer than 28 seconds. **End cycle** restores manual mode.
6. **Reset** clears held inputs, trim and throttle, returns the preview to the initial state, disables controller input and restores the parked display preset. Pausing or leaving the window releases momentary and spring-centred inputs. Throttle, trim and toggles persist until reset.

### Record and replay a session

1. In **Cockpit**, choose **Sessions ↓** to reach the recorder. Choose **Record**. The panel resets, with **Lua inputs** selected. For a controller, enable input again under **Bindings**. Switching bench views keeps the recording active.
2. Try **Cold panel**, **Start**, then **3** to select LAKE. Pause and change pages. Use **Resume** and try the lighting controls. To return from another view, select **Recording** at the top.
3. Press **Stop**. Pending inputs finish, held controls release and the clock pauses. Use **Replay** to reset and send the same commands to Lua. All readbacks must match. A mismatch names the first failing packet, field and values. Stopping playback or switching away from the browser ends the replay. Resume manual control with **Resume**.
4. Use **Save JSON** to keep the session before recording again, reloading or closing the tab. **Load JSON** checks a local file before replacing the clip. Loading alone sends no recorded inputs. Choose **Replay** to test it.

To check a saved session without Chrome, run `node production/flight/testbench/replay.mjs path/to/session.json` from the project root. See [command-line replay](REPLAY.md) for an example, two-runtime checks and failure codes.

The clip contains device commands, elapsed times and expected Lua outputs. It omits the browser session identifier, controller identity, assignments, screen zoom, ACK, test cases and images. It cannot restore a browser view. The comparison checks device behaviour. It says nothing about flight accuracy or simulator compatibility.

- A clip begins with the default reset contract. Packets record input steps, paused page selections and releases. Their timestamps pace playback. If a response is slow, later packets wait their turn. Every recorded tick is sent once. Stored values serve only as expectations.
- Limits are ten minutes, 20,000 packets and 8 MiB. Reaching a limit keeps completed packets. The browser keeps one clip in memory. If Lua disconnects, save any available clip before reconnecting.
- A different command set, output list or reset state rejects the file. Gear labels must match exactly. Numeric comparisons tolerate a difference up to `1e-9 × max(1, |expected|, |actual|)`. The [format implementation](web/tape.mjs) and [format tests](test-tape.mjs) define version 1.

### Test a controller

See [calibration and portable profiles](CONTROLLER.md) for the live raw input monitor, direction, limits, resting centre and dead zone. Try a non-zero centre, then disconnect while holding an input and check that the stick releases. The preview uses browser controller data only.

Open **Bindings**, press a button on the controller and select **Scan devices**. Choose a browser-visible device, assign a button or axis, then select **Enable input**. Axis and button indexes start at zero. The throttle and brake axes map −1 to 0% and +1 to 100%. Use **Flip** to reverse a direction. Buttons held while enabling must be released before use. A controller disconnect or a loss of focus disables polling. Re-enable it on the Bindings page.

Browser assignments are temporary and do not write a DCS profile. The [joystick profile](../module/Tejas-Mk1/Input/Tejas-Mk1/joystick/default.lua) deliberately leaves physical assignments open. The controller tests use simulated input. Real HOTAS detection, calibration and DCS routing remain open.

### Inspect the recorded motion

Open **Motion** to compare 38 recorded samples with the [r30 movie](../../evidence/mac-cycle-30/review.md) at the same frame. The camera shows an older revision. The table combines verified V80 action names with values from the [r45 scrub](../../evidence/mac-visual-r45/scrub-clean.json), [wing review](../../evidence/mac-visual-r45/wing-check.json) and [leg states](../../evidence/mac-visual-r45/link-check.json). The slider advances through recorded samples, so successive frames may be unevenly spaced. The wheel angles show cumulative rotation of representative wheels. Z is the recorded Blender root coordinate.

Select **Closing** and filter by **With sample** to check the 19° canopy pose at frame 121. Select **Wing** to inspect the separate edge readings at frame 421. Use **Preview signal** or **No signal** to find the remaining gaps. This archive cursor never controls the device.

## Run the checks

Use Node 24, Luacheck and at least one of `lua` or `luajit` on PATH. Only the UI tests start a loopback server and an isolated Chrome process. Run from the project root.

```sh
node production/flight/testbench/check.mjs
node production/flight/testbench/check.mjs --json
node production/flight/testbench/check.mjs --v80
node production/flight/testbench/check.mjs --ui
node production/flight/testbench/preflight.mjs
node production/flight/testbench/test-browser.mjs --lab
node production/flight/testbench/test-browser.mjs --clicks
node production/flight/testbench/test-browser.mjs --startup
node production/flight/testbench/test-browser.mjs --replay
node production/flight/testbench/test-browser.mjs --files
node production/flight/testbench/test-browser.mjs --limit
node production/flight/testbench/test-browser.mjs --stalled-frames
node production/flight/testbench/soak-sequence.mjs 30 lua
node production/flight/testbench/test-browser.mjs --full
node production/flight/testbench/test-browser.mjs --cockpit
node production/flight/testbench/test-browser.mjs --cockpit --expiry
node production/flight/testbench/test-browser.mjs --cockpit --endurance 10 --faults --integrated
node production/flight/testbench/soak.mjs 30 lua --panel
node production/flight/testbench/test-failures.mjs
node production/flight/testbench/soak.mjs 30
```

The [Windows worksheet](WINDOWS-CHECKS.md) separates the source checks from simulator testing. The first command is the default offline check. Add `--json` for a machine-readable result. Exit 0 means the selected offline checks passed. A missing standalone LuaJIT is reported as SKIP when standard Lua is available. The runner uses every available Lua executable and disables JIT compilation for LuaJIT tests. Luacheck checks Lua 5.1 globals. A standard Lua run alone leaves LuaJIT compatibility open.

- **Module** checks file names, generated profiles, input IDs and callback effects. [host.lua](host.lua) gives the entry point, input profiles and device separate environments. It calls `SetCommand` directly. The mock does not validate DCS command subscription or the target host's globals.
- **Archive replay** converts the [r45 recorded transitions](../../evidence/mac-visual-r45/link-check.json) into synthetic flags and checks all 2,019 leg indications against the existing [display samples](../cockpit/instruments/samples.js). The [eight cases](replay.lua) cover airspeed, vertical speed, missing readings and independent legs.
- **Suspended drawing** checks recording progress with animation frames withheld, a lost-focus release during a delayed Lua reply, stationary gear travel in a simulated hidden document, recording stop and replay after drawing resumes. Normal operation uses the animation loop. When drawing stops and browser timers still run, the same queue can finish accepted inputs and recording deadlines. A hidden tab skips ordinary motion. A suspended browser process cannot deliver timers or packets. The limit test logs visibility, connection status, timer and paint counts for diagnosis.
- **Session replay** uses the browser recorder, a simulated controller, paused selections, keyboard and panel commands. The test reads the JSON download in memory and loads it back. It checks incorrect expected outputs, damaged JSON and interrupted replay. Add minutes after `--replay` to repeat the test. The `--files` test saves an actual JSON download in the disposable Chrome profile, checks it on the command line, and loads it after a browser reload. It also replays the command-line sample. The separate `--limit` test takes about twenty minutes. It holds one input for the full ten-minute recording window and checks its release after recording and playback.
- **Motion** exercises four playback strides, early reversals and resets. [Canopy](../../evidence/mac-visual-r45/canopy-check.json) and [brake](../../evidence/mac-visual-r45/scrub-clean.json) samples check the presentation curves. Gear percent is timeline progress. Canopy and brake percentages are the fractions of the archived study angles. The door bars are approximate. No value represents a lock, physical limit or verified simulator argument.
- **Inventory** accounts for all 32 action labels from the archived scrub. `--v80` also requires `zstd`, checks the exact [V80 digest](../../evidence/mk1-exterior/log/V80.md), then searches the decompressed file for the action names. This is a read-only identity check. It cannot evaluate geometry, parenting or playback.
- **Browser** checks local access, keyboard, pointer, a simulated controller, display loss, focus changes and widths down to 320 pixels. The separate `--full` run waits for the final frame and the cycle verdict. Screenshots go to `.research/phase1-ui`. The default is Google Chrome on macOS. Set `TEJAS_CHROME` for a different Chrome executable.
- **Cockpit** verifies the additional Lua channel, synthetic sweeps, display masks and screen placement. The Chrome cockpit test exercises the panel using the loopback device. Its captures and endurance logs are under `.research/phase2-ui`. The optional endurance argument is in minutes. It exercises controls every minute, runs the full cycle every fifth minute and reloads every 15 minutes. Add `--faults` to check lost signals, acknowledgement, power interruption during gear travel and loss of focus during a held lamp test. Add `--integrated` to repeat the mock controller, disconnect, tab-switching and reset checks at multiple viewport sizes. The Lua soak takes seconds and accepts `--panel` after the runtime name.
- **Transitions** checks every start and shutdown tick against an independent schedule. The separate `soak-sequence.mjs` takes seconds and a runtime name. Browser tests `--startup`, `--lab` and `--clicks` take an optional number of minutes for repeated runs. Captures go to `.research/phase3-ui`.
- **Failure checks** inject twelve deliberate mistakes into a temporary copy under `.research`, including duplicate IDs, a reversed rudder, a bad closing angle, a missing gear transition, inverted HUD pitch and incorrect point wrapping. The original files are never edited. Each test checks the diagnostic and the exit code.
- **Session expiry** can be tested in the cockpit with `--cockpit --expiry`, which waits 32 minutes, sends a request, checks that the stale device is disabled, then reconnects. Server expiry can also be tested separately with `node production/flight/testbench/test-server.mjs --idle`. Over 32 minutes it checks whether an idle session expires while another one retains its state.
- **Endurance** uses the duration in seconds and an optional second argument, `lua` or `luajit`. Every eight seconds of uninterrupted playback it completes one independent 192-step exercise. It resets after each cycle and reloads the Lua device every tenth cycle, recording response time and post-collection Lua memory. These figures describe this local process only.

### Repeat a browser failure

Run the affected command alone and keep the original failure log. For example, use `--cockpit --endurance 10 --faults --integrated` for ten one-minute sweeps. The final `session-*.jsonl` entry in `.research/phase2-ui` should say `passed` with 10 sweeps, 10 interruptions, 2 cycles and 1,346 frame checks. Also require the command to exit successfully. The runner checks accumulated asset and browser errors after the exercise logs its last entry. An interruption counts only if the browser confirms loss of power before the nose indication reaches up, then shows it reaching up while power is off.

A browser command has 12 seconds to reply. Most condition checks have a five-second deadline. A delayed response that arrives after that deadline cannot pass the condition. On a command timeout the runner reports the operation, elapsed time since the last reply, bytes received, outstanding pipe writes and unfinished message length. Those counters alone cannot tell why the browser stopped responding. Check the isolated browser, other workloads and asset errors before changing the test. A missing local image or film can fail the run even when the controls respond.

## Evidence limits

The [r30 footage](../../evidence/mac-cycle-30/review.md) predates r45, H01 and V80. It illustrates the selected motion from a recorded camera. In manual mode the bench scrubs a single angle in both directions. The full cycle follows the original cuts. An archived image can show other controls in a different position. The cycle verdict checks Lua state against synthetic expectations. It cannot establish which pixels a video decoder presented or prove a combined 3D pose.

The [action map](motion-map.mjs) links 16 labels to review signals including the rudder request. Four wing panels, four wheel spins and the root settle still need providers. Five synthetic display actions and two studio helpers are accounted for separately. All EDM argument assignments remain blank. The [exterior gates](../../QUALITY_GATES.md) and the [Windows tests](../WINDOWS.md) are separate.
