# V94 on Windows · Moving leading-edge slats

**For Blender, open [Tejas-Mk1-V94.blend](../../../art/Tejas-Mk1/Tejas-Mk1-V94.blend).** It is the entire aircraft, including the V93 pilot station. Blender 5.1.1 on the Mac reopened it with 118 packed images and no linked libraries. The source and the DCS installation are separate. Keep [V80 Phase 7 R3](../../windows/phase7/README.md) for the player test.

[Windows start](../../../../WINDOWS_START.md) · [V94 motion views](../../../evidence/wing-94/README.md) · [File identity](../../../evidence/wing-94/manifest.json) · [V93 cockpit details](../cockpit-31/WINDOWS.md#preserve-the-complete-cockpit)

## Inspect the model

1. Open the file in Blender. It starts at frame 1 in the V93 pilot view. In the scene camera picker select **V94 • Wings** for the complete aircraft or **V94 • Left wing** and **V94 • Right wing** for the panels. Use View → Cameras → Active Camera if needed. Return to **Review • Eye** for the cockpit. The text block **V94 • Moving slats** also lists the cameras and frames.
2. Compare 349 closed, 361 halfway, 373 open, 397 open, 421 open, 433 halfway and 445 seated again. Scrub in reverse. Watch the inboard step, both cross joints, the metal behind the panels and the ends next to the tip lights. All three printed faces move on each wing. The lights and the recesses stay on the fixed wing.
3. At 373, 397 and 421 the leading edges hold the same pose while the four rear elevons change. Also inspect 145 and 217 during the departure display, 541 with the gear returning, 601 with both brakes raised and 673 parked. These are Blender presentation poses. Travel, sequencing, wear and concealed shapes are estimates. There is no flight-control schedule in this artwork.

## Choose the right checkout

A single verified V94 file suffices for viewing. For extraction, use a checkout containing this revision. A checkout missing V94 cannot run these checks. From a clean existing non-cone sparse selection, use the following in PowerShell. Leave files with local changes alone. A complete checkout can skip this block.

```powershell
& {
    $list = git show HEAD:production/flight/visual/wing-94/art-files.txt
    if ($LASTEXITCODE -ne 0 -or !$list) { throw 'This revision does not include V94' }
    $list | git sparse-checkout add --stdin
    if ($LASTEXITCODE -ne 0) { throw 'Check the art selection' }
    git status --short --branch
}
```

In a fresh sparse checkout containing this revision use `git sparse-checkout set --no-cone --stdin` in place of `add --stdin`. For a new checkout only, adapt the [clone instructions](../cockpit-31/WINDOWS.md#choose-the-right-checkout) to the [V94 list](art-files.txt). Check that the selected branch actually includes V94 first. V80 and V93 are included for comparison and source validation. No intermediate aircraft assembly is necessary. The smaller [flight selection](../../WINDOWS.md#fresh-checkout) by itself omits both recent Blender files.

## Verify the copy

Run from the project root. The first block works with the aircraft alone when saved at its repository path. Compare with the [manifest](../../../evidence/wing-94/manifest.json). Keep the original intact and work on a disposable copy.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $file = 'production/art/Tejas-Mk1/Tejas-Mk1-V94.blend'
    $sha = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
    if ($sha -ne 'faf13d6bf7a7de24cdeecc5b33e1c77426d61d7ed859ba099365bc95900dfa30') { throw 'Unexpected V94 file' }
    $sha
}
```

For the artwork inventory use the installed Blender with the same [Python and image support](../cockpit-29/WINDOWS.md#verify-the-copy) as V93. Use the full or V94 art selection. This reads the Blender original, writes only to a local build folder, and refuses changed output on repeat. No game installation is needed.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    py -3 -B production/check.py --gate 5
    if ($LASTEXITCODE -ne 0) { throw 'Check production records' }
    py -3 -B production/flight/windows/start.py
    if ($LASTEXITCODE -ne 0) { throw 'Check V80 and archived source' }
    $exe = Read-Host 'Full path to installed blender.exe without quotes'
    if (!(Test-Path -LiteralPath $exe -PathType Leaf)) { throw 'Check Blender path' }
    & $exe --background --factory-startup --disable-autoexec --python-exit-code 1 -P 'production/flight/visual/wing-94/transfer_wing.py'
    if ($LASTEXITCODE -ne 0) { throw 'V94 extraction did not pass' }
    $out = 'build/Tejas-Mk1-V94'
    $rows = @(Import-Csv -LiteralPath "$out/controls.csv" -Encoding UTF8)
    if ($rows.Count -ne 50) { throw 'Check cockpit UV inventory' }
    py -3 -B production/flight/visual/cockpit-29/check_sheets.py "$out/Textures"
    if ($LASTEXITCODE -ne 0) { throw 'Check ten original sheets' }
    $rows | Group-Object motion_group | Format-Table Count,Name
}
```

A clean run should report six slats, two controls, both fixed coves and the separate canopy. The inherited sheet checker reports V92 because the source art is unchanged. The [extractor](transfer_wing.py) checks the pinned V93 and V94 hashes, both slat controls, six child meshes, fixed returns, packed image count and inherited cockpit checks. The CSV still inventories **50 cockpit UV surfaces**. The ten PNGs are the unchanged V92/V93 cockpit set. Keep the fixed sill ends, moving canopy arch, displays and the new wing meshes outside this list. The extractor does not bake the exterior, create an EDM or test DCS.

## Conversion checklist

- Work on a separate editable copy after the [stock and R3 control](../../../../WINDOWS_START.md#start-with-dcs-alone). Keep R3, its controls and game settings intact. The Blender model alone cannot update the installed aircraft.
- Preserve `TJ • Root` → `FRAME_TJ_Slats_L` → `CTRL_TJ_Slats_L` and the corresponding `_R` chain. Each group carries `SM_TJ_SlatInner`, `SM_TJ_SlatMiddle` and `SM_TJ_SlatOuter` with its side suffix. Preserve both local X translation and rotation, the mirrored frame orientation and child inverse transforms. Rotation alone can clip a tip. Both sides use the same rotation sign in their authored frames. Local slide signs differ.
- Keep the eight UV sets, moving NO STEP prints, fixed `SM_TJ_Wing_L/R` recesses and object-linked wing paint. Match the procedural `M_TJ_W94_Rub` sheen in the target material. Six recessed details per side belong to the fixed lining. The old `LeadingJoint1`, `LeadingJoint15`, `LeadingBreak16` and `LeadingBreak24` curves on each wing were retired. Check for duplicates when converting an older exterior. Omit the review cameras and studio.
- For long Cycles renders, watch the small left inlet behind the wing root. In one Mac run it turned black after 60 consecutive renders. The same frames rendered correctly after reopening the file. [Render the clip in two batches](README.md#re-render-the-saved-views) if needed.
- The [R3 surface settings](../../windows/FLIGHT_MODEL.md) cover existing rear controls. **No DCS argument has been assigned to the slats.** Keep rear pitch and roll independent of this visual study. Verify the target mapping in the viewer before wiring a separate game test. Do not derive a schedule from gear position, a Blender frame or a single video angle.
- On the conversion copy inspect the three inherited zero-area triangles per fixed wing listed in the manifest before triangulation or cleanup. Their positions match V93. Protect the new moving seams. Capture both wings in the viewer and simulator at closed, intermediate and open positions, with the rear surfaces moving independently. Check reload, materials and each LOD. Record the build, revision and limitations. No Windows acceptance or P6 advance follows from a Blender check.
