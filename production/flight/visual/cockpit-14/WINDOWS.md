# Windows · Verify the V85 art source

[Start on Windows](../../../../WINDOWS_START.md) · [Installed R3 case](../../windows/phase7/README.md) · [Art study](../../../evidence/cockpit-14/README.md) · [Source](README.md)

The last demonstrated game build is **V80 Phase 7 R3**. Keep it unchanged. The following check extracts a small part inventory and ten art maps from a full V85 without installing anything. It does not generate an EDM.

**Use the 50 rows and ten maps extracted from V85 for this conversion.** Links to earlier versions below explain UV channels and motion names only. Their part lists and textures belong to those older releases.

## Before opening the source

Start at the repository root in PowerShell. A full checkout already has the inputs. For a [sparse checkout in cone mode](../../WINDOWS.md#fresh-checkout), include the art, source and historical receipts. The published local pilot study depends on the cockpit-07 inventory too.

```powershell
git sparse-checkout add production/art/Tejas-Mk1 production/flight production/evidence/cockpit-07 production/evidence/cockpit-08 production/evidence/cockpit-09 production/evidence/cockpit-10 production/evidence/cockpit-12 production/evidence/cockpit-14 production/evidence/dcs-v80-phase7-r3
```

The starter checks the V80 source and nine archived Mac Lua files. Verify R3 separately using the [R3 package guide](../../windows/phase7/README.md) and the [runway and airborne evidence](../../../../WINDOWS_START.md).

Set `$blender` to the installed Blender executable. Mac used 5.1.1. See the [Python note](../../WINDOWS.md#using-an-existing-python-executable) if `py` is unavailable.

```powershell
$art = "production/art/Tejas-Mk1/Tejas-Mk1-V85.blend"
$proof = Get-Content -Raw -Encoding UTF8 production/evidence/cockpit-14/manifest.json | ConvertFrom-Json
if ((Get-FileHash -Algorithm SHA256 $art).Hash -ne $proof.aircraft_sha256) {
    throw "Check the V85 branch and file"
}
py -3 -B production/check.py
if ($LASTEXITCODE -ne 0) { throw "Check the production record" }
py -3 -B production/flight/windows/start.py
if ($LASTEXITCODE -ne 0) { throw "Check V80 and the archived Mac Lua files" }
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-14/transfer_station.py
if ($LASTEXITCODE -ne 0) { throw "Check V85 extraction" }
$root = "build/Tejas-Mk1-V85"
$parts = Import-Csv -Encoding UTF8 "$root/controls.csv"
if ($parts.Count -ne 50) { throw "Unexpected part count" }
$parts | Group-Object motion_group | Format-Table Count,Name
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

[Extraction](transfer_station.py) reopens the published model with scripts and UI loading off. A repeat run verifies the extracted files. Preserve divergent copies before retrying. Expect **44 fixed parts, five pieces on the centre grip and one power grip**. These are the revised components only.

## Avoid a silent texture mismatch

Five files have **the same names and new content** relative to V84. Replace `tj_c08_controls`, `tj_c08_height`, `tj_c08_rm`, `tj_c09_seat` and `tj_c09_surface` together. Use the V85 directory for all ten. Missing updates can leave blank dial faces or different seat wear. C08 light, C10 and C11 images match V84.

Follow the [four UV families and channel conventions](../cockpit-12/WINDOWS.md#transfer-the-right-surfaces). The red channel of the C09–11 surface sheets is height. Use the exporter's material requirements for normal maps and occlusion. Do not pass height directly to an occlusion channel. Shared swatches need unique UVs for a unique occlusion bake. Preserve the existing game textures, six display surfaces and HUD separately.

## First Windows evidence

1. Reopen the [R3 reference](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat). Record simulator and exporter versions, current eye and field of view. Capture a fresh R3 frame before changing sources. Locate the editable Windows conversion scene. The repository contains the compiled R3 shapes.
2. In a separate working copy, check one fixed pad, the right-hand plate and a printed dial against the Mac views. Inspect scale, handedness, rocker visibility, printed indices and colour space. The upper edge of the right insert has moved down. The new painted marks have no assumed light or input bindings.
3. Test the moving grip at both ends and halfway along the fixed rail. Check the centre grip against the boot through travel, then both canopy positions. Separate the [motion groups](../cockpit-09/WINDOWS.md#prove-the-smallest-useful-change-first). Keep the pads and deck fixed.
4. Repeat the five game views at day and night. Record the active texture paths, display alignment, controls, reload, LOD changes, frame times and runtime log. Verify actual hardware inputs and a pilot-flown circuit separately. A passing Mac replay only establishes the art preview.

The [Mac replay](README.md#recheck-the-published-file) reads a 1,598-byte ASCII trace with 34 LF-terminated lines including the header, no BOM and six decimals. Its SHA-256 is `7912e697450ff38980a2b04a62553a970d2bda9f70dea946bdee7aa54b8b30b3`. The extraction above does not require Lua or that trace.
