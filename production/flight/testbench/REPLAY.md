# Verify a local cockpit recording

Run from the testbench directory. Node and either Lua or LuaJIT must be on PATH. No browser, server, network connection or DCS installation is needed.

```sh
node replay.mjs recording.json
node replay.mjs --lua lua --json recording.json
node replay.mjs --sample example.json
node replay.mjs --sample - | node replay.mjs --json -
node test-replay.mjs lua
```

- `--sample FILE` creates a short recording from the current Lua device and verifies it in a second process before writing. It refuses to overwrite an existing file. Use `--sample -` to print only the tape, or `-` as the input path to read stdin.
- `--lua lua` or `--lua luajit` pins the runtime. The default prefers LuaJIT with JIT compilation disabled, then Lua. Run the tests again with `node test-replay.mjs luajit` if available.
- `--json` prints a single status object to stdout. Omit it for human-readable output. The failure phase and packet number distinguish invalid recordings from output mismatches. Exit 0 means success, 1 means a replay output mismatch, 2 means invalid arguments, recording or file access, and 3 indicates a runtime or device failure.
- The CLI validates the complete recording against the local catalog, reset and output contract before applying any recorded packets. It checks each response in order, stops at the first mismatch and discards the fresh device. Timestamps are recorded elapsed time. It runs without waiting between packets. Step ticks drive the device. Selections and releases do not advance the clock.
- The example includes a cold display, a 72-tick startup, an in-progress release, page and point selection, axes, gear travel, lighting, lamp test, shutdown and restart. Results apply only to this synthetic device.

## Try the captured cockpit session

From the project root, run the command below. The [recording](../../evidence/mac-integration-03/review-08h/session.json) comes from a browser session with a simulated controller. It covers focus loss, a paused page change, a restart and a final switch toggle immediately before stopping.

```sh
node production/flight/testbench/replay.mjs production/evidence/mac-integration-03/review-08h/session.json
```

The expected result is 84 packets and 3,612 field comparisons. To watch the same session, open **Cockpit → Sessions ↓ → Load JSON** and select the file, then choose **Replay**.

## Repeat across runtimes

```sh
node production/flight/testbench/test-portability.mjs lua luajit
node production/flight/testbench/test-portability.mjs luajit lua
```

Each command requires both executables. Use `lua lua` for two separate processes running the same executable. The default check uses the available runtimes automatically. Each round creates 1,200 packets, exercising every command, maximum packet lengths, selections, releases, axes and held buttons. It verifies each result in another process. The first round uses seed 1. A third argument from 1 to 180 runs one round per minute with consecutive seeds and writes a local log under `.research/phase3-replay`. This tests repeatability and runtime agreement, with no independent measure of real aircraft behaviour.
