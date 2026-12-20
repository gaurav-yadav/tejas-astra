# Tejas Mk1 · One cycle from four cameras

[Play together](review.html#1/all/forward) · [From the seat](review.html#25/station/forward) · [Look underneath](review.html#289/all/forward) · [Watch the brake](review.html#601/detail/forward) · [Run backwards](review.html#673/all/reverse) · [Review notes for newer copies](../../flight/MAC_MOTION.md)

**Use this film for timing across the aircraft.** Each frame shows a clean aircraft, the cockpit, an opposite view with optional tanks, and one detail in that order. The two broad views use different cameras, so apparent spacing differs. Select a single view to fill the player. Drag to a frame, step either way, or play at half speed through the fold and the first part of the brake opening.

Every tile comes from the same [saved revision 21](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r21/Tejas-Mk1-visual-r21.blend), including its earlier front wheels, door seams, material treatment and canopy trim. Later copies have their own evidence. The four [pose comparisons](poses.html#landing/rear/clean) at each of 13 viewpoints include extra combinations of movements outside the film.

## Reading the sequence

| Frames | Visible in the film | Limits |
| --- | --- | --- |
| [1–144](review.html#25/all/forward) | The canopy lifts, holds and closes. The stationary frame stays over the nose. Look for the moving edge and support in the close-up. | The far junction is partly hidden. The real open angle and path are uncertain. |
| [145–240](review.html#145/all/forward) | The lamps change, the paired front tyres turn and return, the tread rolls and the stance rises. The detail cuts to the main wheel at 193. | The cockpit cuts from the higher gaze to the panel at 146. The floor is a temporary visual aid. |
| [241–348](review.html#241/all/forward) | The nose wheels travel forward and up into the two openings. The main wheels move aft with their covers. Compare the tank view. | The seated indications step through synthetic test cards. The dark recesses hide part of the travel. |
| [349–456](review.html#349/all/forward) | The four trailing panels and rudder move and return. The two wide views show the opposite tips. | The poses test the artwork. Timings, angles and combinations have no flight interpretation. |
| [457–576](review.html#457/all/forward) | The camera moves underneath in advance of the first door opening at 469. Follow the main wheels down in the close view. | A single camera cannot show every covered edge. |
| [577–673](review.html#577/all/forward) | The stance settles and the two perforated plates rise and return. Compare [the lower cameras](ground.html#601/all/marks) with the broad shadow. | The tyres appear suspended from a distance. The ground retest covers five clean poses. Tanks obscure some contact areas on the opposite view. |

The frame numbers belong to the visual demonstration. The cameras change at the starts of the groups above, with additional detail and panel cuts as marked. The scene stays centred for comparison. The backdrop, ground bars, lighting, camera changes and visibility choices were applied in background render jobs only.

## Independent visual review

The reviewers inspected the original images across all 673 times on contact sheets for each track. They also enlarged these samples.

* **Clean** · 32 originals. The reviewer held the ground presentation after inspecting the shadow at 577, 601, 657 and 673. [Fifteen additional images](ground.md) include 589 and show the contact edges on both sides. The reviewer withdrew the hold for the sampled poses. The wider image retains its weak contact cue.
* **Seat** · 30 originals. The centre card reads down at 250, transit from 251 in the samples, up at 316, transit on return at 491 and down at 556. Small lettering is hard to check on the sheets. These are drawn cues for testing presentation.
* **Tanks** · 54 originals. Both tanks appeared attached through the sampled turns, gear travel and settle. Frames 588–591 showed progressive motion. The reviewer verified the 673 tank render hashes against the capture records.
* **Detail** · 41 originals. The support becomes visible as the brake lifts. Individual views of 589–592 showed no abrupt appearance. The reviewer checked 22 original hashes. Dark areas and the far side remain hard to see.

No outstanding blocking visual issue was found in those views. The independent assessment used the rendered sheets and originals. It cannot exclude a brief flicker, a concealed intersection or an error between frames.

## Playback and provenance

The [frame ledger](film-frames.json) and [render checks](../../flight/motion/combined/record.py) tie 2,692 source images at 1152 × 648 to the [reopened aircraft](../mac-visual-r21/reopen.json). The [movie record](film.json) identifies two separate 2304 × 1296 MP4s at 24 fps, with reversed image order for reverse play. The [decoder test](decode.json) checked all timestamps and compared each quadrant against its source at half size. Compression can soften small edges and lettering.

The [offline test](viewer-check.json) covered all four focus choices, 17 chapters, 36 seeks, 390 and 1470 pixel layouts, and playback end to end both ways. Both runs reported zero dropped frames on the test machine. Results can vary with hardware and browser. Playback and the [timeline checks](scrub-clean.json) on [both appearances](scrub-pair.json) demonstrate a local Blender study. Windows DCS rendering, materials, drive and visibility still need direct testing.
