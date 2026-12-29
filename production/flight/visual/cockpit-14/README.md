# V85 · Pilot station and soft trim

[Whole aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V85.blend) · [Evidence](../../../evidence/cockpit-14/README.md) · [V84 source](../cockpit-12/README.md) · [Right deck and fabric](../cockpit-15/README.md) · [Windows](WINDOWS.md)

**Visual hold.** The [tray edge](../../../evidence/cockpit-14/review.html#edgeBank/day/split) and [lower edge](../../../evidence/cockpit-14/review.html#skirtR/day/split) show a shading defect at the right skirt. The [cushion](../../../evidence/cockpit-14/review.html#pad/day/split) also shows coarse ripples. Keep this revision for comparison. The optional [pilot-only extraction](../cockpit-16/README.md) inherits it.

This revision starts with the complete V84. The geometry and textures were generated with Python, then reviewed in Blender renders. All dimensions here refer to the local artwork. Control functions, panel labels and physical dimensions cannot be inferred from the model.

## Areas to inspect

| Area | What changed | Source |
| --- | --- | --- |
| Throttle | A mould seam and small tactile shapes on the moving shell. A folded channel, lip and cover stay with the fixed console. | [Shell](palm.py) · [Guide](guide_l.py) |
| Left controls | Two levels of fittings, small inserts and a clearer divide around the slot. The lever can still obscure the high keys. | [Port bank](paired_l.py) · [Printed indices](transfer_ink.py) |
| Both sidewalls | Short pressed runs and separate fittings replace the heavier repeating rail details. | [Rails](rails.py) |
| Feet | Deeper top edges on the two pads, open space above the heel trays and separate scuff patterns. Pedals remain fixed. | [Footwells](wells.py) · [Wear](worn.py) |
| Right controls | A lower window bank clears the display rocker in five seated projections. Two ranks of controls sit on a stepped plate. | [C15](../cockpit-15/README.md) |
| Stick base and seat | Soft folds and a reshaped front edge. Three fabric swatches follow the existing UV layout. | [C15](../cockpit-15/README.md#soft-surfaces) |

[Station assembly](station.py) uses the existing eleven C08 object names and two C09 names. [Finishing](finish.py) changes eleven C08 areas including six new tiles, plus three C09 areas. The C08 light mask stays byte-identical. [Lineage](lineage.py) selects the latest mesh record for each part and the current sheet for each material. The choice matters for shared swatches and for the two lap folds inherited from V83.

## Recheck the published file

Use the existing project environment on Mac. The saved revision used Blender 5.1.1. Run from the root in zsh. The local extraction folders are dedicated to these revisions. A second extraction checks the previous bytes.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
P="$F/cockpit-08"
K="$F/cockpit-12"
O="$F/cockpit-14"
ART=production/art/Tejas-Mk1
"$PY" -B production/check.py --gate 5
"$PY" -B -m unittest discover -s "$O"
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c14-XXXXXX")
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$ART/Tejas-Mk1-V84.blend" "$D/V84.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$K/transfer_revised.py"
"$PY" -B "$O/finish.py" "$D/maps"
lua "$P/r3_probe.lua" > "$D/input.csv"
cp "$ART/Tejas-Mk1-V85.blend" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$O/verify_station.py" -- "$D/trial.blend" "$D/maps" "$D/input.csv" "$D/audit.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$O/transfer_station.py"
```

For a fresh trial, substitute the following for the line copying V85 to `trial.blend`. The builder refuses an existing output. A new save can have a different hash. The transfer and published-gallery checks always target the released file.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/V84.blend" -t 2 --python-exit-code 1 \
  -P "$O/make_station.py" -- "$D/maps" "$D/trial.blend"
```

[Verification](verify_station.py) checks the stored surfaces against the builder, compares unrelated objects, graphs and pixels with V84, and replays 33 Mac input cases. [Contacts](clearances.py) follow connected shells to a support. The power grip starts at its own moving shoe. The checker also records nearby fixed intersections. It samples 225 stick positions, 111 throttle positions and 97 canopy poses with the lever at rest and at full travel. The [separate motion test](../cockpit-08/motion.py) compares authored actions over 673 frames.

[Sightlines](sightlines.py) projects evaluated triangle edges and samples overlapping image columns. It compares the two rockers and the adjacent shelf details separately. A positive gap in one view cannot certify general visibility. Check the same fitted cameras in the renders as well as in the game.


## Matched pairs

[Camera groups](station_views.py) reuse eight V84 groups and add six. V84 already supplies 44 correctly framed, full-resolution originals from the previous comparison. Its compressed previews alone cannot recover the original PNGs. Use the following to recapture both sides locally, running each group in a separate Blender process. Both jobs in a pair should use the same rendering device. The review used Metal for the eight common groups, cloth, outside and shade. Guide, dials and toes used CPU. The example recaptures on CPU for local inspection. To republish the original comparison, match the recorded devices and use the published V85.

```sh
mkdir -p "$D/pairs/before" "$D/pairs/after"
for group in pilot seated feet bank left throttle centre light toes guide dials cloth outside shade; do
  args=("${(@f)$("$PY" -B -c 'import sys;sys.path.insert(0,sys.argv[1]);import station_views as v;w,n,j=v.GROUPS[sys.argv[2]];print(w,n,*j,sep="\n")' "$O" "$group")}")
  script="$K/art_views.py"
  case "$group" in
    toes|guide|dials|cloth|outside|shade) script="$O/station_views.py";;
  esac
  for side in before after; do
    src="$D/V84.blend"
    if [ "$side" = after ]; then src="$D/trial.blend"; fi
    "$B" -b --factory-startup --disable-autoexec "$src" -t 5 --python-exit-code 1 \
      -P "$script" -- "$D/pairs/$side" $args
  done
done
```

To verify the committed evidence run `"$PY" -B "$O/station_gallery.py"`. The optional `--renders "$D/pairs"` **publishes into the tracked gallery**. Use only in a working copy intended to replace the review evidence.

## Studio and browser

[Open Tejas Cockpit](../../studio/Open%20Tejas%20Cockpit.command) launches V85 in a fresh copy. Choose [one of four new angles](../../studio/detail85_views.py) in the Blender camera selector. From the repository root, verify the published framing and selections with these two commands.

```sh
.venv/bin/python -B production/flight/visual/cockpit-14/detail_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V85
```

The blank display apertures use the [H01 pilot projection](../hardware-h01/photo.py) on the V85 copy at 1552 × 873, 56 samples, `pilot.off`. [The saved recipe](../../../evidence/cockpit-14/studio/pilot.off.json) records that background. The six browser canvases are placed over it. Do not move this eye to compose an inspection view.

To regenerate the inspections **and replace the checked-in Studio evidence**, use a clean work area and the published master. The browser test writes its own selection screenshots under `.research/v85/studio-ui`. The selection checker expects the corresponding two launcher logs in `.research/v85/qa`.

```sh
set -eu
g="$PWD/.research/v85"
mkdir -p "$g/qa"
d=$(mktemp -d "$g/camera-XXXXXX")
.venv/bin/python -B production/flight/visual/cockpit-14/detail_studio.py --capture "$d/workbench"
TMPDIR="$d" "production/flight/studio/Open Tejas Studio.command" --v85 --test --browser \
  > "$g/qa/launcher.out" 2> "$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V85 --capture "$g/qa"
```
