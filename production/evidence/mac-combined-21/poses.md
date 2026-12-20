# Tejas Mk1 · Combined poses on visual 21

[Open the comparison](poses.html#landing/rear/clean) · [Contact retest](ground.html#601/all/marks) · [Selected aircraft](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r21/Tejas-Mk1-visual-r21.blend) · [Cockpit comparison](../mac-visual-r21/review.html#panel/373/change) · [Motion checklist](../../flight/MAC_MOTION.md)

**One aircraft, no new animation keys.** These are original renders of the [verified r21 file](../mac-visual-r21/reopen.json). Choose **Saved + mixed** to compare rear positions. **Clean + tanks** toggles only the optional appearance at a fixed pose. **All four** shows both comparisons from one camera. The work took place in separate background Blender sessions. No review overrides, ground strip or cameras were saved into the aircraft.

## Where to look

| Check | What the images can show |
| --- | --- |
| [Port](poses.html#port/rear/clean) and [starboard](poses.html#right/rear/pair) at 73 | The canopy pivots about the pilot’s right rim. The dark shell edge separates from the windscreen. The mixed versions add two raised brakes and opposite rear-edge poses. |
| [First turn](poses.html#wheel/rear/clean) and [opposite turn](poses.html#turn/rear/clean) | Both tyres follow the carrier. The first lamp view is bright and the second dim. These oblique views foreshorten the distance between the nose and mains. |
| [Rise](poses.html#rise/rear/pair) and [settle](poses.html#cross/rear/clean) | Compare the wheels with the fixed studio ground. On the later frame the partly raised brakes stay on the moving body. |
| [Folding](poses.html#tuck/loads/saved), [underneath](poses.html#keel/loads/saved) and [return](poses.html#unfold/loads/saved) | The moving marked covers and body openings are easier to separate in the clean views. The tanks hide parts of the main door at the same projection. |
| [Fully down](poses.html#lamp/rear/clean), [brakes raised](poses.html#landing/rear/pair), [from above](poses.html#plan/rear/clean), [from behind](poses.html#rear/grid/all) | Check the top panels, the fin, four moving wing edges, visible slots and near tyre. The last three saved views have the upper panels up already. |

The mixed cases [borrow](../../flight/motion/combined/cases.py) the five rear panel angles from 373 or 421 and the two brakes from the named rollout frame. The [capture](../../flight/motion/combined/mix.py) detaches those seven actions in memory only and verifies the evaluated pose before and after rendering. Saved views replay the original values for that exact frame. Both groups keep the original body, gear, lamps and canopy. These combinations test artwork visibility. They do not prescribe real control behaviour.

## What was verified

- [Clean scrub](scrub-clean.json) and [paired scrub](scrub-pair.json) revisit every integer frame in each direction. Across 32 actions and 104 channels including the review stage, the same frame gave identical sampled values in both orders. The [script](../../flight/motion/combined/scrub.py) compares 598 or 604 enabled aircraft transforms and checks the rigid children against their immediate parents. The two brake diagonals have separate base and tip tests. Steering returns relative to the nose support, whose height changes with the body.
- For all 168 intervals with illustrated roll, the lowest vertices on each of the four tyres moved along the same fore-aft direction as the studio floor. The comparison does not test lateral slip, real speed or load. From 241 to 337 the tyre centres travel forward and up at the nose, aft, inward and up at the mains. The working axes are +X forward, +Y left and +Z up. The [gear indicators](../mac-visual-r21/link-check.json) match the saved support poses.
- The [combined check](mixed-check.json) compared 13 original poses and 13 combinations. The evaluated body-relative transforms of 213 pieces matched their source frames. All 214,084 tested pairs across the five families had disjoint bounding boxes. No pair needed a triangle test in this particular check. It excludes checks within each family and against fixed skin. See the separate [gear](../mac-visual-r21/surface-check.json), [tanks](../mac-visual-r21/tank-check.json), [canopy](../mac-visual-r21/canopy-check.json), [brake](../mac-visual-r21/motion-check.json) and [wing](../mac-visual-r21/wing-check.json) results for the sampled local checks.
- The [photo and timing notes](../../flight/MAC_MOTION.md) explain which movement is illustrated or uncertain. Full paths between samples, hidden clearances, tyre proportions, bright glass, the dark main-door line, braking schedule and in-game rendering remain open. The continuous review is separate from the pose grid.

## Independent review

Euclid checked all four versions of all 13 cameras against the selected 21 identifiers and verified all 52 [image digests](pose-records.json). **Pass for the sampled combinations.** Both raised brake panels read clearly against the fin. The open canopy reads from both sides, although reflections and scale hide the inside edge. The near tank masks part of the main door. The dark line and opening at the mains remain conspicuous through retraction and return. This is a readability concern, with no visible collision established by the stills. Shadows limit confidence at the far tyre.

The [viewer check](pose-viewer.json) exercised 117 combinations of camera, comparison mode and appearance at both desktop and phone widths. Original renders and the camera/object checks were made from copies of the selected binary. The [packing script](../../flight/motion/combined/grid.py) verifies identical camera transforms across each set of four. The primary evidence is the images, together with the independent inspection.
