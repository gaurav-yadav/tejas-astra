# V80 · Visual references for the Windows viewer

[Windows start](../../../../WINDOWS_START.md) · [Motion checklist](../../../flight/windows/MOTION.md) · [Assembled aircraft](../ASSEMBLY.md) · [Measured coordinates](extents.json)

**Match the pose before checking scale.** Use frame 1 for the parked aircraft. The [Mac control preview](../../../flight/live3d/rig.py) holds the aircraft in the unloaded stance of frame 241, even with gear down. The fin sits **0.236 Blender units higher** in that pose. The tyres still reach the same level. Resizing to match two different poses would distort the aircraft.

These values describe the V80 artwork in Blender 5.1.1. They do not measure a Tejas or prescribe a simulator origin, suspension setting or exporter conversion. On this source only, +X points forward, +Y to port and +Z up. The [exporter control](../../../flight/FIRST_FLIGHT.md#4-bring-in-the-reviewed-exterior) must establish the destination convention independently.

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
