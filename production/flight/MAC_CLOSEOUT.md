# Mac verification and Windows handoff · 29 December 2026

[First Windows session](../../WINDOWS_START.md) · [Current aircraft](../../Tejas-Mk1.blend) · [Flight roadmap](ROADMAP.md) · [Mac walkthrough](studio/TOUR.md) · [Exterior gate](../QUALITY_GATES.md)

**Use main.** The earlier Windows checklist is integrated. A clean checkout contains the inputs for the Mac preview, the approved appearance, the offline tests and the Windows source check. It does not include an installable aircraft. The first Windows result to collect is a stock DCS control test. Capture the player seat, keyboard response, changing indication and reload in the [local worksheet](testbench/WINDOWS-CHECKS.md#stock-control).

## Choose the right file

| Purpose | File or command | What it contains |
| --- | --- | --- |
| Exterior master and Windows baseline | [Tejas-Mk1.blend](../../Tejas-Mk1.blend) | V80 with the H01 cockpit, 108 packed images and the authored 673-frame presentation. Open at frame 1. |
| See the selected finish on the aircraft | [Build and verify](../evidence/cockpit-07/ASSEMBLY.md#make-the-copy) | A local `build/Tejas-Mk1-Phase7/Tejas-Mk1-Phase7.blend` with the finish selected at [6f1636a3](https://github.com/gaurav-yadav/tejas-astra/commit/6f1636a3dbb1178c903f386054362571816509d8). Each build has its own hash. |
| Interact with the controls | [Open Tejas Studio.command](studio/Open%20Tejas%20Studio.command) on the Mac | A fresh V80 session with local Lua input, preview displays and the six-stop tour. The optional assembled file and [trimmed pilot study](../evidence/cockpit-07/SPLIT.md) do not replace that input. |

Keep the root file intact. The [assembly proof](../evidence/cockpit-07/ASSEMBLY.md#reopen-evidence) connects the material work to the complete aircraft. Warm daylight, control wear and selected warning colours come from the approved source scripts. The stronger wear experiment is archived locally.

## What the Mac checks establish

| Area | Result | Limit |
| --- | --- | --- |
| [Input and cockpit](testbench/README.md) · Phases 1–3 | The [offline groups](visual/cockpit-07/lanes/README.md) ran 17 checks. [Replay](testbench/REPLAY.md) reproduced the archived session of 84 packets and 3,612 fields. | A stub host receives the device calls. The [nine Lua files](module/README.md) alone cannot provide player flight. |
| [Motion](../evidence/mac-live-04/README.md) · Phase 4 | A fresh V80 copy reproduced the 34-pose and 193-frame transform reports. [All 673 authored frames](../evidence/cockpit-07/ASSEMBLY.md#what-survived-the-save) were also compared after saving the assembled copy. | The two timelines exercise different paths. Blender keyframes and local signals have no verified EDM assignments. |
| [Studio](studio/HANDOFF.md) · Phase 5 | The isolated test exercised the browser link, 23 camera choices, six display buffers, HUD, controls, lamps, power and optional audio cues. | The [authored signals](studio/EVIDENCE.md) are for presentation. Flight, performance and startup behaviour in DCS remain open. |
| [Appearance](../evidence/cockpit-07/README.md) · Phases 6–7 | The [pilot split](../evidence/cockpit-07/SPLIT.md) preserved the checked 219-object subset. [Six aircraft views](../evidence/cockpit-07/ASSEMBLY.md#six-aircraft-views) compare V80, the selected finish in memory and the reopened preview. | The eye position, panel depths, glass and fine lettering still need in-game review. The appearance stays frozen. |

### Findings that affect the next build

- **Focus loss.** The earlier bench could hold a control while drawing stalled. It now sends a release after any pending Lua response and services recording deadlines without advancing hidden travel. The [forced stall test](testbench/test-stall.mjs) passed. A ten-minute recording replayed all 14,339 packets and returned the held input to neutral. The fuel check completed depletion, shutdown and restart. After 32 minutes idle, the expired cockpit locked and a clean session accepted Lua input on reconnect.
- **Control sweep.** The original recording passed the movement checks but a patch of the seat darkened on return. Another run showed a black port sill and a dark area near the nose bay. The [new film and stills](../evidence/mac-live-04/recheck/README.md) use the same V80 and Lua poses with persistent render data disabled. The 354 matched pairs passed the additional local check. In the [player](../evidence/mac-live-04/review.html#motion/077), select **Other pass** to compare sample 077 with 115. The player flags unequal brake travel.
- **Gear-down height.** The [parked and unloaded poses](../evidence/cockpit-07/landmarks/README.md) differ by 0.236 Blender units at the fin tip. The Studio stance uses the latter. Match the pose before changing scale.
- **Mesh visibility.** [Both sides and both canopy positions](../evidence/mac-distance-07/README.md) show why the 16 control meshes stay. Hiding them removed keys and lit edges. The triangle reduction alone gives no switch distance or performance result.
- **Materials.** Both aircraft contain the same 108 packed image payloads. The [mapping tables](../evidence/cockpit-07/mapping/README.md) identify face assignments, alternate UVs and the absent fin attribute. Preserve authored masks elsewhere. The tables are source inventories, with baking and export still open.

## Recheck the handoff

A fresh extraction of [995e59aa](https://github.com/gaurav-yadav/tejas-astra/commit/995e59aa881ee960c94dfe31d5e84cd69db795f1) matched all 14,051 tracked files and their executable flags before testing. The background Blender session repeated the 15-pose route 50 times. The browser run reported 27 passes and one skip for the unavailable LuaJIT runtime. The [deliberate failure tests](testbench/test-failures.mjs) detected all 12 changes on isolated copies.

Use a full checkout for the offline artwork and bench tests. From the repository root on the original Mac, with the existing Python environment, Node, Lua and Blender, start with the following checks.

```sh
.venv/bin/python -B production/check.py --gate 5
.venv/bin/python -B production/flight/windows/start.py
node production/flight/studio/doctor.mjs
node production/flight/visual/cockpit-07/lanes/run.mjs
.venv/bin/python -B production/flight/visual/cockpit-07/review.py
.venv/bin/python -B production/flight/visual/cockpit-07/map_report.py
```

The Windows handoff uses standard Python 3. The Mac image checks use the additional packages documented in the [study guide](visual/cockpit-07/README.md). Local verification used Blender 5.1.1, Node 24.13.1, Lua 5.5.1 and Python 3.11.14. There was no standalone LuaJIT here. The [Windows commands](WINDOWS.md) have been rehearsed as source checks on macOS. Native PowerShell, Windows Blender, the exporter, ModelViewer and DCS need testing on the target machine.

**Next decision.** After the stock check, prove the [separate player aircraft and combined cockpit](FIRST_FLIGHT.md) before incorporating the Tejas. The exporter samples can be checked independently. The exterior registry remains at [P5-r04](../evidence/P5-r04/review.md), with P6 waiting for viewer, simulator, reload and LOD evidence and a performance log. Mac Phase 7 does not advance that registry.

## Retained history

The [old Mac art checklist](MAC_TODO.md) and [motion guide](MAC_MOTION.md) explain earlier studies. Historical aircraft links point to the corresponding Git revisions. The H01 films, alternate film edits and standalone preview have no role in a Windows build. Original photographs, working copies, test runs, incomplete r46/r47 trials and extra T01 drafts stay on the authoring Mac. Verified duplicate saves were removed. Unique older Blender trials were compressed and checked by extraction. Local recovery instructions are in `.research/archives/2026-12-28/README.md` on that workstation.
