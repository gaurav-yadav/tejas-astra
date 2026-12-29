# Windows · V89 floor and right console

Keep [V80 Phase 7 R3](../../windows/phase7/README.md) unchanged as the Windows control. Use the complete [V89 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V89.blend) (`2b778701`) built on [V88](../../../evidence/cockpit-21/manifest.json) (`de51a5a8`). This offline art check installs nothing and produces no EDM. V89 remains untested in DCS.

The [V87 upright](../../../evidence/cockpit-19/README.md#review-decision) still blocks two keys in the high and half-travel views. Keep this version for art comparison.

## Check the source

Start in PowerShell at the repository root. Run this first block only for an existing [cone-mode sparse checkout](../../WINDOWS.md#fresh-checkout). The `production/flight` tree includes `cockpit-23`, its [C08 UV layout](controls_uv.json) and the `cockpit-24` modules for the [tray](../cockpit-24/inner_flange.py) and [panel](../cockpit-24/face_divisions.py). Both stages share the [cockpit-23 manifest](../../../evidence/cockpit-23/manifest.json).

```powershell
$evidence = 'P1-r04','P2-r03','P3-r04','P4-r10','P5-r04','mk1-exterior/log',
    'mac-studio-05/final','mac-integration-03/review-12h','dcs-v80-phase7-r3',
    'cockpit-07','cockpit-08','cockpit-09','cockpit-10','cockpit-12',
    'cockpit-14','cockpit-17','cockpit-19','cockpit-21','cockpit-23'
$folders = $evidence | ForEach-Object { "production/evidence/$_" }
git sparse-checkout add production/art/Tejas-Mk1 production/flight @folders
if ($LASTEXITCODE -ne 0) { throw "Check the sparse selection" }
```

Use [existing Python 3](../../WINDOWS.md#using-an-existing-python-executable) and Blender. The Mac check used Blender 5.1.1. The starter checks the root V80 and archived Lua files separately from R3. The [extractor](transfer_relief.py) opens V89 itself and verifies its V88 parent through the manifests.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $art = 'production/art/Tejas-Mk1/Tejas-Mk1-V89.blend'
    if (-not (Test-Path -LiteralPath $art -PathType Leaf)) { throw "This checkout lacks $art" }
    $proof = Get-Content -Raw -Encoding UTF8 production/evidence/cockpit-23/manifest.json | ConvertFrom-Json
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $art).Hash -ne $proof.aircraft_sha256) {
        throw "Check the full V89 source against the manifest"
    }
    py -3 -B production/check.py
    if ($LASTEXITCODE -ne 0) { throw "Check the production record" }
    py -3 -B production/flight/windows/start.py
    if ($LASTEXITCODE -ne 0) { throw "Check the V80 baseline" }
    $blender = Read-Host 'Full path to the installed blender.exe without quotes'
    & $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-23/transfer_relief.py
    if ($LASTEXITCODE -ne 0) { throw "Check the V89 extraction" }
    $parts = Import-Csv -Encoding UTF8 build/Tejas-Mk1-V89/controls.csv
    $parts | Group-Object motion_group | Format-Table Count,Name
}
```

Expect `Created` or `Verified` for `build/Tejas-Mk1-V89`. The extractor checks the packed PNG hashes. A repeat run compares every output byte. Preserve any divergent folder separately before retrying.

## Compare with V88

The CSV covers 50 meshes, with 44 fixed, five on the centre grip and one power grip. Only these four **fixed** `UV_C08` rows change. The details are provisional artwork.

| Object | V88 triangles | V89 triangles | Visual check |
| --- | ---: | ---: | --- |
| `SM_TJ_In_Footwell_L` | 2,560 | 2,688 | Shallow joint and two heads between tread and heel |
| `SM_TJ_In_Footwell_R` | 2,560 | 2,688 | Mirrored joint and heads under grazing light |
| `SM_TJ_In_AftBank_R` | 8,236 | 8,752 | Folded tray edge stays distinct from the existing tab |
| `SM_TJ_In_SidePanel_R` | 8,932 | 9,624 | Recesses around INTEGRAL and LOCAL stay dark at night |

All ten PNGs in `Textures` match V88 byte for byte. Keep the V89 set together, including the V88 footwell wear and cushion finish. Use the [C08–C11 table](../cockpit-12/WINDOWS.md#transfer-the-right-surfaces) for channel meanings only. Red on the C09–C11 surface maps encodes height. Preserve the six display surfaces and HUD separately.

The CSV omits the tapered seat curves. Keep `SM_TJ_Lining2_L` and `SM_TJ_Lining2_R` from the full aircraft with their original parents, materials and middle point radius multiplier of 0.65. Keep `SM_TJ_In_Boot` fixed while `SM_TJ_In_BootBand` moves with the centre grip.

Match the [five R3 views](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat) by eye position and field of view. Start with [right console](../../../evidence/dcs-v80-phase7-r3/cockpit/03-right.jpg) and [look down](../../../evidence/dcs-v80-phase7-r3/cockpit/05-stick.jpg), then inspect the partly hidden floor up close. Record any future viewer and simulator checks separately.
