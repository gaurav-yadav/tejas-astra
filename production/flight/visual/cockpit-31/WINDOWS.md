# Windows · Start from the complete V93 aircraft

**Use [Tejas-Mk1-V93.blend](../../../art/Tejas-Mk1/Tejas-Mk1-V93.blend) from main for the new artwork.** V93 already includes the V80 exterior, Phase 7 front panel, throttle and stick, consoles, pedals, seat, webbing, arch and both fixed sill ends. It opens as one aircraft. Do not assemble the intermediate versions. For a direct game test keep using [V80 Phase 7 R3](../../windows/phase7/README.md). All V93 results so far are from the Mac.

[Windows session card](../../../../WINDOWS_START.md) · [V93 comparison](../../../evidence/cockpit-31/README.md) · [V92 controls](../../../evidence/cockpit-29/README.md) · [R3 simulator evidence](../../../evidence/dcs-v80-phase7-r3/README.md)

## Choose the right checkout

For an existing **clean main** use `git status --short --branch` followed by `git pull --ff-only origin main`. Preserve any local work first. A full checkout needs no sparse steps.

If you only need the Blender file, use the [single download](https://github.com/gaurav-yadav/tejas-astra/blob/main/production/art/Tejas-Mk1/Tejas-Mk1-V93.blend). It has 118 packed images and no linked libraries. The control case and extraction need the additional files below.

For a **new art checkout**, start in an unused parent folder outside DCS in PowerShell. The [selection](art-files.txt) includes V80, V93, flight sources, required records, [project agents and skills](../../../MASTER_PLAN.md#local-guidance-by-task), visual specifications and reference indexes. It skips V81 through V92. The [cockpit comparison images](#optional-review-images) are optional. Original research frames stay on the Mac. Git history and downloads can differ from working tree size.

```powershell
& {
    if (Test-Path -LiteralPath .\tejas-art-v93) { throw "Choose an unused folder" }
    git clone --depth 1 --filter=blob:none --sparse --branch main https://github.com/gaurav-yadav/tejas-astra.git tejas-art-v93
    if ($LASTEXITCODE -ne 0) { throw "Clone failed" }
    Set-Location -LiteralPath .\tejas-art-v93 -ErrorAction Stop
    $list = git show HEAD:production/flight/visual/cockpit-31/art-files.txt
    if ($LASTEXITCODE -ne 0 -or !$list) { throw "Missing V93 selection" }
    $list | git sparse-checkout set --no-cone --stdin
    if ($LASTEXITCODE -ne 0) { throw "Check the V93 selection" }
    git status --short --branch
}
```

An older non-cone art checkout can keep its existing files by using the same `git show` line from its updated main and piping the list to `git sparse-checkout add --stdin`. For a cone checkout that already includes the complete [V92 inputs](../cockpit-29/WINDOWS.md#check-the-source) and aircraft folder, add `production/evidence/cockpit-31`. For the smallest fresh checkout use the first recipe.

## Verify the copy

Start at the checkout root. Use the existing Python 3 launcher and installed Blender, with embedded Python 3.12 or later, NumPy and OpenImageIO as in the [V92 transfer](../cockpit-29/WINDOWS.md#verify-the-copy). Mac used Blender 5.1.1. Keep a clean source tree without junctions or links. The [starter](../../windows/start.py) checks V80 and the exact archived Phase 3 files. Keep the repository line endings.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $file = 'production/art/Tejas-Mk1/Tejas-Mk1-V93.blend'
    $proof = 'production/evidence/cockpit-31'
    $sha = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
    if ($sha -ne '1e1bc0a5880d66cd48444bf840cfe3c07412469267b93189e86c2033f2792f47') { throw "Wrong V93 artwork" }
    foreach ($name in 'manifest.json','motion.json') {
        $item = Get-Content -Raw -Encoding UTF8 -LiteralPath "$proof/$name" | ConvertFrom-Json
        if ($item.aircraft_sha256 -ne $sha) { throw "Wrong V93 record in $name" }
    }
    py -3 -B production/check.py --gate 5
    if ($LASTEXITCODE -ne 0) { throw "Check production records" }
    py -3 -B production/flight/windows/start.py
    if ($LASTEXITCODE -ne 0) { throw "Check V80 and the archived module" }
    $exe = Read-Host 'Full path to the installed blender.exe without quotes'
    if (!(Test-Path -LiteralPath $exe -PathType Leaf)) { throw "Check Blender path" }
    & $exe --background --factory-startup --disable-autoexec --python-exit-code 1 -P 'production/flight/visual/cockpit-31/transfer_sill.py'
    if ($LASTEXITCODE -ne 0) { throw "Check the V93 extraction" }
    $out = 'build/Tejas-Mk1-V93'
    $rows = @(Import-Csv -LiteralPath "$out/controls.csv" -Encoding UTF8)
    if ($rows.Count -ne 50) { throw "Check UV inventory" }
    py -3 -B production/flight/visual/cockpit-29/check_sheets.py "$out/Textures"
    if ($LASTEXITCODE -ne 0) { throw "Check all ten original images" }
    $rows | Group-Object motion_group | Format-Table Count,Name
}
```

The [V93 extractor](transfer_sill.py) reads V93 directly. It checks the fixed trim, moving arch and the 50 UV-mapped surfaces. It creates `build/Tejas-Mk1-V93` once, then compares existing files on repeat and refuses to overwrite differences. The [checker](../cockpit-29/check_sheets.py) identifies the original C29 texture set as V92. V93 uses these same ten sheets. Create the staging `Textures` directory explicitly. Verify the ten original PNGs there before conversion. Check the [working R3 package](../../windows/phase7/README.md#lessons-for-the-next-build) separately. Its aircraft directory contains **40 PNGs, two EDMs and 35 Lua files**. The three missions sit alongside the module. The ten artwork inputs have different filenames. The sheet check alone cannot establish R3 completeness.

**Mac rehearsal.** An isolated checkout of this selection took about 525 MB of working files before outputs and Git history. The registry and starter passed. Two extractions reproduced the complete checkout’s ten PNGs and CSV byte for byte. On a disposable copy, both checks rejected an older V91 control sheet and a missing sheet. Restoring the correct file passed. Repeat this on Windows with disposable outputs before preparing an import. No PowerShell or simulator result is implied.

## Preserve the complete cockpit

**The CSV is a texture inventory.** Its 50 entries cover 44 fixed meshes, five moving centre grip parts and one power grip. Two critical groups have no UV sheet.

| Keep from V93 | What can be missed |
| --- | --- |
| `SM_TJ_In_SillEnds` | One new fixed mesh with both sides and 172 triangles, parent `TJ • Root`. Keep it out of the canopy group. The dark rubber uses `M_TJ_Seal` in Blender. Assign a matching game material on the conversion copy. There is no UV layer. |
| `SM_TJ_In_ArchFixings` | [Moving canopy hardware](../cockpit-25/WINDOWS.md) with three object-linked material slots. Keep the canopy parent, then evaluate Bevel before Weighted Normal on the copy. |
| Seat piping and display surfaces | Keep `SM_TJ_Lining2_L` and `SM_TJ_Lining2_R` and their centre control-point radii. Preserve all six display surfaces and HUD. |
| Both controls | The grip moves separately from the fixed guide. `BootBand` follows the centre grip while `Boot` stays fixed. Keep the revised key clearances, markings and UVs. |

Coming from V86, bring across [all twelve changed meshes and five changed sheets](../cockpit-29/WINDOWS.md#coming-directly-from-v86) **plus** the V93 sill mesh. From V92 only the fixed ends are new. The CSV and ten original PNGs compared byte for byte on the Mac. Keep C08 height separate. Red in the [C09–C11 surface sheets](../cockpit-12/WINDOWS.md#transfer-the-right-surfaces) holds height. Check converted materials in the viewer.

## Compare after conversion

1. Run the [stock case and R3 control](../../../../WINDOWS_START.md#start-with-dcs-alone). Retain the working R3 package. Locate the editable Windows conversion scene. The repository contains the compiled R3 shapes. Work on a separate copy.
2. Open the V93 source at frame 1. Match the [saved pilot frame](../../../evidence/cockpit-31/open.png), then open to frame 73. Check both [sill transitions](../../../evidence/cockpit-31/README.md#six-matched-pairs). Follow the fixed ends through the canopy travel. Inspect the right insert stripes in daylight and at night.
3. Use the [R3 comparison checklist](../cockpit-29/WINDOWS.md#compare-with-the-game) for the original five 3440 × 1440 viewpoints, stick axis crossover, throttle travel and grip positions. The nine-step study shows two camera angles. A key hidden by the grip from overhead can be visible from the seat.
4. After conversion, save fresh viewer and DCS evidence separately. Record revision, load, canopy motion, lighting, control response, a clean reload, LOD transitions and frame times. Keep personal paths and logs local. A pilot-flown takeoff and circuit remain separate checks.

## Optional review images

A complete checkout already contains the images. From the new **non-cone** checkout, use this to add the [V92 review inputs](../cockpit-29/view-files.txt) and V93 evidence. The cockpit inspection, throttle study and six warm portraits use the V92 parent. The paired sill views and saved frame use V93.

```powershell
& {
    $views = Get-Content -LiteralPath 'production/flight/visual/cockpit-29/view-files.txt' -ErrorAction Stop
    ($views + '/production/evidence/cockpit-31/') | git sparse-checkout add --stdin
    if ($LASTEXITCODE -ne 0) { throw "Review files missing" }
    Start-Process -FilePath (Resolve-Path -LiteralPath 'production/evidence/cockpit-31/review.html').Path
}
```

This handoff covers art transfer only. No V93 EDM, simulator installation, flight result or runtime performance claim is included.
