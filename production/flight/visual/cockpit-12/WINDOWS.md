# Windows · V84 pilot station

[Player package](../../../../WINDOWS_START.md) · [R3 control case](../../windows/phase7/README.md) · [V84 evidence](../../../evidence/cockpit-12/README.md) · [C12 source](README.md) · [Material and motion groups](../cockpit-09/WINDOWS.md#prove-the-smallest-useful-change-first)

Use the complete V84 as the source for this checkpoint. The last demonstrated DCS build is **V80 Phase 7 R3**. Keep it installed as the reference and work in a separate conversion copy with a separate build name. V84 inherits all the V81–83 artwork. Its ten revised meshes still use the existing names and UV sets.

## Check the source

A full checkout has the required files. For an existing [small checkout](../../WINDOWS.md#fresh-checkout) in cone mode, add the artwork and earlier manifests once.

```powershell
git sparse-checkout add production/art/Tejas-Mk1 production/flight production/evidence/cockpit-08 production/evidence/cockpit-09 production/evidence/cockpit-10 production/evidence/cockpit-12 production/evidence/dcs-v80-phase7-r3
```

Run from the repository root in PowerShell. Set `$blender` to your existing Blender executable. The Mac checks used Blender 5.1.1. If `py` is unavailable, follow the [Python note](../../WINDOWS.md#using-an-existing-python-executable).

```powershell
$art = "production/art/Tejas-Mk1/Tejas-Mk1-V84.blend"
$proof = Get-Content -Raw -Encoding UTF8 production/evidence/cockpit-12/manifest.json | ConvertFrom-Json
if ((Get-FileHash -Algorithm SHA256 $art).Hash -ne $proof.aircraft_sha256) {
    throw "Check the V84 source and branch"
}
py -3 -B production/check.py
if ($LASTEXITCODE -ne 0) { throw "Check the production record" }
py -3 -B production/flight/windows/start.py
if ($LASTEXITCODE -ne 0) { throw "Check V80 and the archived Mac Lua files" }
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-12/transfer_revised.py
if ($LASTEXITCODE -ne 0) { throw "Check the V84 extraction" }
$parts = Import-Csv -Encoding UTF8 build/Tejas-Mk1-V84/controls.csv
if ($parts.Count -ne 50) { throw "Unexpected V84 part count" }
$parts | Group-Object motion_group | Format-Table Count,Name
```

[Extraction](transfer_revised.py) starts without an open model. It checks the saved sources from V80 to V84 and their manifests. It opens V84 without loading its UI or scripts, then checks the object names, mesh counts, active UVs, materials and packed bytes. The first run writes `controls.csv` and ten PNGs in `Textures/` under `build/Tejas-Mk1-V84/`. A second run verifies them. If a directory has divergent files, preserve it separately before retrying. The script leaves the R3 installation untouched.

## Transfer the right surfaces

Use the **V84** extraction for all four groups. The C08 colour, roughness and relief sheets have different bytes from V83 under identical filenames. Old copies leave the raised right insert with missing artwork. The C08 light mask is unchanged. C09 carries the V83 cushion update, also under the earlier filenames. Check the hashes before conversion.

| Objects | Source sheets without extension | Material interpretation |
| --- | --- | --- |
| 11 · `UV_C08` | `tj_c08_controls`, `tj_c08_rm`, `tj_c08_height`, `tj_c08_light` | sRGB colour. Linear white, roughness and metal. Separate height and lamp mask. |
| 22 · `UV_C09` | `tj_c09_seat`, `tj_c09_surface` | sRGB grip and lower seat. Linear height, roughness and metal. Includes two folded ends. |
| 15 · `UV_C10` | `tj_c10_back`, `tj_c10_surface` | sRGB upper seat. Linear height, roughness and metal. |
| 2 · `UV_C11` | `tj_c11_trim`, `tj_c11_surface` | sRGB fixed inner ledges. Linear height, roughness and metal. |

Red on the C09–C11 surface sheets encodes **height**. Feeding it to an occlusion slot would darken the surface and seams incorrectly. None of these sheets provides a tangent normal or baked AO channel. Use the exporter’s actual material template to decide what to repack, bake and verify. Shared cloth and hardware swatches repeat across surfaces. A unique bake needs a separate unwrap. These ten files cover the revised artwork only. Preserve the rest of the R3 texture set, six display surfaces and HUD.

## First comparison on Windows

1. Establish the [unchanged R3 cockpit](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat). Check the existing controls, record the eye and field of view, and save a pilot capture before loading new art. Locate the editable Windows exporter scene if available. Only the compiled R3 package and the Blender art source are in the repository.
2. Use one static toe pad and the sloping right insert to check scale, handedness and the existing material conventions in a spare shape. Check the raised face, dark edge, lamp mask, legend orientation and fastener slot. The fifteen windows contain illustrative pigment only. New illumination or input bindings require separate approval and evidence.
3. Check the back of the centre grip with the same side light before and after conversion. Inspect the stem join at rest and throughout travel. Keep the five moving pieces together. The boot, seat and ledges stay fixed. The lever remains separate from the fixed guide. Compare its whole travel, both canopy states and boot clearance with the [inherited movement groups](../cockpit-09/WINDOWS.md#prove-the-smallest-useful-change-first).
4. Capture the five R3 angles again in the viewer and in DCS with day and night lighting. Include the exact aircraft and exporter versions, settings, textures, inputs and runtime logs. Restart and reload the candidate. Check LOD transitions and frame time separately. V84 has no measured simulator performance figure.
5. Keep the [physical-controller and pilot circuit checks](../../windows/phase7/README.md#lessons-for-the-next-build) separate from the art verdict. A scripted R3 landing and a Mac presentation replay cannot verify a player-flown V84 circuit.
