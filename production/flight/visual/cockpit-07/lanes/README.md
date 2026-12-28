# Fast offline checks

Use Node 24 and Lua on PATH. No npm packages are required. From the repository root run

```sh
node production/flight/visual/cockpit-07/lanes/run.mjs
node production/flight/visual/cockpit-07/lanes/run.mjs systems motion --json
node production/flight/visual/cockpit-07/lanes/run.mjs --plan --changed production/flight/testbench/web/hud.mjs --changed production/flight/live3d/rig.py
node production/flight/visual/cockpit-07/lanes/test-run.mjs
```

| Suite | Checks |
| --- | --- |
| input | Controller settings, recording format, profile consistency, Lua callbacks and package checks |
| systems | Synthetic power states, sound cue decisions and display startup transitions |
| displays | Instruments, samples, Lua readings, panel callbacks and camera controls with a mock document |
| motion | Lua pose scenarios, archived action labels and timeline playback |

The default runs all four suites concurrently, one entry point at a time within each suite. The report includes wall time, suite and test duration in milliseconds. Use `--lua luajit` for a separate run with standalone LuaJIT. The runner self-test expects standard Lua.

Repeat `--changed` with repository-relative paths using either slash style. Omit `--plan` to run the suggested suites. Shared or unknown paths trigger all suites. Paths are routing hints only and never select executables. The runner does not read Git state.

Each entry point has a 15-second deadline, adjustable via `--timeout-ms`. Exit 0 means success or plan only, 1 indicates a test failure, timeout or missing runtime, and 2 signals invalid usage or project layout. The reviewed commands make no file changes and start no listener, browser or Blender. This subset excludes image comparisons, simulator and live integration tests.
