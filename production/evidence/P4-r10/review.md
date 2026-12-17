# P4-r10 · Consolidated motion study

17 December 2026 · Coordinator authored the file. Pascal (Terra) independently reviewed the saved revision and returned **PASS** for the visual study after a capture correction. See [source and geometry record](study.json) and [sampled checks](gear-checks.json). The user approved the front on r09. The rear size in r10 remains a proposal.

**Reviewed IDs** — body, glass, wings, cheeks, tail, rear, profile, nosegear, maingear, doors, interior, edges, small, panels, motion, state.

The Blender Python branch [consolidate.py](../../assembly/consolidate.py) opened the approved-front [r09](../../history/index.html#P4-r09) directly. It removed 29 redundant review cameras in this copy only, regrouped one aircraft and kept its controls, one shot camera and the original timing. The nose geometry and a sampled transform fingerprint match. No hand edits, overall rescale or imported aircraft. The hidden construction mesh cuts the cockpit aperture.

## Sizing evidence

Kant's bounded reference read and the coordinator both found the main wheel conspicuous on r09. Use [NW](../../../References/Gear-17/NW_0384.jpg) with [parked](nw_001.png), and [PF](../../../References/Gear-17/PF_0417.jpg) with [extended](pf_241.png). The projected nose and aft rim were the alignment points. The apparent diameter looks several pixels smaller than in r09 at a roughly 710–800 px projected length. Wheel travel, depth and yaw cannot be solved with that similarity fit. Different aircraft, compression, pose and edge blur limit comparison. Also see [V06](../../../References/AviationWall/AW_00-25.jpg), [front](frontQ_001.png) and [cover](coverQ_241.png) with its [opposite](reverseQ_241.png). The narrower, tapered plate reads less like a full-height slab.

Model choices relative to r09 are 0.922 tyre diameter, 0.921 tyre width and 0.965 hub size. The contact and axle end were reconciled and both plate faces, insets and adjacent closure edges were shaped together. An early test caught the leg and the corner was revised before saving r10. No measured wheel dimensions are claimed. [Source notes](../../../References/Gear-17/README.md).

## Actual visual review

- Left wing and cheek read continuously in overallL and backL at 001/337. Right wing and cheek read in overallR and backR. Both leading roots, opening lips, front and tail read in top, under, profile, flank, front and tail. No detached edge in panelL, panelR, fan and fin at 349/355/361/367/373 and 373/385/397/409/421/433/445. Close seams remain broad on both.
- Left main and doors in left, mainOpp and reverseQ, right main and doors in right, main and coverQ. Both five-pose series 241/265/289/313/337 and 469/493/517/541/565 read forward/up at the nose and aft/in/up at the mains in retraction, the opposite in extension. The main plates travel with the legs. Both show dark openings at 304, narrowing to seams at 312 and closed at 337. Left and right intermediate frames partly obscure the support. NosePlan, side and belly show the two front openings. Their junction stays crowded.
- Both glass views and highGlass show the open rim, coaming and seat. glassL covers 025/037/049/061/073 and 097/109/121/133/145. LightFace tests the lens around 105/108/110/113/115. gearRoll and steer cover 145/157/169/181/193. The front pair turns visibly together.
- The first wheelBoth series had a foreground obstruction. Pascal initially held the pass. The unchanged file was photographed again with the floor in view. The **contact** series at 193/199/205/211/217 and 577/583/589/595/601 resolved that issue. Use those files for the verdict. The visible tyres keep contact through the subtle body rise and settle. No jump observed.

The test found no intersections among the tested surface pairs at 49 canopy, 97 edge and 266 lower-body samples. It excludes adjoining carrier interfaces and same-group pairs. It cannot resolve hidden trim, all containment or intervening instants. Appearance, timing, travel, recesses, panel taper and wheel size are provisional. No physical or simulator verification.
