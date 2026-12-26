# Mac cockpit · Phase 2

**Eight hours completed on 26 December 2026.** The final [45-file snapshot](08h/snapshot.json) matches the working module and bench. The four timed records passed verification.

| Elapsed | Saved at IST | Source files | Offline results |
| --- | --- | ---: | --- |
| 2 hours | 13:43:34 | [41](02h/snapshot.json) | [Passed](02h/checks.json) |
| 4 hours | 15:43:34 | [42](04h/snapshot.json) | [Passed](04h/checks.json) |
| 6 hours | 17:43:34 | [44](06h/snapshot.json) | [Passed](06h/checks.json) |
| 8 hours | 19:43:34 | [45](08h/snapshot.json) | [Passed](08h/checks.json) |

The local work session started on 26 December 2026 at 11:43:34 IST (06:13:34 UTC). Each timed folder holds a source snapshot of the bench and unchanged module, a SHA-256 manifest and the result of the offline check with V80 identity verification. The source archives rely on existing media, instrument code and evidence in this project. They are for local review, with no DCS installation or distributable package.

The matching review folders contain additional tests and browser captures. Chrome ran with temporary profiles on loopback. The LuaJIT comparison used the locally available LuaJIT library via a temporary wrapper with JIT compilation off. The normal system PATH has standard Lua. The bench uses illustrative readings and a still H01 panel. The module, Windows simulator, EDM and hardware remain unverified in DCS.

[Open the bench instructions](../../flight/testbench/README.md)

## First two hours · live panel

[Panel](review-02h/panel.png) · [Clickable areas](review-02h/find.png) · [Enlarged instrument](review-02h/flight.png) · [Night](review-02h/night.png) · [Phone](review-02h/panel-390.png) · [Two Lua runtimes](review-02h/dual-checks.json)

The plate has six live surfaces. The four device switches, stick, throttle, lighting dials, source selection and three enlarged screens are interactive. The pilot view uses the local H01 powered-off image with live canvas overlays. The original browser suite also passed through the complete 673-frame exercise. The loopback test passed with additional checks for isolation of the optional cockpit commands.

- [Chrome](review-02h/browser.jsonl) completed 105 minutes, 105 sweeps, 21 complete playbacks and six page reloads. The slowest full playback took 28.09 seconds.
- [Lua](review-02h/lua.jsonl) and [LuaJIT](review-02h/luajit.jsonl) each completed a 110-minute panel exercise. Together they handled 320,100 requests. No measured response exceeded 1/24 second. Each log includes timing, post-collection memory, reloads and counts. These are local observations.
- The HUD, alternative multifunction pages, test route and warning review remain for subsequent checkpoints.

## Hours two to four · HUD and multifunction displays

[HUD](review-04h/hud.png) · [No signal](review-04h/hud-lost.png) · [Phone HUD](review-04h/hud-mobile.png) · [Route](review-04h/route.png) · [Phone route](review-04h/route-mobile.png) · [Status](review-04h/status.png) · [Panel controls](review-04h/find.png)

- The HUD shows synthetic airspeed, altitude, heading, pitch, bank and vertical speed against a static r44 runway image. The tape tests cover all 3,600 tenth-degree positions around the compass. [Offline results](review-04h/dual-checks.json)
- The three independent displays offer Flight, Heading, Engine, Status and Route. A five-point schematic supports selection and wrapping via the panel keypad and enlarged controls. It is fictional, with no real navigation. The browser compared the enlarged canvas pixels across 135 combinations of side, page and source.
- [Chrome](review-04h/browser.jsonl) completed a 110-minute session with 110 input sweeps, seven reloads and 22 HUD playbacks. Browser observations covered 14,806 consecutive frames across the playbacks. Every frame matched all six numeric readouts and the HUD heading, speed and altitude readback. Each playback also passed the existing Lua device and gear checks. The route UI was tested in the separate 135-case run.
- All [12 injected defects](review-04h/failures.txt) were detected in isolated copies, including inverted HUD pitch and incorrect point wrapping. The loopback asset and isolation checks also passed.

## Hours four to six · indications and recovery

