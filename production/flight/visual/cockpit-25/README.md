# V90 · The right canopy arch

[Complete aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V90.blend) · [Evidence](../../../evidence/cockpit-25/README.md) · [Profiles](../cockpit-26/README.md) · [Windows](WINDOWS.md)

V90 starts with the complete [V89](../../../evidence/cockpit-23/README.md) and extends **one existing moving mesh**, `SM_TJ_In_ArchFixings`. Its object, canopy parent, three material overrides, modifier stack and original fasteners remain. The local forms use artist coordinates. No new input or action drives them.

## How to find the features

Use the main view in the Indian Air Force [LIMA 2019 recording](https://www.youtube.com/watch?v=osG6GuHuBPg&t=185s). The inset uses a different camera.

- Around [03:05.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=185s) follow the inside of the curved rail from the top insert toward the right mirror. A short divider crosses the two fields. At [03:18](https://www.youtube.com/watch?v=osG6GuHuBPg&t=198s) the narrow lower edge is easier to distinguish from the adjacent reflections.
- Around [03:07.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) and [03:08.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=188s) look below the right mirror for a curved dark projection, a short shelf breaking the edge silhouette and bright points at the corners. Use [03:36](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) as a wider check on how little of this enters the forward view.

These are nearby frames of a single recording. The rear camera is high and offset to the right. The occupant, glare and wide lens obscure parts of the arch. A specific serial and a match to every Mk1 variant cannot be established from this view. The moving attachment, exact shape, fastener count and finish are provisional. The selected placement keeps the trim on the same inner assembly as the mirrors in this model. The left side and the space below the shelf stay as they were.

## Repeat the saved-file checks

From the full checkout on the research Mac, run the following with zsh and the installed Blender and Python environment. The extractor makes a separate ignored build folder or verifies an existing one. Preserve any local content that fails comparison. The checks run against copies under `.research`.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
P="$F/cockpit-08"
O="$F/cockpit-23"
V="$F/cockpit-25"
ART=production/art/Tejas-Mk1
E=production/evidence/cockpit-25
"$PY" -B production/check.py --gate 5
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c25-XXXXXX")
echo "Using $D"
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$ART/Tejas-Mk1-V89.blend" "$D/V89.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$O/transfer_relief.py"
"$PY" -B -m unittest discover -s "$V"
"$PY" -B -m unittest discover -s "$F/cockpit-26"
lua "$P/r3_probe.lua" > "$D/input.csv"
cp "$ART/Tejas-Mk1-V90.blend" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$V/check_arch.py" -- "$D/trial.blend" "$D/input.csv" "$D/audit.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
cmp "$D/audit.json" "$E/manifest.json"
cmp "$D/motion.json" "$E/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$V/transfer_arch.py"
diff -qr build/Tejas-Mk1-V89 build/Tejas-Mk1-V90
```

[Saved-file checks](check_arch.py) compare the archive with V89, verify the original and added surfaces, and repeat the existing control checks. [The canopy audit](trim_audit.py) separates the evaluated islands, checks the attachment of each group to the liner and looks for unintended contact. It samples both opening and closing, including the hold. It checks visible fixed neighbours whose bounds come near the added surfaces. Sparse sampling can miss contact between poses. The two `cmp` lines are for the published save.

## Make a new trial

In a fresh run, replace the command copying V90 to `trial.blend` with these two lines. Leave out both `cmp` lines, the final V90 extraction and the folder comparison. A new save can have a different hash.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/V89.blend" -t 2 --python-exit-code 1 -P "$V/build_arch.py" -- "$D/raw.blend"
"$PY" -B "$F/cockpit-19/compact.py" "$D/raw.blend" "$D/trial.blend"
```

[Assembly](build_arch.py) runs in Python on an isolated copy. The [surface mapping](arch.py) follows the existing liner loops and keeps the original order of the material slots. [Repacking](../cockpit-19/compact.py) verifies the decoded bytes with the existing `zstd` executable. Opening the published master does not require the repacker.

The [transfer reader](transfer_arch.py) checks the moving arch separately. Its three material overrides are outside the four UV atlases. The 50-row control inventory and ten extracted maps should be identical to V89. Carry the moving geometry and its parent from the full master. The [Windows guide](WINDOWS.md) distinguishes the original mesh count from the evaluated silhouette.

## Studio and browser

[Open Tejas Cockpit](../../studio/Open%20Tejas%20Cockpit.command) opens V90 on its own copy. The [four new inspection views](../../studio/arch90_views.py) inherit the same Studio cameras and controls as V89. The [pilot background](../../../evidence/cockpit-25/studio/pilot.off.webp) uses the same [H01 pilot projection](../hardware-h01/photo.py) and six display positions. The [recorded recipe](../../../evidence/cockpit-25/studio/pilot.off.json) uses `pilot.off`, 1552 × 873, 56 samples. Keep that camera fixed when making new inspection views.

From the repository root, verify the committed framing and selections with these commands.

```sh
.venv/bin/python -B production/flight/visual/cockpit-25/arch_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V90
```

To regenerate these captures **and replace the tracked Studio evidence**, use a dedicated working copy. The browser writes local screenshots under `.research/v90/studio-ui`. Its checker also uses the two launcher logs in `.research/v90/qa`.

```sh
set -eu
g="$PWD/.research/v90"
mkdir -p "$g/qa"
d=$(mktemp -d "$g/camera-XXXXXX")
.venv/bin/python -B production/flight/visual/cockpit-25/arch_studio.py --capture "$d/workbench"
TMPDIR="$d" "production/flight/studio/Open Tejas Studio.command" --v90 --test --browser \
  > "$g/qa/launcher.out" 2> "$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V90 --capture "$g/qa"
```

## Matched Cycles comparison

[Camera groups](arch_views.py) define 37 pairs. [Verify the saved gallery](arch_gallery.py) with the first command below after the saved-file checks above. The viewer links 17 before images directly to the V89 gallery. The 20 other comparisons have new originals for both versions. The five simulator views all use the same fitted eye, with different view directions and fields of view. The framing is approximate.

The two high views reuse the [R32 camera record](../../../evidence/mac-visual-r32/captures.json). Its positions are relative to the aircraft. The [C08 renderer](../cockpit-08/render.py) stores the camera in world space. In both saved aircraft the root at frame 1 has identity axes and a Z translation of −0.266 in model units. An early check compared the two coordinate systems directly. Applying the parked transform gives a maximum matrix element difference below 0.00000013 for A2 and A3, with equal focal lengths. This tests the Blender cameras only. The source optics remain estimates.

The rest of this example recaptures a group of pairs from the published artwork, using a fresh folder and one background Blender session per aircraft. Run the existing shell setup first. Set `group` to one of the keys in `GROUPS`. The published Metal groups are `pilot seated outside light shade offset travel`. The CPU groups are `elbow lining follow`.

```sh
"$PY" -B "$V/arch_gallery.py"
"$PY" -B -m unittest discover -s "$V" -p test_arch_gallery.py
group=elbow
output=$(mktemp -d "$D/arch-XXXXXX")
args=("${(@f)$("$PY" -B -c 'import sys;sys.path.insert(0,sys.argv[1]);import arch_views as v;w,n,j=v.GROUPS[sys.argv[2]];print(w,n,*j,sep="\n")' "$V" "$group")}")
driver="$F/cockpit-12/art_views.py"
case "$group" in
  offset|elbow|lining|travel|follow) driver="$V/arch_views.py";;
  outside|shade) driver="$F/cockpit-14/station_views.py";;
esac
device=()
case "$group" in
  pilot|seated|outside|light|shade|offset|travel) device=(--cycles-device METAL);;
esac
for side in before after; do
  src="$D/V89.blend"
  if [ "$side" = after ]; then src="$D/trial.blend"; fi
  "$B" -b --factory-startup --disable-autoexec "$src" -t 3 --python-exit-code 1 \
    -P "$driver" -- "$output/$side" $args $device
done
```

For each pair open the two PNGs and check the corresponding JSON records for source, pose, lighting and sample count. A fresh render can differ from a historical capture. The optional `--renders` argument of [the gallery checker](arch_gallery.py) takes a **complete** folder of original captures and replaces tracked evidence. Only use it in a dedicated working copy when publishing a new comparison.
