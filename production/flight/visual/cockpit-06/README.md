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

## Save and verify the isolated study

[variant.py](variant.py) builds a material-only copy from the verified V80 input. It refuses to replace a saved study. Use a fresh tag to rebuild. The study used for the phone gallery is local at `.research/phase6/Cabin06.blend`. The original camera, world and illumination settings remain in the file. The studio lights and inspection cameras are created only while rendering.

```sh
variantCockpit() {
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec .research/phase5/V80-live.blend --python-exit-code 1 --python production/flight/visual/cockpit-06/variant.py -- "$@"
}
variantCockpit build Cabin06
variantCockpit verify Cabin06
renderCockpitStudy r3 memory 1560 52 panel.day glass.day panel.night glass.night grip.sun web.sun
renderCockpitStudy reopen Cabin06 reopened 1560 52 panel.day glass.day panel.night glass.night grip.sun web.sun
.venv/bin/python -B production/flight/visual/cockpit-06/pixels.py .research/phase6/memory .research/phase6/reopened .research/phase6/Cabin06.json
```

The initial study was built under a temporary tag and copied byte for byte to Cabin06. Two builds passed separate reopen checks. Their [audit records](../../../evidence/cockpit-06/variant.json) agreed except for the binary file hash. The checks cover scene membership, parent and action assignments, transforms at frames 1, 220, 425 and 673, keyframe coordinates and handles, mesh positions, topology, material indices, UVs, packed image data, material slots and shader connectivity. The illumination test writes three presets in memory and checks their node values. The [pixel comparison](../../../evidence/cockpit-06/pixels.json) uses decoded RGB, independent of embedded PNG metadata. These tests sample the scene and do not cover every property or frame.

## R4 · Daylight pigment

[Daylight](daylight.py) uses one shared shader value, `C06 • Ambient finish` → `Day`. The render driver sets it to one for daytime and zero for night. It leaves the H01 lighting controls in place. The group is an art control independent of simulator time. The first four technical comparisons use the same cameras as R2. R4 includes the R3 cabin finishes.

```sh
renderCockpitStudy r4 daylight 2048 72 panel.day glass.day keys.day bezel.day edge.day rake.day bFace.day pilot.day panel.night glass.night bRight.day bLow.day
renderCockpitStudy r4 phone 2296 76 type.sun pad.sun digits.sun window.shade faceplate.sun trim.sun type.shade faceplate.shade
renderCockpitStudy r4 nightcheck 1560 52 panel.night glass.night
```

For the night check compare the decoded RGB arrays against the R3 memory renders from the previous section. Compare with matching seeds, light presets and resolutions.

The camera track code and [sequence utility](encode.py) are for a separate, unfinished R3 camera study. The initial run paused after the webbing and the beginning of the keypad sweep. The utility expects 96 samples for each named shot. It does not form part of the daylight comparison.

## R5 · Warning accents

[Accent layer](accents.py) uses the four-tile V27 UV layout, the left split windows and the existing lower ring. The diagonal mask is read from the original surround artwork. The inks have no emission. R5 uses a provisional red-white border and R5y uses yellow-black. Both retain the original base assignments, geometry, legend masks and night illumination. Both use the R4 ambient control.

```sh
renderCockpitStudy r4 unmarked 1816 62 caution.sun warning.sun guard.sun bridge.sun station.shade port.sun pilot.day
renderCockpitStudy r5 markings 1816 62 caution.sun warning.sun guard.sun bridge.sun station.shade port.sun pilot.day warning.shade caution.shade guard.rim station.sun port.shade
renderCockpitStudy r5y amber 1816 62 warning.sun station.shade bridge.sun pilot.day warning.shade
variantCockpit build DaylightProof r5
variantCockpit verify DaylightProof
renderCockpitStudy reopen DaylightProof installed 2544 80 row.noon sweep.warm cluster.noon plinth.warm vertical.noon
renderCockpitStudy reopen DaylightProof markedcopy 1816 62 warning.sun caution.sun guard.sun bridge.sun pilot.day
```

Use a different tag and `r5y` for a separate yellow-black copy. The [audit](../../../evidence/cockpit-06/daylight-copy.json) lists the eleven material graphs touched after R3 and all affected object users. The `noon` and `warm` camera presets use wider light sources above the panel for review. They represent chosen studio conditions.

### Reopened daylight and night checks

```sh
renderCockpitStudy reopen DaylightProof nightcopy 1560 52 panel.night glass.night
.venv/bin/python -B production/flight/visual/cockpit-06/check_day.py
```

