# Visual 40 · Keeping the centre indications clear of the grip

[Compare three layouts](review.html#transit/three) · [Whole panel at native size](review.html#panel/40/native) · [Forward glance](review.html#seat/40/native) · [Saved Blender study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r40/Tejas-Mk1-visual-r40.blend) · [Previous study](../mac-visual-r39/review.md)

**Keep the column.** At a lower eye, the grip covered two of the three DOWN readings on 39. A shallow raised row also clears them in the audition, but squeezes the compass and puts the longer TRANSIT readings almost end to end. On 40 the compass occupies the left field, with three stacked indications on the right. Each letter group, symbol and state stays together. The heading has a larger number. The original title and TEST DATA flag remain.

These are original, synthetic test graphics for a Blender game-art study. The tested issue was the relationship between the virtual head, grip and screen in our asset. This layout cannot identify an actual Tejas page or an installed cockpit standard. See the [installation research](../../flight/cockpit/RESEARCH.md), [eye study](../mac-eye-36/review.md) and [game connection notes](../../flight/cockpit/CONNECTIONS.md#framing-and-legibility).

## What to judge in the renders

| Check | Reading |
| --- | --- |
| [Low eye on the ground](review.html#down/pair) and [during travel](review.html#transit/three) | The grip still crosses the lower glass. The readings have moved clear. Keep the grip shape and the eye position. |
| [Low left](review.html#lowL/pair) and [low right](review.html#lowR/pair) | Compare the silhouettes over the old words. The stacked groups stay above the obstructed band. |
| [Mains up first](review.html#first/pair) and [first return](review.html#second/pair) | The nose line remains amber while the other two read UP. Test both directions. The timing illustrates the study's pose changes only. |
| [Dim near](review.html#split/pair) and [dim panel](review.html#panelDim/wipe) | The green and amber words remain separated. The dark recess below the keypad is a distinct finish question. |
| [Whole panel](review.html#panel/three) and [wide low view](review.html#brief/40/native) | Judging a full panel and reading tiny type on the forward glance are different tasks. Use Native size to request one image pixel per CSS pixel and pan when necessary. |
| [Level](review.html#level/40/native) | The centre face is outside this crop. Turning the camera down changes the crop. The grip overlap from the same origin is unchanged. |

The [capture record](captures.json) covers 13 close views and nine wider views on both saved files. Six also include the temporary raised-row trial on 39. All 50 viewer images are lossless copies of the full renders. The selected panels come from the saved 40. As a repeat check the column audition on 39 used the identical drawing. One repeat matched the saved RGB exactly. Each other pair differed in at most 15 colour samples by a single 8-bit step. The temporary auditions never replaced the older model.

An independent visual reviewer inspected all 22 saved pairs and six auditions, including mixed states at frames 259, 314, 491 and 545, checked the two file hashes and all paired capture hashes, and preferred the column. The reviewer could distinguish the narrow forward state words but found the smaller labels demanding. Level framing still cuts off the display. The [offline browser exercise](viewer-check.json) checks the image files, modes, navigation, wipe and native display at desktop and narrow widths.

## Where the grip actually blocks the artwork

The [original](grip-39.json) and [selected](grip-40.json) tests send a ray towards the centre of each sampled printed texel in ten regions. These cover three leg labels, three symbols, three states and the heading number. Each mask uses the same brightness criterion, with different bounds for each layout. The sample counts differ because the drawing changed. They do not count screen pixels at the viewer's resolution.

* Sample every one of the 41 centre drawing changes plus five held poses over the 673-frame study. The eye offsets, original eye and projected boxes are recorded with the results.
* Use the centre, two higher/lower offsets, a lower stress position, and both lateral offsets at two heights. These are eight artist-selected origins in model space. No human eye envelope was measured.
* At frame 1 with the eye lowered by 0.052 model units the old NOSE and RIGHT state words each lost 902 of 902 tested samples. At frame 289 they lost 1,257 and 1,183 of 1,286 respectively. The new words had no blocked samples at either pose.
* Across all tested groups 161,961 of 1,778,728 rays were obstructed on 39 and none of 2,031,808 on 40. All tested bounds fit the specific 1280 × 720 view pitched 17° down with a 92° horizontal field. The viewer's table reports only the three **state words** from the corresponding origin, even in a different crop.

The geometric test leaves the compass scale, small explanatory text, filtering, reflections, motion, off-sample head positions and real reading speed open. The smallest type remains a concern at wide angles. The [Windows comparison](../../flight/WINDOWS.md#2-establish-the-windows-control-case) must establish in-game framing, page rendering and readability.

## Implementation and preservation

All changes were made through code, with manual visual selection. [Layout](../../flight/visual/r40/review/layout.js) and [offline rendering](../../flight/visual/r40/review/render.mjs) use the existing synthetic samples in a disposable document. The [sheet builder](../../flight/visual/r40/review/atlas.py) retains the original slot sequence, with 384-pixel drawings and padded borders. [The Blender edit](../../flight/visual/r40/pass_art.py) replaces only the packed centre drawing on a direct copy of 39. The separate instrument lab and older captures keep their earlier designs.

[Study and parent](study.json) · [Reopened file](reopen.json) · [Display playback](display-check.json) · [Visibility method](../../flight/visual/r40/review/grip.py) · [Camera records](captures.json).

The other 47 packed images, all 32 actions, materials' keyed offsets, camera, lighting, grip, geometry and timeline are retained. All seven display positions and their keyed selections were checked. The previous link, wing, brace, canopy, plate, mixed-pose, clean and paired surface checks ran again, with [clean](scrub-clean.json) and [paired](scrub-pair.json) scrub checks. These tests cover the specified sample sets. They establish neither a collision-free continuum nor DCS operation. The [joint film](../mac-flight-36/opening.md) records 36 and therefore shows the earlier card.
