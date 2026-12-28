# Tejas Mk1 · Live V80 control preview

[Open the comparison viewer](../../evidence/mac-live-04/review.html) · [Review the four-camera clip](../../evidence/mac-live-04/motion.mp4) · [Checks and limits](../../evidence/mac-live-04/README.md)

## Open on the Mac

Double-click **[Open Tejas 3D.command](Open%20Tejas%203D.command)** in Finder. Keep Terminal open. The launcher checks the V80 master, makes a separate copy in a private session folder under `.research/phase4`, opens a new Blender window and opens the existing browser cockpit. If the browser does not open, use the loopback address printed in Terminal.

1. Put the two windows side by side. In Blender choose **Trailing edges** in the **Tejas** sidebar. If hidden, press **N** with the pointer over the viewport. You can orbit or zoom as usual.
2. Keep the browser active while sending controls. Click an empty part of the page first if a slider has focus. Hold **↓**, release, then hold **→**. The first input raises all four trailing panels. The second raises the right pair and lowers the left pair. Try both together. The sign and blend are an artwork convention.
3. Try the other views and controls below. The sidebar shows the last received inputs. **Reset** in the browser restores the initial pose. A saved [bench session](../testbench/REPLAY.md) can drive the same preview.
4. Close the separate Blender window when finished. Discard temporary changes. The launcher removes its unchanged session copy, checks the master again and stops the server. A modified saved copy and any additional Blender recovery files stay in the session folder. Close the browser tab afterward.

Use the 3D launcher each time. Opening the raw blend alone shows its authored animation without the live link. The ordinary Phase 3 launcher still works separately. The live launcher uses the existing Node, Lua or LuaJIT, and Blender 5.1.1 installation. Set `TEJAS_BLENDER` if the Blender executable is elsewhere. No add-on installation or changes to saved preferences are required.

## Controls

| Browser input | Blender effect | Suggested view |
| --- | --- | --- |
| ↓ / ↑ or stick pitch | Four trailing panels up / down | Trailing edges |
| ← / → or stick roll | Opposed left and right pairs | Trailing edges |
| K / J / H | Small shared pitch offset up / down / centre | Trailing edges |
| Z / X or rudder axis | Fin trailing panel left / right | Tail |
| A / D or steering axis | Nose carrier and both wheels turn when down. Steering fades out early in retraction. | Nose wheels |
| G | Nose and main groups, braces, doors and leaves, reversible in transit | Underside, Main wheels, Nose bay |
| C | Rear canopy, rim and attached details move together. Windscreen stays fixed. | Canopy, Canopy hinge |
| B | Both upper brake panels with their attached trim and visible links | Air brakes |
| L | Lens material switches. Solid preview uses amber for on. | Nose wheels |
| W or wheel brake axis | Holds the optional **Loop wheels** visual test. Any nonzero brake input holds it. | Nose wheels or Main wheels |
| Page Up / Page Down or throttle axis | Sidebar readback and existing synthetic cockpit readings only | Exterior |

Select **Loop wheels** in Blender with gear down for a constant-rate artwork loop. Select again to stop. The loop is independent of throttle or ground speed. It resets to the starting orientation as the gear leaves the down position. The aircraft stays in its unloaded review stance. There is no aircraft motion through space, simulated thrust or flight physics.

For a joystick follow [browser calibration](../testbench/CONTROLLER.md). Switching to another application releases held inputs and disables the controller. Re-enable it in the browser after choosing a camera. The first browser session owns the link. Closing it releases ownership and restores neutral. The next session sending an update can take over. Use one browser tab for predictable results. If the tab sleeps or stops sending updates for over six seconds, the live server drops its session and restores neutral. Reconnect to resume.

## How it works

The [bench server](../testbench/serve.mjs) forwards accepted Lua results to an optional [session owner](stream.mjs). A [local relay](relay.mjs) publishes eleven bounded numbers by atomic file replacement. A Blender main-thread [reader](receiver.py) takes the latest pose, discards stale data and returns to neutral after three seconds without a heartbeat. This is a live preview. A slow viewport may skip intermediate states. The browser recorder verifies Lua results independently of viewport refresh.

The [sampler](rig.py) detaches V80 movement tracks in memory on the copy and samples each action independently. The fin and wing panels use the original review sweeps. Combined pitch, trim and roll clamp to those endpoints. Gear uses the departure frames, in reverse for extension. Canopy and brakes use their opening curves in both directions. The retraction and closing requests follow the test clock. These are provisional visual choices. They do not specify aircraft behaviour, confirmed limits, DCS commands, EDM arguments or simulator connections.

## Tests

Run from the project root. The viewport test opens and closes a separate Blender process, while the browser option runs Chrome with an isolated temporary profile. Tests require the existing project assets. The standard test launches Blender in the background.

```sh
node production/flight/live3d/test-prepare.mjs
node production/flight/live3d/test-relay.mjs
node production/flight/live3d/test-stream.mjs --real
node production/flight/live3d/test-drive.mjs
node production/flight/live3d/test-scenarios.mjs
node production/flight/live3d/run.mjs --test
node production/flight/live3d/run.mjs --viewport-test --browser
node production/flight/testbench/check.mjs --v80
```

The direct commands `test-drive.mjs`, `test-scenarios.mjs`, `scenarios.mjs` and `scrub.mjs` use the same Lua check as the interactive launcher. They try `luajit` first, then `lua`. Pass one of those names as the first argument to use only that interpreter. The [four-group runner](../visual/cockpit-07/lanes/README.md) has its own `--lua` switch.

Use `--test --rounds=50` to repeat the complete 15-pose route and compare Blender matrices with the first pass. For direct source-frame checks, copy the verified master to a fresh folder under `.research/phase4/` as `V80-live.blend`. Redirect `node production/flight/live3d/scenarios.mjs` and `node production/flight/live3d/scrub.mjs` to separate JSON files. Run Blender on that copy with `--background --factory-startup --disable-autoexec` before the filename and `--python-exit-code 1 --python` followed by [verify.py](verify.py) or [test-scrub.py](test-scrub.py). After `--`, give the corresponding input JSON and output report paths.

[Capture](capture.py) takes the pose JSON, output folder, width and sample count after `--`. For the film use the scrub JSON, `.research/phase4/film 640 3 scrub trailing main bay canopy` and then [motion.command](motion.command). The encoding step requires FFmpeg and refuses to overwrite a saved clip.