[Live panel](review-06h/panel.png) · [Partial signal](review-06h/partial.png) · [Mixed gear](review-06h/mixed-gear.png) · [Lamp test](review-06h/lamp-test.png) · [Power off](review-06h/power-off.png) · [Night lighting](review-06h/night.png) · [Expired session](review-06h/expired.png) · [Offline results](review-06h/dual-checks.json)

- The warning button and ACK control acknowledge the current set of missing test fields. Neither control fills in the missing values. The alert returns on a new set of missing fields or on power restoration. Lamp test is momentary. Loss of focus clears it.
- An independent review of the integrated browser captures and code found one presentation issue. When one leg was missing while another moved, the gear banner omitted the unknown leg. The corrected label includes the count. The offline test and a browser regression reproduce that condition.
- A Chrome tab sat idle for 32 minutes from 10:15:51 UTC to 10:47:52 UTC. A device command then triggered the expiry notice. The test checked that the stale device inputs, source and page buttons locked, reconnected to a reset device and exercised its landing-light command successfully. Expiry is reported on the next request.
- [Chrome fault exercise](review-06h/browser.jsonl) ran for 110 minutes. All 110 sweeps, 22 playbacks and seven reloads passed. Each sweep interrupted power while the gear was moving, changed a partial loss into a full loss, acknowledged both, restored power and data, then released a lamp test on focus loss. All 14,806 playback frames matched the six readouts and the gear and data lamps. The last label and expiry refinements were tested separately after the start of the long run.

## Hours six to eight · integration and review

[Panel](review-08h/panel.png) · [Active controls](review-08h/find.png) · [Simulated controller HUD](review-08h/gamepad-hud.png) · [HUD loss](review-08h/hud-lost.png) · [Route](review-08h/route.png) · [Mixed indication](review-08h/mixed-gear.png) · [Compact layout](review-08h/panel-320.png) · [Offline results](review-08h/dual-checks.json) · [Failure tests](review-08h/failures.txt)

A simulated gamepad exercised pitch, roll, heading wrap, throttle and gear. Disconnect cleared pitch and roll while keeping throttle. The test checked the same device on all five tabs, changed pages while paused, switched to an archived frame and returned to the selected test point. Reset restored the panel and disabled controller input. A separate test compared the pixels of 135 combinations of pages, displays and data sources.

The independent reviewer inspected the corrected mixed-gear view, simulated controller HUD, missing-data case, power loss, 320-pixel layout and expired session. The result was a pass for the offline study. They reran the available Lua 5.5 checks. The coordinator's additional run passed all 17 checks across both runtimes. Luacheck reported zero warnings and zero errors in 16 files. The V80 identity check was read-only.

The Chrome test launcher now requests a clean close over the debugging pipe and bounds the time spent waiting for its own temporary browser process. This follows a slow shutdown after a successful original-bench test. The cockpit test was repeated after that launcher change.

The [integrated Chrome session](review-08h/browser.jsonl) completed 106 minutes, 106 combined input and fault sequences, 22 full playbacks and seven clean reloads. The viewport cycled through ten widths between 320 and 1512 pixels. All 14,806 observed frames in the complete playbacks matched the selected readouts and lamps. The slowest full playback in this run took 28.07 seconds.

### Clean checkout test

A local Git archive of `77ccfb4f` supplied the module, bench, instrument fixtures, V80 file and only the tracked media and evidence needed for these tests. The executable launcher bit was preserved. The [offline check](review-08h/checkout-checks.json) passed on both runtimes. The local asset and session tests, full original browser exercise and cockpit test also passed from that directory. A separate [48-minute LuaJIT run](review-08h/checkout-luajit.jsonl) on the extracted source completed 69,842 requests, 360 cycles and 36 reloads.

### Verify the record

From the repository root, run the following with Python 3.

```sh
python3 -B production/evidence/mac-cockpit-02/verify.py --current
```

The verifier reads the archives without extracting or executing them, checks their file hashes and recorded times, compares the input module with the baseline, and checks recorded results and playback counts. Omit `--current` after further development to check only the historical archives. Use `--through 6` to stop after the first six hours. A separate negative test confirmed that a changed file hash in a temporary copy failed verification.

The four timed browser exercises total 431 minutes and 87 full playbacks. These figures exclude separate short tests and overlapping Lua runs. The displays and controls are a Mac preview. No simulator time, physical controller certification, flight model or EDM verification is implied.
