# Windows · Verify the V88 art source

[Start on Windows](../../../../WINDOWS_START.md) · [Installed R3 case](../../windows/phase7/README.md) · [Art study](../../../evidence/cockpit-21/README.md) · [Source](README.md)

The last demonstrated game build is **V80 Phase 7 R3**. Keep it unchanged. The following check extracts a small part inventory and ten art maps from a full V88 without installing anything. It does not generate an EDM.

**Use the full V88 file, including its two tapered seat curves inherited from V86, and the 50 rows and ten maps extracted from V88 for this conversion.** Links to earlier versions below explain UV channels and motion names only. Their part lists and textures belong to those older releases.

## Before opening the source

Start at the repository root in PowerShell. A full checkout already has the inputs. For a [sparse checkout in cone mode](../../WINDOWS.md#fresh-checkout), include the art, source and historical receipts. The earlier pilot study depends on the cockpit-07 inventory. The V85 study still contains the tray defect. Use Blender directly to open V88. No repacking command is required on Windows.

```powershell
git sparse-checkout add production/art/Tejas-Mk1 production/flight production/evidence/cockpit-07 production/evidence/cockpit-08 production/evidence/cockpit-09 production/evidence/cockpit-10 production/evidence/cockpit-12 production/evidence/cockpit-14 production/evidence/cockpit-17 production/evidence/cockpit-19 production/evidence/cockpit-21 production/evidence/dcs-v80-phase7-r3
```

The starter checks the V80 source and nine archived Mac Lua files. Verify R3 separately using the [R3 package guide](../../windows/phase7/README.md) and the [runway and airborne evidence](../../../evidence/dcs-v80-phase7-r3/README.md#runway-07).

Set `$blender` to the installed Blender executable. Mac used 5.1.1. See the [Python note](../../WINDOWS.md#using-an-existing-python-executable) if `py` is unavailable.

```powershell
$art = "production/art/Tejas-Mk1/Tejas-Mk1-V88.blend"
$proof = Get-Content -Raw -Encoding UTF8 production/evidence/cockpit-21/manifest.json | ConvertFrom-Json
if ((Get-FileHash -Algorithm SHA256 $art).Hash -ne $proof.aircraft_sha256) {
    throw "Check the V88 branch and file"
}
py -3 -B production/check.py
if ($LASTEXITCODE -ne 0) { throw "Check the production record" }
py -3 -B production/flight/windows/start.py
if ($LASTEXITCODE -ne 0) { throw "Check V80 and the archived Mac Lua files" }
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-21/transfer_seat.py
if ($LASTEXITCODE -ne 0) { throw "Check V88 extraction" }
$root = "build/Tejas-Mk1-V88"
$parts = Import-Csv -Encoding UTF8 "$root/controls.csv"
if ($parts.Count -ne 50) { throw "Unexpected part count" }
$groups = $parts | Group-Object motion_group -AsHashTable -AsString
if ($groups["fixed"].Count -ne 44 -or $groups["power grip"].Count -ne 1 -or
    $groups["centre grip"].Count -ne 5) { throw "Check the motion groups" }
foreach ($entry in $proof.parts.PSObject.Properties) {
    $row = @($parts | Where-Object { $_.object -ceq $entry.Name })
    if ($row.Count -ne 1 -or $row[0].motion_group -ne "fixed" -or
        $row[0].uv -ne "UV_C09" -or [int]$row[0].triangles -ne $entry.Value.triangles) {
        throw "Check the details on $($entry.Name)"
    }
}
$maps = foreach ($group in $proof.maps.PSObject.Properties) {
    foreach ($item in $group.Value.PSObject.Properties) {
        $png = Join-Path "$root/Textures" ($item.Name + ".png")
        if ((Get-FileHash -Algorithm SHA256 -LiteralPath $png).Hash -ne $item.Value) {
            throw "Check $png"
        }
        $item.Name
    }
}
if ($maps.Count -ne 10) { throw "Unexpected sheet count" }
```

[Extraction](transfer_seat.py) reopens the published model with scripts and UI loading off. A repeat run verifies the extracted files. Preserve divergent copies before retrying. Expect **44 fixed parts, five pieces on the centre grip and one power grip**. These are the revised components only.

## Avoid a silent texture mismatch

Use the complete V88 set. Relative to V87, **four files changed under their existing names**. These are `tj_c08_controls`, `tj_c08_rm`, `tj_c09_seat` and `tj_c09_surface`. Loading older sheets loses the footwell wear or the cushion finish. The C08 height and light sheets and the C10–11 sheets retain their V87 hashes.

**Two curves sit outside the CSV.** Keep both `SM_TJ_Lining2_L` and `SM_TJ_Lining2_R` from the complete V88. Compare their evaluated appearance before any conversion to mesh. Their middle control points use a radius multiplier of 0.65. Keep the original material, parent and side. The inventory of 50 revised meshes does not replace the rest of the cockpit.

Follow the [four UV families and channel conventions](../cockpit-12/WINDOWS.md#transfer-the-right-surfaces). The red channel of the C09–11 surface sheets is height. Use the exporter's material requirements for normal maps and occlusion. Do not pass height directly to an occlusion channel. Shared swatches need unique UVs for a unique occlusion bake. Preserve the existing game textures, six display surfaces and HUD separately.

## First Windows evidence

1. Reopen the [R3 reference](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat). Record simulator and exporter versions, current eye and field of view. Capture a fresh R3 frame before changing sources. Locate the editable Windows conversion scene. The repository contains the compiled R3 shapes.
2. Check the pilot-left folded strap from both edges and the seated view. Preserve the C09 UVs of the complete lap tab and boot. The moving collar and the fixed gaiter are separate meshes. Inspect the softer cushion seams and the different toe and heel finishes at several light angles. Compare at the five seated angles before using close-ups.
3. Test the moving grip at both ends and halfway along the fixed rail. Check the centre grip against the boot through travel, then both canopy positions. Separate the [motion groups](../cockpit-09/WINDOWS.md#prove-the-smallest-useful-change-first). Keep the pads and deck fixed.
4. Repeat the five game views at day and night. Record the active texture paths, display alignment, controls, reload, LOD changes, frame times and runtime log. Verify actual hardware inputs and a pilot-flown circuit separately. A passing Mac replay only establishes the art preview.

The [Mac replay](README.md#repeat-the-saved-file-checks) reads a 1,598-byte ASCII trace with 34 LF-terminated lines including the header, no BOM and six decimals. Its SHA-256 is `7912e697450ff38980a2b04a62553a970d2bda9f70dea946bdee7aa54b8b30b3`. The extraction above does not require Lua or that trace.
