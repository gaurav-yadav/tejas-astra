# Visual 43 · Canopy reflections from the seat

[Compare right](review.html#glanceR/pair) · [Compare left](review.html#otherL/wipe) · [Lateral eye shift](review.html#starRight/pair) · [Outside](review.html#outerL/pair) · [Local reference frames](options.html#photos) · [Blender copy](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r43/Tejas-Mk1-visual-r43.blend)

**Keep the sharper, faint reflection.** In the earlier side views it was easy to miss the glass altogether. The change is clearest across the grass and runway. The wing, HUD frame, existing synthetic cards, eye and outside paint remain as in [42](../mac-visual-r42/review.md). The fixed windscreen is unchanged.

## Evidence and choice

[The local frames with landmarks](options.html#photos) show two recordings with different viewpoints. In [Formation at 22 seconds](https://www.youtube.com/watch?v=VqJgG8f7xC0&t=22s) and [38 seconds](https://www.youtube.com/watch?v=VqJgG8f7xC0&t=38s), pale arcs and shapes appear over a darker sky. [IAF LIMA at 187 seconds](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) and [216 seconds](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) preserve a clear outside view in brighter conditions. Read the [source and variant notes](../../flight/cockpit/RESEARCH.md#canopy-side-reflections--20-december-2026) with the frames. The older recording has uncertain fit. The views look past an occupied seat. Different camera positions, light, exposure and the missing occupant limit comparison. None gives a numerical value for the optics.

The [four temporary treatments](options.html) compare the original, stronger, stronger and sharper, and sharper only. More weight introduced conspicuous gold and pale ghosts. I kept the last option. It makes cabin shapes a little easier to see as reflections, while the runway edge and skyline remain visible. In a bright view the result can still be very quiet. The gold flecks can look like dirt in a still.

I used [Python in background Blender](../../flight/visual/r43/pass_art.py) to change the material on the moving sheet of a direct copy of 42. There was no hand edit. One mix uses the existing inward, near-eye factor to take the reflection roughness from 0.163 towards 0.046. These are Cycles art settings. Reflection strength, tint, transmitted view, edge artwork, the three bow inserts and overhead trace retain their earlier settings. The [reopened material check](glazing-check.json) compared the two node graphs, the active path and the previous defaults and links. It found one new node and two new links on the moving glass.

## How to judge it

- **Compare like views.** Each of 30 pairs shares a camera, pose and light. The [ordinary side view](review.html#star/pair) uses the saved horizon lighting. [Scene](review.html#starScene/pair) also lets glossy rays see the eight artificial backdrop parts. The [hard light](review.html#glanceR/wipe) moves to the [other side](review.html#otherR/wipe). Lighting and camera variations live only in the capture process.
- **Check the eye.** Compare [closer](review.html#portLeft/pair) and [farther](review.html#portRight/pair), with the same direction and the eye moved 0.067 model units to either side and 0.012 up. The [forward view](review.html#forward/43/native) looks down 17°. Check the [dim view](review.html#dim/pair), [rearward obstruction](review.html#aftL/pair) and [crown](review.html#above/pair). These are provisional viewpoints.
- **Check the opening.** Step through [1, 42, 52, 73, 115, 135 and 145](review.html#shut/pair). The new reflection becomes faint as the pane turns away, then returns. At 52 and 73 the paired images match in RGB. The broad bright streak in the raised view is inherited. Both exterior views at both limits also matched pixel for pixel. This is a control for this setup only.
- **Judge the actual size.** The saved pairs are 1024 × 576 at 16 samples. The 16 trial images are 640 × 360 at ten samples. All 76 are stored losslessly and decoded against their source renders. Noise and denoising affect the finest streaks. [Records](captures.json) · [Still viewer checks](viewer-check.json) · [Trial viewer checks](options-check.json).

An independent reviewer inspected all 30 pairs in two groups of 15. The reviewer confirmed improved side visibility of the glass, a readable horizon, the same outside appearance and no obvious new glare or broken edge. The remaining small flecks and exposed raised reflection warrant checking in motion. These stills do not establish temporal stability.

## Integration and limits

[Study](study.json) · [Reopen](reopen.json) · [Original motion](motion-check.json) · [Displays](display-check.json) · [Gear and cards](link-check.json) · [Canopy](canopy-check.json) · [Gear](surface-check.json) · [Wings and fin](wing-check.json) · [Combinations](mixed-check.json) · [Clean](scrub-clean.json) · [Tanks](scrub-pair.json)

The stored visual animation is unchanged. The scrub and surface checks screen for regressions in the saved copy. They cannot prove continuous clearance or a likeness to the real aeroplane. The Cycles near-eye treatment is a reference for a future game material. Its nodes do not establish simulator behaviour. Check the result in the intended renderer at normal, offset and wide views before matching the effect there. No export, runtime, systems or phase change follows.

## Moving eye with the canopy closed

[Full turn](turn.html#1/all/forward) · [Port](turn.html#26/look43/forward) · [Forward](turn.html#61/all/forward) · [Starboard](turn.html#95/look43/forward) · [Reverse](turn.html#121/all/reverse)

Retain 43 for this test. The pale diagonal and small warm patches travel with the view. The ambient light and roadway stay readable through the side glass. The right-side patches remain slightly distracting. Independent QA reviewed all seven sheets and enlarged 37 matched source pairs. Samples 39–42 showed no clear jump. The centre crossing at 55–68 left the forward view clear, while 78–82 and 93–96 made the gold flecks most apparent on the right. Mild mottling persists near 115–121.

The two columns compare the saved 42 and 43, both held at aircraft frame 373. The 121 **camera samples** sweep from 68° left to 68° right with a small sideways and vertical offset. Neither aircraft is opening the canopy. This is one synthetic hard-light shot. The result leaves the raised canopy, other lighting, real-time perception, VR and game shaders open. The later shroud change in 45 is absent.

The [source check](film-frames.json) pairs 242 original 864 × 486 PNGs at 16 samples per pixel using the [same camera trajectory](../../flight/visual/r43/review/turn.py). Both directions of the 24 fps [film](film.json) passed [decode, timing and half-size colour checks](decode.json). The [nine lossless pauses](stills.json) preserve the source RGB values. The [local browser check](turn-check.json) covered stepping, seeking, enlarged columns, both directions and two viewport widths. A clean decode cannot establish the quality of the motion.
