# C08 · Building the V81 pilot controls

[Complete aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V81.blend) · [Comparison gallery](../../../evidence/cockpit-08/README.md) · [Windows transfer](WINDOWS.md) · [Studio](../../studio/TOUR.md)

The tracked aircraft in `production/art/Tejas-Mk1/` is ready to open. Use a disposable copy for experimentation. This document describes how to reproduce the work on the research Mac. A new Blender save can have different bytes. Check its properties and render it again before assigning it a new identity.

## Inputs and authorship

The protected V80 root supplied the exterior and authored presentation. The [Phase 7 assembler](../cockpit-07/assemble.py) applied the front-panel appearance selected at `6f1636a3`. The [C08 manifest](../../../evidence/cockpit-08/manifest.json) records the hashes of all three generations. The approved C08 mockups were local design references. No raster mockup is used on the model.

The artists authored the meshes in code. [forms.py](forms.py) builds closed lofts with per-face UVs. [throttle.py](throttle.py) owns the moving lever and its fixed guide. [consoles.py](consoles.py) owns the fixed side panels, right shoulder and both rail inserts. [footwells.py](footwells.py) owns the two fixed faces and recesses. [atlas.py](atlas.py) generates 54 padded swatches in four 2048² maps from blank fields, curves and glyphs. [build.py](build.py) installs the geometry on the original objects and connects the material to the existing lightplate control. All dimensions in these helpers are local model choices.

## Make and reopen a local trial

Use the project root, its existing Python with NumPy and Pillow, Blender 5.1.1 and Lua. The example uses zsh on the Mac. It creates fresh scratch paths under `.research`. No one needs to rebuild the model to use Studio or to extract the four maps.

```sh
set -eu
P=production/flight/visual/cockpit-08
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
"$PY" -B production/check.py --gate 5
"$PY" -B production/flight/visual/cockpit-07/assemble.py
"$PY" -B -m unittest discover -s "$P"
mkdir -p .research/phase7
D=$(mktemp -d "$PWD/.research/c08-review-XXXXXX")
cp Tejas-Mk1.blend "$D/V80.blend"
cp build/Tejas-Mk1-Phase7/Tejas-Mk1-Phase7.blend "$D/Phase7.blend"
"$PY" -B "$P/atlas.py" "$D/maps"
lua "$P/r3_probe.lua" > "$D/inputs.csv"
"$B" -b --factory-startup --disable-autoexec "$D/Phase7.blend" -t 4 --python-exit-code 1 \
  -P "$P/build.py" -- "$D/maps" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 4 --python-exit-code 1 \
  -P "$P/verify.py" -- "$D/trial.blend" "$D/maps/layout.json" "$D/inputs.csv" "$D/trial.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 4 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/flight.json"
```

For **exact release verification**, compare the SHA-256 of `build/Tejas-Mk1-Phase7/Tejas-Mk1-Phase7.blend` with `phase7` in the [release manifest](../../../evidence/cockpit-08/manifest.json). If the matching local assembly is missing, this exact parent comparison is blocked. Use the tracked release and its published evidence directly, or test a fresh trial against its own parent. With the matching assembly, copy the [tracked V81](../../../art/Tejas-Mk1/Tejas-Mk1-V81.blend) to a fresh `$D/trial.blend` instead of running the build command. The verifier starts in a V80 copy because the shared Phase 7 guards check that parent at import. It opens the approved assembly and the candidate with scripts disabled. It checks model origins, material graphs, protected geometry and UVs, packed bytes, 19 sampled poses and unchanged action keys. It compares each replacement with the generated geometry and atlas, samples triangle intersections along the lever path and exercises the local Studio display and control code.

[The Lua probe](r3_probe.lua) loads the actual R3 registration, cockpit gauges and update routine against stubbed simulator callbacks. Its 33 rows include mixed input, reversal and sensor loss. Studio consumes the resulting cockpit values. Its visual rotation and travel are authored guesses. The fixed-pilot views read [R3 Views.lua](../../windows/phase7/Mods/aircraft/TejasV80/Views.lua) independently.

## Repeat the visual review

From the same shell, use a new output path for each capture. This example makes a pair at the original game resolution. Add `--cycles-device METAL` at the end of each command to use Metal on a compatible Mac. Both images in any pair must use the same device.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/Phase7.blend" -t 6 --python-exit-code 1 \
  -P "$P/render.py" -- "$D/comparison/before" 3440 40 lap.day
"$B" -b --factory-startup --disable-autoexec "$D/trial.blend" -t 6 --python-exit-code 1 \
  -P "$P/render.py" -- "$D/comparison/after" 3440 40 lap.day
```

[render.py](render.py) lists the 23 main jobs. [seated_angles.py](seated_angles.py) accepts the same arguments for the seven fixed-eye jobs. The [capture index](../../../evidence/cockpit-08/captures.json) records resolution, lens, matrices, lights, panel levels, samples and source hashes. Work with the raw PNG and JSON pairs first. [gallery.py](gallery.py) requires the recorded aircraft and script identities before publishing to the review set. The original PNGs stay local. WebP previews keep the original pixel dimensions.

The Studio background uses the existing H01 pilot projection. Recreate it with [photo.py](../hardware-h01/photo.py) on a verified V81 copy with `-- v81-panel 1552 56 pilot.off` in a fresh `.research/hardware-h01/v81-panel` directory. The panel has six blank apertures. The browser overlays live local canvases. On a complete release set, run `workbench.py "$D/studio"` on the release first. Then run `gallery.py --plate PATH/TO/pilot.off.png --output "$D/review"`, `gallery.py --studio "$D/studio" --output "$D/review"` and `gallery.py --renders "$D/comparison" --output "$D/review"` in order. The archived H01 capture recipe must match apart from the sample count. Never mix trial and release images.

## Check the saved work

```sh
"$PY" -B "$P/gallery.py"
"$PY" -B "$P/workbench.py" "$D/studio"
node production/flight/live3d/test-prepare.mjs
node production/flight/live3d/run.mjs --studio --v81 --test --browser
node production/flight/live3d/run.mjs --studio --v81 --test --browser --tour-test
node production/flight/live3d/run.mjs --studio --test
node production/flight/visual/cockpit-07/lanes/run.mjs
lua production/flight/windows/phase7/test_controls.lua
```

The [Workbench capture](workbench.py) uses a disposable Studio copy, the actual control geometry and the same camera-placement routine as the launcher. Its screens are cold. The interactive tests cover the browser, display link, moving grips and power cycle separately. No command here runs DCS, publishes an EDM or measures frame rate.
