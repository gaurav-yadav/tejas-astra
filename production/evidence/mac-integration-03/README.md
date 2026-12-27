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

## Panel command map

[Clickable areas](review-04h/bezel.png) · [Selections during pause](review-04h/paused-pages.png) · [Shortcut table](review-04h/shortcuts.png) · [Offline checks](review-04h/dual-checks.json) · [Preflight](review-04h/preflight.json)

Thirty H01 click areas are mapped to 29 private Lua commands. WP and the centre Route button are the two ways to invoke the same command. The zoom, ACK and source controls remain browser features. The recorded areas are pixel estimates on the study image. They cannot identify DCS connectors.

In the button test, pointer events hit the centre of each bezel and point button. The test checks page and point readback and the frozen gear position while paused. Other cases cover direction, power loss, held buttons, point rollover, commands rejected on the input-only channel, and rejection of mixed requests before any selection changes.

[Pointer exercise](review-04h/bezel.jsonl) · [Integrated browser exercise](review-04h/integration.jsonl)

The pointer run completed 109 rounds across six window widths. Each round checked all 15 bezel selections, the five numbered buttons, both point arrows, independent switches and keyboard input. A concurrent 102-minute combined run passed 102 fault and controller sequences, six reloads and 21 full playbacks. All 14,133 playback frames matched.

## Display startup and restart

[Cold panel](review-06h/cold.png) · [Startup test](review-06h/starting.png) · [Shutdown](review-06h/closing.png) · [Narrow layout](review-06h/sequence-mobile.png) · [Offline results](review-06h/dual-checks.json) · [Source inventory](review-06h/preflight.json)

The panel can start from dark, run a three-second colour test and return to dark after a two-second shutdown. The times and indications are fictional. This exercises the display state machine only. It gives no evidence about real aircraft procedures.

[Chrome](review-06h/startup.jsonl) · [Lua](review-06h/lua.jsonl) · [LuaJIT](review-06h/luajit.jsonl)

Chrome completed 107 rounds across six window widths, including pause, one tick, restart during shutdown and power loss during the colour test. Each Lua runtime ran for 111 minutes, completing 621 cycles and 4,976 button actions. No response exceeded the 41.67 ms frame interval in these two runs. The slowest responses were 39.515 ms in Lua and 28.933 ms in LuaJIT.

## Browser session recording

[Record](review-08h/recording.png) · [Replay](review-08h/replaying.png) · [Match](review-08h/matched.png) · [Narrow layout](review-08h/matched-mobile.png) · [Intentional mismatch](review-08h/mismatch.png) · [Sample JSON](review-08h/session.json)

Choose **Sessions ↓** in the cockpit. Load the sample and select **Replay**. Its 84 packets include a simulated controller disconnect, startup, keyboard and pointer input, a paused point selection, focus loss and a final switch change. Both local runtimes matched all 3,612 field comparisons. Screenshots show the browser display. Only Lua values are compared.

[Initial run](review-08h/initial.jsonl) · [Revised test](review-08h/replay.jsonl) · [First limit test](review-08h/limit.jsonl) · [Limit retest](review-08h/limit-retest.jsonl) · [Combined exercise](review-08h/integration.jsonl)

The original 111-round test passed 8,992 packets but missed a timing problem. An independent reviewer noticed that Pause or focus loss could discard a click accepted earlier in the same browser task. A new test reproduced the missing toggle. The revised recorder drains accepted commands before the release. It passed 78 rounds covering the three immediate actions of Pause, blur and Stop, verifying 6,631 packets. Both ten-minute runs released the held input automatically and on replay, matching 14,400 and 14,399 packets respectively. Packet counts depend on browser scheduling.

A separate 75-minute regression overlapped the revision, including four reloads, 75 fault exercises and 15 complete archive cycles. All 10,095 frame comparisons passed. A 32-minute idle test checked that the [expired tab](review-08h/expired.png) locked and a new session worked. The concurrent server test preserved its active device.