[check_day.py](check_day.py) requires the R3 memory, R5 markings, markedcopy and nightcopy outputs from above. It checks matching settings, source identities and decoded pixels. The [recorded run](../../../evidence/cockpit-06/day-check.json) compares the reopened daytime views with R5 and the reopened night pair with R3. Any RGB channel difference greater than one 8-bit code value triggers review. The byte digests of PNG files may differ even when their pixel arrays match.

## Selected R5y · Yellow and black

The selected file lives at `.research/phase6/Tejas-Cockpit-06.blend`. Keep that file with its matching JSON locally. The repository includes a [copy audit](../../../evidence/cockpit-06/selected-copy.json) and the images. The build step refuses to overwrite a file. Use the verify command directly on an existing copy.

```sh
variantCockpit build Tejas-Cockpit-06 r5y
variantCockpit verify Tejas-Cockpit-06
renderCockpitStudy r5y yellowdirect 816 16 warning.sun bridge.sun panel.day glass.day panel.night glass.night
renderCockpitStudy reopen Tejas-Cockpit-06 yellowsaved 816 16 warning.sun bridge.sun panel.day glass.day panel.night glass.night
.venv/bin/python -B production/flight/visual/cockpit-06/check_lighting.py r5y
```

The [lighting check](../../../evidence/cockpit-06/selected-check.json) verifies the study and master file hashes and the job-specific recipe. The recipe covers camera placement and lens, depth of field, world name, studio lights, colour management, illumination preset and Cycles parameters. It is recorded in new captures only. Use `proofdirect` and `proofsaved` with R5 and DaylightProof to reproduce the [earlier comparison](../../../evidence/cockpit-06/lighting-check.json). Omit the last argument to check_lighting.py for that version.

The R5 and R5y graph topology matches. The verification step also rebuilds the expected node settings from the selected version, then compares the defaults, operations, attributes and Day group after reopening. The right-hand accent layer applies faint grain across its shared artwork, including areas outside the warning border. [Source checks](sources.py) associate the published folders with their expected revisions and audit files.

The square close-ups use `renderCockpitStudy reopen DaylightProof full 4096 96 closeup.noon screen.noon`. Both crops exclude the changed right-hand border.

## R6 · Daytime usage marks

[wear.py](wear.py) adds contact polishing and scuffing to the four key pigments and two square MFD button materials on top of R5y. The ambient finish control disables the new layer at night. The original H01 wear control also gates it. The saved copy is `.research/phase6/Tejas-Cockpit-06-Used.blend`. The previous yellow-black version remains available.

```sh
variantCockpit build Tejas-Cockpit-06-Used r6
variantCockpit verify Tejas-Cockpit-06-Used
renderCockpitStudy reopen Tejas-Cockpit-06-Used used 1744 48 pad.sun closeup.noon trim.sun screen.noon digits.sun
renderCockpitStudy reopen Tejas-Cockpit-06-Used usednight 816 16 panel.night glass.night
renderCockpitStudy reopen Tejas-Cockpit-06 selected 2304 72 row.noon plinth.warm sweep.warm warning.shade station.shade vertical.noon
renderCockpitStudy reopen Tejas-Cockpit-06 final 4096 90 row.noon plinth.warm
```

Use review.py with the folder and view list for each published set. The captures refer to the study hash of the file used for the published run. A new build can have a different binary digest. When reproducing, use the new audit for the matching folder in an isolated checkout. Run `node production/flight/testbench/test-browser.mjs --materials` to test the local viewer and `.venv/bin/python -B production/flight/visual/cockpit-06/check_gallery.py` to verify the gallery. The optional [phone PDF generator](phone.py) uses Python with ReportLab, Pillow and pypdf, available in the existing Codex runtime.

### Lighter wear trial

The strong R6 treatment showed too many equally bright marks. R6b retains the yellow-black border and changes abrasion strength with a second mask. This produces isolated bright scuffs among quieter surfaces. The new finish uses no downloaded texture assets.

```sh
variantCockpit build Tejas-Cockpit-06-Satin r6b
variantCockpit verify Tejas-Cockpit-06-Satin
renderCockpitStudy reopen Tejas-Cockpit-06-Satin satin 1424 30 pad.sun closeup.noon screen.noon trim.sun
.venv/bin/python -B production/flight/visual/cockpit-06/check_lighting.py night
```

The night command compares the earlier strong R6 against R5y. For manual matching in Blender set the ambient finish value to zero when using the H01 night preset. The render driver sets it per camera.

For the R6b night comparison use the same command with the lighter copy.

```sh
renderCockpitStudy reopen Tejas-Cockpit-06-Satin satinnight 816 16 panel.night glass.night
.venv/bin/python -B production/flight/visual/cockpit-06/check_lighting.py satinnight
```
