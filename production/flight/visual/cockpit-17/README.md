# V86 · Seat and console edges

[Aircraft source](../../../art/Tejas-Mk1/Tejas-Mk1-V86.blend) · [Review](../../../evidence/cockpit-17/README.md) · [V85 parent](../cockpit-14/README.md) · [Surface details](../cockpit-18/README.md) · [Windows](WINDOWS.md)

V86 preserves the front displays, input bindings, authored actions and complete exterior. The source is a direct copy of V85 with nine revised fixed meshes, two revised piping curves and four revised packed sheets. Python builds the geometry and paint. The art decisions come from looking at the photographs and rendering candidate shapes at the same cameras. No vertices were moved by hand in the live scene.

## Repeat the saved-file checks

Run in zsh from the project root using Blender 5.1.1 and the existing project environment. Each invocation gets a new scratch directory. A previously extracted art folder is checked against the source. Preserve it separately if it differs.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
P="$F/cockpit-08"
O="$F/cockpit-14"
V="$F/cockpit-17"
ART=production/art/Tejas-Mk1
E=production/evidence/cockpit-17
"$PY" -B production/check.py --gate 5
"$PY" -B -m unittest discover -s "$V"
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c17-XXXXXX")
echo "Using $D"
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$ART/Tejas-Mk1-V85.blend" "$D/V85.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$O/transfer_station.py"
"$PY" -B "$V/accent.py" "$D/maps"
lua "$P/r3_probe.lua" > "$D/input.csv"
cp "$ART/Tejas-Mk1-V86.blend" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$V/check_detail.py" -- "$D/trial.blend" "$D/maps" "$D/input.csv" "$D/audit.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
cmp "$D/audit.json" "$E/manifest.json"
cmp "$D/motion.json" "$E/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$V/transfer_detail.py"
```

The two `cmp` lines check the published aircraft with the same tools. For a new trial, replace the line copying V86 to `trial.blend` with the following. Leave out both `cmp` lines and the final extraction for that trial. A new Blender save can have a different file hash. [Transfer](transfer_detail.py) specifically checks the recorded aircraft.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/V85.blend" -t 2 --python-exit-code 1 \
  -P "$V/assemble_detail.py" -- "$D/maps" "$D/trial.blend"
```

## Where the evidence comes from

- [Assembly](assemble_detail.py) keeps the original names, parent spaces, active UVs and shader nodes. The model receives only the finishes and parts selected in [the part list](cabin_parts.py).
- [Paint](accent.py) starts with the V85 extraction. [Cushion weave](weave.py), [bolster highlights](sidelight.py), [lap trim](lap_finish.py), [dial strokes](ink.py) and [sill finish](patina.py) work inside named swatches. The C11 pigment page is copied unchanged. Raw RGB signatures check all five pages, including both seams on each liner. Packed-file hashes cover the PNG bytes separately.
- [Saved-file audit](check_detail.py) checks vertex positions, winding, UVs, smooth faces, neighbours, connected pieces, surfaces, protected pixels and movement. The tapered middle control points of two piping curves are the only allowed changes to curve data. The tapered seat caps can tessellate differently. For bolster contact with the cushion, the comparison uses original polygon pairs. Other case contacts use triangle pairs.
- [Rocker checks](../cockpit-14/sightlines.py) compare the projected outlines of each rocker, lower shelf and console. [Visibility sampling](vista.py) casts a ray every six pixels to estimate how much of each bank can be seen through the rest of the aircraft. The changed right skirt can occlude the bank but is excluded from its target area. Each result uses the pose and full image dimensions of its [saved camera](../../../evidence/cockpit-12/captures.json). The bank sample count is sensitive to camera position.
- [Historical inventory](cabin_parts.py) walks the aircraft releases in order. The V83 lap details still use the C09 atlas. Keep the ten final V86 sheets together, plus both curved piping details in the full aircraft.

The saved-art checks exercise the Mac rig. They cannot answer how a new conversion looks or performs in DCS.

## Studio and browser

[Open Tejas Cockpit](../../studio/Open%20Tejas%20Cockpit.command) opens V86 on its own copy. The [four new inspection views](../../studio/edge86_views.py) inherit the same Studio cameras and controls as V85. The [pilot background](../../../evidence/cockpit-17/studio/pilot.off.webp) uses the same [H01 pilot projection](../hardware-h01/photo.py) and six display positions. The [recorded recipe](../../../evidence/cockpit-17/studio/pilot.off.json) uses `pilot.off`, 1552 × 873, 56 samples. Keep that camera fixed when making new inspection views.

From the repository root, verify the committed framing and selections with these commands.

```sh
.venv/bin/python -B production/flight/visual/cockpit-17/edge_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V86
```

To regenerate these captures **and replace the tracked Studio evidence**, use a dedicated working copy. The browser writes local screenshots under `.research/v86/studio-ui`. Its checker also uses the two launcher logs in `.research/v86/qa`.

```sh
set -eu
g="$PWD/.research/v86"
mkdir -p "$g/qa"
d=$(mktemp -d "$g/camera-XXXXXX")
.venv/bin/python -B production/flight/visual/cockpit-17/edge_studio.py --capture "$d/workbench"
TMPDIR="$d" "production/flight/studio/Open Tejas Studio.command" --v86 --test --browser \
  > "$g/qa/launcher.out" 2> "$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V86 --capture "$g/qa"
```
