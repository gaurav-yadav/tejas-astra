# C27 · Expose the right dial group

[Complete V91 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V91.blend) · [Evidence](../../../evidence/cockpit-27/README.md) · [Pedal shoulders](../cockpit-28/README.md) · [Windows checks](WINDOWS.md)

The right pad hid the principal dial in all three of our views from the seat. [The 2019 cockpit](https://x.com/delhidefence/status/1088737396886302725) shows the relationship between the side shelf and the seat from above. The photograph gives little information about the eye height or the shape under the cushion. The [game captures](../../../evidence/dcs-v80-phase7-r3/README.md) show our V80 baseline and help set the fields of view. Neither source supports deriving a physical seat profile.

## The edit

[The profile](profile_right.py) rolls the front of the right bolster down and narrows its top toward the seat. The binding and both thin cords in the same mesh follow the surface. Keep the bottom seam, both strap exits and the other side. A trial with a lateral tilt produced two extra intersections at the binding and was discarded. The current field drops each ring across its width. All numerical offsets are in the model's local art space.

Use [the dial check](dial_view.py) to distinguish a new sightline from a changed material. It samples the same surfaces on two grids offset by one pixel. Each sample tests the closest visible geometry against an unchanged control cluster. The three seated directions share an eye. The fourth position is above the cockpit. Neither sample counts nor the number of images establishes the correct pilot view. Assess the front roll and the shadow below it at normal screen size.

[C28](../cockpit-28/pad_edges.py) adds the two dark turned edges beside the pedals. Four mesh data blocks differ from V90. No map or UV change is required on the seat. The old pale handle still crosses part of the **left** display pad from some directions. Keep V91 as an intermediate art study.

## Repeat the saved-file checks

Use zsh from the project root. Run the checks against a fresh local copy. The extractors create an ignored folder per version on first use and check the contents if it already exists. Preserve divergent output for inspection.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
P="$F/cockpit-08"
O="$F/cockpit-25"
V="$F/cockpit-27"
ART=production/art/Tejas-Mk1
E=production/evidence/cockpit-27
"$PY" -B production/check.py --gate 5
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c27-XXXXXX")
echo "Using $D"
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$ART/Tejas-Mk1-V90.blend" "$D/V90.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$O/transfer_arch.py"
"$PY" -B -m unittest discover -s "$V"
"$PY" -B -m unittest discover -s "$F/cockpit-28"
lua "$P/r3_probe.lua" > "$D/input.csv"
cp "$ART/Tejas-Mk1-V91.blend" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$V/check_sight.py" -- "$D/trial.blend" "$D/input.csv" "$D/audit.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
cmp "$D/audit.json" "$E/manifest.json"
cmp "$D/motion.json" "$E/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$V/transfer_sight.py"
diff -qr build/Tejas-Mk1-V90/Textures build/Tejas-Mk1-V91/Textures
```

[Assembly](build_sight.py) evaluates the right pad and pedal edits on a separate V90 copy. Its source check requires the full parent. [Repacking](../cockpit-19/compact.py) compares the decoded Blender blocks using the existing `zstd` executable. The [Windows reader](transfer_sight.py) opens the published V91 and checks the separate moving canopy and seat curves outside the 50 inventory rows.

To make an additional editable trial after the commands above, give the script a new output name. The trial will have its own file hash. Keep the published evidence with its original master.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/V90.blend" -t 2 --python-exit-code 1 \
  -P "$V/build_sight.py" -- "$D/new.blend"
"$PY" -B "$F/cockpit-19/compact.py" "$D/new.blend" "$D/check.blend"
```

## Studio and browser

[Open Tejas Cockpit](../../studio/Open%20Tejas%20Cockpit.command) opens V91 on its own copy. The [four new inspection views](../../studio/sight91_views.py) inherit the same Studio cameras and controls as V90. The [pilot background](../../../evidence/cockpit-27/studio/pilot.off.webp) uses the same [H01 pilot projection](../hardware-h01/photo.py) and six display positions. The [recorded recipe](../../../evidence/cockpit-27/studio/pilot.off.json) uses `pilot.off`, 1552 × 873, 56 samples. Keep that camera fixed when making new inspection views.

From the repository root, verify the committed framing and selections with these commands.

```sh
.venv/bin/python -B production/flight/visual/cockpit-27/sight_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V91
```

To regenerate these captures **and replace the tracked Studio evidence**, use a dedicated working copy. The browser writes local screenshots under `.research/v91/studio-ui`. Its checker also uses the two launcher logs in `.research/v91/qa`.

```sh
set -eu
g="$PWD/.research/v91"
mkdir -p "$g/qa"
d=$(mktemp -d "$g/camera-XXXXXX")
.venv/bin/python -B production/flight/visual/cockpit-27/sight_studio.py --capture "$d/workbench"
TMPDIR="$d" "production/flight/studio/Open Tejas Studio.command" --v91 --test --browser \
  > "$g/qa/launcher.out" 2> "$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V91 --capture "$g/qa"
```

## Matched Cycles comparison

[Camera groups](sight_views.py) define 41 comparisons. 17 before images come directly from the V90 comparison. The other 24 views require new renders of both files. Each pair uses the same camera, lighting and sampling. The seven new detail captures must match the full pose, output size and focal length of the declared camera. Day and night images must retain the same camera with different lighting, including the panel.

The five R3 comparisons use a fitted viewpoint and different look directions. The game lens and lighting remain approximate. The simulator captures show V80 Phase 7.

After the saved-file checks, run the first line below to verify the [published gallery](sight_gallery.py). The remaining lines recapture one group from the same aircraft in a new directory. Metal groups are `pilot seated outside light shade bank right feet cloth`. CPU groups are `reveal bolster hood toes`. Use the same device for both sides of each pair.

```sh
"$PY" -B "$V/sight_gallery.py"
group=hood
output=$(mktemp -d "$D/sight-XXXXXX")
args=("${(@f)$("$PY" -B -c 'import sys;sys.path.insert(0,sys.argv[1]);import sight_views as v;w,n,j=v.GROUPS[sys.argv[2]];print(w,n,*j,sep="\n")' "$V" "$group")}")
driver="$F/cockpit-12/art_views.py"
case "$group" in
  reveal|bolster|hood) driver="$V/sight_views.py";;
  toes|outside|shade|right|cloth) driver="$F/cockpit-14/station_views.py";;
esac
device=()
case "$group" in
  pilot|seated|outside|light|shade|bank|right|feet|cloth) device=(--cycles-device METAL);;
esac
for side in before after; do
  src="$D/V90.blend"
  if [ "$side" = after ]; then src="$D/trial.blend"; fi
  "$B" -b --factory-startup --disable-autoexec "$src" -t 3 --python-exit-code 1 \
    -P "$driver" -- "$output/$side" $args $device
done
```

For each pair open the two PNGs and check the corresponding JSON records for source, pose, lighting and sample count. A fresh render can differ from a historical capture. The optional `--renders` argument of [the gallery checker](sight_gallery.py) takes a **complete** folder of original captures and replaces tracked evidence. Only use it in a dedicated working copy when publishing a new comparison.
