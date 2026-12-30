# C12 · V84 pilot station

[Open V84](../../../art/Tejas-Mk1/Tejas-Mk1-V84.blend) · [Evidence and review](../../../evidence/cockpit-12/README.md) · [C13 consoles](../cockpit-13/README.md) · [Windows source check](WINDOWS.md) · [V83 parent](../../../evidence/cockpit-10/README.md)

This revision starts from a byte-identical copy of the complete saved V83. The front panel, canopy mechanism, exterior and authored timeline carry through. Each edit was made in code, with visual selection from renders. The dimensions here are choices in the file’s local art coordinates.

## Changes

| Area | Code | Visual intent |
| --- | --- | --- |
| Return behind the centre grip | [hood.py](hood.py) | Replace the reflective planar closing face with a shallow 1.28 model-mm crown. Three intermediate rings and a centre fan preserve the rim and interpolate its existing UV coordinates. |
| Base of the stick | [folds.py](folds.py) | Put a little asymmetry into the soft middle folds. Keep the floor edge and collar interface fixed. |
| Seat pan | [nose_pad.py](nose_pad.py) | Draw in the two forward corners between the existing console boxes. |
| Toe faces and heel trays | [pads.py](pads.py) · [rubber.py](rubber.py) | Raise the upper arcs by 11 model mm along the C08 face. Retain the lower roll, soften the heel lip and vary the two wear paths. These surfaces remain fixed. |
| Side consoles | [C13](../cockpit-13/README.md) | Fit the small left return, sloped right insert and stepped right-hand deck. |

[controls.py](controls.py) ties the ten meshes to existing object names. [revise.py](revise.py) changes their data on an isolated copy. It restores per-face flat and smooth assignments after Blender’s angle split on the seven revised C08 parts. The unchanged power grip, left track and two rail inserts retain their earlier shading. [recoat.py](recoat.py) updates eight padded regions and puts two more in empty atlas space. The C08 lamp image retains its exact bytes. The lower seat still uses the V83 C09 sheet.

## Check the published aircraft on Mac

Start in the repository root with the existing project Python, Lua and Blender. These examples use zsh and Blender 5.1.1. The separate Windows commands are in [WINDOWS.md](WINDOWS.md).

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
P="$F/cockpit-08"
J="$F/cockpit-11"
K="$F/cockpit-12"
A=production/art/Tejas-Mk1
"$PY" -B production/check.py --gate 5
"$PY" -B -m unittest discover -s "$K"
mkdir -p .research/phase7
D=$(mktemp -d "$PWD/.research/c12-check-XXXXXX")
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$A/Tejas-Mk1-V83.blend" "$D/V83.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$J/transfer_cabin.py"
"$PY" -B "$K/recoat.py" "$D/maps"
lua "$P/r3_probe.lua" > "$D/input.csv"
cp "$A/Tejas-Mk1-V84.blend" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 3 --python-exit-code 1 \
  -P "$K/check_revised.py" -- "$D/trial.blend" "$D/maps" "$D/input.csv" "$D/audit.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$K/transfer_revised.py"
```

The V80 start copy satisfies the inherited source check. [check_revised.py](check_revised.py) subsequently opens the saved V83 and the trial. The checks compare other geometry, UVs, shaders, decoded protected pixels, hierarchy and scene data. [bonds.py](bonds.py) checks individual surfaces and follows triangle contacts from each shell to a support. Adjacent, separately modelled pieces intentionally intersect. The input replay and the frame comparison exercise different paths. Neither includes the game. The two transfer scripts always read the published models.

For a **new art trial** in an otherwise fresh run, replace the line copying V84 to `trial.blend` with this command. Reopening and recapturing are required for a new file. A new Blender save may have a different binary hash.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/V83.blend" -t 2 --python-exit-code 1 \
  -P "$K/revise.py" -- "$D/maps" "$D/trial.blend"
```

## Matched captures

[art_views.py](art_views.py) enumerates ten groups and 55 pairs. A single group runs in each background process on one side of the comparison. The seven reverse shots use the earlier [C09 rig](../cockpit-09/reverse.py) at the original settings. Keep the four neutral-material shots in a separate process. They apply grey only to the five moving grip objects in memory. The named day, night and grazing shots use the surface materials.

For a complete local set on CPU, after the source checks above, run the following from zsh. For a faster Mac run add `--cycles-device METAL` at the very end of the Blender command for a supported group, using the same device for both sides. The reviewed set used CPU for the neutral and reverse groups.

```sh
for group in pilot seated feet bank left throttle centre light reverse neutral; do
  args=("${(@f)$("$PY" -B -c 'import sys;sys.path.insert(0,sys.argv[1]);import art_views as v;w,n,j=v.GROUPS[sys.argv[2]];print(w,n,*j,sep="\n")' "$K" "$group")}")
  script="$K/art_views.py"
  if [ "$group" = reverse ]; then script="$F/cockpit-09/reverse.py"; fi
  for side in before after; do
    src="$D/V83.blend"
    if [ "$side" = after ]; then src="$D/trial.blend"; fi
    "$B" -b --factory-startup --disable-autoexec "$src" -t 4 --python-exit-code 1 \
      -P "$script" -- "$D/pairs/$side" "${args[@]}"
  done
done
```

[review_revised.py](review_revised.py) verifies the published gallery when run with no arguments. Its `--renders "$D/pairs"` option writes release evidence for the pinned files. Use a separate review folder for unpublished studies and retain their original PNGs locally.

## Studio captures

The [V84 launcher](../../studio/Open%20Tejas%20V84.command) opens a copy with the [four additional cameras](../../studio/station_views.py). Run the saved record checks from the repository root.

```sh
.venv/bin/python -B production/flight/visual/cockpit-12/station_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V84
```

To replace the published inspections on a verified V84, run both captures in sequence. Both capture steps replace published evidence. Workbench needs a fresh directory. The browser writes to `.research/v84/studio-ui` and the two launcher logs must be in `.research/v84/qa`. The [browser checker](../../studio/check_selection.py) reads the matching launcher logs. For the six live displays, keep the [plate](../../../evidence/cockpit-12/studio/pilot.off.json) at the inherited H01 projection.

```sh
set -eu
g="$PWD/.research/v84"
mkdir -p "$g/qa"
d=$(mktemp -d "$g/station-XXXXXX")
.venv/bin/python -B production/flight/visual/cockpit-12/station_studio.py --capture "$d/workbench"
TMPDIR="$d" "production/flight/studio/Open Tejas Studio.command" --v84 --test --browser \
  >"$g/qa/launcher.out" 2>"$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V84 --capture "$g/qa"
```
