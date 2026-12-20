# Tejas Mk1 · Main-wheel contact on visual 21

[Check both sides at frame 601](ground.html#601/all/marks) · [The original angle](ground.html#577/W) · [Aft during the return](ground.html#589/X) · [Combined stills](poses.html#landing/rear/clean) · [Motion checklist](../../flight/MAC_MOTION.md) · [Saved 21](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r21/Tejas-Mk1-visual-r21.blend)

**Keep the poses and show the close angles with the wide shot.** The rear three-quarter view has a broad shadow under the fuselage. In isolation the dark main tyres can look suspended above the floor. Select **Left** and **Right** at 577 and 601. Look at the small contact edges and the moving tread marks. The two close cameras and the lower rear camera resolve contact in the five samples. The tyre shapes remain round even as the aircraft settles.

## Independent review

Euclid initially held the wide presentation after viewing all 673 whole-aircraft frames at contact-sheet size and 32 original frames. The issue was most apparent at 577, 601, 657 and 673. The reviewer identified no further blocker in that track. Recesses, overlapping doors and the distant side were hard to assess in flight.

The reviewer then checked the 15 new renders at **577, 589, 601, 657 and 673**, their hashes and the associated wide frames. Both near tyres reach the ground at those instants. The rear angle shows the pair together. The reviewer cleared the sampled concern and recommended accompanying angles or a lower camera for a standalone presentation. The other film tracks have their own review. This test leaves the front wheels, unobserved contacts and motion between the five samples open.

## What changed in the view

The [camera script](../../flight/motion/combined/contact.py) reopened the same [21 study](../mac-visual-r21/study.json) in background Blender. Its two side angles and rear view use the same floor, motion, studio lighting and clean configuration as the original 1152 × 648 images. The near cameras use 896 × 504 pixels and eight Cycles samples. They add no shadows or contact decals. Nothing was written back to the scene.

The [image register](ground.js) ties each of the 15 angles to its corresponding source frame and records the two projected points. The guide uses the floor at the horizontal position of the lowest visible-model tread sample, including the average of near-equal minima. The vertical difference is at most 0.061 image pixels across the checks, with a largest absolute model-space difference under 0.000119. The rounded mesh, antialiasing and the width of a pixel limit interpretation. These checks describe the studio scene only.

[Packaging](../../flight/motion/combined/ground.py) checked lossless RGB conversion on all 20 images. The [offline browser check](ground-test.json) covered the five frame choices and five layouts at each width, image decoding, marker counts, enlargement, frame stepping and returning to the grid. DCS, real deformation, weight and ground physics remain untested.
