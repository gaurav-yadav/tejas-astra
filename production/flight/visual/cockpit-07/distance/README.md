# Exterior distance comparison

[Result and visual decision](../../../../evidence/mac-distance-07/README.md) · [Offline comparison](../../../../evidence/mac-distance-07/index.html) · [Complete aircraft](../../../../evidence/cockpit-07/ASSEMBLY.md)

## Verify the published study

Run from the root of a full checkout with the existing Python environment containing NumPy and Pillow with WebP support. The tests create only temporary numerical fixtures. The verifier reads the 36 packaged images, compares their hashes and decoded pixels with the recorded values and repeats the measurements. It checks capture metadata against the [camera plan](plan.py), source recipes, original [visibility list](../../../../evidence/cockpit-07/distance.json) and restoration records. It cannot reproduce a Blender render from metadata alone.

```sh
study=production/flight/visual/cockpit-07
.venv/bin/python -B -m unittest discover -s "$study/distance"
.venv/bin/python -B "$study/distance/compare_set.py"
```

## Repeat on a working copy

Use the [protected copy](../../cockpit-06/README.md) and a fresh tag. The [background script](../distance_render.py) applies the approved controls in memory and submits a triplet for every named camera. The job list can be split into smaller groups if every triplet uses a distinct job name under that tag. Existing files are protected. Original PNGs and sidecars stay local under `.research/phase7`.

```sh
study=production/flight/visual/cockpit-07
tag=DistanceReview
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec \
  .research/phase5/V80-live.blend --python-exit-code 1 --python "$study/distance_render.py" -- \
  --controls "$tag" 1920 96 canopy.closed canopy.open canopyR.closed canopyR.open \
  nose.closed nose.open noseR.closed noseR.open full.closed full.open opposite.closed opposite.open
.venv/bin/python -B "$study/distance/compare_set.py" --inspect "$tag"
```

The original gallery used `--publish` in place of `--inspect` once. It refuses to replace an existing frames directory. Use inspection for repeat runs. The [visibility context](../distant.py) hides only the named leaves and checks the restored state. Lights, camera and appearance changes end with that Blender process. Both full renders include the approved controls.

## Inspect a single triplet

Use three separate, opaque 8-bit RGB or RGBA PNGs with matching dimensions. Keep camera, pose, lighting, sample count, denoising and colour settings fixed. Use seed A for full detail and distant detail, and seed B for the second full-detail render. Verify the recipes separately. The script records source hashes and cannot recover seeds or camera settings from pixels.

From this folder, substitute real paths and the canopy rectangle. Coordinates start at the top left. Right and bottom edges are exclusive.

```sh
python3 -B distance_compare.py full-A.png full-B.png distant-A.png --region 640 220 810 310
python3 -B test_distance_compare.py
```

Python callers can use `compare(full, repeat, distant, region)` with paths or `measure(full, repeat, distant, region)` with RGB uint8 arrays. Both return a JSON-compatible dictionary. CLI output goes to stdout. Invalid inputs exit 2.

- `canopy` covers the rectangle and `rest` covers its complement. Each pixel's score is the largest absolute RGB channel change from full A, in 0–255 code values. `changedFraction` counts nonzero scores divided by samples.
- `aboveNoise` counts scores strictly larger than both the full B control at that location and the region's 99th percentile control score. `aboveNoiseBox` encloses all such locations, including gaps. `aboveNoisePeakXY` identifies the first strongest location. Both are null when none qualify.
- `coherent3x3` repeats these statistics on overlapping 3×3 windows fully inside each region. It measures the largest absolute mean signed channel change supported by at least six pixels moving that way. Counts and coordinates refer to patch centres. Very small regions without a valid patch return null.
- `identicalControls` flags a zero measured noise floor. One seed pair cannot establish visibility, statistical significance or a quality threshold. These measurements guide visual inspection.
