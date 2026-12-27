# Tejas Mk1 · Mac cockpit studio

[Open Tejas Studio.command](Open%20Tejas%20Studio.command) · [Checkpoint evidence](../../evidence/mac-studio-05/README.md) · [Control list](../live3d/README.md#controls)

Double-click the launcher in Finder and leave Terminal open. The launcher uses the existing Node, Lua or LuaJIT, and Blender installation. It checks the recorded V80 hash, creates a new temporary copy under `.research/phase5`, and opens a browser and Blender. No add-on is required.

1. Arrange both windows so the 3D view is visible. Use the **Cockpit** tab in the browser for input. If the browser does not open automatically, follow the local address printed in Terminal.
2. Choose **Pilot** or **Panel**. With the browser focused, hold an arrow key. Watch the stick and attitude display. Choose **Trailing edges** and repeat to see the wings. The throttle slider moves the left power grip.
3. Choose any of the 15 camera positions with the selector. Option + 1 through 5 select Pilot, Panel, Chase, Port wing and Starboard wing outside text and form controls. After orbiting manually, switch to another camera and back to restore the view.
4. Use the browser cockpit to change the display pages or brightness. **Cold** in the display test darkens the three main screens. **Start** plays the panel test and restores the readings. The browser supplies synthetic data. The initial Blender upper displays and combiner are static.
5. Close the isolated Blender window when finished and discard the temporary changes. Close the browser tab too. The launcher deletes only a byte-identical session copy and its known temporary files. It checks the original again on exit.

Keep a single tab open. The first tab owns the scene. An idle but responsive tab sends a heartbeat. On closure or after a lost heartbeat for more than six seconds, the link returns to neutral. Reopen the local address for a fresh connection. A switch away from the browser releases held keys and disables a connected controller. See [calibration](../testbench/CONTROLLER.md).

## Local verification

Run from the project root. The viewport check opens an isolated Blender window and uses a temporary Chrome profile. Leave the window visible. It writes screenshots to `.research/phase5`. The pixel test uses the project Python environment and the captured Panel, Cold and Restart images.

```sh
node production/flight/studio/test-views.mjs
node production/flight/studio/test-bridge.mjs
node production/flight/live3d/run.mjs --studio --viewport-test --browser
.venv/bin/python -B production/flight/studio/test-pixels.py
node production/flight/live3d/run.mjs --studio --test --browser --minutes=5
```

The 24 Hz input bench sends mechanical poses through the existing local relay. The cockpit mirrors the three main canvas faces at up to eight updates per second. Blender updates UV-mapped image textures on the copied screen meshes. The studio stores the most recent fixed-size RGBA frame only when it changes. The local relay accepts a fixed list of camera names and rejects uploads from other sessions. Camera switching and texture mirroring are preview features. The session does not write new actions into the aircraft file.

All grip travel, panel behaviour and instrument data are illustrative. This is a Mac artwork preview. It does not establish aerodynamic behaviour, physical hardware compatibility, EDM export or simulator integration.
