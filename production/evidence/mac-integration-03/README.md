# Mac integration · Phase 3

[Start the bench](../../flight/testbench/README.md) · [Controller setup](../../flight/testbench/CONTROLLER.md) · [Windows checks](../../flight/testbench/WINDOWS-CHECKS.md)

Started on 26 December 2026 at 17:14:36 UTC (22:44:36 IST) from `eb2d18b7`. The local launcher uses a separate Lua process for each browser tab. All instruments and sequences use illustrative test values. The H01 panel and r44 runway remain static studies. This work does not change the master aircraft or establish a flyable DCS module.

Each timed folder contains a source archive of the bench and candidate module, its SHA-256 manifest, and a check of the source tree, offline behaviour and V80 identity. The archives require the project's existing media and instrument fixtures. They are local review evidence. Additional reports use the installed Lua executable and a temporary command wrapper for the existing local LuaJIT 2.1 library with compilation disabled. A standard shell without a standalone LuaJIT executable reports that test as skipped.

## Shared panel, controller editor and source checks

[Calibration](review-02h/calibration.png) · [Narrow layout](review-02h/calibration-narrow.png) · [Offline results](review-02h/dual-checks.json) · [Source inventory](review-02h/preflight.json) · [Deliberate defects](review-02h/failures.txt)

The input callback now publishes the panel readings and lighting state through private study parameters. The browser uses these published values. The input-only channel remains available. The comparison test independently drives a second instance and checks isolation, invalid events and reset.

The controller editor reports raw and adjusted values, supports signed and idle-end dead zones, validates assignments and lets the reviewer copy and restore JSON profiles. The browser tests use simulated devices. Hardware detection, controller feel and DCS input routing remain open.

The static preflight reads the source files and checks names, path spelling, Windows filename conflicts and literal references. The first candidate had nine Lua files and eight resolved references. A passing source check never authorises installation. No player-aircraft definition or exported model is present.

[Lua exercise](review-02h/lua.jsonl) · [LuaJIT exercise](review-02h/luajit.jsonl) · [Browser calibration](review-02h/calibration.jsonl)

Both runtimes completed 111 minutes with 832 complete input cycles and 83 reloads each. All state checks passed. Of 323,009 local requests, one LuaJIT response took 42.01 ms, exceeding the 41.67 ms frame interval. There were no late responses in the standard Lua run. Chrome passed 107 one-minute calibration rounds alternating disconnect and controller layout change. The keyboard, display and playback regression suites passed separately.
