# Phase 6 · Cockpit materials

[Phone review](../../../evidence/cockpit-06/README.md) · [References](../../../evidence/cockpit-06/RESEARCH.md)

Use the recorded V80 binary only as a byte source. This study uses Blender 5.1.1 in a separate background process, factory settings and disabled file scripts. It reuses the protected preview input produced in Phase 5. For a new checkout run these commands from the repository root. The copy step refuses to overwrite another file.

```sh
mkdir -p .research/phase5
cp -n Tejas-Mk1.blend .research/phase5/V80-live.blend
shasum -a 256 Tejas-Mk1.blend .research/phase5/V80-live.blend
```

Both hashes must be `09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd`. The script checks the paths identify separate files and verifies their hashes. The inputs stay unchanged. The material changes are made in memory on each invocation.

```sh
renderCockpitStudy() {
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec .research/phase5/V80-live.blend --python-exit-code 1 --python production/flight/visual/cockpit-06/study.py -- "$@"
}
renderCockpitStudy inspect
renderCockpitStudy base myOriginal 2048 72 panel.day glass.day
renderCockpitStudy r1 myStudy 2048 72 panel.day glass.day
```

The rendering arguments are revision, scratch subfolder, width, maximum Cycles samples and one or more view names. Choose a fresh scratch name for each separate run. Full comparison views are `panel.day glass.day keys.day bezel.day edge.day rake.day bFace.day pilot.day panel.night glass.night`. Output goes under `.research/phase6`. The H01 [camera records](../../../evidence/hardware-h01/study.json) supply lens, position, lighting and aspect. [Finish layers](finishes.py) reuse the H01 maps already packed into V80. No photo textures, mesh edits or animation changes are required.

For publication, use the scratch folder names `reference` and `r1` respectively. The [review utility](review.py) takes the scratch folder name followed by all the view names. It validates each original PNG against the recorded SHA-256 and size, then uses macOS sips to produce the corresponding JPEGs. It writes the matching folder under `production/evidence/cockpit-06`. Use the project Python environment with Pillow and NumPy. The delta field measures mean absolute RGB change in the original matched PNGs on a 0–255 scale. It cannot rank realism.

Static Cycles lighting is independent of the Solid viewport in the [interactive Mac preview](../../studio/README.md). No DCS runtime or export verdict follows from this work.

Run `node production/flight/testbench/test-browser.mjs --materials` with the existing Chrome test environment to check image loading, comparison controls and layout at 390 and 1,440 pixels. The HTML viewer requires only its neighbouring image folders.

## R2 · Refined surfaces

Run each recipe directly from the verified copy. R2 includes the R1 layers. [Portrait cameras](portraits.py) use local art coordinates. The sun, shade and rim presets are studio lights, independent of the H01 day and night comparison.

```sh
renderCockpitStudy r2 matchedR2 2048 72 panel.day glass.day keys.day bezel.day edge.day rake.day bFace.day pilot.day panel.night glass.night bRight.day bLow.day mount.day dial.day
renderCockpitStudy r2 angledR2 2296 76 type.sun faceplate.sun pad.sun trim.sun corner.rim rotary.sun type.shade faceplate.shade
node production/flight/testbench/test-browser.mjs --materials
```

## R3 · Cabin and controls

[Cockpit materials](cabin.py) use each object's resolved slots. The mesh defaults alone miss overrides on the grip, strap and buckle. The script makes 62 local material copies, preserves linked metallic maps and blends the original roughness with each new finish. Small Cycles bevels change edge reflections. The weave uses directional noise to avoid coherent interference with the original fabric pattern.

```sh
renderCockpitStudy base cabinbase 1856 64 grip.sun power.sun right.rim web.sun harness.sun pilot.day
renderCockpitStudy r3 weave 1856 64 grip.sun power.sun right.rim web.sun harness.sun pilot.day web.rim grip.shade power.shade right.sun
.venv/bin/python -B production/flight/visual/cockpit-06/check_gallery.py
```

Run [review.py](review.py) with each folder and its list of views to publish after rendering. The weave set uses cabinbase as the matched reference. [Gallery QA](check_gallery.py) checks the published JPEGs against the capture lists and tests local Markdown destinations within the gallery.

For the tighter instrument details run `renderCockpitStudy r3 close 2704 92 digits.sun keeper.shade sill.sun window.shade`.
