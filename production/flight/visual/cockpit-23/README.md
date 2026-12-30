# V89 · Floor joints and right console

[Complete aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V89.blend) · [Evidence](../../../evidence/cockpit-23/README.md) · [Tray and plates](../cockpit-24/README.md) · [Windows](WINDOWS.md)

The parent is the complete [V88](../../../evidence/cockpit-21/README.md). Four fixed meshes change. [The two pan joints](pan_joint.py) sit in the area between the heel inserts and pedal faces. [The right console](../cockpit-24/README.md) gains a folded edge and a few shallow recesses. All edits use Python in an isolated Blender copy. Visual comparison determined the outlines and which of three edge trials to keep.

## What the photographs support

In the [2019 empty cockpit](https://x.com/delhidefence/status/1088737396886302725) follow the faint transverse line and dark points between the left pedal and the near edge of the floor. The stick and seat hide the centre of the pan. The [older photo](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) shows a similarly broad clear region but the finish and other details differ. The two pans in this model share a profile. Their hardware count, depth and symmetry are provisional. The broad tread faces, wear and rounded rims come from earlier passes.

The [assembly](build_relief.py) uses the existing C08 mesh builders and [recorded UV layout](controls_uv.json). [The four replacements](recesses.py) need no extra swatches, letters, lamps or controls. The lower and upper seat pieces retain the V88 versions. Check the approved Phase 7 instrument cluster in the same seated framing before accepting changes around its edges.

## Repeat the saved-file checks

Use zsh at the project root with the installed Mac environment. These commands create a new research folder. Each extractor writes an ignored build folder on first use and verifies its existing files on a repeat run. Preserve a folder if it fails verification.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
P="$F/cockpit-08"
O="$F/cockpit-21"
V="$F/cockpit-23"
ART=production/art/Tejas-Mk1
E=production/evidence/cockpit-23
"$PY" -B production/check.py --gate 5
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c23-XXXXXX")
echo "Using $D"
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$ART/Tejas-Mk1-V88.blend" "$D/V88.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$O/transfer_seat.py"
"$PY" -B -m unittest discover -s "$V"
"$PY" -B -m unittest discover -s "$F/cockpit-24"
lua "$P/r3_probe.lua" > "$D/input.csv"
cp "$ART/Tejas-Mk1-V89.blend" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$V/check_relief.py" -- "$D/trial.blend" "$D/input.csv" "$D/audit.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
cmp "$D/audit.json" "$E/manifest.json"
cmp "$D/motion.json" "$E/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$V/transfer_relief.py"
```

[The saved-file audit](check_relief.py) checks shapes and UVs against the art modules, the four edited surfaces against nearby geometry, the inherited appearance and the movement of the grips and canopy. It also checks the five pilot views and repeats the local R3 input trace. [The motion comparison](../cockpit-08/motion.py) is a separate check on the 673 authored frames. The two `cmp` commands compare the results with the reports from the exact saved aircraft.

## Make a new trial

Replace the line that copies the V89 aircraft to `trial.blend` with the two commands below in a fresh run. Omit both `cmp` lines and the final extraction. A separate save can have a different hash.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/V88.blend" -t 2 --python-exit-code 1 -P "$V/build_relief.py" -- "$D/raw.blend"
"$PY" -B "$F/cockpit-19/compact.py" "$D/raw.blend" "$D/trial.blend"
```

[Repacking](../cockpit-19/compact.py) checks the decoded bytes of each compressed block using the existing `zstd` executable. The published Blender aircraft opens directly. The [Windows inventory](transfer_relief.py) checks all four replaced rows against the saved meshes and recovers the same ten packed texture maps as V88. The [tests](test_transfer.py) check that replacing a C08 mesh cannot silently change the ownership of the seat and boot artwork.

## Studio and browser

[Open Tejas Cockpit](../../studio/Open%20Tejas%20Cockpit.command) opens V89 on its own copy. The [four new inspection views](../../studio/relief89_views.py) inherit the same Studio cameras and controls as V88. The [pilot background](../../../evidence/cockpit-23/studio/pilot.off.webp) uses the same [H01 pilot projection](../hardware-h01/photo.py) and six display positions. The [recorded recipe](../../../evidence/cockpit-23/studio/pilot.off.json) uses `pilot.off`, 1552 × 873, 56 samples. Keep that camera fixed when making new inspection views.

From the repository root, verify the committed framing and selections with these commands.

```sh
.venv/bin/python -B production/flight/visual/cockpit-23/relief_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V89
```

To regenerate these captures **and replace the tracked Studio evidence**, use a dedicated working copy. The browser writes local screenshots under `.research/v89/studio-ui`. Its checker also uses the two launcher logs in `.research/v89/qa`.

```sh
set -eu
g="$PWD/.research/v89"
mkdir -p "$g/qa"
d=$(mktemp -d "$g/camera-XXXXXX")
.venv/bin/python -B production/flight/visual/cockpit-23/relief_studio.py --capture "$d/workbench"
TMPDIR="$d" "production/flight/studio/Open Tejas Studio.command" --v89 --test --browser \
  > "$g/qa/launcher.out" 2> "$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V89 --capture "$g/qa"
```

## Matched Cycles comparison

[Camera groups](relief_views.py) define 45 pairs. [Verify the saved gallery](relief_gallery.py) with the first command below after the saved-file checks above. The viewer links 26 before images directly to the V88 gallery. The 19 other comparisons have new originals for both versions. The five simulator views all use the same fitted eye, with different view directions and fields of view. The framing is approximate.

The rest of this example recaptures a group of pairs from the published artwork, using a fresh folder and one background Blender session per aircraft. Run the existing shell setup first. Set `group` to one of the keys in `GROUPS`. The published Metal groups are `pilot seated outside light shade feet bank shadows right`. The CPU groups are `toes dials edge panel floor`.

```sh
"$PY" -B "$V/relief_gallery.py"
group=edge
output=$(mktemp -d "$D/relief-XXXXXX")
args=("${(@f)$("$PY" -B -c 'import sys;sys.path.insert(0,sys.argv[1]);import relief_views as v;w,n,j=v.GROUPS[sys.argv[2]];print(w,n,*j,sep="\n")' "$V" "$group")}")
driver="$F/cockpit-12/art_views.py"
case "$group" in
  edge|panel|floor) driver="$V/relief_views.py";;
  toes|outside|shade|right|dials) driver="$F/cockpit-14/station_views.py";;
esac
device=()
case "$group" in
  pilot|seated|outside|light|shade|feet|bank|shadows|right) device=(--cycles-device METAL);;
esac
for side in before after; do
  src="$D/V88.blend"
  if [ "$side" = after ]; then src="$D/trial.blend"; fi
  "$B" -b --factory-startup --disable-autoexec "$src" -t 3 --python-exit-code 1 \
    -P "$driver" -- "$output/$side" $args $device
done
```

For each pair open the two PNGs and check the corresponding JSON records for source, pose, lighting and sample count. A fresh render can differ from a historical capture. The optional `--renders` argument of [the gallery checker](relief_gallery.py) takes a **complete** folder of original captures and replaces tracked evidence. Only use it in a dedicated working copy when publishing a new comparison.
