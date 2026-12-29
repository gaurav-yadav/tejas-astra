# Windows · Transfer the V81 cockpit controls

[Windows start](../../../../WINDOWS_START.md) · [Playable R3 package](../../windows/phase7/README.md) · [V81 review](../../../evidence/cockpit-08/README.md)

**Goal** · Reproduce the revised pilot station on a separate cockpit export while preserving the R3 player package, exterior, controls and live instrument code. Keep the original R3 available as a control case. The packed V81 file has no new EDM. It will not change a running DCS installation.

## 1. Confirm the inputs

Use [the Windows checkout instructions](../../WINDOWS.md#existing-checkout). Work on a clean, current main checkout. If it already uses Git's cone-mode sparse selection, add the art and both comparison sets from its root. A full checkout needs no sparse command.

```powershell
git sparse-checkout add production/art/Tejas-Mk1 production/flight production/evidence/cockpit-08 production/evidence/dcs-v80-phase7-r3
```

The two older bases have different jobs. Keep `Tejas-Mk1.blend` for V80 checks and the [R3 player aircraft](../../windows/phase7/README.md) for the game. The [art model](../../../art/Tejas-Mk1/Tejas-Mk1-V81.blend) already includes the Phase 7 appearance selected at `6f1636a3`.

```powershell
$aircraft = "production/art/Tejas-Mk1/Tejas-Mk1-V81.blend"
$receipt = Get-Content -Raw "production/evidence/cockpit-08/manifest.json" | ConvertFrom-Json
if ((Get-FileHash -Algorithm SHA256 $aircraft).Hash -ne $receipt.aircraft_sha256) {
    throw "V81 differs from the checked aircraft"
}
py -3 -B production/check.py
py -3 -B production/flight/windows/start.py
```

The Python checks cover the protected root and older records. The SHA comparison above identifies the new art. Follow the [source check alternatives](../../WINDOWS.md#using-an-existing-python-executable) if the Python launcher is unavailable.

## 2. Inspect the complete aircraft and unpack only the new material

Open a **copy** of V81 in Blender. The Mac used Blender 5.1.1. The in-file text `V81 • Cockpit controls` describes the new parts. Never save over the packed source. From PowerShell, with `$blender` pointing to your existing Blender executable, run the following from the checkout root.

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-08/extract.py
if ($LASTEXITCODE -ne 0) { throw "Inspect the V81 extraction error" }
Import-Csv -Encoding UTF8 build/Tejas-Mk1-V81/C08.csv | Format-Table
```

The [extractor](extract.py) checks the saved aircraft hash, 11 mesh bindings, UV layer, image nodes and packed bytes. It creates `build/Tejas-Mk1-V81/C08.csv` and four 2048² PNGs in `build/Tejas-Mk1-V81/Textures/`. A repeat checks the files and refuses divergent content. For a fresh extraction, first move any divergent `build/Tejas-Mk1-V81` folder intact to a safe location in the project. The extractor uses that fixed output path. This small set supplements the existing cockpit art.

| Packed image | Meaning in the Blender master | Transfer check |
| --- | --- | --- |
| `tj_c08_controls.png` | sRGB base colour and printed legends | Start with the unlit swatches. Check readable, upright words on both consoles. |
| `tj_c08_rm.png` | Linear data. Red is white, green is roughness, blue is metallic. | Check the actual exporter material slots and required packing. No AO bake is supplied by the white red channel. |
| `tj_c08_light.png` | Linear single-channel mask for legend apertures | Use the existing cockpit light path if supported, keep unlit caps dark and verify both daytime and night. |
| `tj_c08_height.png` | Linear scalar relief for a Blender Bump node | Rebuild or bake relief in the target workflow if needed. This image contains no tangent-space normals. |

All 11 meshes use `UV_C08` and `C08 • Flight deck controls`. The atlas deliberately reuses swatches. Preserve the existing UV set and hard/soft edges. A unique light or surface bake needs its own unwrap on an export copy. Do not feed the four maps straight into an assumed material preset.

## 3. Recover the R3 cockpit conversion on Windows

The [Windows module](../../windows/phase7/Mods/aircraft/TejasV80/) contains the compiled `Cockpit/Shapes/Cockpit_Tejas.edm` and `Shapes/Tejas-Mk1.edm`. The original Windows conversion scene, exact export recipe and exporter material map are absent from this checkout. Look for the successful R3 working files on the Windows machine first. If unavailable, reproduce one static material and one moving grip on a new test copy, then check them in the viewer before expanding the conversion. Record the exporter build, conversion steps, source SHA, material assignment and viewer result. Keep all diagnostic work in a separate copy.

- Match the R3 cockpit origin, scale and display apertures. Keep the six live screen surfaces and the HUD path. Blender screen artwork is a presentation state.
- Replace only the 11 named objects in `C08.csv`. Keep `SM_TJ_In_PowerGrip` separate. It contains the grip, stem and moving shoe. The guide lives in `SM_TJ_In_AftBank_L`. Both rails and both footwells stay fixed.
- Use [mainpanel_init.lua](../../windows/phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/mainpanel_init.lua), [flight_data.lua](../../windows/phase7/Mods/aircraft/TejasV80/Cockpit/Scripts/flight_data.lua) and [Views.lua](../../windows/phase7/Mods/aircraft/TejasV80/Views.lua) as the game source. R3 uses 601 and 602 for the stick and 603 for the throttle. Confirm the **exported** travel, axis and sign rather than inferring them from a Blender origin. The 55 model mm in Studio are illustrative. Argument 17 is the exterior rudder. No separate pedal channel was confirmed.
- Keep the working R3 input mapping. Its Windows session observed crossed stick getter names. Check pitch alone, roll alone, combined input, release, throttle increase and return. Compare against starting trim. The [offline probe](r3_probe.lua) can catch a changed Lua contract and cannot check an EDM.
- Start with the clean R3 module inventory in [Lessons for the next build](../../windows/phase7/README.md#lessons-for-the-next-build). Create the new texture directory explicitly. Record additions and replacements against the original 40 PNGs and two models. Keep temporary control and camera drivers out of the player copy.

## 4. Compare in the viewer and the game

1. Inspect a still cockpit and three lever positions in the viewer. Reject visible collision, double levers, inverted legends, moving fixed panels, unbound materials or a blank screen.
2. In a clean single-player test, repeat the five [R3 game angles](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat) at 3440 × 1440 where possible. Match by screen corners, roll, trim, pose and field of view. Record lens and head offsets if known. Check the opening above each toe pad and the narrow controls beside the right seat pad.
3. Check daylight, night, canopy edges, near clipping, switching F1/F2 and a reload. Preserve the local before and after logs. Test a held input and its return separately. Verify live readings still move independently of the lever.
4. Keep simulation and appearance conclusions separate. The scripted R3 landing predates this artwork. Pilot-flown takeoff, circuit, full stop, reload, distance behaviour and performance need their own records. Do not promote V81 as a game build until its own viewer and game evidence exists.
