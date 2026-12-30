# V92 · Inspect the complete cockpit

[All areas](../../../evidence/cockpit-29/inspection.html#lap/day/after) · [Throttle travel](../../../evidence/cockpit-29/travel.html#4) · [Main comparison](../../../evidence/cockpit-29/review.html#mid/day/split) · [Checks on the saved aircraft](README.md)

## Comparing revisions

All thirty-nine final views use the **same complete V92 aircraft**. An earlier view comes from the version named above its image. It may be several steps older than V91. For a comparison of just the last edit, use the main comparison instead. The [game shots](../../../evidence/dcs-v80-phase7-r3/README.md#from-the-pilot-seat) show V80 Phase 7 R3. Its lens, viewpoint, illumination and displays differ from the fitted Blender views. **High angle** uses a separate [portrait fit from the 2019 image](../../../evidence/cockpit-12/README.md). Its ten landmarks cluster around the displays. The seat and floor are less constrained.

The [inspection checker](inspection.py) selects twenty-five V92 images from the main comparison and checks fourteen additional captures made with the original drivers. It verifies the source aircraft and render records, including the grip and stick matrices, camera, engine settings, light and frame number. The earlier image is used directly. Only thumbnails are cropped to fill the strip.

| Earlier aircraft | What to compare | Earlier source |
| --- | --- | --- |
| V86 | Seated and exterior views, throttle, stick, liner, seat and right controls | [C17](../../../evidence/cockpit-17/README.md) and the V86 side of [C19](../../../evidence/cockpit-19/README.md) |
| V87 | The left upright at half travel and from above, plus pedals, centre boot and belt | [C19](../../../evidence/cockpit-19/README.md) and the V87 side of [C21](../../../evidence/cockpit-21/README.md) |
| V88 | Right control plates and the tray return | V88 side of [C23](../../../evidence/cockpit-23/README.md) |
| V89 | Fitting, upper channel and raised shelf | V89 side of [C25](../../../evidence/cockpit-25/README.md) |
| V90 | The dial at the edge of the seat | V90 side of [C27](../../../evidence/cockpit-27/README.md) |
| V91 | Nine switch face markings in daylight and at night | V91 side of [C29](../../../evidence/cockpit-29/README.md) |

## Checking grip travel

Both cameras use nine matching positions. The seated camera comes from `portIdle` and `portFull`. The higher, closer view uses `mid` throughout. Neither camera follows the grip. The end positions from the seat and the middle position above the slot are the original three V92 frames. The [camera script](power_views.py) renders the other fifteen from the saved aircraft. Every stop uses the existing [art track](../cockpit-08/throttle.py) in the [parked review scene](../cockpit-08/render.py).

Choose [Focus on keys](../../../evidence/cockpit-29/travel.html#4/keys) to enlarge the same two images by 3.5× with the display keys in view. Each crop stays fixed while the grip moves. The full frame links always open the complete images. The apparent overlap depends strongly on the selected viewpoint.

The [travel checker](power_gallery.py) verifies the two views show the same grip transform at every stop, with the same centre grip pose as their own reference. The position advances in equal eighths across 55 model millimetres. The values are visual interpolation in this asset. They do not establish a measured distance, physical detent, simulator axis or engine response. The [key visibility samples](../../../evidence/cockpit-29/manifest.json) describe specific recorded poses. Inspect the images for letter readability.

## Verify the published pages

Use the full checkout. From the root in zsh, after the saved-file checks in [C29](README.md), run the following.

```sh
V=production/flight/visual/cockpit-29
PY=.venv/bin/python
"$PY" -B "$V/deck_gallery.py"
"$PY" -B "$V/inspection.py"
"$PY" -B "$V/power_gallery.py"
"$PY" -B -m unittest discover -s "$V" -p 'test_inspection.py'
"$PY" -B -m unittest discover -s "$V" -p 'test_power_gallery.py'
```

Open the HTML locally. In **Cockpit inspection** select each area, move with the arrow keys, drag **Wipe**, compare two images and follow the original-size links. Use **Move the throttle** to compare the same positions in both cameras. Step from idle to full and back, then drag quickly and make sure the final two frames match. Toggle **Focus on keys** and step through the same sequence. Opening the saved address should restore both the selected position and the crop.

## Recapture in a separate folder

Use a new location under `.research` with the existing Mac setup. The commands below render originals without replacing evidence. On this machine we used Metal for the seat, grip, wide footwells and boot. The other views use CPU. The render backend matters when comparing to the earlier versions.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
F=production/flight/visual
V="$F/cockpit-29"
mkdir -p .research
D=$(mktemp -d "$PWD/.research/inspect-v92-XXXXXX")
cp production/art/Tejas-Mk1/Tejas-Mk1-V92.blend "$D/V92.blend"
echo "Using $D"
mkdir -p "$D"/{extra,power}/after
function tejas_v92_capture() {
  local folder="$1" script="$2"
  shift 2
  "$B" -b --factory-startup --disable-autoexec "$D/V92.blend" -t 3 --python-exit-code 1 \
    -P "$script" -- "$D/$folder/after" "$@"
}
tejas_v92_capture extra "$F/cockpit-12/art_views.py" 1744 40 closeL.day --cycles-device METAL
tejas_v92_capture extra "$F/cockpit-12/art_views.py" 1856 40 feet.day feet.rake --cycles-device METAL
tejas_v92_capture extra "$F/cockpit-12/art_views.py" 1744 36 boot.day --cycles-device METAL
tejas_v92_capture extra "$F/cockpit-19/flank_views.py" 1512 32 braceL.day wallR.day
tejas_v92_capture extra "$F/cockpit-14/station_views.py" 1600 32 frontToe.day frontOther.day
tejas_v92_capture extra "$F/cockpit-21/webbing_views.py" 1552 36 strap.day
tejas_v92_capture extra "$F/cockpit-23/relief_views.py" 1536 32 denseR.day
tejas_v92_capture extra "$F/cockpit-23/relief_views.py" 1456 32 lipRear.day
tejas_v92_capture extra "$F/cockpit-25/arch_views.py" 1512 32 angleR.day linerR.day
tejas_v92_capture extra "$F/cockpit-25/arch_views.py" 1456 32 raisedShelf.day
tejas_v92_capture power "$V/power_views.py" 2072 40 eye{1..7}.day --cycles-device METAL
tejas_v92_capture power "$V/power_views.py" 1700 36 slot{0..3}.day slot{5..8}.day
```

For a release, first inspect the new PNGs and corresponding JSON files. In a separate publication checkout, passing `--renders "$D/extra"` to `inspection.py` or `--renders "$D/power"` to `power_gallery.py` updates the relevant images and receipt. A freshly rendered frame can differ from an earlier one. Keep original evidence intact when making a new study.

## Presentation renders

The [six V92 portraits](../../../evidence/cockpit-29/portraits/README.md) show the approved cockpit studies in warm daylight with the canopy open. Use the [photo viewer](../../../evidence/cockpit-29/portraits/index.html#quarter) for a tour or the [render instructions](../../../evidence/cockpit-29/portraits/README.md#how-the-views-were-made) to reproduce the views on a separate copy.
