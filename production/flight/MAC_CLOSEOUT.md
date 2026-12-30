# Mac verification and Windows handoff · 30 December 2026

[First Windows session](../../WINDOWS_START.md) · [V93 art](../art/Tejas-Mk1/Tejas-Mk1-V93.blend) · [Flight roadmap](ROADMAP.md) · [Mac walkthrough](studio/TOUR.md) · [Exterior gate](../QUALITY_GATES.md)

**Use main.** The [complete V93 cockpit](../evidence/cockpit-31/review.html) is ready to inspect in Blender and Mac Studio. The [in-game screenshots](../evidence/dcs-v80-phase7-r3/README.md) belong to [Windows R3](windows/phase7/README.md). Use a separate copy for the [V93 transfer](visual/cockpit-31/WINDOWS.md).

This pass carries the [V86 controls and seat](../evidence/cockpit-17/README.md) through seven revisions. The [V87 left fitting](../evidence/cockpit-19/README.md#review-decision) hid the keys in some views. The [V92 correction](../evidence/cockpit-29/README.md#the-left-keys) keeps the pale end clear of the key faces we sampled. The throttle itself still masks part of the lower row from above. [V93](../evidence/cockpit-31/README.md) adds both fixed ends where the lining meets the instrument panel. See the [revision index](../../README.md#review-without-blender) for the intermediate versions.

## Choose the right file

| Purpose | File or command | What it contains |
| --- | --- | --- |
| Current visual build | [V93](../art/Tejas-Mk1/Tejas-Mk1-V93.blend) and [Open Tejas Cockpit.command](studio/Open%20Tejas%20Cockpit.command) | Side controls, grips, pedal wells, seat, belt and canopy trim. 76 Studio cameras. |
| V83 parent | [V83](../art/Tejas-Mk1/Tejas-Mk1-V83.blend) and [Open Tejas V83.command](studio/Open%20Tejas%20V83.command) | Harness, head pad and fixed ledges. 38 Studio cameras. |
| V82 parent | [V82](../art/Tejas-Mk1/Tejas-Mk1-V82.blend) and [Open Tejas V82.command](studio/Open%20Tejas%20V82.command) | V81 controls, revised grip, harness and seat. 34 Studio cameras. |
| V81 parent | [V81](../art/Tejas-Mk1/Tejas-Mk1-V81.blend) and [Open Tejas V81.command](studio/Open%20Tejas%20V81.command) | Selected Phase 7 finish, new throttle, side controls, rails and footwells. 30 Studio cameras. |
| Exterior master and Windows baseline | [Tejas-Mk1.blend](../../Tejas-Mk1.blend) | V80 with the H01 cockpit, 108 packed images and the authored 673-frame presentation. Open at frame 1. |
| See the selected finish on the aircraft | [Build and verify](../evidence/cockpit-07/ASSEMBLY.md#make-the-copy) | A local `build/Tejas-Mk1-Phase7/Tejas-Mk1-Phase7.blend` with the finish selected at [6f1636a3](https://github.com/gaurav-yadav/tejas-astra/commit/6f1636a3dbb1178c903f386054362571816509d8). Each build has its own hash. |
| Compare the V80 controls | [Open Tejas Studio.command](studio/Open%20Tejas%20Studio.command) on the Mac | A fresh V80 session with local Lua input, preview displays and the six-stop tour. The optional assembled file and [trimmed pilot study](../evidence/cockpit-07/SPLIT.md) do not replace that input. |

Keep the root file intact. The [assembly proof](../evidence/cockpit-07/ASSEMBLY.md#reopen-evidence) connects the material work to the complete aircraft. Warm daylight, control wear and selected warning colours come from the approved source scripts. The stronger wear experiment is archived locally.

## What the Mac checks establish

| Area | Result | Limit |
| --- | --- | --- |
| [Input and cockpit](testbench/README.md) · Phases 1–3 | The [offline groups](visual/cockpit-07/lanes/README.md) ran 17 checks. [Replay](testbench/REPLAY.md) reproduced the archived session of 84 packets and 3,612 fields. | A stub host receives the device calls. The [nine Lua files](module/README.md) alone cannot provide player flight. |
| [Motion](../evidence/mac-live-04/README.md) · Phase 4 | A fresh V80 copy reproduced the 34-pose and 193-frame transform reports. [All 673 authored frames](../evidence/cockpit-07/ASSEMBLY.md#what-survived-the-save) were also compared after saving the assembled copy. | The two timelines exercise different paths. Blender keyframes and local signals have no verified EDM assignments. |
| [Studio](studio/HANDOFF.md) · Phase 5 | The isolated test exercised the browser link, 23 camera choices, six display buffers, HUD, controls, lamps, power and optional audio cues. | The [authored signals](studio/EVIDENCE.md) are for presentation. Flight, performance and startup behaviour in DCS remain open. |
| [Appearance](../evidence/cockpit-07/README.md) · Phases 6–7 | The [pilot split](../evidence/cockpit-07/SPLIT.md) preserved the checked 219-object subset. [Six aircraft views](../evidence/cockpit-07/ASSEMBLY.md#six-aircraft-views) compare V80, the selected finish in memory and the reopened preview. | The eye position, panel depths, glass and fine lettering still need in-game review. The selected front panel is retained. |
| [Cockpit controls and materials](../evidence/cockpit-29/README.md#cockpit-inspection) · V81–V92 | The 39 views cover both consoles, grips, pedals, footwells and seat. Two fixed cameras show the same nine grip positions. | The grip occludes some lower keys when viewed from above. The fitted camera cannot establish real dimensions. |
| [V93 release](../evidence/cockpit-31/README.md) | Six matched pairs cover both ends of the sill. The inherited motion passed a 673-frame replay. The 76-camera session and six-stop tour ran on isolated V93 copies. | The taper is estimated. The 248-pose clearance check covers the sampled motion. DCS still needs a material assignment, new captures and a reload. |

The [19 matched views](../evidence/cockpit-07/ASSEMBLY.md#matched-renders) compared the saved aircraft with the approved material study. All twelve CPU comparisons matched pixel for pixel. The largest difference across seven Metal images was one 8-bit level. In a [separate seated test](../evidence/cockpit-07/ASSEMBLY.md#six-screens-in-the-complete-aircraft), all six display grids fit the Pilot and Panel views with either finish. The Upper panel view shows only the top row of centre-screen samples. Check framing and legibility again on the Windows host.

The [V93 transfer rehearsal](visual/cockpit-31/WINDOWS.md#verify-the-copy) used a fresh local sparse checkout. The source set occupied about 525 MB before Git storage and outputs. The test reproduced the 50-row inventory and all ten PNGs twice. In the disposable copy both checks rejected an obsolete sheet and a missing one. Restoring the current sheet passed. This exercised the Mac tools. The PowerShell commands still need verification on Windows.

### Findings that affect the next build

- **Focus loss.** The earlier bench could hold an input when drawing stalled. It now releases the control after the pending Lua response. The [stall test](testbench/test-stall.mjs) checked the release during an interrupted reply and confirmed that hidden gear travel stayed paused. After 32 minutes idle, the expired cockpit locked and a fresh session accepted input.
- **Control sweep.** The original recording passed the movement checks even as the seat darkened on return. Another run showed a black port sill and a dark area near the nose bay. With persistent render data disabled, [two runs](../evidence/mac-live-04/recheck/README.md) passed all 354 return comparisons each. Select **Other pass** in the [player](../evidence/mac-live-04/review.html#motion/077) to compare 077 with 115. Unequal brake poses are flagged.
- **Main doors.** Samples [062](../evidence/mac-live-04/review.html#motion/062) and 130 show motion. Use [096](../evidence/mac-live-04/review.html#motion/096) for stow. The [curved seam beside each 97 marking](windows/MOTION.md#main-door-close-up) remains visible at full stow. Some sightlines reach the underlying well or strut. Compare both sides after conversion.
- **Gear-down height.** The [parked and unloaded poses](../evidence/cockpit-07/landmarks/README.md) differ by 0.236 Blender units at the fin tip. The Studio stance uses the latter. Match the pose before changing scale.
- **Mesh visibility.** The optional [distance comparison](../evidence/mac-distance-07/README.md) covers both sides and both canopy positions. Keep the 16 control meshes. Hiding them removed keys and lit edges. No switch distance or performance gain was established.
- **Materials.** [All 108 textures](../evidence/cockpit-07/mapping/README.md#moving-the-packed-files) decoded identically from the relocated files. Blender found no unpacked dependencies. The [fin-base check](../evidence/cockpit-07/mapping/README.md#fin-base-exception) matched a zero mask on that material only. Preserve the authored masks on the fuselage, spine and airbrakes. Baking and export remain open.

## Recheck the handoff

A fresh extraction of [717c92ed](https://github.com/gaurav-yadav/tejas-astra/commit/717c92ed10c45c477ad60c78f83c592bf9844fb4) matched all 14,088 tracked files and executable flags. A separate check decoded 11,248 image files and 12,673 frames across 40 films, and verified the 12 tracked ZIPs. The [player](../evidence/mac-live-04/review.html#motion/077) reached all 193 expected sample times across widths of 320 to 1440 pixels.

All 33 initial commands passed. Blender repeated the 15-pose test 50 times. The [fault tests](testbench/test-failures.mjs) detected 12 deliberate changes on isolated copies. The [browser suite](testbench/README.md) reported 27 passes and one skip for LuaJIT.

### Browser timing and recovery

Several long browser tests timed out during concurrent rendering, including six during one 83-minute run. Both original and intermediate tests were affected. With rendering idle, the original and revised tests each completed ten one-minute exercises and two 673-frame cycles. Each eight-minute sound and power test produced one low-fuel warning, shutdown and restart. The final ten-minute recording replayed all 14,400 packets and ended at neutral.

The revised exercise and power tests also passed during a second render. The [stricter check](testbench/README.md#repeat-a-browser-failure) confirmed all ten power interruptions before the nose indicator reached up. The earlier timeouts remain unexplained.

A separate 31-minute run reloaded the browser after 15 and 30 minutes. It completed 31 exercises with 31 interruptions and checked 4,711 updates in seven full playback cycles. Physical controllers and mission reload need direct testing in DCS.

### Run the checks

**V93 artwork** · Open [Tejas Cockpit](studio/Open%20Tejas%20Cockpit.command) on the Mac. [Verify the complete source](visual/cockpit-31/README.md#verify-v93) on a disposable copy. On Windows use [the V93 selection and extraction](visual/cockpit-31/WINDOWS.md#choose-the-right-checkout). Add the [review images](visual/cockpit-31/WINDOWS.md#optional-review-images) for the local cockpit pages.

**V80 baseline and earlier bench** · Use the [smaller checkout](WINDOWS.md#fresh-checkout) or [local transfer ZIP](WINDOWS.md#offline-source-copy). At [a4a5bb63](https://github.com/gaurav-yadav/tejas-astra/commit/a4a5bb63af236a438bad470406650b59ce18c246), this selection had 2,389 files, about 477 MB before compression. The complete working tree was about 4.49 GB. Sizes exclude Git history and installed tools.

For the original Mac bench and Phase 7 front panel checks, use a complete checkout and the existing Python environment, Node, Lua and Blender. These historical checks do not verify the V93 aircraft.

```sh
.venv/bin/python -B production/check.py --gate 5
.venv/bin/python -B production/flight/windows/start.py
node production/flight/studio/doctor.mjs
node production/flight/visual/cockpit-07/lanes/run.mjs
.venv/bin/python -B production/flight/visual/cockpit-07/review.py
.venv/bin/python -B production/flight/visual/cockpit-07/map_report.py
```

The Windows handoff uses standard Python 3. The Mac image checks use the additional packages documented in the [study guide](visual/cockpit-07/README.md). Local verification used Blender 5.1.1, Node 24.13.1, Lua 5.5.1 and Python 3.11.14. There was no standalone LuaJIT here. The [Windows commands](WINDOWS.md) have been rehearsed as source checks on macOS. Native PowerShell, Windows Blender, the exporter, ModelViewer and DCS need testing on the target machine.

**Next decision.** Record a pilot-flown R3 circuit and verify any new cockpit export independently. Use the [R3 lessons](windows/phase7/README.md#lessons-for-the-next-build) to check stick axes, control return, lever motion and texture packaging.

## Retained history

The [old Mac art checklist](MAC_TODO.md) and [motion guide](MAC_MOTION.md) explain earlier studies. Historical aircraft links point to the corresponding Git revisions. The H01 films, alternate film edits and standalone preview have no role in a Windows build. Original photographs, working copies, test runs, incomplete r46/r47 trials and extra T01 drafts stay on the authoring Mac. Verified duplicate saves were removed. Unique older Blender trials were compressed and checked by extraction. Local recovery instructions are in `.research/archives/2026-12-28/README.md` on that workstation.
