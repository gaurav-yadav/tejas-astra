# Windows · V90 right canopy lining

Keep [V80 Phase 7 R3](../../windows/phase7/README.md) unchanged as the game control. Use the [full V90 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V90.blend) (`31277237`), built on [V89](../../../evidence/cockpit-23/manifest.json) (`2b778701`). This offline art check installs nothing and produces no EDM. V90 remains untested in the viewer and DCS.

The [V87 upright](../../../evidence/cockpit-19/README.md#review-decision) still blocks two keys in the high and half-travel views. Keep this version for art comparison.

## Check the source

For a [sparse checkout](../../WINDOWS.md#fresh-checkout), keep `Tejas-Mk1.blend`, `production/check.py`, `production/COMPONENT_REGISTRY.json` and the folders below. The full `production/flight` tree includes the [C08 layout](../cockpit-23/controls_uv.json), [C25 arch](arch.py) and [C26 fitting](../cockpit-26/elbow.py). C25 and C26 share the [cockpit-25 manifest](../../../evidence/cockpit-25/manifest.json).

```text
production/art/Tejas-Mk1                  production/flight
production/evidence/P1-r04                production/evidence/P2-r03
production/evidence/P3-r04                production/evidence/P4-r10
production/evidence/P5-r04                production/evidence/mk1-exterior/log
production/evidence/mac-studio-05/final   production/evidence/mac-integration-03/review-12h
production/evidence/cockpit-07            production/evidence/dcs-v80-phase7-r3
production/evidence/cockpit-08            production/evidence/cockpit-09
production/evidence/cockpit-10            production/evidence/cockpit-12
production/evidence/cockpit-14            production/evidence/cockpit-17
production/evidence/cockpit-19            production/evidence/cockpit-21
production/evidence/cockpit-23            production/evidence/cockpit-25
```

Run in PowerShell from the project root with [existing Python 3](../../WINDOWS.md#using-an-existing-python-executable) and Blender. Mac used 5.1.1. The starter checks V80 and archived Lua separately from R3. The [extractor](transfer_arch.py) opens V90 itself.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $art = 'production/art/Tejas-Mk1/Tejas-Mk1-V90.blend'
    $proof = 'production/evidence/cockpit-25'
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $art).Hash
    foreach ($file in 'manifest.json','motion.json') {
        $record = Get-Content -Raw -Encoding UTF8 -LiteralPath "$proof/$file" | ConvertFrom-Json
        if ($hash -notlike '31277237*' -or $hash -ne $record.aircraft_sha256) { throw "V90 mismatch in $file" }
    }
    py -3 -B production/check.py
    if ($LASTEXITCODE -ne 0) { throw "Check the production record" }
    py -3 -B production/flight/windows/start.py
    if ($LASTEXITCODE -ne 0) { throw "Check the V80 baseline" }
    $blender = Read-Host 'Full path to the installed blender.exe without quotes'
    if (-not (Test-Path -LiteralPath $blender -PathType Leaf)) { throw "Check the Blender path" }
    & $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-25/transfer_arch.py
    if ($LASTEXITCODE -ne 0) { throw "Check the V90 extraction" }
    $out = 'build/Tejas-Mk1-V90'
    $parts = @(Import-Csv -Encoding UTF8 -LiteralPath "$out/controls.csv")
    $maps = @(Get-ChildItem -LiteralPath "$out/Textures" -File -Filter '*.png')
    if ($parts.Count -ne 50 -or $maps.Count -ne 10) { throw "Check the inherited inventory" }
    $parts | Group-Object motion_group | Format-Table Count,Name
}
```

Expect `Verified separate canopy SM_TJ_In_ArchFixings CTRL_TJ_Canopy`, then `Created` or `Verified`. A repeat checks every output byte. Preserve any divergent folder separately before retrying.

## Inspect the moving trim

The Mac extraction matched V89 byte for byte. The 50 [C08–C11](../cockpit-12/WINDOWS.md#transfer-the-right-surfaces) rows cover 44 fixed meshes, five centre grip pieces and one power grip. Their 174,878 source triangles and ten PNGs exclude the arch. Keep the seat curves, six displays and HUD from the full aircraft.

**Only the existing `SM_TJ_In_ArchFixings` mesh changed.** Take it directly from V90 under `CTRL_TJ_Canopy`. Keep its **object-linked** material slots in order from index 0 through 2 — `C06 • V03_Graphite`, `M_TJ_V32_InnerFixing`, `C06 • V03_Ash`. Preserve Bevel followed by Weighted Normal.

The raw V90 arch has 1,607 vertices, 1,215 faces and no UVs. Its 57 shells include 39 retained, 12 added below and six added above.

| Arch triangles only | V89 | V90 | Added |
| --- | ---: | ---: | ---: |
| Raw mesh | 1,092 | 2,986 | 1,894 |
| Evaluated with modifiers | 3,588 | 7,670 | 4,082 |

1. Match the eye and field of view in the [five R3 views](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat), starting with the bow and right rail. Compare V89 and V90 in daylight and at night. Look below the right mirror for the plate, curved stem and two bright heads on the shelf. Check the stepped channel between the centre and right mirrors for flicker or buried fasteners.
2. Follow the trim against the fixed sill at frames 1 (shut), 44 (opening), 73 (open), 126 (closing) and 145 (shut). Watch for drift from the liner or clipping. The Mac manifest records zero overlaps between the new trim and sampled fixed surroundings in 241 half-frame samples from 25 to 145. The [motion record](../../../evidence/cockpit-25/motion.json) covers 673 frames. The reference shows only the closed canopy, so the moving attachment remains provisional.

Only a later [A2/A3 camera comparison](arch_views.py) needs [`production/evidence/mac-visual-r32/captures.json`](../../../evidence/mac-visual-r32/captures.json). Record future viewer and simulator observations separately.