[Offline checks](review-08h/dual-checks.json) · [Source inventory](review-08h/preflight.json) · [Deliberate defects](review-08h/failures.txt)

## Command-line verification and file exchange

[Verifier guide](../../flight/testbench/REPLAY.md) · [Browser download](review-10h/download.json) · [Generated example in Chrome](review-10h/sample-replayed.png) · [Saved cockpit sample checked in Lua](review-10h/lua-sample.json) · [Same sample in LuaJIT](review-10h/luajit-sample.json)

[Lua to LuaJIT](review-10h/lua-luajit.jsonl) · [LuaJIT to Lua](review-10h/luajit-lua.jsonl) · [Chrome file exchange](review-10h/files.jsonl)

Each direction completed 112 rounds with consecutive input seeds. Each round sent 1,200 packets through a fresh device, then verified the recording in a second process. That gives 268,800 packets and 11,558,400 field comparisons across the two runs. Every comparison matched. This checks repeatability under different interpreters. Both still use the same synthetic device logic.

The file test completed 108 rounds. Chrome wrote a real JSON download inside its temporary profile and the command-line tool rechecked it. A reload cleared the in-memory clip. The test loaded the file back, attempted to replace it with a late invalid command, and verified that the good clip still replayed. Chrome also replayed the example produced by the command-line tool. Together these checks covered 1,626 packets and 69,918 field comparisons.

[Offline checks](review-10h/dual-checks.json) · [Source inventory](review-10h/preflight.json) · [Deliberate defects](review-10h/failures.txt)

## Clean checkout and final review

[Panel](review-12h/panel.png) · [HUD](review-12h/hud.png) · [Display test](review-12h/starting.png) · [Calibration](review-12h/calibration-narrow.png) · [Full archive cycle](review-12h/complete.png) · [Replay](review-12h/matched.png) · [Narrow replay](review-12h/matched-mobile.png) · [Deliberate mismatch](review-12h/mismatch.png)

The clean test used [commit 1215bab2](review-12h/clean-commit.txt). A local Git archive supplied the bench and module, instrument fixtures, recorded images and motion references, the eight-hour sample and the V80 file. The 69 bench and module files matched the ten-hour manifest. No personal profile or local working-tree edits were needed. The additional LuaJIT run used the separate local runtime described above.

[Both interpreters](review-12h/dual-checks.json) · [Source inventory](review-12h/preflight.json) · [Browser and server](review-12h/clean-ui.json) · [Injected defects](review-12h/failures.txt) · [Sample in Lua](review-12h/lua-sample.json) · [Sample in LuaJIT](review-12h/luajit-sample.json)

All 28 offline checks passed. The eight server and Chrome runs also passed, including a full archived cycle, 135 display comparisons, panel hit areas, calibration, display transitions, recording and real file exchange. All twelve deliberate defects in temporary copies triggered the expected failures. The V80 file passed the identity check. No live scene or export was involved.

Independent review accepted the Mac preview of `1215bab2` after inspecting the real captures, input queue correction and its regression cases. The reviewer reran the standard Lua checks on the clean tree. Physical controllers and Windows integration remain unverified.

[109-minute browser test](review-12h/integration.jsonl) · [Lua timing](review-12h/lua.jsonl) · [LuaJIT timing](review-12h/luajit.jsonl)

The combined run completed 109 fault exercises, 22 full archive cycles and seven reloads. All 14,806 frames matched. The 78-minute timing repeats saw no late replies in 226,979 requests. The worst responses were 24.53 ms in Lua and 27.43 ms in LuaJIT. The earlier 42.01 ms outlier remains part of the record.

Run `.venv/bin/python -B production/evidence/mac-integration-03/verify.py` from the project root to check the historical snapshots. Use `--current` only when the bench and module have not advanced beyond Phase 3.
