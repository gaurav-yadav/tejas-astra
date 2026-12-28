# V80 motion review

## Authored timeline

This check is separate from the 193-frame Lua exercise. It compares the Blender presentation on the V80 master copy with the saved Phase 7 aircraft. Make a [verified local preview](../../../../evidence/cockpit-07/ASSEMBLY.md#make-the-copy) and a [protected V80 source copy](../../cockpit-06/README.md) first. Run from the repository root.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec \
  .research/phase5/V80-live.blend -t 2 --python-exit-code 1 \
  --python production/flight/visual/cockpit-07/motion/timeline.py
```

The [checker](timeline.py) reads the actual animated properties and world matrices after each frame change. It checks the names, action slots, bound channels, marker list, active camera and object visibility. It rejects unexpected action stacks and compares finite property values with no epsilon. A signed zero counts separately. It writes no Blender files. On success the output ends with a `MATCHED_TIMELINE` JSON line before Blender exits. See the [reviewed result](../../../../evidence/cockpit-07/ASSEMBLY.md#what-survived-the-save) for the scope of the comparison.

## Evaluated surfaces

Run the same Blender command above with `--python production/flight/visual/cockpit-07/motion/dependencies.py` in place of the timeline script. It compares an isolated V80 copy with the saved Phase 7 aircraft and prints a `SURFACE_CHECK` line. Keep the [reviewed record](../../../../evidence/cockpit-07/landmarks/dependencies.json) as the Mac baseline. A different save has a different file hash.

The [script](dependencies.py) records the active aircraft modifiers and follows six links from the visible surfaces. It checks the cockpit opening at frame 1, the two upper forks and nose stroke at all 673 frames, six main gear surfaces at 241–337 and 469–565 and both brake diagonals at 577–657. This gives 3,346 surface samples per file. Each sample includes ordered local vertex coordinates as 32-bit floats and the six extrema in world space rounded to seven decimals. The digest depends on vertex order and Blender version. Distinct coordinate sets can include rounding differences.

For each main gear surface, the script pairs frames equidistant from the stowed hold, starting at 241 and 565 and ending at 337 and 469. It reports the largest absolute difference between corresponding minima or maxima across X, Y and Z. Each end must agree within 0.000001 Blender unit. Interior poses can differ. This measurement gives neither the distance between two parts nor a clearance test. Use the [Windows checklist](../../../windows/MOTION.md#which-objects-to-follow) to review the actual shapes.

## Door sightlines

The [readback](../../../../evidence/cockpit-07/landmarks/door-sightlines.json) identifies the first V80 surface at selected points of the [main-door study](../../../../evidence/mac-studio-05/06h/doors.html). Use a separate, byte-identical V80 copy. From the project root on the Mac, run

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec \
  .research/phase5/V80-live.blend -t 2 --python-exit-code 1 \
  --python production/flight/visual/cockpit-07/motion/door_sightlines.py
```

Compare the JSON after `DOOR_SIGHTLINES` with the readback. The [script](door_sightlines.py) uses the three orthographic camera definitions from [the original study](../../../studio/door-study.py). It matches the twelve recorded transforms to [the 401-step survey](../../../../evidence/mac-studio-05/06h/sweep.json) at 60%, 65%, 70% and 100%. A different Blender build can change those digests. The script reads evaluated geometry in memory and saves nothing.

Each pose has four horizontal scans from underneath and two more from each side. A span gives its inclusive first and last column and the name of the surface reached first. Both light directions use the same camera. The [interpretation](../../../../evidence/cockpit-07/landmarks/README.md#what-lies-behind-the-door-seam) applies to these 880 × 560 projections only. It does not model transparency, shadows, antialiasing or wear.

## Preview sweep

Run from the repository root with the existing Python environment, NumPy, Pillow,
FFmpeg, ffprobe, Node and Lua. Both commands are read-only.

```sh
.venv/bin/python -B production/flight/visual/cockpit-07/motion/motion_pixels.py
.venv/bin/python -B production/flight/visual/cockpit-07/motion/test_motion.py
```

The first command prints JSON and exits nonzero on a failed check. It runs the
local Lua sweep via `live3d/scrub.mjs` and decodes the [rechecked four-view film](../../../../evidence/mac-live-04/recheck/motion.mp4). An optional movie argument accepts another recording
with the same four cameras, crop, lighting, frame order and encoding settings.
The recorded movie digest identifies the exact file tested. The source ID is
checked against the V80 and Phase 4 records. A replacement movie needs its own
source provenance. To make a new clip without touching the archive, follow the
[isolated capture instructions](../../../live3d/README.md#recreate-the-four-camera-clip).

- Compare four separate trailing-edge strips against the pitch endpoint stills.
  Check direction, correlation with the Lua sweep, sudden changes and return.
  Follow the dark fin edge independently.
- Compare each brake's visible dark area at seven matching fractions. Opening
  and closing take different numbers of preview frames.
- Check canopy, main gear and nose bay against five matched stills each,
  compare every outbound frame with its return, and check for pauses in
  visibly moving stretches. The last two main-gear views are too similar
  to distinguish reliably. The nose bay supplies a separate late-motion check.
- Check the port sill separately at every frame. In this fixed 160 × 90 crop,
  the median of seven RGB means along the painted strip stayed above 138/255
  in the archive. A faulty fresh render fell below 17 throughout frames 000–053.
  The check flags values below 64 even if both directions have the same fault.
  The threshold applies only to this camera, lighting and crop.
- Compare local regions between sample `i` and `192 − i`. Each 640 × 360 view
  is reduced to 160 × 90 by averaging. Move a four-by-four window one reduced
  pixel at a time. Report a mismatch if the mean absolute RGB change reaches
  32 on the 0–255 scale. Each window covers 16 × 16 source pixels. The test
  sums all 48 channel changes before comparing with 1,536. It checks 96 pairs
  in the canopy and each gear view. The rear view uses the 66 pairs with equal
  airbrake travel. Its other 30 pairs still contribute to the motion checks.

The thresholds allow for image compression in this framing. Scores describe
pixels only. They do not measure hinge angles, timing on a real aircraft,
clearances, or whether the current Blender rig still renders these frames.
The [tests](test_motion.py) include an exact-threshold case, a local fault
in each camera, simultaneous sill and bay faults, unequal brake travel and an
isolated dark point. The original motion checks and thresholds still apply.
The [earlier film](../../../../evidence/mac-live-04/motion.mp4) is retained
as a negative example for the new comparison. See the [measurements and
limits](../../../../evidence/mac-live-04/recheck/README.md). No gate is advanced.
