# Start DCS work on Windows

[First Windows session](../../WINDOWS_START.md) · [Project guide](../../README.md) · [Flight roadmap](ROADMAP.md) · [First-flight checklist](FIRST_FLIGHT.md) · [Reuse research](README.md)

**Use main for Windows testing.** The [Phase 7 R3 package](windows/phase7/README.md) contains the playable module and three missions. The [test results](windows/phase7/README.md#r3-handling-checks) cover scripted inputs and a full-stop landing on DCS 2.9.28.26385. Record your installed version before comparing results. The [R3 screenshots](../evidence/dcs-v80-phase7-r3/README.md) show the actual build.

**For a flight test**, read the [R3 lessons](windows/WINDOWS_LESSONS.md) and use the [validation card](windows/VALIDATION.md). Save each log before relaunch and [compare the recorded runs offline](windows/LOG_CHECK.md). The [research index](../../WINDOWS_START.md#flight-research-and-tests) links the Mk1 sources, comparisons and current Lua settings. Keep the R3 settings fixed for the first artwork comparison.

**V93 visual work.** [V93](../art/Tejas-Mk1/Tejas-Mk1-V93.blend) includes the selected front panel, throttle, side controls, footwells, centre grip, seat and inner canopy trim. Use the [transfer guide](visual/cockpit-31/WINDOWS.md) for the optional sparse folders, material extraction, visual motion and fresh game evidence. The [V80 root](../../Tejas-Mk1.blend) stays pinned for the control case. The [Studio walkthrough](studio/TOUR.md) uses an isolated Mac copy. V93 has yet to be tested in DCS.

The [Mac input study](module/README.md) tests the device callbacks through a mock host. Its registration draft does not provide a player aircraft. Verify button delivery, release events, axis direction, device environment and any listener requirements on the separate test package before relying on these bindings.

**Only DCS and Blender installed?** Start with the [stock test and a local note](../../WINDOWS_START.md#start-with-dcs-alone). Open the standalone V93 aircraft in Blender for the latest cockpit. The checkout steps below are for source verification and project work.

## 1. Verify the checkout

### Offline source copy

If you received a `Tejas-Astra-source-<revision>.zip` and its `.zip.sha256` file from the authoring Mac, you can use them for inspection without Git. The pair is built locally from the [smaller selection](#fresh-checkout). It includes the source inputs, evidence needed by the checker, selected viewers and the cockpit assembly scripts. Git history, local experiments, installed tools and the DCS player package are absent. The ZIP itself stays outside the repository. Keep it private. [Packed image records](../evidence/cockpit-07/mapping/README.md#moving-the-packed-files) and some older render metadata contain paths from the original Mac. The packed images travel with the aircraft. Leave the source file and stored paths intact.

Keep both files together. In PowerShell, supply the full path to the ZIP without surrounding quotes. Compare the checksum before extraction. This checks the transfer. Use a trusted copy of the checksum.

```powershell
& {
    $zip = Read-Host 'Full path to the Tejas source ZIP'
    $line = Get-Content -LiteralPath ($zip + '.sha256') -TotalCount 1 -ErrorAction Stop
    $expected = ($line -split '\s+')[0]
    if ($expected -notmatch '^[0-9a-f]{64}$') { throw "Check the checksum file" }
    $actual = (Get-FileHash -LiteralPath $zip -Algorithm SHA256 -ErrorAction Stop).Hash
    if ($actual -ne $expected) { throw "The source ZIP does not match its checksum" }
    Write-Output "The transfer matches its checksum"
}
```

After a match, use **Extract All** into a **new** short path outside DCS, such as `C:\Work\TejasCheck`. Open the extracted `Tejas-Astra` folder with [WINDOWS_START.md](../../WINDOWS_START.md#open-this-checkout). Run the two Python checks there. In the local worksheet note the archive name and keep the revision unconfirmed until checked against main. Use a Git checkout for changes you intend to merge. Keep local results separate.

### Existing checkout

If you have a complete source copy without Git or its metadata, [run the Python checks directly](../../WINDOWS_START.md#open-this-checkout). You can still inspect V80 and use the worksheet. Confirm the revision separately before developing against that copy.

First check whether you have a clean copy of `main` from [this repository](https://github.com/gaurav-yadav/tejas-astra). A matching V80 hash alone can pass on an older revision with an incomplete handoff. From the checkout root, the following PowerShell block checks the origin and branch, then advances only by fast-forward. It never switches branches or discards edits.

```powershell
& {
    if (-not (Test-Path -LiteralPath .git)) { throw "Start at the checkout root" }
    $remote = git remote get-url origin
    if ($LASTEXITCODE -ne 0 -or $remote -notmatch '^(https://github\.com/|git@github\.com:)gaurav-yadav/tejas-astra(\.git)?/?$') { throw "Check the origin" }
    $branch = git branch --show-current
    if ($LASTEXITCODE -ne 0 -or $branch -cne "main") { throw "Use a separate checkout of main" }
    $changes = git status --porcelain
    if ($LASTEXITCODE -ne 0 -or $changes) { throw "Keep this checkout intact" }
    git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main
    if ($LASTEXITCODE -ne 0) { throw "Cannot confirm the current main" }
    git merge-base --is-ancestor HEAD origin/main
    if ($LASTEXITCODE -ne 0) { throw "Keep local commits and use a separate checkout" }
    git merge --ff-only --no-overwrite-ignore origin/main
    if ($LASTEXITCODE -ne 0) { throw "Could not fast-forward" }
    $head = git rev-parse HEAD
    if ($LASTEXITCODE -ne 0) { throw "Cannot read HEAD" }
    $tip = git rev-parse origin/main
    if ($LASTEXITCODE -ne 0 -or $head -ne $tip) { throw "Check the revision" }
    Write-Output "Verified main at $head"
}
```

On success reopen the updated [session card](../../WINDOWS_START.md#open-this-checkout). For an older sparse checkout, compare `git sparse-checkout list` with the selection below. If a step fails or an older selection lacks files, keep that checkout intact and use a fresh sibling folder. Do not reset local work. Without network access you can still run the stock control and record your local revision as unconfirmed.

### Fresh checkout

**New checkout for testing.** In PowerShell use a short, unused local path outside the game. For the smaller option, use a Git version with partial clone and sparse checkout support. This selects V80, the R3 package, all five flight guides, review records and key images. It omits V93 artwork, the R3 screenshot gallery and most historical galleries and films. Run the complete sparse command before checking the project. For the V93 source use the [art checkout](visual/cockpit-31/WINDOWS.md#choose-the-right-checkout), which also includes R3 and the guides. Both selections carry the [project agents and skills](../MASTER_PLAN.md#local-guidance-by-task).

```powershell
& {
    if (Test-Path -LiteralPath .\tejas-windows) { throw "Choose a parent without tejas-windows" }
    git clone --depth 1 --filter=blob:none --sparse --branch main https://github.com/gaurav-yadav/tejas-astra.git tejas-windows
    if ($LASTEXITCODE -ne 0) { throw "Clone failed" }
    git -C .\tejas-windows sparse-checkout set .agents .codex/agents References production/flight production/exterior production/evidence/P1-r04 production/evidence/P2-r03 production/evidence/P2-r05 production/evidence/P3-r04 production/evidence/P4-r10 production/evidence/P5-r04 production/evidence/mk1-exterior/log production/evidence/mac-studio-05/final production/evidence/mac-studio-05/06h production/evidence/mac-integration-03/review-12h production/evidence/mac-visual-r12 production/evidence/mac-visual-r45 production/evidence/hardware-h01 production/evidence/cockpit-07 production/evidence/mac-live-04 production/evidence/mk1-exterior/frames/V79 production/evidence/mk1-exterior/frames/V80 production/evidence/mk1-exterior/comparisons/V78 production/evidence/mk1-exterior/comparisons/V80
    if ($LASTEXITCODE -ne 0) { throw "Sparse checkout failed" }
    Set-Location -LiteralPath .\tejas-windows -ErrorAction Stop
}
```

The older folders in that command supply specific files. The [P3 comparison](../evidence/P3-r04/compare.html) uses the [P2-r05 quarter view](../evidence/P2-r05/parked_quarter.png), the [r45 shroud viewer](../evidence/mac-visual-r45/review.html#brow/pair) uses [r12 styles](../evidence/mac-visual-r12/look.css) and the [P5 review](../evidence/P5-r04/review.html) links to the [exterior build notes](../exterior/BUILD_SPEC.md). The Mac photos remain local. Links to earlier chapters and the V78 walkaround require the corresponding folders or a full checkout.

**Full current tree.** Use this alternative if you want all the history viewers or your client lacks sparse checkout support. Skip both clone commands when you already have a clean checkout of main.

```powershell
& {
    if (Test-Path -LiteralPath .\tejas-astra) { throw "Choose a parent without tejas-astra" }
    git clone --depth 1 --branch main https://github.com/gaurav-yadav/tejas-astra.git
    if ($LASTEXITCODE -ne 0) { throw "Clone failed" }
    Set-Location -LiteralPath .\tejas-astra -ErrorAction Stop
    git status --short --branch
}
```

**Verify either checkout.** Use the [first-session commands](../../WINDOWS_START.md#open-this-checkout) to check the files and create one local worksheet. For a read-only rehearsal without creating a worksheet use

```powershell
(Get-FileHash -Algorithm SHA256 .\Tejas-Mk1.blend).Hash
py -3 -B .\production\check.py --gate 5
py -3 -B .\production\flight\windows\start.py
```

Both clone options skip the old checkpoint history. To expand the smaller checkout later, run `git sparse-checkout disable` in that checkout with network access and space for the full tree. Keep a checkout with uncommitted experiments intact and use another folder. For Blender alone, download the [V93 aircraft](https://github.com/gaurav-yadav/tejas-astra/blob/main/production/art/Tejas-Mk1/Tejas-Mk1-V93.blend). The [V80 root](../../Tejas-Mk1.blend) is the R3 baseline. The [exterior log](../evidence/mk1-exterior/README.md) lists the revisions. A standalone Blender download is insufficient for the source checks.

**Optional visual studies.** The smaller selection includes [six matched aircraft views](../evidence/cockpit-07/ASSEMBLY.md#six-aircraft-views) and [seven pairs of V80 poses](../evidence/cockpit-07/landmarks/README.md#matched-camera-views). It also includes the [four-view motion player](../evidence/mac-live-04/review.html#motion/077), [frame comparisons](../evidence/mac-live-04/recheck/README.md) and the [three-angle main-door study](../evidence/mac-studio-05/06h/doors.html). Open the viewers from disk. For the [distance comparison](../evidence/mac-distance-07/README.md) and earlier cockpit studies, add `git sparse-checkout add production/evidence/mac-distance-07 production/evidence/cockpit-06` from the checkout root.

**Optional Mac bench assets.** The smaller selection covers the Python handoff. The archived browser replay and the bench's earlier gear footage need additional files. To reproduce those offline tests in a compatible environment, expand that checkout from its root with `git sparse-checkout add production/evidence/mac-integration-03/review-08h production/evidence/mac-cycle-30`. See [replay instructions](testbench/REPLAY.md). Node and a separate Lua runtime are unnecessary for the Windows source check or stock test.

The baseline SHA-256 is `09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd`. PowerShell may show uppercase letters. Use a recent Python 3 interpreter. The checker uses the standard library. Local tests covered Python 3.11 and 3.13. If your Python 3 command is `python`, substitute it for `py -3`. The original Mac virtual environment is unnecessary. Expect P5 to pass on record and P6 to have 0 of 21 groups ready. This verifies the saved review records and files.

### Using an existing Python executable

If neither `py -3` nor `python` runs Python 3, look for `python.exe` under the Blender version folder, for example in `python\bin`. Use it only if present. In PowerShell, paste its full path without surrounding quotes at the prompt below. No PATH change or installation is needed.

```powershell
$python = Read-Host 'Full path to the existing python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw "Check the executable path" }
& $python -B --version
if ($LASTEXITCODE -ne 0) { throw "Could not run Python" }
```

Confirm it prints Python 3. In the [first-session commands](../../WINDOWS_START.md#open-this-checkout), replace both occurrences of `py -3` with `& $python` and keep `-B`. Use the same substitution for the optional Blender check below and the [assembled preview](../evidence/cockpit-07/ASSEMBLY.md#make-the-copy). If no interpreter is available, use the manual stock worksheet and inspect V80 in Blender.

On the Mac, Blender 5.1.1’s own Python 3.13.9 ran the P5 check, verified a fresh sparse checkout, generated a local worksheet and ran the [Blender comparison](#check-v80-in-the-installed-blender). The executable location and these commands still need checking on the Windows machine.

### Check V80 in the installed Blender

This optional test opens a temporary V80 copy with the existing [Studio inventory script](studio/inspect-copy.py). It needs the checkout, Python and Blender. It runs without Node, Lua, the EDM add-on or a simulator. Supply the full path to the installed Blender executable without surrounding quotes.

```powershell
$blender = Read-Host 'Full path to the installed blender.exe'
py -3 -B .\production\flight\windows\start.py --blender $blender
if ($LASTEXITCODE -ne 0) { throw "Read the local Blender inspection error" }
```

If creating a run for the first time, you can add `--blender $blender` to the one `start.py --new` invocation instead. This includes the measured version, frame, counts and reference digest in `SOURCE.json`. A failed inspection creates no worksheet. To keep working on the stock test, omit `--blender` and record that failure separately.

Expect **703 visible surfaces and 1,069,023 evaluated triangles** at frame 1. The checker compares the reported fields, including the 32 action names, 108 packed images, visible surfaces by collection, transform counts and linked file counts, against the [Mac inventory](../evidence/mac-studio-05/final/inventory.json). The host Blender version is recorded separately. A mismatch means to compare versions and the named fields before conversion. The total includes presentation scenery. It measures neither export cost nor visual agreement. Inspect the [parked view](../evidence/cockpit-07/aircraft/frames/parked.source.webp) separately.

The default check without either option is read-only. The Blender check launches a background process with factory startup and automatic scripts disabled, checks the hashes of both files and removes its temporary directory under `.research/phase5`. It never saves the aircraft. Keep any diagnostic output local.

## 2. Establish the Windows control case

Continue the same local record, including any manual stock observations. If you need a fresh generated run, use the [first-session commands](../../WINDOWS_START.md#open-this-checkout) once. The [worksheet](testbench/WINDOWS-CHECKS.md) lists the observations to record. The optional [evidence inventory](visual/cockpit-07/handoff/README.md) checks the supplied files without judging their contents.

1. Begin with [test plan §1](FIRST_FLIGHT.md#1-establish-a-control-case). Record the actual DCS build, distribution, input device, free aircraft and mission. Launch that aircraft first in a fresh session. Check player entry, inputs, cockpit indications and external view, then reload. Keep raw game logs and personal paths local.
2. Use the [R3 player package](windows/phase7/README.md) for the restart check. Confirm the player seat, live indications, cockpit stick and exterior surfaces in the same session. Keep the separate [provider experiments](FIRST_FLIGHT.md#2-decide-what-to-reuse) available for troubleshooting.
3. Independent exporter samples can run during step 2, even when the player package is unavailable. Record actual tool versions and sample results. Only after both the combined test and exporter controls pass, move to [Tejas conversion and viewer checks](FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior). The first circuit and [P6 runtime acceptance](../QUALITY_GATES.md) have separate success criteria.

The master includes the H01 cockpit and r45 motion. The [approved Phase 7 finish](../evidence/cockpit-07/README.md) can be rebuilt on a [complete local copy](../evidence/cockpit-07/ASSEMBLY.md). This optional inspection step has only been tested on Mac. The smaller checkout contains the builder and its inputs. Use [the V80 paired renders](../evidence/mk1-exterior/comparisons/V80/index.html#row15-pair/pair) for the exterior. Photo modes require the research Mac or the linked public source. Use the [material worksheets](../evidence/cockpit-07/mapping/README.md) for face assignments, named UVs and packed image digests before any future bake. Use the [connection map](cockpit/CONNECTIONS.md) to distinguish synthetic display artwork from the planned live instruments. The full checkout includes earlier cockpit and motion studies in the [archive](../history/index.html#mac).

**Later cockpit framing check.** Once the reviewed Tejas cockpit can be viewed in DCS, capture level, forward, downward and zoomed views with the same seated position and known indication state. Record the actual view angles or zoom, aspect ratio and resolution. Compare full-size 1280 × 720 and 1920 × 1080 captures where available, in daylight and shade. Check the main readouts, upper faces and menu, recording frame clipping, grip overlap and text legibility separately. In a full checkout, the [36 Blender forward view](../evidence/mac-eye-36/review.html#forward/day/1280/centre/marks), [panel view](../evidence/mac-eye-36/review.html#panel/day/1920/menu) and [comparison report](../evidence/mac-eye-36/review.md) supply examples at a fixed provisional eye. Actual in-game settings, sightlines and readable limits remain to be established.

## 3. What travels with the project

- [Tejas-Mk1.blend](../../Tejas-Mk1.blend) opens at frame 1 with 108 packed images in [V80](../evidence/mk1-exterior/log/V80.md), the seated camera, an empty seat and the tank pair hidden. See the [673-frame guide](../../README.md#open-the-aircraft), [earlier H01 reopen record](../evidence/hardware-h01/reopen.json) and [hardware controls](visual/hardware-h01/README.md#study-controls).
- Start with the [H01 pilot view](../evidence/hardware-h01/review.html#pilot/used/original) and [night comparison](../evidence/hardware-h01/review.html#pilot/dark/low). The [r45 sightline check](../evidence/mac-visual-r45/sight.html#low) records the earlier shroud. The [motion players](MAC_MOTION.md#moving-reviews-by-source-aircraft) identify the revision used for each earlier film. In a full checkout, the [r10 whole-aircraft viewer](../evidence/mac-visual-r10/review.html#wholeR/day/after) predates later gear, wing and canopy changes.
- The full checkout includes the DCS plans, project skills, production scripts, registry, review notes, [P5-r04 renders and pose viewer](../evidence/P5-r04/review.html#poses) and linked historical captures. Open HTML viewers locally. Earlier scripts describe individual builds and can depend on the original tools, fonts or archives. Do not rerun them to reconstruct the master.
- The original workstation retains the reference photos and extracted video stills, nested tool checkouts, Mac configuration, scratch files, unreferenced intermediate renders, the r01 report containing local paths and the retired-build ZIP. The [photo guide](../../Tejas-Mk1-photo-guide.html), photo panes and recovery links need those local files. The [P5 review](../evidence/P5-r04/review.md), pose renders and standard production checker work without that material.

Keep the project folder separate from the game installation. The first useful result is a reproducible control-case record with observed failures or successes, before any Tejas conversion.
