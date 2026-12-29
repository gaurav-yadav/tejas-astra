# V88 · Seat and footwells

[Full V88 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V88.blend) · [Review](../../../evidence/cockpit-21/README.md) · [V87 parent](../cockpit-19/README.md) · [C22 surfaces](../cockpit-22/README.md) · [Windows](WINDOWS.md)

The complete V87 file supplies the exterior, cockpit, lighting and animation. [Assembly](build_seat.py) changes two fixed C09 meshes and four C08 and C09 images in a new copy. The modelling, texture adjustments and comparisons are scripted. The choice of profile and finish came from visual checks at the same angles. No live Blender edits were made.

## How to inspect the differences

- [Lap fold](keeper.py) adds a doubled end to the pilot's left webbing and a dark support under the circular fitting. Keep the existing web and clamp. The support settles into the seat and meets the strap end. Inspect the curl and the line where the upper ply returns onto the strap. Take particular care to compare both edges at low angles.
- [Stick gaiter](drape.py) presses down six of the free rings on the V85 loft. The boot stays fixed around the existing moving band. The settled folds converge unevenly around the front and rear. Three render studies informed that choice. A zero blend retains the reference mesh. The shape at full blend is an artist's interpretation.
- [The 2019 empty seat](https://x.com/delhidefence/status/1088737396886302725) shows diagonal bunching and overlapping webbing near the round release. The centre stick hides part of the gaiter. The high camera and hard highlights limit estimates of thickness and colour. The two footwells show more muted centres and clearer rims than the earlier paint study. The configuration, exact mounting and age of the fittings are uncertain.
- [Wear](seat_wear.py) uses the V87 extraction. The [surface notes](../cockpit-22/README.md) describe which colour, height and roughness channels changed. No light, new click target, moving pedal, strap behaviour or interactive release was added.

## Repeat the saved-file checks

Use zsh at the project root with the existing Blender 5.1.1 and project Python. The first extraction produces the V87 inputs needed by the wear tests. Repeating it checks any existing output. Preserve a divergent build separately if the check fails.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
P="$F/cockpit-08"
O="$F/cockpit-19"
V="$F/cockpit-21"
ART=production/art/Tejas-Mk1
E=production/evidence/cockpit-21
"$PY" -B production/check.py --gate 5
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c21-XXXXXX")
echo "Using $D"
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$ART/Tejas-Mk1-V87.blend" "$D/V87.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$O/transfer_flanks.py"
"$PY" -B -m unittest discover -s "$V"
"$PY" -B "$V/seat_wear.py" "$D/maps"
lua "$P/r3_probe.lua" > "$D/input.csv"
cp "$ART/Tejas-Mk1-V88.blend" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$V/check_seat.py" -- "$D/trial.blend" "$D/maps" "$D/input.csv" "$D/audit.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
cmp "$D/audit.json" "$E/manifest.json"
cmp "$D/motion.json" "$E/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$V/transfer_seat.py"
```

The two `cmp` checks compare the published aircraft against the checked-in manifests. [Saved-file verification](check_seat.py) checks protected pixels and channels, original objects and curves, UVs, winding, shading, contact with the seat, canopy poses and moving controls. [Additional contact checks](support.py) distinguish the two added shells. The separate timeline comparison uses every authored frame. The image hashes and input trace apply to the exact saved file.

## Make a fresh trial

In a new run, replace the command that copies V88 to `trial.blend` with these two lines. Use the same checks on that trial. Omit both `cmp` lines and the final V88 extraction. Blender saves can have different hashes.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/V87.blend" -t 2 --python-exit-code 1 -P "$V/build_seat.py" -- "$D/maps" "$D/raw.blend"
"$PY" -B "$O/compact.py" "$D/raw.blend" "$D/trial.blend"
```

[Lossless repacking](../cockpit-19/compact.py) uses the existing local `zstd` tool. The published Blender file opens directly. It preserves the 160 decoded blocks of the original save, including the preview and mesh data. [Transfer](transfer_seat.py) lists 50 moving and fixed meshes and writes ten verified maps. [Inventory resolution](vacant.py) follows the seat's history. The boot belongs to the earlier lower assembly. The lap tab is specified by the later upper seat record even though both use C09.

## Studio and browser

[Open Tejas Cockpit](../../studio/Open%20Tejas%20Cockpit.command) opens V88 on its own copy. The [four new inspection views](../../studio/web88_views.py) inherit the same Studio cameras and controls as V87. The [pilot background](../../../evidence/cockpit-21/studio/pilot.off.webp) uses the same [H01 pilot projection](../hardware-h01/photo.py) and six display positions. The [recorded recipe](../../../evidence/cockpit-21/studio/pilot.off.json) uses `pilot.off`, 1552 × 873, 56 samples. Keep that camera fixed when making new inspection views.

From the repository root, verify the committed framing and selections with these commands.

```sh
.venv/bin/python -B production/flight/visual/cockpit-21/webbing_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V88
```

To regenerate these captures **and replace the tracked Studio evidence**, use a dedicated working copy. The browser writes local screenshots under `.research/v88/studio-ui`. Its checker also uses the two launcher logs in `.research/v88/qa`.

```sh
set -eu
g="$PWD/.research/v88"
mkdir -p "$g/qa"
d=$(mktemp -d "$g/camera-XXXXXX")
.venv/bin/python -B production/flight/visual/cockpit-21/webbing_studio.py --capture "$d/workbench"
TMPDIR="$d" "production/flight/studio/Open Tejas Studio.command" --v88 --test --browser \
  > "$g/qa/launcher.out" 2> "$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V88 --capture "$g/qa"
```

## Matched Cycles comparison

[Camera groups](webbing_views.py) define 47 pairs. [Verify the saved gallery](webbing_gallery.py) with the first command below after the saved-file checks above. The viewer links 17 before images directly to the V87 gallery. The 30 other comparisons have new originals for both versions. The five simulator views all use the same fitted eye, with different view directions and fields of view. The framing is approximate.

The rest of this example recaptures a group of pairs from the published artwork, using a fresh folder and one background Blender session per aircraft. Run the existing shell setup first. Set `group` to one of the keys in `GROUPS`. The published Metal groups are `pilot seated outside light shade feet centre cloth`. The CPU groups are `toes belt graze`.

```sh
"$PY" -B "$V/webbing_gallery.py"
group=graze
output=$(mktemp -d "$D/webbing-XXXXXX")
args=("${(@f)$("$PY" -B -c 'import sys;sys.path.insert(0,sys.argv[1]);import webbing_views as v;w,n,j=v.GROUPS[sys.argv[2]];print(w,n,*j,sep="\n")' "$V" "$group")}")
driver="$F/cockpit-12/art_views.py"
case "$group" in
  belt|graze) driver="$V/webbing_views.py";;
  toes|cloth|outside|shade) driver="$F/cockpit-14/station_views.py";;
esac
device=()
case "$group" in
  pilot|seated|outside|light|shade|feet|centre|cloth) device=(--cycles-device METAL);;
esac
for side in before after; do
  src="$D/V87.blend"
  if [ "$side" = after ]; then src="$D/trial.blend"; fi
  "$B" -b --factory-startup --disable-autoexec "$src" -t 3 --python-exit-code 1 \
    -P "$driver" -- "$output/$side" $args $device
done
```

For each pair open the two PNGs and check the corresponding JSON records for source, pose, lighting and sample count. A fresh render can differ from a historical capture. The optional `--renders` argument of [the gallery checker](webbing_gallery.py) takes a **complete** folder of original captures and replaces tracked evidence. Only use it in a dedicated working copy when publishing a new comparison.
