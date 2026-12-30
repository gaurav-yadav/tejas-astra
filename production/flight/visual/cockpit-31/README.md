# C31 · V93 integrated aircraft

[Full V93 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V93.blend) · [Six paired views](../../../evidence/cockpit-31/README.md) · [V92 parent](../../../art/Tejas-Mk1/Tejas-Mk1-V92.blend) · [Windows handoff](WINDOWS.md)

**V93 is the complete Blender aircraft.** Open this one file for the V80 exterior, approved front panel, revised controls, seat, canopy and both fixed trim ends. The [Mac cockpit](../../studio/Open%20Tejas%20Cockpit.command) uses an isolated copy. The working Windows R3 package remains V80.

The [builder](sill_ends.py) ran on a copy of V92. The last local candidate, named `Tejas-Mk1-V92-sill.blend` during comparison, was promoted byte for byte after independent inspection. Its [recorded digest](../../../evidence/cockpit-31/manifest.json) starts with `1e1bc0a5`. The earlier revision notes inside Blender identify inherited work. The additional mesh carries the `C31` property. All geometry edits in this pass were made through Blender Python.

## Why two short returns

In the local Frontlines frames at 03:26 and 03:28.6, light above the sill is plausible. Neither the [2019 high view](https://x.com/delhidefence/status/1088737396886302725) nor the [Udayblr cockpit photograph](https://commons.wikimedia.org/wiki/File:Tejas_Cockpit_image_1.jpg) establishes a hole under its edge. The exact junction is small and affected by reflections, perspective and possible differences in trim.

The V92 liner finishes short of the display corner. From one low viewpoint, background shows below the closed canopy trim. Extending the entire liner into this space intersected the moving arch in the Mac study. A narrower first attempt covered the opening but left a thin projecting tip in the raised view.

The selected shape broadens the inner end, rounds the upper edge and tapers down to the fixed sill. Each side occupies about 25 × 6 × 12.5 mm in the artwork. The profile and colour are visual estimates. The small ends follow the aircraft root. They intentionally overlap the stationary liner and sill on their own side. Both use the existing procedural `M_TJ_Seal` material. The new mesh has no UV layer. A future game version would need its own surface assignment and an in-game check.

## Verify V93

From a complete Mac checkout, check the saved [aircraft inventory](release.py), images, Studio and menu replies. This reads the published proof and opens a disposable copy in Blender. Frame 1 should open at the pilot eye. In the **Layout** workspace use **Numpad 0** to return there if needed.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
V=production/flight/visual/cockpit-31
mkdir -p .research
D=$(mktemp -d "$PWD/.research/check-v93-XXXXXX")
cp production/art/Tejas-Mk1/Tejas-Mk1-V93.blend "$D/check.blend"
"$B" -b --factory-startup --disable-autoexec "$D/check.blend" -t 2 --python-exit-code 1 -P "$V/release.py"
.venv/bin/python -B "$V/evidence.py"
.venv/bin/python -B "$V/sill_studio.py"
.venv/bin/python -B production/flight/studio/check_selection.py V93
```

The [two cameras](../../studio/sill93_views.py) look toward the front corners from inside the cockpit. The [Workbench comparison](../../../evidence/cockpit-31/studio/workbench.json) keeps 52 previous captures at their original poses. Of these, 41 matched pixel for pixel. The other 11 showed local differences near the trim. The [Studio walkthrough](../../studio/TOUR.md) covers the interactive check.

### Replay the saved aircraft

Continue in the same shell after the checks above. The [motion checker](../cockpit-08/motion.py) needs the local `.research/phase7` directory. An empty directory is sufficient. Both tests work on copies and leave the published aircraft and evidence untouched.

```sh
mkdir -p .research/phase7
cp Tejas-Mk1.blend "$D/control.blend"
cp production/art/Tejas-Mk1/Tejas-Mk1-V92.blend "$D/base.blend"
"$B" -b --factory-startup --disable-autoexec "$D/base.blend" -t 3 --python-exit-code 1 \
  -P "$V/check_ends.py" -- "$D/check.blend" "$D/sweep.json"
"$B" -b --factory-startup --disable-autoexec "$D/control.blend" -t 3 --python-exit-code 1 \
  -P production/flight/visual/cockpit-08/motion.py -- "$D/check.blend" "$D/motion.json"
cmp "$D/sweep.json" production/evidence/cockpit-31/sweep.json
cmp "$D/motion.json" production/evidence/cockpit-31/motion.json
```

The two reports cover 248 sampled canopy poses and the 673-frame presentation. The comparisons check the exact saved files on the original Mac setup with Blender 5.1.1. With another Blender build, inspect any difference in the reports, including the recorded Blender version.

## Reproduce on a Mac

Use zsh in the **complete** checkout. This uses the existing Python, Blender and `zstd`. Review the [V92 source checks](../cockpit-29/README.md#repeat-the-saved-file-checks) first. The following builds a complete study aircraft in a new local folder. New Blender saves can have different file hashes. Compare the checked geometry and motion.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=.venv/bin/python
F=production/flight/visual
V="$F/cockpit-31"
mkdir -p .research/phase7
D=$(mktemp -d "$PWD/.research/sill-XXXXXX")
cp production/art/Tejas-Mk1/Tejas-Mk1-V92.blend "$D/source.blend"
cp Tejas-Mk1.blend "$D/control.blend"
trial="$D/Tejas-Mk1-V92-sill.blend"
render_tejas_sill_study() {
  local aircraft="$1" driver="$2"
  shift 2
  "$B" -b --factory-startup --disable-autoexec "$aircraft" -t 3 --python-exit-code 1 -P "$driver" -- "$@"
}
render_tejas_sill_study "$D/source.blend" "$V/sill_ends.py" "$D/raw.blend"
"$PY" -B "$F/cockpit-19/compact.py" "$D/raw.blend" "$trial"
render_tejas_sill_study "$D/source.blend" "$V/check_ends.py" "$trial" "$D/sweep.json"
render_tejas_sill_study "$D/control.blend" "$F/cockpit-08/motion.py" "$trial" "$D/motion.json"
echo "$trial"
```

[The checker](check_ends.py) compares inherited mesh positions, face indices, UVs, material assignments, image bytes and object identities. It tests the view through the four corner windows at frame 1 and checks for triangle intersections with the moving canopy at 248 poses. The latter assumes each tested part remains rigid in the canopy frame. The full timeline replay compares the inherited animation with the protected V80 aircraft.

## Recheck the images

The published [evidence check](evidence.py) reads the committed files without opening Blender.

```sh
.venv/bin/python -B production/flight/visual/cockpit-31/evidence.py
```

To render a fresh set using the same variables and folder, run these CPU captures. The [closed views](windows.py) crop the render at its source resolution. The [raised cameras](open_ends.py) use the same viewpoint on each side with the canopy open at frame 73.

```sh
for side in before after; do
  model="$D/source.blend"
  if [ "$side" = after ]; then model="$trial"; fi
  render_tejas_sill_study "$model" "$V/windows.py" "$D/$side" 1512 32 elbowL.day elbowR.day postL.day postR.day
  render_tejas_sill_study "$model" "$V/open_ends.py" "$D/${side}Up" 1160 40 endL.day endR.day
done
```

Use `--renders "$D"` on `evidence.py` only when publishing from a dedicated working copy. It checks input hashes against the sweep record and refuses to overwrite different prior captures.
