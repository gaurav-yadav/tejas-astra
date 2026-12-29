# Windows · V82 pilot controls and seat

[Windows start](../../../../WINDOWS_START.md) · [R3 control case](../../windows/phase7/README.md) · [V82 evidence](../../../evidence/cockpit-09/README.md) · [Earlier C08 material guide](../cockpit-08/WINDOWS.md)

V82 is a complete Blender aircraft. R3 still supplies the playable module and the earlier cockpit EDM. Keep the working R3 player installation and test controls intact. Use a separate conversion copy and a separate test location for any new shape or texture.

## Add the source and evidence

For a [smaller checkout](../../WINDOWS.md#fresh-checkout) already using cone-mode sparse checkout, add these folders from the repository root. A full checkout already includes them.

```powershell
git sparse-checkout add production/art/Tejas-Mk1 production/flight production/evidence/cockpit-08 production/evidence/cockpit-09 production/evidence/dcs-v80-phase7-r3
```

This selection includes both complete Blender files, the original V81 controls, the V82 comparisons, the R3 captures and the transfer scripts. Reserve space for the checkout, the extracted maps and a separate conversion copy. The photos and videos used for research stay on the art machine.

## Identify the input

From the project root in PowerShell, with `$blender` pointing to the existing Blender executable, run the checks below. The Mac verified the source with Blender 5.1.1. If the Python launcher is absent use the [existing Python instructions](../../WINDOWS.md#using-an-existing-python-executable).

```powershell
$art = "production/art/Tejas-Mk1/Tejas-Mk1-V82.blend"
$receipt = Get-Content -Raw "production/evidence/cockpit-09/manifest.json" | ConvertFrom-Json
if ((Get-FileHash -Algorithm SHA256 $art).Hash -ne $receipt.aircraft_sha256) {
    throw "V82 differs from the reviewed aircraft"
}
py -3 -B production/check.py
if ($LASTEXITCODE -ne 0) { throw "Check production records" }
py -3 -B production/flight/windows/start.py
if ($LASTEXITCODE -ne 0) { throw "Check V80 and the archived Mac Lua files" }
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-09/transfer.py
if ($LASTEXITCODE -ne 0) { throw "Review V82 inventory error" }
$parts = Import-Csv -Encoding UTF8 build/Tejas-Mk1-V82/controls.csv
$parts | Group-Object motion_group | Format-Table Count,Name
```

The [offline inventory](transfer.py) validates the V81 and V82 aircraft hashes, part names, polygon and triangle counts, material assignments, active UV sets, movement groups and packed image bytes. It creates `build/Tejas-Mk1-V82/controls.csv` and six PNGs under `Textures/` in the same folder. A second run compares those files. A divergent or incomplete output raises an error so you can preserve the whole old folder before retrying. This subset supplements the existing cockpit textures.

## Keep the two material layouts distinct

| Mesh group | Texture | Interpretation in Blender |
| --- | --- | --- |
| 11 C08 parts, `UV_C08` | `tj_c08_controls.png` | sRGB colour, including lettering |
| C08 | `tj_c08_rm.png` | Linear. Red is constant white, green roughness, blue metallic |
| C08 | `tj_c08_height.png` | Linear scalar relief |
| C08 | `tj_c08_light.png` | Linear aperture mask for lighted legends |
| 22 C09 parts, `UV_C09` | `tj_c09_seat.png` | sRGB colour, including grip and fabric |
| C09 | `tj_c09_surface.png` | Linear. **Red is height**, green roughness, blue metallic |

The two red channels serve different purposes. Neither material supplies baked ambient occlusion or tangent-space normals. Keep the C09 height out of the target AO slot. Repack from the source channels according to the actual exporter template. Rebuild or bake the relief separately on an export copy, checking the normal direction under grazing light. Both sets reuse UV swatches. A unique surface bake would need a separate unwrap. Check pale text, lamp masks and roughness in day and night lighting before committing to a full conversion.

## Prove the smallest useful change first

1. Recover the original R3 cockpit conversion scene and exporter settings from the Windows work session if available. The checkout includes the compiled models and scripts. The successful editable conversion scene is missing. Confirm the exporter version, units, origin, material slots, display apertures and draw arguments on an unchanged control first.
2. Convert one still seat part and the five moving grip parts in a test shape. Inspect them in the viewer. Keep the upper face upright, smooth the rubber and cloth without blurring hard edges and compare a close shot and a normal pilot view. Look for missing textures, inside-out surfaces, flickering joins and duplicate old parts. Retain the six dynamic screen surfaces and HUD. The Blender displays are illustrative.
3. Use `controls.csv` to **replace** the 33 source objects if the conversion preserves their names. If it merged them, reconstruct the grouping on a copy and document the mapping. The expected groups are 27 fixed, five centre and one power. The five `SM_TJ_In_` objects `CentreGrip`, `GripCap`, `GripCrown`, `ThumbRest` and `BootBand` form one moving centre group. `Boot` and `GripPlinth` stay fixed. Keep `PowerGrip` separate from its fixed guide in `AftBank_L`. The two footwells remain static.
4. Inspect [mainpanel_init.lua](../../windows/phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/mainpanel_init.lua), [flight_data.lua](../../windows/phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/flight_data.lua) and [Views.lua](../../windows/phase7/Mods/aircraft/TejasV80/Views.lua). R3 uses 601 and 602 for the stick and 603 for the throttle. The Windows work recorded crossed getter names. Test pitch alone, roll alone, both diagonals, release, power increase and return independently of trim. Derive the signs and travel from the exported shape and actual inputs. Keep the working Lua unchanged until that evidence exists.
5. Repeat the [R3 seated views](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat) at 3440 × 1440 where possible. Match by MFD corners, eye offset, lens, trim and control position. Compare pilot centre, down limit, left and right, canopy open and shut, F1/F2 return, night lighting and reload. Check the web ends, round fitting on the pilot’s left, open tab on the right and grip outline against the V82 pictures. A hidden lap fitting at the normal eye is different from a missing mesh.
6. Archive before and after images, camera and exporter settings, source SHA, material mapping, viewer result, flight inputs and log. Recheck the [R3 deployment lessons](../../windows/phase7/README.md#lessons-for-the-next-build), including the original 40 PNGs and two models. Keep temporary drivers out of the player copy. A viewer check and the older scripted R3 landing leave pilot-flown takeoff, circuit, landing, reload and performance open for the new shape.

The Mac checks cover object bindings and sampled visual travel. They cannot establish the exported cockpit origin, DCS lighting, framerate, clickability, input direction or pilot-flown behaviour.
