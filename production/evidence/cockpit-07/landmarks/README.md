# V80 · Visual references for the Windows viewer

[Windows start](../../../../WINDOWS_START.md) · [Motion checklist](../../../flight/windows/MOTION.md) · [Assembled aircraft](../ASSEMBLY.md) · [Measured coordinates](extents.json)

**Match the pose before checking scale.** Use frame 1 for the parked aircraft. The [Mac control preview](../../../flight/live3d/rig.py) holds the aircraft in the unloaded stance of frame 241, even with gear down. The fin sits **0.236 Blender units higher** in that pose. The tyres still reach the same level. Resizing to match two different poses would distort the aircraft.

These values describe the V80 artwork in Blender 5.1.1. They do not measure a Tejas or prescribe a simulator origin, suspension setting or exporter conversion. On this source only, +X points forward, +Y to port and +Z up. The [exporter control](../../../flight/FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior) must establish the destination convention independently.

## Matched camera views

Open the [local pose viewer](index.html#travel/second/split) with its neighbouring folders. Drag the divider, press **1** or **2** to alternate the two poses and use **Z** for a closer look. The left and right arrows switch pairs. For a single image on GitHub, choose a frame below.

| Compare | First pose | Second pose | What to follow |
| --- | --- | --- | --- |
| [Stance](index.html#stance/second/split) | [1 · Parked](frames/park.webp) | [241 · Unloaded](frames/unloaded.webp) | Body rising over the wheels with the camera fixed |
| [Nose leg](index.html#nose/second/split/detail) | [1 · Parked](frames/tyres.webp) | [241 · Extended](frames/extended.webp) | Silver section below the two lamp housings |
| [Return](index.html#return/second/split) | [1 · Start](frames/tyres.webp) | [673 · Finish](frames/returned.webp) | Tyre contacts and plate positions. Wheel rotation differs. |
| [Underside](index.html#belly/second/split/detail) | [241 · Down](frames/doors.webp) | [337 · Stowed](frames/clean.webp) | Forward seams, both 97s, centre slots and hidden tyres |
| [Main gear](index.html#travel/second/split) | [293 · Retracting](frames/inbound293.webp) | [513 · Extending](frames/outbound513.webp) | Wider opening beside each tyre on extension |
| [Port airbrake](index.html#port/second/split/detail) | [673 · Shut](frames/portShut.webp) | [601 · Raised](frames/portRaised.webp) | Perforated panel, fixed recess and diagonal |
| [Starboard airbrake](index.html#starboard/second/split/detail) | [673 · Shut](frames/starboardShut.webp) | [601 · Raised](frames/starboardRaised.webp) | Compare this side to itself. Light and markings differ across the fin. |

[![Main gear during extension from below, frame 513](frames/outbound513.webp)](frames/outbound513.webp)

All thirteen images show the **V80 source** with tanks hidden. These are perspective renders of the artwork. The cameras, lighting and lens within each pair match. To compare with a future viewer, align the centreline and two outboard landmarks before interpreting apparent gaps or size. Use the numeric extents for scale. Neither a render nor a matching pose verifies simulator motion.

## Frames to compare

| Frame | Pose | Root Z | Fin tip Z | Lowest tyre level |
| ---: | --- | ---: | ---: | --- |
| 1, 73, 673 | Parked, canopy raised at 73, parked again | −0.266 | 4.400 | Near 0 for all four |
| 241, 565 | Unloaded, before retraction or after extension | −0.030 | 4.636 | Near 0 for all four |
| 289 | In transit | −0.030 | 4.636 | Front pair 0.487, mains 0.980 |
| 337 | Stowed | −0.030 | 4.636 | Front pair 1.494, mains 1.568 inside the silhouette |
| 601 | Raised brakes, settled stance | −0.266 | 4.400 | Near 0 for all four |

Track the **bottom of each tyre mesh** against world Z = 0. Ignore the position of the tyre object origin and the presentation floor. Across all 350 integer frames in 1–241 and 565–673, each tyre minimum stayed within 0.00042 Blender units of that plane. The largest offsets for the front pair occurred at frame 188, and for the mains at 580. This is a visual check. It does not establish actual ground contact, wheel clearance through travel or the agreement of an in-game indicator.

## Gear in both directions

The [main gear bounds](dependencies.json) agree at the two extended poses and at the two stowed poses. In between, the two main wheels, their numbered plates and the separate leaves take slightly different paths. In the source timeline, compare 241–337 against 565–469. Those are 97 pairs of integer poses at equal offsets from the stowed hold.

| Surface on each side | Frames of largest difference in a world-space bound | Largest shift, in Blender units |
| --- | --- | ---: |
| Main tyre | 288 and 518 | 0.043 |
| Plate marked 97 | 289 and 517 | 0.020 |
| Separate leaf | 294 and 512 | 0.052 |

The [Mac controls](../../../flight/live3d/rig.py) use the 241–337 poses for both directions. They cannot demonstrate the authored differences on extension. Compare both authored sequences on a future viewer copy. The figures above compare outer limits of evaluated surfaces. They do not measure physical gaps or specify the timing of a real aircraft.

The [surface test](../../../flight/visual/cockpit-07/motion/README.md#evaluated-surfaces) matched 3,346 samples per aircraft. A separate Blender calculation on the GitHub checkout reproduced the three peak frame pairs on both sides and agreed within 0.000001 unit on the maximum shifts. In temporary tests, disabling any one of the six [dependencies](../../../flight/windows/MOTION.md#which-objects-to-follow) triggered a failure. Setting each nose Hook strength to zero in turn changed the evaluated points while leaving its object's world matrix unchanged. All tests used disposable Blender sessions.

## What lies behind the door seam

The [three-angle review](../../mac-studio-05/06h/doors.html) shows two different features. At 65% travel the outer edge is still closing. At 100% a thin curved line remains between the numbered door and the separate leaf on both sides. The [Windows guide](../../../flight/windows/MOTION.md#main-door-close-up) links the matched stills. Use [sample 096](../../mac-live-04/review.html#motion/096) to compare the stowed pose.

We checked which surface the camera would meet first. In the [stowed underside view](../../mac-studio-05/06h/doors/below-far-100.jpg), each pair of rows below crosses the same part of the join on opposite sides. Coordinates start at the upper left of the original 880 × 560 image, counting from zero.

| Row on port / starboard | Columns at 60% | Columns at 65%, 70% and 100% | First surface between the doors |
| --- | --- | --- | --- |
| 146 / 413 | 465–473 | 470–472 | Strut on the corresponding side |
| 36 / 523 | 494–501 | 498–500 | Wheel well on the corresponding side |

The [readback](door-sightlines.json) also covers two rows in each oblique view. At full stow those rows meet a joint or the well between the panels. In these samples the camera can see past the edges to underlying surfaces. None of the 2,300 sampled rays missed the aircraft. The rows cover selected points only. They cannot establish the colour of a shaded pixel, a physical clearance, or the condition of the entire seam.

The [repeatable check](../../../flight/visual/cockpit-07/motion/README.md#door-sightlines) produced identical results on two isolated V80 copies. A separate local check projected evaluated triangles into the three views and picked the nearest surface at each sampled pixel centre. All 2,300 names agreed with the camera rays. The geometry and paint remain as approved.

## Size in the source

| Frame 1, no tanks | Extent in Blender units | Endpoints |
| --- | ---: | --- |
| Body along X | 13.180 | Metal rim to opaque nose |
| Entire visible length | 13.459 | Rear bead to fine nose extension |
| Wings along Y | 8.200 | Left and right wing meshes |
| Entire visible width | 8.203 | Both tip caps included |
| Parked height | 4.400 | Tyre level to fin tip |

The fin tip and the artwork's root are separate landmarks. The lowest visible point at 337 is the chin plate, so the aircraft occupies only 3.525 units vertically there. Keep the same scale through the transition. The [earlier P5 measurements](../../P5-r04/review.md) cover an older mesh and different endpoints. The [project specification](../../../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) gives the published family figures and their limits.

## How this was checked

The [Blender script](../../../flight/visual/cockpit-07/landmarks.py) sampled eight frames on the protected V80 copy and the [reopened aircraft](../ASSEMBLY.md). It used world coordinates of evaluated vertices on 695 visible, render-enabled aircraft surfaces in the active view layer, including evaluated curves. It excluded presentation objects and the hidden tank pair. It also sampled all four tyres at every gear-down frame above. Both copies returned the same measurements and tyre trace digest. An independent calculation using Blender's vector operations reproduced all 88 sampled extrema, tyre levels and root positions to within 0.000001 unit. The Mac preview's neutral pose separately put the fin at 4.636 with all four tyre bottoms near zero.

For an optional rerun on the authoring Mac, use the [protected V80 source](../../../flight/visual/cockpit-06/README.md) and [verified preview](../ASSEMBLY.md#make-the-copy). Run from the repository root. Omit `--compare` to inspect just the source copy.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec \
  .research/phase5/V80-live.blend -t 2 --python-exit-code 1 \
  --python production/flight/visual/cockpit-07/landmarks.py -- --compare
```

The script prints a `VISUAL_EXTENTS` record. Keep both aircraft unchanged. Check version and pose before comparing rounded values from another host.

## Repeat the images

On the authoring Mac, use the [protected V80 copy](../../../flight/visual/cockpit-06/README.md) and [complete verified preview](../ASSEMBLY.md#make-the-copy). Run from the root with fresh tags. The following commands make 26 CPU renders locally. They do not replace the images here.

```sh
(
  set -e
  study=production/flight/visual/cockpit-07
  blender=/Applications/Blender.app/Contents/MacOS/Blender
  for version in source saved
  do
    "$blender" --background --factory-startup --disable-autoexec .research/phase5/V80-live.blend \
      -t 4 --python-exit-code 1 --python "$study/landmark_views.py" -- "$version" CheckPoses01 1600 64
    "$blender" --background --factory-startup --disable-autoexec .research/phase5/V80-live.blend \
      -t 3 --python-exit-code 1 --python "$study/motion/gear_views.py" -- "$version" CheckGear01 1600 64
  done
)
```

The [stance and brake cameras](../../../flight/visual/cockpit-07/landmark_views.py) and [matched travel cameras](../../../flight/visual/cockpit-07/motion/gear_views.py) use the [same renderer](../../../flight/visual/cockpit-07/whole_views.py). Results are under `.research/phase7` in separate directories for each tag and version. The second command reuses the two camera slots that hide the presentation floor. Its local filenames `doors` and `clean` identify frames 293 and 513 respectively. Both show the gear in transit.

The [image record](views.json) gives the matched camera settings, render hashes and RGB comparisons against the reopened build. Each published WebP decodes to the same RGB values as its original V80 PNG. The Phase 7 copies are local controls. Compare like frames across the two files separately from the intentional pose changes in the viewer.

Across the 13 matched V80 and Phase 7 views, 12,045 of 18,720,000 pixels differed in at least one RGB channel. All 1,519 changes larger than one 8-bit level fell inside the canopy area of the two front views. The largest change was 12 levels. In the eleven closer gear, underside and airbrake views, 2,323 pixels changed by one level at most. This checks that the cockpit finish stayed local in these views. It cannot establish that each shape matches a real aircraft or will survive an export.
