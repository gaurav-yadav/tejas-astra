# V87 · Cockpit sidewalls and display corners

[Full aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V87.blend) · [Evidence](../../../evidence/cockpit-19/README.md) · [V86 parent](../cockpit-17/README.md) · [Paint](../cockpit-20/README.md) · [Windows transfer](WINDOWS.md)

## What to compare

The [2019 Delhi Defence Review image](https://x.com/delhidefence/status/1088737396886302725) is the main reference. From the high rear viewpoint, follow each side from the lower display corner past the console. Short steps catch the light at the display ends. A long pressed shape returns below each upper sill. There is a separate pale upright on the left, with a rounded top projecting inboard. The photograph obscures the lower end and loses highlight detail on the left. Its camera position and exposure differ from the game.

The [Udayblr photograph](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) and [oblique photograph](https://x.com/strategicfront/status/1368765938586296325) help separate the sidewall, ledge and panel. The [labelled front view](https://fullafterburner.weebly.com/uploads/8/4/8/6/84869598/cockpitcomponents-copy_orig.jpg) gives context around the outer displays. The photos do not prove identical aircraft, production standard or fit. The console attachment, fold depth, fastener pattern and exact colour remain visual estimates. The upright is a fixed detail without a simulated function.

- [Side liners](wallfold.py) follow the existing rail profile. The folded sections have overlapping edges, broad bends, shorter laps and recessed fittings. Keep their finishes distinct on the two sides.
- [Corner returns](cornerstep.py) form a short step at each outer display corner. Judge them from the rocker and the outer cheek rather than the edge of the photo.
- [Left upright](pale.py) adds a tapered base, a narrow stem and a turned end. Compare the visible portion at idle and full travel from the same left-wall camera. The upright stays with the deck.
- [Paint](paint_flanks.py) starts with the extracted V86 maps. [Assembly](build_flanks.py) only extends the two C08 rail inserts and two console groups. Original vertices, faces, UVs, smoothing and swatch assignments remain at the start of each group. All four additions were created in Python on an isolated copy. Visual decisions came from direct comparison of candidate renders.

## Repeat the saved-file checks

Run in zsh from the project root using Blender 5.1.1 and the existing project Python. The following verifies the published artwork. Each run creates a scratch folder. The final extraction verifies existing output when present.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
P="$F/cockpit-08"
O="$F/cockpit-17"
V="$F/cockpit-19"
ART=production/art/Tejas-Mk1
E=production/evidence/cockpit-19
"$PY" -B production/check.py --gate 5
"$PY" -B -m unittest discover -s "$V"
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c19-XXXXXX")
echo "Using $D"
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$ART/Tejas-Mk1-V86.blend" "$D/V86.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$O/transfer_detail.py"
"$PY" -B "$V/paint_flanks.py" "$D/maps"
lua "$P/r3_probe.lua" > "$D/input.csv"
cp "$ART/Tejas-Mk1-V87.blend" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$V/check_flanks.py" -- "$D/trial.blend" "$D/maps" "$D/input.csv" "$D/audit.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
cmp "$D/audit.json" "$E/manifest.json"
cmp "$D/motion.json" "$E/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$V/transfer_flanks.py"
```

### Build an alternate trial

In the same command sequence, substitute these two commands for the line that copies V87 to `trial.blend`. Omit both `cmp` commands and the final extraction for the alternate trial. New Blender saves can have different file hashes.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/V86.blend" -t 2 --python-exit-code 1 \
  -P "$V/build_flanks.py" -- "$D/maps" "$D/native.blend"
"$PY" -B "$V/compact.py" "$D/native.blend" "$D/trial.blend"
```

The native trial exceeded the repository file limit. [Repacking](compact.py) uses the local `zstd` executable for the Mac build only. It preserves Blender’s preview and all 160 block boundaries. It decodes and compares every block of the new and original saves. The published file shrank from 105,083,572 to 104,115,856 bytes. There is no reduction in polygon count or texture resolution. Reading the checked-in file and extracting its artwork need no separate compression tool.

[Verification](check_flanks.py) reopens the aircraft and checks exact paint and geometry, protected atlas regions, original data, motion, neighbours and sampled sightlines. [Transfer](transfer_flanks.py) resolves every change through V86 first and then updates four mesh records and three maps. Use the current ten maps together.

## Studio and browser

[Open Tejas Cockpit](../../studio/Open%20Tejas%20Cockpit.command) opens V87 on its own copy. The [four new inspection views](../../studio/flank87_views.py) inherit the same Studio cameras and controls as V86. The [pilot background](../../../evidence/cockpit-19/studio/pilot.off.webp) uses the same [H01 pilot projection](../hardware-h01/photo.py) and six display positions. The [recorded recipe](../../../evidence/cockpit-19/studio/pilot.off.json) uses `pilot.off`, 1552 × 873, 56 samples. Keep that camera fixed when making new inspection views.

From the repository root, verify the committed framing and selections with these commands.

```sh
.venv/bin/python -B production/flight/visual/cockpit-19/flank_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V87
```

To regenerate these captures **and replace the tracked Studio evidence**, use a dedicated working copy. The browser writes local screenshots under `.research/v87/studio-ui`. Its checker also uses the two launcher logs in `.research/v87/qa`.

```sh
set -eu
g="$PWD/.research/v87"
mkdir -p "$g/qa"
d=$(mktemp -d "$g/camera-XXXXXX")
.venv/bin/python -B production/flight/visual/cockpit-19/flank_studio.py --capture "$d/workbench"
TMPDIR="$d" "production/flight/studio/Open Tejas Studio.command" --v87 --test --browser \
  > "$g/qa/launcher.out" 2> "$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V87 --capture "$g/qa"
```

## Matched Cycles comparison

[Camera groups](flank_views.py) define 59 pairs. [Verify the saved gallery](flank_gallery.py) with the first command below after the saved-file checks above. The viewer links 49 before images directly to the V86 gallery. The 10 other comparisons have new originals for both versions. The five simulator views all use the same fitted eye, with different view directions and fields of view. The framing is approximate.

The rest of this example recaptures a group of pairs from the published artwork, using a fresh folder and one background Blender session per aircraft. Run the existing shell setup first. Set `group` to one of the keys in `GROUPS`. The published Metal groups are `pilot seated bank left light outside shade`. The CPU groups are `guide lip shelf junction lining`.

```sh
"$PY" -B "$V/flank_gallery.py"
group=junction
output=$(mktemp -d "$D/flank-XXXXXX")
args=("${(@f)$("$PY" -B -c 'import sys;sys.path.insert(0,sys.argv[1]);import flank_views as v;w,n,j=v.GROUPS[sys.argv[2]];print(w,n,*j,sep="\n")' "$V" "$group")}")
driver="$F/cockpit-12/art_views.py"
case "$group" in
  junction|lining) driver="$V/flank_views.py";;
  lip|shelf) driver="$F/cockpit-17/edge_views.py";;
  guide|outside|shade) driver="$F/cockpit-14/station_views.py";;
esac
device=()
case "$group" in
  pilot|seated|bank|left|light|outside|shade) device=(--cycles-device METAL);;
esac
for side in before after; do
  src="$D/V86.blend"
  if [ "$side" = after ]; then src="$D/trial.blend"; fi
  "$B" -b --factory-startup --disable-autoexec "$src" -t 3 --python-exit-code 1 \
    -P "$driver" -- "$output/$side" $args $device
done
```

For each pair open the two PNGs and check the corresponding JSON records for source, pose, lighting and sample count. A fresh render can differ from a historical capture. The optional `--renders` argument of [the gallery checker](flank_gallery.py) takes a **complete** folder of original captures and replaces tracked evidence. Only use it in a dedicated working copy when publishing a new comparison.
