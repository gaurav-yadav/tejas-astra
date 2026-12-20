# Main gear covers · inspection on 24

[Play both lights](review.html#both/302) · [Closing](review.html#closing/306) · [Opening](review.html#opening/504) · [Stowed](review.html#wide/337) · [Source file](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r24/Tejas-Mk1-visual-r24.blend) · [Earlier gear review](../mac-visual-r14/review.md)

**Keep the current visual motion.** A dark opening is visible above each 97 when the cover is partly raised. It narrows to a fine perimeter seam in the stowed pose. I would leave the intermediate opening visible. The marked cover and neighbouring flap still have to move past each other. This inspection made no edits to the aircraft or animation.

## What to inspect

| Saved frames | Visible result |
| --- | --- |
| [295–306](review.html#closing/295) | Look at the scalloped join and then the forward border above the markings. One edge closes while the other is still moving. Both numbers and small raised details move with the plates. |
| [308–315](review.html#closing/310) | The heavy line narrows on both sides. At [337](review.html#wide/337), only a fine joint reads at aircraft scale. |
| [491–511](review.html#opening/500) | The darker line becomes visible again and the lower edges separate. Compare [494](review.html#wide/494), [500](review.html#wide/500) and [504](review.html#wide/504). The motion has different easing on return. |

The player advances two distinct 21-frame windows together. They occupy different times on the same 24 fps timeline. There is no jump cut from 315 to 491 in the aircraft animation. Choose one direction to compare the two lights at larger scale. Whole aircraft mode steps between eight individual stills.

## What the evidence supports

The [capture script](../../flight/motion/doors/capture24.py) used a fixed underside view, one daylight pass and a second low cross-light. The covers appear on both halves of the image. The [packing script](../../flight/motion/doors/pack24.py) verified the source, camera, 42 corresponding sets of controller matrices, and pixel equality between all 92 original RGB images and their lossless copies. The temporary lighting record is in the studio and lighting fields of the [capture record](captures.json). No optional tanks were visible.

At 864 × 486, a narrow image probe on the top edge counted roughly five or six very dark pixels per column around frame 302, close to two at 306 and zero at 310. At 504 it counted six on both sides. The [record](captures.json) lists exact image locations and threshold. This helps locate the moment in this view only. A zero count can also occur with the cover farther open when the line moves outside the probe. It says nothing about physical gap size.

Bernoulli independently reviewed 92 frames and their hashes by 20:29 UTC on 19 December. The reviewer saw smooth travel without a visible jump, sliding markings or a persistent open slot at rest. Hidden contacts, motion between frames, exact cover sizes and the real sequence remain uncertain. The [14 camera study](../mac-visual-r14/review.html#T99) is the earlier visual evidence for wheel proportions. [25](../mac-visual-r25/review.md) retains these motion keys.

The [offline player check](viewer-check.json) exercised 113 positions in six layouts, playback, direct links and every image at desktop and phone widths. Local browser speed can vary under load.
