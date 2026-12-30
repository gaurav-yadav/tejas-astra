# Windows · V92 left display keys and right paddle marks

**V92 is an art study.** Keep [V80 Phase 7 R3](../../windows/phase7/README.md) intact. This offline check installs nothing and produces no EDM. V92 remains untested on Windows, in ModelViewer and in DCS.

## Check the source

Use a local checkout outside DCS, without links or junctions. For a sparse copy include the V92 aircraft below and these inputs.

- `Tejas-Mk1.blend` (V80), `production/check.py`, `production/COMPONENT_REGISTRY.json` and all of `production/flight`, including `visual/cockpit-30/tips.py` and `visual/cockpit-23/controls_uv.json`.
- Under `production/evidence/` include `P1-r04`, `P2-r03`, `P3-r04`, `P4-r10`, `P5-r04`, `mk1-exterior/log/V80.json`, `mac-studio-05/final/inventory.json` and `mac-integration-03/review-12h/preflight.json`.
- Include `production/evidence/cockpit-NN/manifest.json` for **08, 09, 10, 12, 14, 17, 19, 21, 23, 25, 27 and 29**, plus `cockpit-29/motion.json`. C29 and C30 share this evidence. The [extractor](transfer_deck.py) checks V91 (`95d546b3`) through C27 and opens V92 directly. Skip the V91 build and repaint.

**Mac rehearsal.** A separate copy with only the listed inputs passed the registry check and starter. The extractor reproduced the full checkout’s CSV and all ten images byte for byte. That copy contained about 525 MB of source and review inputs without Git history or comparison galleries. This checks the file list. PowerShell and the Windows Blender installation still need a local run.

### Get only the art and extraction inputs

Skip this step for a complete checkout. For a **fresh, separate folder** with Git for Windows, start PowerShell in an unused parent outside DCS. The [selection](art-files.txt) includes the protected V80 file, the full V92 aircraft and flight sources. It omits historical aircraft, renders and galleries. The download and Git object store will differ in size from the working files. Keep any existing checkout intact.

```powershell
& {
    if (Test-Path -LiteralPath .\tejas-art-v92) { throw "Choose a different parent folder" }
    git clone --depth 1 --filter=blob:none --sparse --branch main https://github.com/gaurav-yadav/tejas-astra.git tejas-art-v92
    if ($LASTEXITCODE -ne 0) { throw "Clone failed" }
    Set-Location -LiteralPath .\tejas-art-v92 -ErrorAction Stop
    $paths = git show HEAD:production/flight/visual/cockpit-29/art-files.txt
    if ($LASTEXITCODE -ne 0 -or !$paths) { throw "Check the revision and file list" }
    $paths | git sparse-checkout set --no-cone --stdin
    if ($LASTEXITCODE -ne 0) { throw "Cannot select the V92 files" }
    git status --short --branch
}
```

