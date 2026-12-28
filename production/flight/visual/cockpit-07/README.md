# Phase 7 · Mac visual studies

**Current build.** Use the [complete aircraft instructions](../../../evidence/cockpit-07/ASSEMBLY.md) to make a local copy with the finish selected at `6f1636a3`. The [wrapper](assemble.py) and [background worker](whole.py) create or verify the output. The following research commands describe separate studies and require the authoring environment. Retain existing captures and choose new tags for any reproductions.

[Phone gallery](../../../evidence/cockpit-07/README.md) · [Research](../../../evidence/cockpit-07/RESEARCH.md) · [Archived motion regression](motion/README.md) · [Windows preflight](handoff/README.md)

Run from the repository root with the same Blender 5.1.1 environment as Phase 6. Use the [protected source copy instructions](../cockpit-06/README.md). The input must be a separate byte-identical copy of V80 beneath .research. All rendering happens in a separate Blender process. The scripts do not start the interactive studio.

```sh
renderPhaseSeven() {
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec .research/phase5/V80-live.blend --python-exit-code 1 --python production/flight/visual/cockpit-07/study.py -- "$@"
}
views="index.sun test.shade adjust.noon wheel.sun post.warm lower.noon rotary.sun keeper.shade panel.night"
renderPhaseSeven satin before 1896 60 $views
renderPhaseSeven controls controls 1896 60 $views
.venv/bin/python -B production/flight/visual/cockpit-07/review.py before satin - $views
.venv/bin/python -B production/flight/visual/cockpit-07/review.py controls controls before $views
.venv/bin/python -B production/flight/visual/cockpit-07/review.py
```

Use Bash for the example above. The satin recipe reconstructs the Phase 6 lighter wear variant and the yellow-black border. The controls pass adds a day-only finish to fourteen existing H01 materials. [Angle definitions](angles.py) extend the Phase 6 cameras. [Capture checks](review.py) compare matching source, lens and lighting recipes, resolution, seed, engine and samples. Pixel changes indicate a difference, with no implied realism score.

## Complete aircraft comparison

