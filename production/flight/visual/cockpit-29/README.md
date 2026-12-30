# C29 · Left key clearance

[Full V92 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V92.blend) · [Evidence](../../../evidence/cockpit-29/README.md) · [Right switch inserts](../cockpit-30/README.md) · [Windows](WINDOWS.md)

## What we can see

The [2019 Delhi Defence Review photograph](https://x.com/delhidefence/status/1088737396886302725) shows a pale rolled end inboard of the left sidewall. The [Udayblr view](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) and [oblique view](https://x.com/strategicfront/status/1368765938586296325) help separate it from the wall and throttle. Its exact role, size, attachment and variation between aircraft are unresolved. The [original C19 review](../../../evidence/cockpit-19/README.md#review-decision) found that the end blocked keys even with the grip physically clear.

[The bend](port_fit.py) keeps the socket, gasket, first stem rings and face patches in place. The top moves forward 22, outboard 5 and up 1 in model millimetres. The inboard reach beyond the band is scaled to 0.84 of its former length. The diameter is scaled by 0.96. The washer rotates and moves as one piece. These are fit adjustments to our artwork. None is a measurement of an aircraft. The upper part stays fixed as the grip moves.

## Sightline checks

[Key probes](key_view.py) project a 15 × 7 grid onto each unchanged cap and a narrow strip on the DISPLAY title. We use the recorded camera, root and grip pose. Twelve views use the [V87 comparison](../../../evidence/cockpit-19/captures.json). One more uses the [V86 track view](../../../evidence/cockpit-17/captures.json). Check the closest surface for each in-frame point. Only transitions from the upright to the intended cap count as recoveries. Occlusion by the grip is separate. A target outside the crop contributes nothing.

The [independent projection test](test_port_fit.py) rasterises the grip and two fittings in memory and checks the result against the saved aircraft. The Blender pass uses the whole evaluated scene. Neither check measures contrast, confirms lettering or proves that a physical control is usable. Look at the matching daylight and dark views. The six key legends are illustrative.

## Repeat the saved-file checks

Use zsh at the project root with the existing Mac setup. Each run uses a fresh folder under `.research`. Each extractor creates its own ignored build directory on first use and verifies existing files on later runs. Preserve any mismatched directory separately before retrying.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
P="$F/cockpit-08"
O="$F/cockpit-27"
V="$F/cockpit-29"
ART=production/art/Tejas-Mk1
E=production/evidence/cockpit-29
"$PY" -B production/check.py --gate 5
mkdir -p .research
D=$(mktemp -d "$PWD/.research/c29-XXXXXX")
echo "Using $D"
cp Tejas-Mk1.blend "$D/V80.blend"
cp "$ART/Tejas-Mk1-V91.blend" "$D/V91.blend"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$O/transfer_sight.py"
"$PY" -B -m unittest discover -s "$V"
"$PY" -B -m unittest discover -s "$F/cockpit-30"
"$PY" -B "$V/paint_tips.py" "$D/artwork"
lua "$P/r3_probe.lua" > "$D/input.csv"
cp "$ART/Tejas-Mk1-V92.blend" "$D/trial.blend"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$V/check_deck.py" -- "$D/trial.blend" "$D/artwork" "$D/input.csv" "$D/audit.json"
"$B" -b --factory-startup --disable-autoexec "$D/V80.blend" -t 2 --python-exit-code 1 \
  -P "$P/motion.py" -- "$D/trial.blend" "$D/motion.json"
cmp "$D/audit.json" "$E/manifest.json"
cmp "$D/motion.json" "$E/motion.json"
"$B" -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P "$V/transfer_deck.py"
cmp build/Tejas-Mk1-V91/controls.csv build/Tejas-Mk1-V92/controls.csv
for page in tj_c08_controls tj_c08_rm tj_c08_height; do
  cmp "$D/artwork/$page.png" "build/Tejas-Mk1-V92/Textures/$page.png"
done
```

[The assembly script](build_deck.py) works on a copy of V91. It only changes the left fitting, the UV assignment on the two marked faces of each paddle and the three C08 sheets in [C30](../cockpit-30/README.md). The [Windows reader](transfer_deck.py) checks the whole saved aircraft. The inventory has the same counts as V91. Comparing the CSV alone will miss both changes.

The following optional step produces a fresh editable trial from the input and maps above. The [repacker](../cockpit-19/compact.py) uses the existing `zstd` executable and verifies the decoded content. A new save has its own file hash. Leave the published evidence with the original file.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/V91.blend" -t 2 --python-exit-code 1 \
  -P "$V/build_deck.py" -- "$D/artwork" "$D/new.blend"
"$PY" -B "$F/cockpit-19/compact.py" "$D/new.blend" "$D/check.blend"
```

## Studio and browser

[Open Tejas Cockpit](../../studio/Open%20Tejas%20Cockpit.command) opens V92 on its own copy. The [four new inspection views](../../studio/deck92_views.py) inherit the same Studio cameras and controls as V91. The [pilot background](../../../evidence/cockpit-29/studio/pilot.off.webp) uses the same [H01 pilot projection](../hardware-h01/photo.py) and six display positions. The [recorded recipe](../../../evidence/cockpit-29/studio/pilot.off.json) uses `pilot.off`, 1552 × 873, 56 samples. Keep that camera fixed when making new inspection views.

From the repository root, verify the committed framing and selections with these commands.

```sh
.venv/bin/python -B production/flight/visual/cockpit-29/deck_studio.py
.venv/bin/python -B production/flight/studio/check_selection.py V92
```

To regenerate these captures **and replace the tracked Studio evidence**, use a dedicated working copy. The browser writes local screenshots under `.research/v92/studio-ui`. Its checker also uses the two launcher logs in `.research/v92/qa`.

```sh
set -eu
g="$PWD/.research/v92"
mkdir -p "$g/qa"
d=$(mktemp -d "$g/camera-XXXXXX")
.venv/bin/python -B production/flight/visual/cockpit-29/deck_studio.py --capture "$d/workbench"
TMPDIR="$d" "production/flight/studio/Open Tejas Studio.command" --v92 --test --browser \
  > "$g/qa/launcher.out" 2> "$g/qa/launcher.err"
.venv/bin/python -B production/flight/studio/check_selection.py V92 --capture "$g/qa"
```

## Matched Cycles comparison

[Camera groups](deck_views.py) define 43 comparisons. 25 before images come directly from the V91 comparison. The other 18 views require new renders of both files. Each pair uses the same camera, lighting and sampling. The left track camera must match the original V86 capture. Five comparisons at three wall angles use the C19 camera rig. The right LOCAL keys and throttle views use the C14 rig. Use `clearL` in C29 for the left DISPLAY panel. The checker also verifies the full pose, output dimensions and focal length of each new camera.

The five R3 comparisons use a fitted viewpoint and different look directions. The game lens and lighting remain approximate. The simulator captures show V80 Phase 7.

After the saved-file checks, run the first line below to verify the [published gallery](deck_gallery.py). The remaining lines recapture one group from the same aircraft in a new directory. Metal groups are `pilot seated outside light shade bank right cloth rows`. CPU groups are `reveal guide upright leftDark legends catches`. Use the same device for both sides of each pair.

```sh
"$PY" -B "$V/deck_gallery.py"
group=legends
output=$(mktemp -d "$D/deck-XXXXXX")
args=("${(@f)$("$PY" -B -c 'import sys;sys.path.insert(0,sys.argv[1]);import deck_views as v;w,n,j=v.GROUPS[sys.argv[2]];print(w,n,*j,sep="\n")' "$V" "$group")}")
driver="$F/cockpit-12/art_views.py"
case "$group" in
  legends|catches) driver="$V/deck_views.py";;
  guide|outside|shade|right|rows|cloth) driver="$F/cockpit-14/station_views.py";;
  upright|leftDark) driver="$F/cockpit-19/flank_views.py";;
  reveal) driver="$F/cockpit-27/sight_views.py";;
esac
device=()
case "$group" in
  pilot|seated|outside|light|shade|bank|right|cloth|rows) device=(--cycles-device METAL);;
esac
for side in before after; do
  src="$D/V91.blend"
  if [ "$side" = after ]; then src="$D/trial.blend"; fi
  "$B" -b --factory-startup --disable-autoexec "$src" -t 3 --python-exit-code 1 \
    -P "$driver" -- "$output/$side" $args $device
done
```

For each pair open the two PNGs and check the corresponding JSON records for source, pose, lighting and sample count. A fresh render can differ from a historical capture. The optional `--renders` argument of [the gallery checker](deck_gallery.py) takes a **complete** folder of original captures and replaces tracked evidence. Only use it in a dedicated working copy when publishing a new comparison.

### Recheck the display corners

With the V92 copy from the saved-file check and the published captures, run the [display check](check_fit.py). It compares the positions of ten vertices per view with the markers in the local viewer and checks all five source images. The [fit table](../../../evidence/cockpit-29/README.md#how-the-game-camera-was-fitted) explains how to read these marks.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/trial.blend" -t 2 --python-exit-code 1 -P "$V/check_fit.py"
```

### The saved pilot view

The saved [V92 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V92.blend) uses **Layout**, **Material Preview** and **Camera Perspective**. With its own screen layout loaded, the model opens on `Review • Eye`. If you are outside the camera, press **Numpad 0** or choose **View → Cameras → Active Camera**. Press **F12** on frame 1 to see the saved Cycles lighting. The [original frame](../../../evidence/cockpit-29/open.png) deliberately retains the stored 20-sample ceiling, 1920 × 1080 output and closed canopy.

To reproduce that view on a fresh copy, use the same zsh variables as the saved-file check. The output path is the only render override. The following command writes the new image under the temporary review directory.

```sh
"$B" -b --factory-startup --disable-autoexec "$D/trial.blend" -t 2 -o "$D/open-####" -f 1
```

The default camera differs from both the fitted game angles and the Studio inspection views. Material Preview can also look different from the saved render under Cycles.

## Cockpit inspection

[Inspect 39 matched views](../../../evidence/cockpit-29/inspection.html#lap/day/after) or [move the grip through nine positions](../../../evidence/cockpit-29/travel.html#4/keys). The [capture guide](INSPECTION.md) identifies the earlier source for every group, explains the two camera angles and gives repeatable checks for the set. Use [the optional image selection](WINDOWS.md#optional-images-for-a-sparse-checkout) with a smaller local checkout.
