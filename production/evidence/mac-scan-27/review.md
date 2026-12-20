# 27 · A look around the panel

[Play from the seat](review.html#277/scan/forward) · [Left display](review.html#333/scan/forward) · [Lower panel](review.html#381/scan/forward) · [Right display](review.html#443/scan/forward) · [Reverse](review.html#505/scan/reverse) · [Blender 27](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r27/Tejas-Mk1-visual-r27.blend)

Watch how the grip, lower displays and canopy bow enter or leave the picture as the view changes. The horizon, fixed eye location and existing panel are common to the sequence. The review camera turns and changes field of view. The cockpit graphics use synthetic values. **Use half speed** to study the fast middle turn. At 12 positions the paused player shows the original lossless still.

**Revision matters.** This film shows the [27 right surround](../mac-visual-r27/review.html#rim/three/marks). The left amber mark is still outboard. See [29](../mac-visual-r29/review.html#rim/three/marks) for its later relocation beside the keypad. The [upper card viewer](../mac-visual-r26/cards.html#443) isolates the graphics. No camera or action changes were saved in this study.

## Camera path

| Scene frames | Looking direction and horizontal field |
| --- | --- |
| 277–285 | Forward, 17° down, 92° wide |
| 333–345 | 16° left, 27° down, 57° wide |
| 381–401 | Centred, 37° down, 61° wide |
| 443–455 | 16° right, 26° down, 55° wide |
| 499–505 | Back to the first direction and field |

The [camera path](../../flight/motion/scan/gaze.py) interpolates between the holds. These are illustrative review angles, with no claim of measured cockpit sightlines or simulator field of view. The [capture script](../../flight/motion/scan/seat.py) uses one provisional eye and a level studio scene. The centre card and side faces change independently of the camera path.

## Independent review

The reviewer inspected five sheets covering all 229 frames, checked 22 enlarged originals and verified 13 sampled image hashes against the saved file. They found no clear clipping or abrupt pose jump. The [middle sweep](review.html#364/scan/forward) is brisk around 364–366. The left, centre and right displays read more clearly during their holds. Some edges leave the frame during the turns and small characters remain hard to read in the wide view. This review used original images. Playback comfort in a headset or simulator remains unknown.

## Delivery

[Capture records](film-frames.json) · [Film](film.json) · [Decode checks](decode.json) · [Browser test](viewer-check.json) · [Forward MP4](forward.mp4) · [Reverse MP4](reverse.mp4) · [Motion overview](../../flight/MAC_MOTION.md)

Both 1152 × 648 movies traverse the same 229 source frames, 277–505, at 24 frames per second. Each takes about 9.54 seconds. Both sequences were decoded in full, checked for presentation order and compared to reduced originals. The browser harness checked all 229 positions at 1470 and 390 pixels wide, the 12 full-quality holds, 34 seeks across the two directions and playback to both endpoints. No dropped frames were reported on this run. These checks cover delivery. The independent visual observations above determine whether the study is useful.
