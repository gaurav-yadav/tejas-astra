# Windows · V91 footwells and right seat

Keep [V80 Phase 7 R3](../../windows/phase7/README.md) intact as the playable control. **V91 remains an art study pending correction.** The inherited left upright still hides keys at some angles. Compare the [high view](../../../evidence/cockpit-19/review.html#mouldHi/day/split) with the [clearer angle](../../../evidence/cockpit-19/review.html#runL/day/after) in the V87 review. This offline check installs nothing and produces no EDM. V91 remains untested in ModelViewer and DCS.

## Check the source

Use the [C25 checkout list](../cockpit-25/WINDOWS.md#check-the-source) plus `production/evidence/cockpit-27`. [C27](sight.py) and [C28](../cockpit-28/pad_edges.py) share that evidence folder. Wait for the complete V91 aircraft, `manifest.json` and `motion.json` from the same revision. The [extractor](transfer_sight.py) checks the [V90 parent](../../../evidence/cockpit-25/manifest.json) and opens V91 itself.

Run in PowerShell from the project root with [existing Python 3](../../WINDOWS.md#using-an-existing-python-executable) and Blender. The starter checks V80 and the archived source separately from R3.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $art = 'production/art/Tejas-Mk1/Tejas-Mk1-V91.blend'
    $proof = 'production/evidence/cockpit-27'
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $art).Hash
    foreach ($file in 'manifest.json','motion.json') {
        $record = Get-Content -Raw -Encoding UTF8 -LiteralPath "$proof/$file" | ConvertFrom-Json
        if ($hash -ne $record.aircraft_sha256) { throw "V91 mismatch in $file" }
    }
    py -3 -B production/check.py
    if ($LASTEXITCODE -ne 0) { throw "Check the production record" }
    py -3 -B production/flight/windows/start.py
    if ($LASTEXITCODE -ne 0) { throw "Check the V80 baseline" }
    $blender = Read-Host 'Full path to the installed blender.exe without quotes'
    if (-not (Test-Path -LiteralPath $blender -PathType Leaf)) { throw "Check the Blender path" }
    & $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-27/transfer_sight.py
    if ($LASTEXITCODE -ne 0) { throw "Check the V91 extraction" }
    $out = 'build/Tejas-Mk1-V91'
    $parts = @(Import-Csv -Encoding UTF8 -LiteralPath "$out/controls.csv")
    $maps = @(Get-ChildItem -LiteralPath "$out/Textures" -File -Filter '*.png')
    if ($parts.Count -ne 50 -or $maps.Count -ne 10) { throw "Check the V91 inventory" }
    $parts | Group-Object motion_group | Format-Table Count,Name
}
```

Expect `Verified separate canopy SM_TJ_In_ArchFixings CTRL_TJ_Canopy`, then `Created` or `Verified`. A repeat compares every output byte. Preserve any divergent folder separately before retrying.

## Compare with V90

Expect 50 mesh rows in `controls.csv` — 44 fixed, five centre grip and one power grip, totalling 175,230 source triangles. The extractor checks that all ten [C08–C11 maps](../cockpit-12/WINDOWS.md#transfer-the-right-surfaces) match V90 byte for byte. Only four fixed meshes change. The two seat rows keep their counts, so check their shape in the full V91 aircraft.

| Object | UV set | V90 triangles | V91 triangles |
| --- | --- | ---: | ---: |
| `SM_TJ_In_Footwell_L` | `UV_C08` | 2,688 | 2,864 |
| `SM_TJ_In_Footwell_R` | `UV_C08` | 2,688 | 2,864 |
| `SM_TJ_Bolster_R` | `UV_C09` | 7,008 | 7,008 |
| `SM_TJ_In_SideHem_R` | `UV_C09` | 2,204 | 2,204 |

Outside the CSV, keep the [V90 arch](../cockpit-25/WINDOWS.md#inspect-the-moving-trim) under `CTRL_TJ_Canopy` and the seat curves `SM_TJ_Lining2_L` and `SM_TJ_Lining2_R` with their 0.65 middle radius multiplier. Preserve the six displays and HUD separately.

Once the [V90 and V91 pairs](../../../evidence/cockpit-27/review.html#lap/day/split) are available, compare each pair at the same eye position and field of view. Use the [R3 look-down and right views](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat) for context.

1. **Both footwells.** Compare [daylight](../../../evidence/cockpit-27/review.html#feet/day/split) and [grazing light](../../../evidence/cockpit-27/review.html#feet/rake/split), then inspect the [left](../../../evidence/cockpit-27/review.html#hoodL/day/two) and [right](../../../evidence/cockpit-27/review.html#hoodR/day/two) folds. Look for a broad, dark shoulder above each short outer highlight. Both tread faces and highlights should remain distinct.
2. **Right seat edge.** Compare the [dial sightlines](dial_view.py) in `lap`, `right`, `starboardBank` and `seatGuide` by day. The three seated views share a single eye. Expect more of the large centre dial and a sliver of the outer dial. The inner cap stays hidden from that eye. The high open view is a second viewpoint. Check that the switches and tray stay in place. Check the dial rims [by day](../../../evidence/cockpit-27/review.html#rimCheck/day/split) and [at night](../../../evidence/cockpit-27/review.html#rimCheck/night/split), then inspect the [crown](../../../evidence/cockpit-27/review.html#form/day/two) and [binding](../../../evidence/cockpit-27/review.html#edge/day/two) for gaps or cords cutting through the hem.
