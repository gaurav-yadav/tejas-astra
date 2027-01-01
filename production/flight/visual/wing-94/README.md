# V94 · Reproduce and verify the Blender wing update

[Aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V94.blend) · [Visual review and references](../../../evidence/wing-94/README.md) · [Saved manifest](../../../evidence/wing-94/manifest.json) · [Windows transfer](WINDOWS.md)

## What changed

[slats.py](slats.py) runs on a disposable, hash-checked copy of the complete [V93 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V93.blend). It finds the rolled wing bands by their existing UV landmarks, splits 720 quads per wing into three painted faces of 240 quads each, trims the edges within the old seams and closes each moving panel. The stationary wing receives a curved lining, stepped recesses and the procedural material `M_TJ_W94_Rub`. Eight old overlaid line objects are retired. Their names are in the manifest.

| Assembly | Follow in Blender |
| --- | --- |
| Fixed | `SM_TJ_Wing_L` and `SM_TJ_Wing_R` retain the lining and returns. The lights stay on the tips. |
| Moving | Under `TJ • Root`, each `FRAME_TJ_Slats_*` sets a local coordinate frame. Each `CTRL_TJ_Slats_*` moves three separate `SM_TJ_SlatInner_*`, `SM_TJ_SlatMiddle_*` and `SM_TJ_SlatOuter_*` meshes. The suffix is L or R. |
| Actions | `AN_TJ_Slats_L` and `AN_TJ_Slats_R` animate local X rotation and translation together. Each moves the slats as a group. The frames account for wing sweep. The original four elevon actions are independent. |
| Inspection | **V94 • Wings**, **V94 • Left wing** and **V94 • Right wing** are additional cameras. **Review • Eye** remains the active camera. Three timeline markers and the text **V94 • Moving slats** help locate the motion. |

The local rotation reaches 19° with 0.014 model units of mirrored travel along the local axis. These values were chosen to show the lowered profile and avoid the fixed tip. They are estimates for this model. Blender has no assigned slat argument, gear linkage, automatic deployment logic or flight dynamics here. The original 32 actions, 118 packed images and V93 pilot station remain in the same aircraft.

## Verify a saved copy on Mac

From the project root, run in a fresh shell. The installed Blender used for release was 5.1.1. No live scene is required. The scripts check paths and expect fresh output under the project’s ignored research folder.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
A=production/art/Tejas-Mk1
V=production/flight/visual/wing-94
E=production/evidence/wing-94
mkdir -p .research
D=$(mktemp -d "$PWD/.research/check-v94.XXXXXX")
cp "$A/Tejas-Mk1-V93.blend" "$D/base.blend"
cp "$A/Tejas-Mk1-V94.blend" "$D/candidate.blend"
shasum -a 256 "$D/base.blend" "$D/candidate.blend"
"$B" -b --factory-startup --disable-autoexec -noaudio "$D/base.blend" \
  --python-exit-code 1 -P "$V/verify_wing.py" -- "$D/candidate.blend" "$D/manifest.json"
cmp "$D/manifest.json" "$E/manifest.json"
```

[verify_wing.py](verify_wing.py) opens each copy with scripts disabled. It compares the inherited mesh data outside the two fixed wings, action curves, packed image bytes, all eight UV sets on the moving faces and the evaluated transforms and visibility of 768 retained objects across all 673 frames. It checks the closed shells, winding, reseating, mirrored motion and the hold with changing rear edges.

The clearance report covers 212 poses including quarter-frame samples of the full opening and return. Each side checks three slats against five selected neighbours and one another. The 7,632 tested pairs showed no triangle intersections. This is a sampled check of the listed neighbours. It cannot exclude all hidden intersections. The three zero-area triangles on each fixed wing already existed in V93 and match the original positions. Inspect those separately on a conversion copy. The saved manifest is specific to this release and Blender environment.

## Re-render the saved views

Continue with the same variables. The renderer selects the saved cameras in memory and leaves the file unchanged.

Run the clip in **two fresh Blender sessions**. In the first continuous Mac render, the stationary left aft inlet (`SM_TJ_BackInlet_L`) went black from frame 409. It rendered correctly at 408, 409 and 445 in a new process on the same file. The published clip uses the fresh second batch from 409. If a long render shows the fault, compare a single frame in a fresh session before modifying the material. The cause is unconfirmed.

```sh
"$B" -b --factory-startup --disable-autoexec -noaudio "$D/candidate.blend" \
  --python-exit-code 1 -P "$V/inspect_views.py" -- "$D/cameras" 1440 12 \
  whole@397 whole@1 left@397 right@397 right@349 right@361 right@373 right@421 right@433 right@445 eye@1
"$B" -b --factory-startup --disable-autoexec -noaudio "$D/candidate.blend" \
  --python-exit-code 1 -P "$V/inspect_views.py" -- "$D/clip" 1280 8 left@349-408
"$B" -b --factory-startup --disable-autoexec -noaudio "$D/candidate.blend" \
  --python-exit-code 1 -P "$V/inspect_views.py" -- "$D/clip" 1280 8 left@409-445
ffmpeg -n -framerate 24 -start_number 349 -i "$D/clip/left-%d.png" -frames:v 97 \
  -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -movflags +faststart "$D/wing-motion.mp4"
```

The matched pairs use [the exterior capture script](../mk1-exterior/photos.py). The [render record](../../../evidence/wing-94/captures.json) gives the exact shot arguments. Reproduce a matched pair under an unused local name with the same script and light on both copies.

```sh
mkdir -p .research/mk1-exterior
R=$(mktemp -d "$PWD/.research/mk1-exterior/check94_XXXXXX")
for model in base candidate
do
  cp "$D/$model.blend" "$R/$model.blend"
  "$B" -b --factory-startup --disable-autoexec -noaudio "$R/$model.blend" \
    --python-exit-code 1 -P production/flight/visual/mk1-exterior/photos.py -- \
    "$(basename "$R")_$model" 1440 12 modStrip@397 modStrip@1
done
```

## Rebuild only for a new study

The published V94 needs no assembly. To reproduce the edit from V93 with the variables above, leave the originals untouched. The optional [compression helper](../cockpit-19/compact.py) uses the existing zstd executable to compare every decoded block with the initial save. Each new Blender save may have a different file digest. Verify the new file independently before considering any replacement.

```sh
"$B" -b --factory-startup --disable-autoexec -noaudio "$D/base.blend" \
  --python-exit-code 1 -P "$V/slats.py" -- "$D/draft.blend"
.venv/bin/python -B production/flight/visual/cockpit-19/compact.py "$D/draft.blend" "$D/repacked.blend"
"$B" -b --factory-startup --disable-autoexec -noaudio "$D/base.blend" \
  --python-exit-code 1 -P "$V/verify_wing.py" -- "$D/repacked.blend" "$D/rebuilt.json"
```

The [art selection](art-files.txt) was rehearsed in an isolated Mac folder. The [extractor](transfer_wing.py) created the 50-row inventory and ten original cockpit PNGs, verified them again, then refused a deliberately changed test inventory. The clean output matched V93 byte for byte. Actual Windows, exporter and DCS checks remain open.
