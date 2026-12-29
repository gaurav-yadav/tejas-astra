# Windows · V83 cabin artwork

[Windows start](../../../../WINDOWS_START.md) · [R3 package](../../windows/phase7/README.md) · [Review](../../../evidence/cockpit-10/README.md) · [Local verification](README.md) · [Movement groups](../cockpit-09/WINDOWS.md#prove-the-smallest-useful-change-first)

V83 is one complete Blender aircraft with revised seat covers, strap ends and fixed sill liners. The playable control case is still V80 Phase 7 R3. Keep its working player installation, scripts, EDMs and original textures available for a direct comparison. Work on a separate conversion copy.

## Check the source

A full checkout has the required files. For an existing [small checkout](../../WINDOWS.md#fresh-checkout) in cone mode, add the artwork and earlier manifests once.

```powershell
git sparse-checkout add production/art/Tejas-Mk1 production/flight production/evidence/cockpit-08 production/evidence/cockpit-09 production/evidence/cockpit-10 production/evidence/dcs-v80-phase7-r3
```

Run from the repository root in PowerShell. Set `$blender` to your existing Blender executable. The Mac checks used Blender 5.1.1. If `py` is unavailable, follow the [Python note](../../WINDOWS.md#using-an-existing-python-executable).

```powershell
$art = "production/art/Tejas-Mk1/Tejas-Mk1-V83.blend"
$proof = Get-Content -Raw -Encoding UTF8 production/evidence/cockpit-10/manifest.json | ConvertFrom-Json
if ((Get-FileHash -Algorithm SHA256 $art).Hash -ne $proof.aircraft_sha256) {
    throw "Check the V83 source and branch"
}
py -3 -B production/check.py
if ($LASTEXITCODE -ne 0) { throw "Check the production record" }
py -3 -B production/flight/windows/start.py
if ($LASTEXITCODE -ne 0) { throw "Check V80 and the archived Mac Lua files" }
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-11/transfer_cabin.py
if ($LASTEXITCODE -ne 0) { throw "Check the V83 extraction" }
$parts = Import-Csv -Encoding UTF8 build/Tejas-Mk1-V83/controls.csv
if ($parts.Count -ne 50) { throw "Unexpected V83 part count" }
$parts | Group-Object motion_group | Format-Table Count,Name
```

[Extraction](transfer_cabin.py) starts without an open model. It checks the saved sources from V80 to V83 and their manifests. It opens V83 without loading its UI or scripts, then checks the object names, mesh counts, active UVs, materials and packed bytes. The first run writes `controls.csv` and ten PNGs in `Textures/` under `build/Tejas-Mk1-V83/`. A second run verifies them. If a directory has divergent files, preserve it separately before retrying. The script leaves the R3 installation untouched.

## Transfer the right surfaces

Use the **V83** extraction for all four groups. C09 reuses V82 filenames for two sheets whose cushion regions have changed. A cached V82 texture can make the geometry look correct while restoring the old regular cloth pattern.

| Objects | Source sheets without extension | Material interpretation |
| --- | --- | --- |
| 11 · `UV_C08` | `tj_c08_controls`, `tj_c08_rm`, `tj_c08_height`, `tj_c08_light` | sRGB colour. Linear white, roughness and metal. Separate height and lamp mask. |
| 22 · `UV_C09` | `tj_c09_seat`, `tj_c09_surface` | sRGB grip and lower seat. Linear height, roughness and metal. Includes two folded ends. |
| 15 · `UV_C10` | `tj_c10_back`, `tj_c10_surface` | sRGB upper seat. Linear height, roughness and metal. |
| 2 · `UV_C11` | `tj_c11_trim`, `tj_c11_surface` | sRGB fixed inner ledges. Linear height, roughness and metal. |

Red on the C09–C11 surface sheets encodes **height**. Feeding it to an occlusion slot would darken the surface and seams incorrectly. None of these sheets provides a tangent normal or baked AO channel. Use the exporter’s actual material template to decide what to repack, bake and verify. Shared cloth and hardware swatches repeat across surfaces. A unique bake needs a separate unwrap. These ten files cover the revised artwork only. Preserve the rest of the R3 texture set, six display surfaces and HUD.

## Test in a separate shape

1. Recover the known-good Windows conversion project and exporter configuration if available. The compiled R3 module is in the checkout. Its editable export scene is absent. Check an unchanged part against the original before moving a control or changing a material.
2. Try one shoulder fitting, one folded end and one ledge. Under side light look for the roller highlight, cloth edge and seam. Check texture orientation and normal direction, then compare both sides from the pilot seat and above. Watch for overlapping old and new meshes.
3. Use `controls.csv` to match replacement parts. There are **44 fixed, five centre grip and one power grip**. The liners stay with the fuselage. The canopy and its handle move above them. Use the [C09 control checks](../cockpit-09/WINDOWS.md#prove-the-smallest-useful-change-first) for groups and R3 arguments. Pedals remain fixed in this artwork.
4. Record R3 and candidate shots at the [same seated views](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat). Use the MFD corners to assess camera differences before judging shape. Include both canopy positions, pitch and roll extremes, idle and full throttle, day, night, view return, restart and reload. Keep ordinary night exposure for comparisons with the game.
5. Capture the exact build, source hash, exporter settings, input log, viewer images, simulator images, errors, LOD and frame-time measurements. Run the [player test](../../windows/phase7/README.md#lessons-for-the-next-build) separately from scripted tests. The existing R3 scripted landing cannot validate the revised cockpit.

The Mac inventory and Blender motion tests cannot establish EDM compatibility, control response, runtime lighting or flight behaviour.
