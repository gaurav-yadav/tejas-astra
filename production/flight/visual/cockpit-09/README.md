# C09 · Building the V82 pilot station

[Packed aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V82.blend) · [Review and limits](../../../evidence/cockpit-09/README.md) · [Windows transfer](WINDOWS.md) · [V81 source](../cockpit-08/README.md)

Start from a copy of the saved V81. The complete aircraft carries the selected Phase 7 front panel, V81 throttle, side controls and fixed footwells. All C09 shape, UV and material edits were made through code. The artists used the photographs for visual judgement. No hand-edited mesh, donor model or raster photograph enters the build.

## Where to make a change

| Part | Source |
| --- | --- |
| Grip, face and collar | [handgrip.py](handgrip.py), [gaiter.py](gaiter.py), [surrounds.py](surrounds.py) |
| Pan and bolsters | [upholstery.py](upholstery.py), [side_hems.py](side_hems.py) |
| Drape, loose ends and fittings | [webbing.py](webbing.py), [lap_bands.py](lap_bands.py), [lap_hardware.py](lap_hardware.py), [pan_cord.py](pan_cord.py) |
| Woven trim, rubber and metal | [cloth.py](cloth.py), [palette.py](palette.py) |
| Object selection and assembly | [geometry.py](geometry.py), [integrate.py](integrate.py) |
| Reopen, contacts and travel | [audit.py](audit.py), [seat_contact.py](seat_contact.py), [motion.py](../cockpit-08/motion.py) |

The two shoulder web meshes start with points read from the parent. The lower paths are art decisions. Local coordinates are model millimetres. The checked parent has 775 objects and 32 actions. Keep the five centre pieces separate from the stationary rubber base and from the power lever.

## Repeat the offline checks

Run from the project root with Blender 5.1.1, Lua and the existing Python environment with Pillow and NumPy. This example checks the **saved release**. For a new trial, use the alternate build line in the same block instead of copying V82. Keep every output under a new local scratch directory.

```sh
set -eu
P=production/flight/visual/cockpit-08
Q=production/flight/visual/cockpit-09
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
A=production/art/Tejas-Mk1
"$PY" -B production/check.py --gate 5
"$PY" -B -m unittest discover -s "$Q"
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c09-review-XXXXXX")
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$A/Tejas-Mk1-V81.blend" "$D/V81.blend"
"$PY" -B "$Q/palette.py" "$D/maps"
lua "$P/r3_probe.lua" > "$D/probe.csv"
cp "$A/Tejas-Mk1-V82.blend" "$D/trial.blend"
# Alternate build in place of the preceding copy
# "$B" -b --factory-startup --disable-autoexec "$D/V81.blend" -t 4 --python-exit-code 1 -P "$Q/integrate.py" -- "$D/maps" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 4 --python-exit-code 1 \
  -P "$Q/audit.py" -- "$D/trial.blend" "$D/maps/layout.json" "$D/probe.csv" "$D/trial.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 4 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
```

Both checks start from an isolated V80 copy to satisfy the inherited baseline guard. The C09 parent comparison opens V81, then the candidate. The timeline check samples every authored frame against V80. A new Blender save can have different bytes. The recipe checks the reopened data of a trial, while the [manifest](../../../evidence/cockpit-09/manifest.json) and [timeline](../../../evidence/cockpit-09/motion.json) identify one specific saved file. Recreate the images when changing the input. A different image writer or font rasterizer can change packed hashes.

## Studio on the saved release

Use the [V82 launcher](../../studio/Open%20Tejas%20V82.command) or the [walkthrough](../../studio/TOUR.md). A temporary copy carries the live displays and control movement. The launcher validates the named release and its copy. If a session copy changes, it is left in place. The same commands with `--v81` or with no version flag select the earlier V81 or V80 respectively.

```sh
node production/flight/live3d/run.mjs --studio --v82 --test --browser
node production/flight/live3d/run.mjs --studio --v82 --test --browser --tour-test
"$PY" -B "$Q/preview.py"
"$PY" -B "$Q/sweep.py"
```

The last two commands check the [Workbench captures](../../../evidence/cockpit-09/studio/workbench.json) and [travel pairs](../../../evidence/cockpit-09/travel.json) without launching Blender. The `--capture` option takes a new scratch folder and republishes the corresponding images beside those records. Use that option only to refresh the release. The full browser test records the four added camera selections and Blender positions under `.research/v82/studio-ui/` and in the test output. The [browser record](../../../evidence/cockpit-09/studio/browser.json) pairs those readings with the four selection images.

## Capture a visual comparison

[study.py](study.py) extends the C08 renderer. Its jobs are grouped by subject. Run identical arguments in a new background process for each aircraft. A small local example follows.

```sh
for side in before after
do
  src="$D/V81.blend"
  if [ "$side" = after ]; then src="$D/trial.blend"; fi
  "$B" -b --factory-startup --disable-autoexec "$src" -t 4 --python-exit-code 1 \
    -P "$Q/study.py" -- "$D/pairs/$side" 1080 12 clearance.day pull.day push.day rollL.day rollR.day
done
```

The motion set uses a common camera and applies the Studio preview gesture at frame 241 in the parked frame. The local angle and pivot are part of the artwork. Full-resolution release pairs must agree on aircraft hash, camera, light, settings, input and moving-object transforms. [publish.py](publish.py) checks those fields and the earlier R3 image. The original PNGs stay in the local study folder. The motion samples support a visual inspection. They do not certify DCS behaviour.