For a **V86 cone-mode checkout** already updated to the accepted main with the [V86 art folders](../cockpit-17/WINDOWS.md#before-opening-the-source), add the six new evidence directories. This includes their galleries. A cone checkout containing the aircraft directory also includes older aircraft files.

```powershell
git sparse-checkout add production/evidence/cockpit-19 production/evidence/cockpit-21 production/evidence/cockpit-23 production/evidence/cockpit-25 production/evidence/cockpit-27 production/evidence/cockpit-29
```

### Optional images for a sparse checkout

Use this only with the new **non-cone** selection above, on a revision containing the V92 galleries. The [review list](view-files.txt) adds the V92 evidence folder, 67 images from earlier studies and all five R3 cockpit captures with their notes. It covers the images used by all three V92 pages. Use the full checkout for historical pages, source comparisons and earlier evidence.

```powershell
& {
    $views = Get-Content -LiteralPath 'production/flight/visual/cockpit-29/view-files.txt' -ErrorAction Stop
    $views | git sparse-checkout add --stdin
    if ($LASTEXITCODE -ne 0) { throw "Check the local V92 review selection" }
    Start-Process -FilePath (Resolve-Path -LiteralPath 'production/evidence/cockpit-29/inspection.html').Path
}
```

Open **Move the throttle** to compare both angles at nine positions. **V91 vs V92** opens the last edit in isolation. For a comparison with the original [R3 framing](../../../evidence/dcs-v80-phase7-r3/cockpit/05-stick.jpg), select a seated daylight view and choose **Compare with DCS R3**.

### Verify the copy

Run PowerShell from the project root with [existing Python 3](../../WINDOWS.md). For Blender use a build with embedded Python 3.12 or later on Windows, NumPy and OpenImageIO. The [extractor](../cockpit-09/transfer.py) checks mount points and hashes files inside Blender. Mac used Blender 5.1.1. If needed, replace `py -3` with `& 'full path to python.exe'` for the separate command line checks.

The [starter](../../windows/start.py) checks V80 and the exact bytes and file list of the archived Phase 3 Lua module. Added files or changed line endings can fail that check. Preserve your current work and retry with the fresh sibling checkout above if the archive differs. R3 needs its own check.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $art = 'production/art/Tejas-Mk1/Tejas-Mk1-V92.blend'
    $proof = 'production/evidence/cockpit-29'
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $art).Hash
    if ($hash -ne 'e51912b08597b75c39e12c7ddcf3dbf69ee38bb29751d6dcd543c53e1ba71982') { throw "Wrong V92 aircraft" }
    foreach ($file in 'manifest.json','motion.json') {
        $record = Get-Content -Raw -Encoding UTF8 -LiteralPath "$proof/$file" | ConvertFrom-Json
        if ($hash -ne $record.aircraft_sha256) { throw "V92 mismatch in $file" }
    }
    py -3 -B production/check.py --gate 5
    if ($LASTEXITCODE -ne 0) { throw "Check the production record" }
    py -3 -B production/flight/windows/start.py
    if ($LASTEXITCODE -ne 0) { throw "Check V80 and the archived Lua files" }
    $blender = Read-Host 'Full path to the installed blender.exe without quotes'
    if (-not (Test-Path -LiteralPath $blender -PathType Leaf)) { throw "Check the Blender path" }
    & $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P 'production/flight/visual/cockpit-29/transfer_deck.py'
    if ($LASTEXITCODE -ne 0) { throw "Check the V92 extraction" }
    $out = 'build/Tejas-Mk1-V92'
    $parts = @(Import-Csv -Encoding UTF8 -LiteralPath "$out/controls.csv")
    $maps = @(Get-ChildItem -LiteralPath "$out/Textures" -File -Filter '*.png')
    if ($parts.Count -ne 50 -or $maps.Count -ne 10) { throw "Check the V92 inventory" }
    py -3 -B production/flight/visual/cockpit-29/check_sheets.py "$out/Textures"
    if ($LASTEXITCODE -ne 0) { throw "Check the ten V92 texture inputs" }
    $parts | Group-Object motion_group | Format-Table Count,Name
}
```

Expect `Verified separate canopy SM_TJ_In_ArchFixings CTRL_TJ_Canopy`, then `Created` or `Verified`. A repeat compares every byte. Preserve a divergent folder separately before retrying.

## Coming directly from V86

Take the full V92 aircraft and the ten V92 images together. A comparison of the [V86](../../../evidence/cockpit-17/manifest.json) and [V92](../../../evidence/cockpit-29/manifest.json) versions finds **twelve changed meshes**. Eight rows change in `controls.csv`. Four other changes would be easy to miss.

| Comparison | What to bring across |
| --- | --- |
| Eight changed rows | Both `RailInsert`, both `SidePanel`, both `Footwell`, `AftBank_R` and `LapTab_L`, all with the `SM_TJ_In_` prefix. Preserve the V92 left fitting and right paddle UVs even though those two final edits have no effect on counts. |
| Three unchanged rows | The fixed boot `SM_TJ_In_Boot`, right seat pad `SM_TJ_Bolster_R` and binding `SM_TJ_In_SideHem_R` have new shapes with the same topology. |
| Outside the CSV | The [canopy fitting](../cockpit-25/WINDOWS.md) `SM_TJ_In_ArchFixings` follows the canopy. Preserve its three object-linked materials and modifier order. It has no UV layer. |

Five sheets differ from V86. Take `tj_c08_controls`, `tj_c08_rm`, `tj_c08_height`, `tj_c09_seat` and `tj_c09_surface` from the new extraction to retain the pedal, heel and cushion finish along with the console changes. The C08 light mask and all C10 and C11 sheets match V86. Keep the [C23 layout](../cockpit-23/controls_uv.json) and [C30 extension](../cockpit-30/tips.py) together.

The CSV source triangle count increases from 164,460 to 175,230. The evaluated canopy fitting goes from 3,588 to 7,670. Those two changes explain the increase of 14,852 in the scene mesh sum. These counts say nothing about DCS frame time.

## Compare V91 and V92

**The Mac `controls.csv` files match byte for byte.** Their 50 rows cover 175,230 source triangles across 44 fixed meshes, five centre grip pieces and one power grip. Take both changed `UV_C08` meshes from the full V92.

| Fixed object | What to inspect |
| --- | --- |
| `SM_TJ_In_SidePanel_L` · 11,108 triangles | The upright bends forward and its shorter end clears the stationary keys. Check L and DAY in `mouldHi` and `trackL`, L and C at half travel (`mid`), then idle and full. At half travel the grip still hides DAY. |
| `SM_TJ_In_AftBank_R` · 8,752 triangles | Two faces per paddle have new UVs. Count the nine shorter, darker marks in `tips`. Use `glints` for the ends and `shadowR` for the bank from above. In `glints`, five stripes are clear, a sixth shows only its upper end and three marks are hidden. Keep top indices and coloured collars. The face marks should never glow. |

Across **13 left views** in the manifest’s `keys.views`, the upright cleared 641 samples and blocks none of the 9,213 tested. The grip still masks 305. Check lettering separately. Twelve poses use `cockpit-19/captures.json` and `trackL` uses `cockpit-17/captures.json`.

Use all ten V92 PNGs together. Three retain their names but change in one 144 × 144 patch each — `tj_c08_controls.png` (`f214fb8e`), `tj_c08_rm.png` (`c0d7c29d`) and `tj_c08_height.png` (`fd2f63e3`). The extractor checks full hashes against `maps`. The mask `tj_c08_light.png` and six C09–C11 sheets match V91. On [C09–C11 surface maps](../cockpit-12/WINDOWS.md#transfer-the-right-surfaces) red encodes height. Keep it out of the occlusion channel. C08 stores height in a separate file. Its `rm` sheet has white in the red channel on the allocated patches and black in unused space.

### Check the copied images before conversion

A [clean R3 build](../../windows/phase7/README.md#lessons-for-the-next-build) exposed a missing texture directory. When staging V92 for conversion, repeat the [ten-image check](check_sheets.py) on **the copy you will import**. It reads the unmodified PNGs next to any other artwork. It does not write to the folder.

```powershell
$staged = Read-Host 'Folder containing the ten original V92 PNG copies'
py -3 -B production/flight/visual/cockpit-29/check_sheets.py "$staged"
if ($LASTEXITCODE -ne 0) { throw "Resolve missing or older V92 images before conversion" }
```

Pair these images with the V92 geometry and UVs. The hashes cannot establish which faces use a texture or confirm converted maps, an EDM, a livery override or the rendered result. Keep the R3 package intact.

## Keep the full aircraft

- **Outside the CSV** keep the [C25 arch](../cockpit-25/WINDOWS.md) `SM_TJ_In_ArchFixings` under `CTRL_TJ_Canopy` with object-linked slots in order, Bevel then Weighted Normal. Retain the C09 seat curves `SM_TJ_Lining2_L` and `SM_TJ_Lining2_R` with their parents, materials and 0.65 middle radius multiplier. Preserve all six display surfaces and the HUD.
- For parts prefixed `SM_TJ_In_`, keep `BootBand` with the centre grip, `Boot` fixed and `PowerGrip` separate from its fixed guide in `AftBank_L`.

## Compare with the game

Use the [session card](../../../../WINDOWS_START.md) for the stock check and fresh R3 captures. R3 uses installed Su-25T input and radio references. Preserve its textures, live displays and scripts. The [R3 stick names](../../windows/phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/flight_data.lua) cross over — `getStickRollPosition` supplies pitch (601), `getStickPitchPosition` roll (602). Throttle uses 603. The checkout supplies compiled shapes. Locate the editable conversion scene on Windows for later work on a separate copy.

Match the [five R3 shots](../../../evidence/dcs-v80-phase7-r3/README.md) in `production/evidence/dcs-v80-phase7-r3/cockpit/` by eye, field of view and screen corners at 3440 × 1440. Start with `02-left.jpg` and `03-right.jpg`, then `01-forward.jpg`, `04-instruments.jpg` and `05-stick.jpg` (`lap`).

The five views alone miss the earlier key obstruction. Take additional images looking down the slot (`mid`), over the grip (`mouldHi`) and along the seat (`trackL`). Compare at matched grip positions. Capture the right paddles up close in daylight and at night, then look at the same marks from the seat. Keep the labels and tip highlights separate. The original R3 [capture notes](../../../evidence/dcs-v80-phase7-r3/README.md#capture-notes) describe a temporary camera driver. Do not assume the distributed player build includes it.

For the two-camera throttle comparison use `cockpit-29/travel.html` with both `frames` and `travel`. **Focus on keys** enlarges each camera’s view at the same position.

For the 39-view `inspection.html`, include `cockpit-29` with its `frames` and `inspection` images plus `frames` in `cockpit-17`, `cockpit-19`, `cockpit-21`, `cockpit-23`, `cockpit-25` and `cockpit-27`. Use the full checkout for the capture verification scripts.

For the [V92 viewer](../../../evidence/cockpit-29/review.html#lap/day/game), include the whole `cockpit-29` evidence folder. **Before** also needs the 25 shared views from `cockpit-27/frames`. **Phase 7** needs `cockpit-08/frames`. **R3** needs the simulator screenshots above. For a future candidate, repeat day and night with matched grip poses and both canopy states. Record clipping, legibility, reload, LOD changes, frame times and logs separately for viewer and simulator.
