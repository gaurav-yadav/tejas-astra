# C11 · V83 cabin assembly and checks

[Saved V83](../../../art/Tejas-Mk1/Tejas-Mk1-V83.blend) · [Evidence](../../../evidence/cockpit-10/README.md) · [C10 upper seat](../cockpit-10/README.md) · [Windows extraction](WINDOWS.md) · [Parent V82](../cockpit-09/README.md)

One Blender save combines the C10 seat and this pair of fixed liners. [Assembly](assemble_cabin.py) reads a fresh copy of the reviewed V82. The C10 pass keeps the original seat location and lap fittings. [Trim](rim_parts.py) reads the two original sections directly from that copy in aircraft-root coordinates. [Seal](seal.py) preserves the seven points at each crown station, including the right-side jog. [Ledge](ledge.py) adds a folded inner face and small heads below it. [Paint](enamel.py) and [layout](rim_maps.py) generate the two trim maps. Geometry, UVs, material setup and assembly use code. Visual judgements came from comparing photographs with test renders.

## Verify a saved model

Run from the repository root on the research Mac with the existing Blender 5.1.1, Lua and project Python environment. The root aircraft stays untouched. Commands below create an isolated scratch directory and a local extraction of the V82 maps needed for the three lower cloth swatches. They leave the V83 file intact.

```sh
set -eu
P=production/flight/visual/cockpit-08
Q=production/flight/visual/cockpit-09
T=production/flight/visual/cockpit-10
J=production/flight/visual/cockpit-11
A=production/art/Tejas-Mk1
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
"$PY" -B production/check.py --gate 5
"$PY" -B -m unittest discover -s "$T"
"$PY" -B -m unittest discover -s "$J"
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c11-review-XXXXXX")
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$A/Tejas-Mk1-V82.blend" "$D/V82.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$Q/transfer.py"
"$PY" -B "$T/seat_atlas.py" "$D/seat"
"$PY" -B "$J/rim_maps.py" "$D/trim"
lua "$P/r3_probe.lua" > "$D/probe.csv"
cp "$A/Tejas-Mk1-V83.blend" "$D/trial.blend"
# For a new build use the next command in place of the V83 copy.
# "$B" -b --factory-startup --disable-autoexec "$D/V82.blend" -t 4 --python-exit-code 1 -P "$J/assemble_cabin.py" -- "$D/seat" "$D/trim" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 4 --python-exit-code 1 \
  -P "$J/check_cabin.py" -- "$D/trial.blend" "$D/seat" "$D/trim" "$D/probe.csv" "$D/manifest.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 4 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$J/transfer_cabin.py"
```

[Reopen checks](check_cabin.py) start on an isolated copy of V80 to satisfy the inherited source check. They load the saved V82, then the candidate, checking the retained data and comparing the decoded pixels outside the three lower swatches. [Contacts](contacts.py) includes a sampled canopy sweep and [motion](../cockpit-08/motion.py) compares every authored integer frame. The final extraction always reads the **published** aircraft. Both the saved byte hash and its matching evidence matter. A new Blender save or image library can produce different bytes. Recheck and recapture any changed source before associating it with a revision.

## Matched renders

[Stills](stills.py) defines ten groups and 39 camera and light combinations. The same script runs once per group per source. Each comparison uses a copy of V82 for `before` and a copy of V83 for `after`. Use clean output folders under `.research`. Run both sides of a group on the same device. For example, with the saved copies above, the first group uses the following command on each aircraft.

```sh
for side in before after; do
  src="$D/V82.blend"
  if [ "$side" = after ]; then src="$D/trial.blend"; fi
  "$B" -b --factory-startup --disable-autoexec "$src" -t 6 --python-exit-code 1 \
    -P "$J/stills.py" -- "$D/pairs/$side" 3440 40 lap.day pilot.day left.day right.day --cycles-device METAL
done
```

Use `GROUPS` for the remaining width, sample count and view names. The seat, rim and side detail cameras move off the pilot eye. The pilot retains ordinary night exposure. The two night liner inspections use +1.5 EV and the night seat uses +3 EV on both aircraft. These are diagnostic brackets. The rendered cameras record the lights, pose, lens, grade, input and source. The [comparison check](cabin_gallery.py) also verifies the fitted pilot framing against the earlier C08 records.

Raw sources stay local. The gallery publisher writes the review set when invoked with `--renders`. Its default mode only checks published material. Run `"$PY" -B "$J/cabin_gallery.py"` after the complete set is present.

## Studio captures

The [Mac launcher](../../studio/Open%20Tejas%20Cockpit.command) selects V83 on an isolated copy. The [Workbench check](cabin_studio.py) compares the 11 older inspection cameras with V82 before adding four new positions. The [browser check](../../studio/check_selection.py) ties camera selection to Blender readback and the saved framing. The screen with the camera menu and the camera view itself are separate images.

To verify the saved evidence without opening a scene, run the following commands from the project root.

```sh
.venv/bin/python -B production/flight/visual/cockpit-11/cabin_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V83
```

To publish replacement captures from a verified release, choose a fresh Workbench folder. These commands update the V83 evidence. Keep the panel plate at the H01 projection so the six screen overlays register correctly.

```sh
g=.research/v83
mkdir -p "$g/qa"
.venv/bin/python -B production/flight/visual/cockpit-11/cabin_studio.py --capture "$g/new-workbench"
"production/flight/studio/Open Tejas Cockpit.command" --test --browser >"$g/qa/launcher.out" 2>"$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V83 --capture "$g/qa"
```

A browser session uses a short connection lease. If a busy machine drops the local session, treat that run as failed and rerun it before reporting a pass.
