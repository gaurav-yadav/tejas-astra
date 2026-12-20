# Start DCS work on Windows

[Project guide](../../README.md) · [Flight roadmap](ROADMAP.md) · [First-flight checklist](FIRST_FLIGHT.md) · [Reuse research](README.md)

**Start with the DCS control case.** The accepted P5-r04 exterior is ready to open in Blender. The [Mac motion and cockpit handoff](MAC_MOTION.md) identifies the newest candidate, with earlier studies in the [review log](MAC_TODO.md#review-log). The first-person cockpit, flight provider, package and simulator integration remain untested in DCS. There is no flyable Tejas mod to copy into DCS yet.

## 1. Verify the checkout

In PowerShell, from a parent folder where you want to keep the project, use Git to clone the repository. Skip the clone if you already have it.

```powershell
git clone --branch codex/mac-visual-checkpoints https://github.com/gaurav-yadav/tejas-astra.git
Set-Location .\tejas-astra
git status --short --branch
(Get-FileHash -Algorithm SHA256 .\Tejas-Mk1.blend).Hash
py -3 -B .\production\check.py --gate 5
```

This command checks out the [Mac checkpoint branch](https://github.com/gaurav-yadav/tejas-astra/tree/codex/mac-visual-checkpoints). To leave an existing checkout untouched, use a different parent directory for this clone. Both branches keep the same root aircraft. For the Mac artwork, start at the top of [MAC_MOTION.md](MAC_MOTION.md), use the newest backed-up candidate available in your checkout and check its digest against its own `study.json`.

The baseline SHA-256 is `c22b597727600a9d73368fd9ebe55ef19679a5386745e100ab890b7847ba04c3`. PowerShell may show uppercase letters. The checker uses standard Python 3 libraries. If your Python 3 command is `python`, substitute it for `py -3`. The original Mac virtual environment is unnecessary. Expect P5 to pass on record and P6 to have 0 of 21 groups ready. This verifies the saved review records and files.

## 2. Establish the Windows control case

1. Begin with [test plan §1](FIRST_FLIGHT.md#1-establish-a-control-case). Record the actual DCS build, distribution, input device, free aircraft and mission. Launch that aircraft first in a fresh session. Check player entry, inputs, cockpit indications and external view, then reload. Keep raw game logs and personal paths local.
2. Use a separate permitted test aircraft for [flight and avionics experiments](FIRST_FLIGHT.md#2-decide-what-to-reuse). Keep the DCS installation and the packed Tejas master intact. Check whether the chosen flight provider, player controls and live indications [work together after restart](FIRST_FLIGHT.md#integration-check-before-the-tejas-export).
3. Only after that test passes, move to the [export-copy and viewer checks](FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior). Use the actual Windows tool versions. The first circuit and [P6 runtime acceptance](../QUALITY_GATES.md) have separate success criteria.

The [seated cockpit study](ROADMAP.md#first-build--cockpit-review-on-the-mac) is separate from the Windows test. The checkpoint branch carries backed-up Blender studies, tests and rendered views. Source photos and videos stay local to the Mac. The [cockpit connection map](cockpit/CONNECTIONS.md) records the original test instruments and later synthetic display artwork. The root aircraft is still P5-r04.

**Later cockpit framing check.** Once the reviewed Tejas cockpit can be viewed in DCS, capture level, forward, downward and zoomed views with the same seated position and known indication state. Record the actual view angles or zoom, aspect ratio and resolution. Compare full-size 1280 × 720 and 1920 × 1080 captures where available, in daylight and shade. Check the main readouts, upper faces and menu, recording frame clipping, grip overlap and text legibility separately. The [36 Blender forward view](../evidence/mac-eye-36/review.html#forward/day/1280/centre/marks), [panel view](../evidence/mac-eye-36/review.html#panel/day/1920/menu) and [comparison report](../evidence/mac-eye-36/review.md) supply examples at a fixed provisional eye. Actual in-game settings, sightlines and readable limits remain to be established.

## 3. What travels with the project

- [Tejas-Mk1.blend](../../Tejas-Mk1.blend) has eight packed artwork sheets, an empty seat and the optional tanks hidden. Start at frame 1. Check the canopy at 73 and the gear at 241, 289 and 337. The original handoff was checked in Blender 5.1.1.
- The separate [Mac study 10](../evidence/mac-visual-r10/Tejas-Mk1-visual-r10.blend) is the starting checkpoint for subsequent motion work. It opens with 36 packed images and both upper air brakes closed. Use the [whole-aircraft viewer](../evidence/mac-visual-r10/review.html#wholeR/day/after), [brake poses](../evidence/mac-visual-r10/brakes/review.html#axis/day/pair) and [gear checks](../evidence/mac-visual-r10/return/review.html#downR306/day/pair) locally. Without the Mac photographs the 10 viewer falls back to the renders. The [review](../evidence/mac-visual-r10/review.md) covers the visible differences and limits.
- The checkout includes the DCS plans, project skills, production scripts, registry, review notes, [P5-r04 renders and pose viewer](../evidence/P5-r04/review.html#poses) and linked historical captures. Open HTML viewers locally. Earlier scripts describe individual builds and can depend on the original tools, fonts or archives. Do not rerun them to reconstruct the master.
- The original workstation retains the reference photos and extracted video stills, nested tool checkouts, Mac configuration, scratch files, unreferenced intermediate renders, the r01 report containing local paths and the retired-build ZIP. The [photo guide](../../Tejas-Mk1-photo-guide.html), photo panes and recovery links need those local files. The [P5 review](../evidence/P5-r04/review.md), pose renders and standard production checker work without that material.

Keep the project folder separate from the game installation. The first useful result is a reproducible control-case record with observed failures or successes, before any Tejas conversion.
