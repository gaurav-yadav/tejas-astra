# 18 · Across the canopy

[Open the viewer](review.html#M/337/three) · [Play the sweep](review.html#motion/25) · [Blender](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r18/Tejas-Mk1-visual-r18.blend) · [17 rear deck](../mac-visual-r17/review.html#Aft/73/three) · [Motion and cockpit handoff](../../flight/MAC_MOTION.md)

**20 December 2026 IST.** This is a visual study of the single-seat aircraft. The [saved file](study.json) is a direct branch of [17](../mac-visual-r17/study.json). The accepted [P5-r04](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) and all earlier revisions are untouched.

## What changed

- A rounded pair of pale strokes with a fine darker core now follows the upper canopy as it moves. A second UV map on the original shell reads one packed, original two-channel mask. The old UV map remains active. There is no second pane or animated line object.
- The inside of the moving pane picks up more reflection at a slant, using the existing proximity blend around the provisional eye. The fixed screen retains its earlier material. The three inserts on the inside arch reflect the scene. The left finish is inferred.
- I chose the reference points, colours, shape and final comparison by eye. [Blender Python](../../flight/visual/r18/pass_art.py) made every edit on the saved parent. No hand mesh edits, geometry changes or new keys. No source photographs were used as textures. [Reopened copy](reopen.json) has 624 objects, 44 packed images and 32 actions.

## What the references show

Read the [local evidence and public source notes](../../flight/cockpit/RESEARCH.md) with the views. The source images stay on the research machine. The original model renders, camera metadata and viewer travel with this checkpoint.

| View | Evidence | Limitation |
| --- | --- | --- |
| [Banked LA-5018](review.html#M/337/pair) | A pale pair turns above the helmet and runs aft toward the frame. In this crop the two arms are roughly 14–16 image pixels apart, each only a few pixels thick. [MoD original](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5018%29_of_Squadron_18_Flying_Bullets.jpg) | The first placement sat very close here. The selected turn lies about 16 pixels farther aft than the photo pick on an 800 px crop. The highlight and occupancy differ. |
| [Raised WAC](review.html#W/73/three) · [Long-lens alternative](review.html#Wflat/73/three) | A distinct round end and narrow darker centre are visible. The first placement almost touched the bow in projection. The selected gap reads closer in both cameras. [WAC original](https://pbs.twimg.com/media/F2BENK3aMAMLVd-?format=jpg&name=4096x4096) | The returned end still sits closer to the bow than in the photo. The perspective estimate puts it high, the long lens fits its height better and misses the rear outline. No confirmed serial. |
| [Bengaluru](review.html#B/73/three) · [LA-5021](review.html#R/1/pair) | The other side of the lifted shell shows two runs. At the runway angle the pair can almost disappear. | The study slopes more steeply in Bengaluru. Glints on the runway view do not establish another pair. The raised lower side trim and visible dark pads still differ from LA-5021. |
| [LIMA A1](review.html#A1/1/pair) · [A2](review.html#A2/1/pair) · [A3](review.html#A3/1/pair) | The sky behind the return makes it darker in the flight footage. The centre and right inserts have glossy faces with highlights. [IAF footage](https://www.youtube.com/watch?v=osG6GuHuBPg&t=12s) | One 2019 observation group. The helmet hides the left. Illumination, lens, eye and reflection strength differ. The artwork has no occupant. |

The stroke spacing, position and rear ends are estimates. I kept one centred pair. I moved its forward turn back by 0.048 model units after comparing both WAC projections and the inside view. This trades a small loss of alignment on LA-5018 for a better gap when raised. No physical measurement or equipment function is claimed.

## Camera and playback checks

The [original bank](review.html#Mfull/337/pair), [original right side](review.html#Rfull/1/pair) and [original open](review.html#Bfull/73/pair) keep the earlier aircraft fits. For local inspection I shifted only the camera window by (+170, +6), (−91, −31) and (−28, +62) native crop pixels respectively. No rescaling or stretching of the glass. The large shifts leave full aircraft registration and local positioning unresolved. WAC uses a separate rim and structure fit. The two historical LIMA mounts are approximate, and A1 is an additional lower test position. The line itself was excluded from the camera fits. Use the optional landmarks, then hide them to inspect the strokes. The [capture record](captures.json) stores individual render hashes, cameras, native reference rectangles, picks and limitations.

- [Surface check](glass-check.json) reads the packed channels and checks the original UV selection, unused image margins, two strokes, one return and attachment at 13 poses. [Canopy sweep](canopy-check.json) repeats the test against the current fixed surfaces. There were no reported crossings in 44,147 tested pairs over 248 sampled poses. Intentional joins within the moving group and continuous clearances remain open.
- [Display repeat](display-check.json) checks all 673 frames and eight jumps across five animated and two static synthetic sheets. Keep the [forward](review.html#forward/373/change), [seated panel](review.html#panel/373/change) and [dim view](review.html#forwardLow/373/change) together when judging legibility.
- [Film record](film.json) covers one fixed eye angled up and right at frames 25–145, including the open pause. The [movie](views/canopy.mp4) is silent at 24 fps. [Playback test](viewer-check.json) covers desktop and narrow views. The motion, lighting and synthetic horizon are Blender studies. Actual DCS transparency, mirror behaviour, argument wiring, instrument rendering, performance and export remain untested.

## Independent review

Euclid checked the selected 18 file and sampled photographs, earlier renders and motion. The rounded pair reads consistently from outside and moves with the bow. It can look heavy or detached against clear sky. The inserts look too silver-white in some views, especially as the opening crosses the studio lights. The [dim bow](review.html#bowLow/373/change) is quieter. The fine side reflections remain difficult to read. These findings motivate a restrained finish comparison with the existing HUD pane.

**Playback follow-up · passed at 18:46 UTC.** The reviewer inspected the encoded sequence as decoded frames at contact-sheet scale, checked all 121 source records and 88 stills, and compared the left, right, high, front and back views. The trace and moving rim return visibly to their initial positions at frame 145. The open hold is stable. The silver-white highlight is strongest around mid travel, including 109 and 121 on closure. The visible pause and return passed with the two finish concerns above. The [earlier full-airframe motion tasks](../../flight/MAC_MOTION.md#first-sweep-and-combined-review) remain separate.