[View the six poses](../../../evidence/cockpit-07/ASSEMBLY.md#six-aircraft-views) in the local checkout. Verify the published settings, checksums, decoded RGB data and full-frame differences with `.venv/bin/python -B production/flight/visual/cockpit-07/aircraft_gallery.py` using NumPy and Pillow with WebP support. Only verification of the published set works without the local preview.

For a new comparison, first build and verify the complete aircraft. Use the protected V80 copy above. Set a fresh tag before each run. This takes 18 renders.

```sh
(
  set -e
  here=production/flight/visual/cockpit-07
  tag=CheckAircraft01
  for variant in source controls saved
  do
    /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec \
      .research/phase5/V80-live.blend -t 4 --python-exit-code 1 --python "$here/whole_views.py" -- "$variant" "$tag" 1920 64
  done
  .venv/bin/python -B "$here/aircraft_gallery.py" --inspect "$tag"
)
```

The [capture script](whole_views.py) keeps results under `.research/phase7`. The [gallery checker](aircraft_gallery.py) inspects each triplet before any publication. Review changes against the V80 and before-save controls separately. Keep the checked-in gallery intact.

## Exterior visibility

Open the [distance study](../../../evidence/mac-distance-07/README.md) to compare the two sides with the canopy closed and raised. The [capture and verification commands](distance/README.md) cover the 12 full, repeat and hidden triplets. Keep the full controls in the aircraft.

## Material dependencies

Use the [worksheets and fin test](../../../evidence/cockpit-07/mapping/README.md) for the latest measurements on both aircraft. `map_report.py` validates the published tables without launching Blender. The earlier `inventory.py` command writes fixed filenames for the original working set. Only use it in a fresh study directory.

## Independent development

Use [the offline runner](lanes/README.md) to run 17 checks in four concurrent groups. Use the [handoff preflight](handoff/README.md) and [recorded motion comparison](motion/README.md) separately. These require no render queue.

The pilot study is a generated working copy. Its 216 cockpit and canopy objects keep the root, camera and canopy controller. The master stays the only source of shared placement. The release checks pin the accepted appearance sources. Preserve both reference copies.

```sh
runCabinCheck() {
  local check="$1"
  shift
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec .research/phase5/V80-live.blend --python-exit-code 1 --python "production/flight/visual/cockpit-07/$check.py" -- "$@"
}
runCabinCheck inventory
runCabinCheck pilot build Pilot07 controls
runCabinCheck pilot verify Pilot07 controls
.venv/bin/python -B -m unittest discover -s production/flight/visual/cockpit-07
node production/flight/visual/cockpit-07/lanes/test-run.mjs
```

Use a fresh tag to build another working copy. Build refuses to replace an existing file. The verification step reconstructs the expected state from the checked source, then reads the saved file with scripts disabled. It checks object membership and parentage, canopy pose keys and frame 241, effective material names, face slot indices, UV data, shader graph sizes and packed image digests. The [seat preflight](seat_adapter.py) checks display surfaces, lamp windows, camera and movable grip names. Matching graph sizes alone cannot prove identical shading.

The [complete aircraft test](../../../evidence/cockpit-07/ASSEMBLY.md#reopen-evidence) keeps the exterior present for comparisons. Do not run the full Studio launcher on the trimmed copy. The original V80 guard and rig requirements are unchanged.

The gallery publisher stages all files before adding captures to a set. Include all previous views to extend a set. Replacements belong in a new folder. Renderer version, image dimensions, camera and lighting recipe, seed and sample count must match for comparisons.

## Seat integration on Mac

Run `runCabinCheck seated Pilot07` from the same Bash session after verification. [The isolated test](seated.py) opens the saved cockpit and exercises Studio's display, grip and lamp code in memory. It skips the exterior constructor and the Solid-mode keycap replacement. The original interactive launch path is unchanged.

- A synthetic display packet addresses three lower screens, three upper screens and the HUD. For each of three patterns the check reads back all 311,296 Blender image pixels. It includes a status-only update, rejects short packets without losing good data and verifies clearing on disconnect.
- Neutral, single-axis and return checks cover pitch, roll and throttle poses. Five annunciator windows light individually. These poses and indicators are preview artwork.
- [The result](../../../evidence/cockpit-07/Pilot07-seat.json) identifies the tested file by digest. It checks image buffers and object movement. Screen placement in the final camera, viewport drawing, live hardware and DCS still need separate tests.

## Check Studio with the complete aircraft

From the project root, run [installed_check.py](installed_check.py) without a Blender input file. The check makes a temporary V80 copy, opens it twice, and prints `INSTALLED_CHECK` followed by JSON. The first pass uses V80 materials. The second applies the verified finish in memory. Both attach the Studio overlays in a background process with the aircraft present. Nothing is saved to a Blender file.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec \
  -t 2 --python-exit-code 1 --python production/flight/visual/cockpit-07/installed_check.py
```

See the [results and camera crops](../../../evidence/cockpit-07/ASSEMBLY.md#six-screens-in-the-complete-aircraft). To test GPU drawing and sightlines with the controls moving, use the separate [Studio walkthrough](../../studio/TOUR.md).

## Compare installed and isolated views

The study uses a process-only Cycles command-line override to put all three sets on the same Metal device. Omit the override from all three commands for a CPU comparison. The stage option appends only the backdrop and sweep from the verified copy for the duration of the render.

```sh
views="closeup.noon screen.noon pilot.day panel.night vertical.noon grip.sun power.shade"
renderPhaseSeven controls installed 1944 64 $views --cycles-device METAL
renderPhaseSeven pilot separate 1944 64 $views --cycles-device METAL
renderPhaseSeven stage scenic 1944 64 pilot.day screen.noon power.shade --cycles-device METAL
review=production/flight/visual/cockpit-07/review.py
.venv/bin/python -B "$review" installed controls - $views
.venv/bin/python -B "$review" separate pilot installed $views
.venv/bin/python -B "$review" scenic stage installed pilot.day screen.noon power.shade
```

The first two CPU sets predate automatic device and version fields. Their manifests include the CPU selection and Blender version confirmed from the source settings and each completed render process. The optional Metal runs and all subsequent captures log these directly.

For the larger [phone views](../../../evidence/cockpit-07/README.md) use `renderPhaseSeven controls firstLight 3024 80 vertical.noon closeup.noon screen.noon` and `.venv/bin/python -B "$review" firstLight controls - vertical.noon closeup.noon screen.noon`.
