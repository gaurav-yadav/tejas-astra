# Tejas Mk1 · Offline input study 01

**26 December 2026 · Candidate 2 · Mac review passed within the scope below.**

[Open the bench](../../flight/testbench/README.md) · [Lua source guide](../../flight/module/README.md) · [Checks](checks.json) · [Windows control case](../../flight/FIRST_FLIGHT.md#1-establish-a-control-case)

[![Tejas input bench showing the initial gear shot, independent controls and Lua indications](controls.png)](controls.png)

[Completed cycle](complete.png) · [Motion inspector](motion.png) · [Three displays](displays.png) · [Simulated controller](controller.png) · [390 px layout](controls-390.png)

## What ran

- The project checker confirmed P5 on record and P6 open. V80 matched the [saved digest](../mk1-exterior/log/V80.md). The separate inventory scan found all 32 action names in the packed file. The bench links 16 to preview signals. No simulator argument is assigned.
- [checks.json](checks.json) records Luacheck, display fixtures, profile checks, Lua device callbacks, resets and motion comparisons. The host opens separate environments for registration, profiles and device scripts. It invokes the callback directly. This leaves DCS input delivery unverified.
- Standard Lua 5.5.1 was available on PATH. For the second runtime check, a temporary process loaded the existing IINA LuaJIT 2.1 library with JIT compilation disabled. No standalone LuaJIT was installed. Ordinary checks skip it when unavailable. The bench does not depend on IINA.
- The [Chrome test](../../flight/testbench/test-browser.mjs) ran with a fresh project-local profile. It exercised keyboard, drag, short trim taps, blur, pause, stepping, preset loss, duplicate mappings, mixed keyboard and simulated controller input, disconnect and reset. The full run reached the final archived frame and compared 673 Lua states. The controller screenshot shows a simulated device. Hardware was not exercised.
- The [fault tests](../../flight/testbench/test-failures.mjs) caught nine deliberately introduced defects in a scratch copy. A clean baseline passed before and after injection.
- The [session isolation check](../../flight/testbench/test-server.mjs) ran from 04:44:25 to 05:16:26 UTC. It started two devices, kept one gear request up and left the other session idle. After 32 minutes the server returned HTTP 410 for the idle session. Reopening it produced a new session with default values while the active device retained its original state.

## Review and corrections

The first review identified a canopy timing discrepancy. Frame 121 is halfway through closing but the r45 study records 19° of the 79° opening angle. The revised readout uses the original presentation curves. The tests check 248 canopy samples and 76 brake samples within 0.001° of the archived values. Gear percentage indicates phase. The door indicators are illustrative. The lighting request switches at the full-on and full-off keys and omits the brightness ramp.

A separate reviewer inspected all six candidate 2 captures and ran the read-only V80 check. The reviewer found no blocking issues for the Mac study. The independent run used Lua 5.5, with the missing standalone LuaJIT reported as a skip. The long-duration tests are separate coordinator checks.

## Endurance results

Both coordinator runs passed. They overlapped during the two-hour work session on the Apple Silicon Mac. The [runner](../../flight/testbench/soak.mjs) sent independent 192-step cycles to the local Lua device at a target 24 Hz, releasing held inputs, resetting after each cycle and loading fresh device scripts every tenth cycle.

| Runtime and raw log | Elapsed | Completed cycles | Device reloads | State comparisons | Mean response | Late responses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Lua 5.5.1](lua-soak.jsonl) | 114 min | 855 | 85 | 850,752 | 0.571 ms | 0 |
| [Embedded LuaJIT 2.1](luajit-soak.jsonl) | 75 min | 562 | 56 | 559,684 | 0.509 ms | 1 |

The two runs completed 1,410,436 field comparisons without a mismatch. The first response from the LuaJIT helper took 185.36 ms including startup. All subsequent responses on both runs stayed within the 41.67 ms review interval. The post-collection Lua heap readings stayed at 86 KiB and 102 KiB respectively, rounded to the nearest KiB. These numbers measure the test process and its local communication, not browser frame rate, system memory or DCS performance.

The [tested source hashes](endurance.sha256) were checked before and after the runs. The HTML, motion inspector and UI tests developed alongside the device have separate browser results. For the standard run use `node production/flight/testbench/soak.mjs 6840` from the project root. With a standalone LuaJIT executable the analogous command is `node production/flight/testbench/soak.mjs 4500 luajit`. Startup costs depend on the runner.

## Limits

The footage is the earlier [r30 film](../mac-cycle-30/review.md). The [r45 measurements](../mac-visual-r45/scrub-clean.json) are for the same study timeline, with different artwork. The V80 check establishes file identity and name coverage. The video does not render current combinations of requests or establish V80 motion. Individual decoded video frames were not compared pixel by pixel.

No Blender scene was opened or altered. The study supplies no flyable package, player entry, verified DCS command listeners, physical HOTAS results, live instrument values, flight model, EDM export or P6 runtime evidence.
