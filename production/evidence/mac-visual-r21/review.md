# Display glass and the test menu · Mac visual 21

[Open 21](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r21/Tejas-Mk1-visual-r21.blend) · [Compare the menu](review.html#panel/373/change/crop) · [See the right reflection](review.html#rightCard/373/change) · [See all three frames](review.html#front/1/three/marks) · [Motion record](../../flight/MAC_MOTION.md)

**Keep this finish for the next visual check.** It preserves the chosen cockpit layout and makes the small menu easier to read. A bright return can still obscure parts of a display. All readings and ON labels are synthetic. The accepted [P5-r04 exterior](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) remains unchanged.

## What was edited

I branched the [selected 20 file](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r20/Tejas-Mk1-visual-r20.blend) in background Blender. The [Python edit](../../flight/visual/r21/pass_art.py) changes three existing face materials and the image and intensity on the small keypad screen. I wrote the [menu drawing](../../flight/visual/r21/menu.js) as canvas artwork. The [268 × 268 result](../../flight/visual/r21/menu.png) is packed. I picked the comparison landmarks and judged the material options manually. No live scene edits or hand mesh edits were made. First saved shader trial source at 00:41 IST on 20 December 2026, selected copy at 00:54 and still review complete by 01:03. Work overlapped the end of the 20 review.

| Change | 20 | 21 | What to look for |
| --- | --- | --- | --- |
| Main faces | Glass mix 0.145, roughness 0.195 | Mix 0.43, roughness 0.153 | The narrow moving highlight should read over the graphic. Check the [centre card](review.html#centreCard/373/change/crop). |
| Main card emission before mixing | 2.05 | 2.83 | The net card multiplier falls slightly from 1.753 to 1.613. Thin lines should remain visible. |
| Keypad test | Earlier lettering at 0.55 | Heavier, larger lettering at 0.685 | The four rows and lower label are more distinct [in dim light](review.html#panelLow/373/change/crop). |

The four [shader trials](../../flight/visual/r21/coating.py) included the inherited, moderate, glossy and soft finishes. I chose the moderate one after viewing the same seated angle and simulated reflection. The weights and powers are artist settings. The [temporary card](../../flight/visual/r21/review/card.py) only affects glossy rays and is absent from the saved aircraft. Use the left, centre and right tabs to compare three positions at equal strength. The [stronger return](review.html#veil/373/change) is a separate challenge.

## Evidence and camera limits

- [Frontlines at 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) shows a broad blue shape and silhouette over the left screen, with weaker detail on the right. The [lower camera](review.html#front/1/pair/marks) is a fresh pinhole estimate using eight approximate outer-display corners in a 1280 × 540 active picture. Corner differences range from about 3 to 20 image pixels. The lower keypad corners miss by about 101 and 125 px and the approximate grip crown by about 195 px. These three were withheld from the fit. The grip is partly obscured and its pose is unknown. Lens distortion, an uncertain camera mount, shadows and a possible equipment difference all matter. These offsets do not establish a physical change to make.
- The [IAF 03:07.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) and [03:36](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) frames remain the layout guides. [A2](review.html#A2/1/pair/crop/marks) and [A3](review.html#A3/1/pair/crop/marks) reuse the earlier camera hypotheses. Look for the step at the brow, the keypad foot and the right display and outboard window. The helmet masks the opposite side. Black video areas cannot establish power state or real brightness. The redrawn cards deliberately stay readable.
- The [source discussion](../../flight/cockpit/RESEARCH.md#display-finish--20-december-2026) distinguishes finish cues from page content. Local photographs are linked in place. Where a source frame is unavailable, the viewer offers the public video. The [records](captures.json) contain image hashes, camera settings and the [fit](../../flight/visual/r21/review/fitpanel.py). The two models share one set of coordinates because all geometry and camera transforms are identical. The video landmarks are separate.

## Independent review

**Euclid passed the sampled 21 cockpit stills.** The reviewer checked the selected file, direct parent and 66 comparison image hashes. The day and dim menus and both offset eyes improved. Reflected light can wash out some right-screen detail and lower menu text. Opening samples at 49, 73, 121 and 145 and gear samples at 289 and 517 showed no new face problem. The earlier keypad and grip mismatch remains visible. The reviewer did not assess continuous film at this checkpoint.

## Reopen and verification

[Study](study.json) · [Reopen](reopen.json) · [Viewer checks](viewer-check.json). The selected copy has 625 objects, 45 packed images and 32 actions. The camera, lights, mesh data, UVs, motion and display offsets carry forward. The offline desktop and phone checks opened all 33 pairs and wipes and three photo comparisons. Single frames and the tests below cannot establish continuous visual quality.

| Test on 21 | Result and scope |
| --- | --- |
| [Seven display surfaces](display-check.json) | 673 frames and eight shuffled seeks with 235 keyed samples. All five changing faces selected the expected artwork. The menu and strips are static. |
| [Gear and indications](link-check.json) | 673 poses checked against the synthetic leg states. The maximum sampled contact offset was about 0.00042 scene units. |
| [Clean](surface-check.json) and [optional tanks](tank-check.json) | Each gear test sampled 491 poses. No surface intersections detected between the tested independent groups. Internal contacts within rigid groups are excluded. |
| [Canopy](canopy-check.json) | 248 samples, including the moving inner trim against the selected neighbours. |
| [Brakes](motion-check.json) and [rear edges](wing-check.json) | 218 sampled brake poses plus four challenges and 620 rear control cases. The simplified lining meets the diagonal at its attachment. |

Continue with the integrated seated and exterior motion review. Exact travel, hidden clearances, service panel fit, readability in a headset and DCS rendering remain open. No simulator, navigation, control input, export or flight model is implemented by this study.
