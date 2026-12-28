# V80 · Four views on the return pass

[Rechecked clip](motion.mp4) · [Open the local player at sample 077](../review.html#motion/077) · [Measurements](measurements.json) · [Original clip](../motion.mp4) · [Reproduce the sweep](../../../flight/live3d/README.md#recreate-the-four-camera-clip)

Open **Other pass** to switch between samples 077 and 115. Watch the cloth at the left edge of the seat in the upper-right view. Move to 051 and 141 to check the painted rail below the canopy. In the lower-right view, compare the small feature near the upper edge at 057 and 135. These are zero-based samples from the Mac Lua demonstration. Use the [authored poses](../../cockpit-07/landmarks/README.md) for the separate 673-frame Blender timeline.

## What changed

The original four-view film passed the movement checks even though a small part of the seat darkened on return. Another render from the same V80 bytes showed a much larger black strip and a separate dark area near the nose bay. Rebuilding the sequence with persistent render data disabled retained the source, poses, cameras, lighting and encoding. The cockpit materials and geometry were left alone. The earlier film stays available for comparison.

The stills below are full camera frames before video encoding. The published JPEGs omit local file metadata. Their compressed image data and decoded pixels match the source frames. Open one at its original size for the smaller details.

| Earlier pass | Matching canopy or gear travel | Rechecked view |
| --- | --- | --- |
| [![Earlier seat, sample 077](frames/seat-old-077.jpg)](frames/seat-old-077.jpg) | [![Dark seat edge, sample 115](frames/seat-old-115.jpg)](frames/seat-old-115.jpg) | [![Seat, sample 115](frames/seat-115.jpg)](frames/seat-115.jpg) |
| Original · seat 077 | Original · seat 115 | Rechecked · seat 115 |
| [![Black sill, sample 051](frames/sill-trial-051.jpg)](frames/sill-trial-051.jpg) | [![Painted sill, sample 141](frames/sill-trial-141.jpg)](frames/sill-trial-141.jpg) | [![Sill, sample 051](frames/sill-051.jpg)](frames/sill-051.jpg) |
| First rerender · sill 051 | First rerender · sill 141 | Rechecked · sill 051 |
| [![Cheek, sample 057](frames/bay-trial-057.jpg)](frames/bay-trial-057.jpg) | [![Dark cheek, sample 135](frames/bay-trial-135.jpg)](frames/bay-trial-135.jpg) | [![Cheek, sample 135](frames/bay-135.jpg)](frames/bay-135.jpg) |
| First rerender · nose 057 | First rerender · nose 135 | Rechecked · nose 135 |

In each affected 16 × 16 region, nine rays from the Blender camera hit the same named objects at corresponding samples. Seven reached the port bolster in the seat comparison, nine reached the sill in the second comparison and seven reached the port cheek in the third. The upper left corners in each 640 × 360 view were (368, 228), (420, 220) and (196, 4). This locates the changes in the images. It does not isolate the renderer’s internal cause.

## What the checks can catch

Each run used Blender 5.1.1, Cycles on CPU, up to three samples per pixel and four 640 × 360 views. The silent 1280 × 720 movie has 193 frames at 24 fps. All runs used the same source digest and Lua pose file. The [checker](../../../flight/visual/cockpit-07/motion/README.md#preview-sweep) retains the motion, direction, sill and endpoint checks. It also compares small areas across 96 paired poses per canopy and gear camera, plus 66 rear pairs with equal brake travel.

| Recording | Canopy pairs flagged | Main gear | Nose bay | Rear | Largest local change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 40 | 0 | 0 | 0 | 68.875 |
| First rerender | 54 | 0 | 71 | 0 | 145.188 |
| Cached repeat | 0 | 0 | 0 | 0 | 2.625 |
| Rechecked | 0 | 0 | 0 | 0 | 2.750 |
| Rechecked from main | 0 | 0 | 0 | 0 | 2.729 |

The last column is the largest mean absolute change across the RGB channels of a 16 × 16 source area, after averaging down to 160 × 90. The review flags a change of 32 or more on a 0–255 scale. The independent seven-point sill check also rejected samples 000 through 053 in the first rerender.

An independent calculation reproduced all four camera counts and peaks from each MP4. Before encoding, the largest single-channel differences on the first rechecked run’s JPEG pairs were 8, 5, 7 and 4 for canopy, main gear, nose bay and rear respectively. The repeat from main gave 8, 5, 6 and 4 in the same order. The [record](measurements.json) includes those measurements, the hashes and the count of source pixels with a change above 40 in any channel. That count is diagnostic only.

The cached repeat also passed. The render log reached the last image at 26 min 41 s. The two runs with persistent data disabled reached that point at 1 h 23 min 19 s and 38 min 32 s. Workloads differed. The timings cannot establish the cost of disabling persistent data or explain the original shading problem.

**Repeat from [main at 569d560d](https://github.com/gaurav-yadav/tejas-astra/commit/569d560d750798eeb3628e3062ab548ec6a62a29).** The repeat passed all 354 return comparisons. We also compared the same camera and time across both runs with persistent data disabled. That check includes the midpoint and every brake position. Of 772 camera frames, 45 matched pixel for pixel. Across the decoded JPEGs, 114,657 of 177,868,800 pixels differed in at least one channel. The largest difference was 7 levels out of 255. These are consistency checks. The first rechecked film is the published example. The repeat and test footage stay on the research Mac.

**Limits.** The local comparison can miss small features. For example, small areas changed below this threshold in the original main view at 074 and 118, and near the upper edge of the first rerender’s rear view at 019 and 173. Identical defects on both passes can also escape it. Sample 096 has no separate partner. The rear view omits 30 unequal brake pairs from this comparison and tests brake movement separately. These results apply to the Mac review cameras. No viewer, cockpit integration, runtime or flight result follows from them.
