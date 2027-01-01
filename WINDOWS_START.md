# Tejas Mk1 · First session on Windows

Open the [complete V94 Blender aircraft](production/art/Tejas-Mk1/Tejas-Mk1-V94.blend) for the six moving leading-edge slats and the V93 cockpit. [Inspect the wing motion](#v94-artwork-on-windows) without installing anything in DCS. For a game test, keep the [V80 Phase 7 R3 player package](production/flight/windows/phase7/README.md) intact. V94 still needs a separate conversion and Windows checks.

## Flight research and tests

**For the next Windows session**, run the [stock check](#start-with-dcs-alone), then [R3](production/flight/windows/phase7/README.md) with the [test card](production/flight/windows/VALIDATION.md#first-session). Record a player-flown circuit and repeat after reload and restart. Hold the [current flight settings](production/flight/windows/phase7/Mods/aircraft/TejasV80/TejasV80.lua) fixed through the first V94 comparison. Investigate handling separately.

| Read in order | Use it to decide |
| --- | --- |
| 1 · [Previous Windows runs](production/flight/windows/WINDOWS_LESSONS.md) | What R3 changed, which tests used automation and why a final bank angle can hide a control problem. |
| 2 · [Validation and local record](production/flight/windows/VALIDATION.md) | Which mission to run, what to capture and what is still unverified. **Record the filename.** Both airborne missions log `case=air`. |
| 3 · [Flight model in this build](production/flight/windows/FLIGHT_MODEL.md) | Where to check bindings, display and surface motion, mission fuel and provisional game settings. |
| 4 · [Mk1 aircraft reference](production/flight/windows/AIRCRAFT_REFERENCE.md) | Which figures have public support, where the sources disagree and which depend on the variant. |
| 5 · [Other fighters](production/flight/windows/COMPARATIVE_RESEARCH.md) | Optional comparisons with the Mirage 2000C, Gripen C, F-16C and FA-50. Use them to choose observations. Keep their numbers out of the Tejas tables. |

**Before testing R3**, [verify the 84 player files and three missions](production/flight/windows/LOG_CHECK.md#verify-the-two-r3-folders). Try the [interactive example](production/flight/windows/LOG_CHECK.md#interactive-chart) without launching DCS. After closing the game, save each log locally before relaunch. The [offline reader](production/flight/windows/LOG_CHECK.md#one-flight) lists observer starts and compares two saved runs. For a continuous runway attempt use [`--circuit`](production/flight/windows/LOG_CHECK.md#check-a-full-runway-attempt). Confirm player input, the circuit and the stop from your own observations.

## V94 artwork on Windows

1. Use a revision containing [`Tejas-Mk1-V94.blend`](production/art/Tejas-Mk1/Tejas-Mk1-V94.blend). Check [SHA-256](production/flight/visual/wing-94/WINDOWS.md#verify-the-copy) `faf13d6bf7a7de24cdeecc5b33e1c77426d61d7ed859ba099365bc95900dfa30`. The standalone aircraft has all 118 images packed. For the project checks choose the [V94 art selection](production/flight/visual/wing-94/WINDOWS.md#choose-the-right-checkout) or the full tree.
2. In Blender choose the scene camera **V94 • Left wing** or **V94 • Right wing**. Scrub **349 → 361 → 397 → 433 → 445**. Check the moving lettering, both joints and the fixed tip lights. At 373, 397 and 421 the front panels hold down while the rear elevons move. [See the renders](production/evidence/wing-94/README.md) and [motion clip](production/evidence/wing-94/wing-motion.mp4). **Review • Eye** returns to the pilot.
3. Run [the V94 extraction checks](production/flight/visual/wing-94/WINDOWS.md#verify-the-copy). Expect `build/Tejas-Mk1-V94/controls.csv` with 50 cockpit rows and ten PNGs. The checks also inspect the slats, fixed sill ends and canopy fitting outside that table. See the [V93 cockpit record](production/flight/visual/cockpit-31/WINDOWS.md#preserve-the-complete-cockpit).
4. After the stock and R3 tests, work on a separate conversion copy. [Preserve both slat transforms](production/flight/visual/wing-94/WINDOWS.md#conversion-checklist), including the small slide. No slat argument or real deployment schedule is established. Record both sides in the viewer and game, the cockpit view, reload, LODs and logs. Keep the original R3 flight settings for comparison.

## Start with DCS alone

No download, plug-in or source check is needed for this step. Use a local note or a copy of the [stock worksheet](production/flight/testbench/WINDOWS-CHECKS.md#stock-control). If you already have the checkout and Python, you can [create that record automatically](#open-this-checkout) first.

1. Choose a local session ID such as `stock-01` or use the generated run folder name. Note the date, Windows and DCS builds, distribution and active Saved Games profile. Start DCS fresh. Choose a simple existing single-player mission with an installed free aircraft as the first aircraft. Record the mission, map, start state and whether you can enter the player seat.
2. Press and release a bound keyboard control and record the visible response. Check a physical axis separately if available, including its return to centre. If there is no controller, mark only the device check **BLOCKED**. Keep the existing bindings.
3. Note a changing cockpit reading with its label, units and the change you observed. Capture the cockpit and exterior in the same state. Reload the mission, repeat the input check and note new errors in the baseline log. Keep captures, logs and personal paths local.

After the reload check, close DCS. Before the next launch, keep a local copy of [`dcs.log`](https://www.digitalcombatsimulator.com/en/support/faq/support_ticket/) from `Saved Games\<active DCS profile>\Logs`. Confirm that its timestamp matches this run. Label the copy with your session ID. If you cannot identify the right log, mark that evidence as missing. Avoid copying the log into tracked files.

If the stock aircraft fails, record the exact step and diagnose that before attributing any failure to Tejas. If it works, carry these observations forward as step 1 below. This test checks the host only.

## What the project provides

After the stock check, open the [Phase 7 R3 installation guide](production/flight/windows/phase7/README.md). With DCS closed, check for existing TejasV80 folders before copying the supplied module and missions into Saved Games. Start with the runway mission, then try the air start and approach. Close DCS between builds to release the GPU and preserve each log before relaunching.

The player package includes both R3 exported models, live displays and the provisional DCS simple flight model. The [earlier Phase 7 Blender assembly](production/evidence/cockpit-07/ASSEMBLY.md) is optional. Keep the earlier nine-file input experiment out of the installed module.

## Open this checkout

For the project checks, read [AGENTS.md](AGENTS.md), [production plan](production/MASTER_PLAN.md), [current progress](production/PROGRESS.md) and [Windows guide](production/flight/WINDOWS.md). For an [existing checkout](production/flight/WINDOWS.md#existing-checkout), confirm the remote and fast-forward clean main before checking files. For a [fresh checkout](production/flight/WINDOWS.md#fresh-checkout), choose the smaller selection or a shallow clone of main. Leave any older checkout with local work intact. The historical Windows branch at `985a1b58` predates V80.

**Working without Git?** If you have the optional [offline source ZIP](production/flight/WINDOWS.md#offline-source-copy), verify and extract it first. With a complete source copy or that selection, skip the checkout and update commands. Run the two Python checks below from the folder containing this file. Record the revision and local edits as **unconfirmed** until you can verify them. A match on the source files alone cannot establish that you have the tip of main.

For one new local session run this block in PowerShell from the project root. If you already have a worksheet for this build and session, keep using it and omit `--new`. If `py -3 --version` is unavailable, use `python` if it runs Python 3, or check for [a Python executable alongside Blender](production/flight/WINDOWS.md#using-an-existing-python-executable).

```powershell
& {
    py -3 -B .\production\check.py --gate 5
    if ($LASTEXITCODE -ne 0) { throw "Check the recorded exterior evidence" }
    py -3 -B .\production\flight\windows\start.py --new
    if ($LASTEXITCODE -ne 0) { throw "Read the handoff error before using the source" }
}
```

The [starter](production/flight/windows/start.py) checks V80 and nine Lua files against the archived Mac Phase 3 record. With `--new` it creates an ignored `build/windows/run-…` folder with `SOURCE.json` and **RESULTS.md**. Append the [flight observations](production/flight/windows/VALIDATION.md#local-entry) to that local record. Omit `--new` for a read-only check. No game files, logs, settings or installations are touched. Verify the [separate Phase 7 R3 package](production/flight/windows/phase7/README.md) on Windows. Check the printed commit and local changes against your intended build. If either is unconfirmed, note the source of the copy in the worksheet and leave the commit unconfirmed.

**Optional Blender test.** Follow the [installed Blender check](production/flight/WINDOWS.md#check-v80-in-the-installed-blender) to compare frame 1 with the Mac inventory on a temporary V80 copy. Record the version and result. Skip this step for the stock flight.

## Work down this card

For an existing R3 installation, repeat steps 1, 6 and 7. Use steps 2–5 to isolate a regression or validate a new export. Record physical inputs separately from the [scripted tests](production/flight/windows/phase7/README.md#r3-handling-checks).

| Order | Run | Evidence to keep in the local run |
| --- | --- | --- |
| 1 | **Stock control.** Use the [DCS-only check](#start-with-dcs-alone) and [stock rows](production/flight/testbench/WINDOWS-CHECKS.md#stock-control). | Carry over the exact session ID and observations if already tested. Save the original baseline log. |
| 2 | **Independent player test.** Follow the [separate package checks](production/flight/FIRST_FLIGHT.md#1-establish-a-control-case) for a distinct aircraft ID and input profile, then the [provider tests](production/flight/FIRST_FLIGHT.md#2-decide-what-to-reuse). Test flight and avionics dependencies separately. | Distinguish discovery, editor placement, player entry, command delivery and actual control. Repeat after a full restart with the test aircraft first. Record the first unmet dependency. |
| 3 | **Combined test.** Use a simple permitted exterior and the minimum live cockpit in the same test aircraft. Run the [integration check](production/flight/FIRST_FLIGHT.md#integration-check-before-the-tejas-export). | Record input press, release, axis signs, live units, zero, missing data and recovery. Check the independent aircraft on both starts. A borrowed cockpit alone cannot establish player flight. |
| 4 | **Exporter control.** If the supported Windows tools and samples are available, verify the matching exporter example, then a separate asymmetric sample. This tool check can run in parallel with 2–3. | Record Blender, exporter and viewer versions. Check axes, scale, ground reference, transparency and a moving child. Review [handoff risks](production/flight/studio/HANDOFF.md) and the [export guide](.agents/skills/dcs-export/SKILL.md). |
| 5 | **Tejas load.** After the combined test and exporter control pass, work on a separate aircraft copy. Follow the [conversion checklist](production/flight/FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior). Keep the known inputs and flight provider fixed. | Check the clean shape and [moving parts](production/flight/windows/MOTION.md) in the viewer, then in the test package. Select Tejas first after launch. Capture actual exterior, seated view, instrument state, motion and any new log errors. |
| 6 | **Two starts.** Use repeatable clear-weather missions on the same map. In the air, check pitch, roll, yaw and throttle, then a controlled turn, climb, descent and level recovery. On the runway start stationary with the engine running. | Check gear travel airborne and canopy motion while stopped from both views. Record steering, braking, tyre contact, roll, liftoff and sustained controllable climb. Record circuit, landing and stop separately. Airborne spawn proves no runway behaviour. |
| 7 | **Repeat.** Reload the missions, exit DCS and relaunch. Select Tejas first again. | Repeat both starts. Check bindings, textures, duplicate registrations and stale readings. Check clean and optional states. Have a second tester reproduce the result. Verify the stock control again after rollback. |

For any permitted deployment, close DCS first. Use a new, uniquely named folder under the active Saved Games profile. Check for collisions before writing and record how to remove only the test package. Protect the DCS installation, other mods, controller profiles, source master and personal data. Never copy game assets, download unreviewed binaries or change system settings to force a result.

Skip click testing until v0.2 unless your package already supports it. If blocked, record what failed, the smallest reproduction and the next independent check. Preserve unobserved results as **UNVERIFIED** or **BLOCKED**. Keep dated screenshots and relevant log excerpts local. A viewer load, AI spawn or Mac demonstration cannot establish first flight. [Runtime art approval](production/QUALITY_GATES.md) also needs independent review of the LOD, reload, simulator and viewer evidence with performance measurements.

After the basic cases hold, use the [instrument connection map](production/flight/cockpit/CONNECTIONS.md), [source research](production/flight/SOURCES.md), [flight checklist](production/flight/FIRST_FLIGHT.md) and [roadmap](production/flight/ROADMAP.md) for the next build. Leave advanced systems and cosmetic work for later.
