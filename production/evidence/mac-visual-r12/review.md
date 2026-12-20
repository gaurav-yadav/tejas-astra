# Mac visual 12 · Canopy in motion

[Compare photographs](review.html#A73) · [Play from the left](review.html#motion/A/25) · [Play from the hinge side](review.html#motion/hingeR/25) · [Open the study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r12/Tejas-Mk1-visual-r12.blend) · [Source ledger](../../../References/Motion-19/README.md#canopy) · [Earlier air brakes](../mac-visual-r11/review.md)

**Visual decision.** The raised canopy was markedly high and had a knife-like free edge. Keep the lower arc and the deeper painted rim for the next study. The model still sits high in the more frontal photographs. Preserve the closed outline. The photographs leave the seat-to-sill junction, precise axis and open stop uncertain.

## What changed

The coordinator used Blender Python on a direct copy of [11](../mac-visual-r11/study.json). All edits were made in code. Inspection of the footage and renders, selection of the trial and hand picks on stationary features were visual tasks. No live scene editing.

- **Open silhouette.** The study controller now follows a slightly inclined axis through a repositioned point on the right edge. The presentation stop changes from 81° to 79°. Its children keep the same closed pose. The clear surfaces, fixed screen, seat and fuselage use the same mesh data.
- **Return.** A slower initial lift from 25 to 73, a hold through 97, a comparatively quick early descent and a gentle approach to 145. The strokes have distinct curves. The closest uninterrupted view is [Ankit Meena at 05:43](https://www.youtube.com/watch?v=DehzNw_W7CA&t=343s). Compare 103, 109, 115, 121, 129, 137 and 145 in sequence. The matching uses visible stages of that motion. No real operating angle or timing has been established.
- **Exposed rim.** Two new painted returns and a small group of metallic fittings on the lifting left lip travel with the arch and liner. Compare the darker inside face on [LA-5015](https://www.youtube.com/watch?v=Drj45_2o7Fc&t=96s) and the bright accents seen [from in front](https://www.youtube.com/watch?v=6KjuSdbCLrk&t=8s). Form and positions are visual estimates. The hidden attachment stays simplified.

## What the photographs say

The marked separation is the difference in height between the highest visible part of the moving rim and the fixed bow, in pixels of that source crop. The source points are approximate picks. The render points come from the projected silhouettes. The highest point can migrate along the bar. Read each row separately. A small difference can coexist with an incorrect slope, depth, horizontal position or lens.

| Comparison | Photo, approx. px | 11, px | 12, px | Remaining concern |
|---|---:|---:|---:|---|
| [A · left](review.html#A73) | 132 | 178 | 136 | Height comes close. The raised rear corner should read slightly higher relative to the front. The photo and model crests occur at different places along the rail. |
| [B · front quarter](review.html#B73) | 113 | 206 | 159 | The gap remains large. The forward tip of the fixed screen is poorly aligned. |
| [C · near frontal](review.html#C73) | 156 | 231 | 184 | The photo is another angle of event A. Probe visibility and framing differ. |
| [I2 · Bengaluru](review.html#bengaluru73) | 101 | 202 | 163 | The largest remaining vertical difference. A 2021 IOC reference with the exact serial uncertain. |
| [17 · LA-5022](review.html#guide1773) | 33 | 60 | 48 | The projected gap is still high. This is a small source crop with a different view of the far edge. |

Both models share one camera per pair. The first three cameras approximate a long lens from the fixed bow crown, foot, two dorsal points and screen toe. The five stationary residuals range from roughly 11 to 33 px in A, 10 to 104 px in B and 7 to 46 px in C. The closing camera stays fixed while the source operator moves a little. The last two use the earlier perspective estimates. The [Bengaluru and guide notes](../../../References/Cockpit-19/README.md#i--bengaluru-2021) include the conflicting media descriptions. A single-seat Mk1 with the fictional number LA-5097 is the subject. None of the views proves a universal production fit.

## Movement and evidence

[Saved changes](study.json) · [Reopen](reopen.json) · [Surface sweep](canopy-check.json) · [Capture records](captures.json) · [Glazing check](glass-check.json) · [Viewer checks](viewer-check.json)

The sampled sweep followed 22 moving pieces against 177 nearby fixed surfaces at 248 poses including every half frame from 25 to 145. No overlap occurred in 43,662 candidate surface tests. Intentional joins inside the rigid group remain. The three new pieces also passed open-edge, winding and degenerate-face checks on both source and evaluated geometry. These tests can miss a narrow event or a visible gap. They cannot validate the photographic fit.

An initial right-side render turned both clear panes black from frame 51. The reviewer stopped that batch. Fresh renders of the same binary at 1, 50, 51, 73, 121 and 145 showed the glass correctly. The full right stroke and exterior checks were recaptured with Cycles render data reuse disabled in a disposable process. The rejected batch stays in scratch. The root cause is unconfirmed. No material was changed to cover it up.

The [source scripts](../../flight/visual/r12/) contain the edits, camera estimates, sampling and packaging. The two 24 fps movies each use all 121 Blender frames. The 12 matched pairs and 18 additional stills are original renders. Only the original research Mac has the reference photos. The viewer still opens in another checkout and provides public links.

## Independent review

**Pass for the visual study on 19 December 2026.** Euclid inspected both complete sequences at reduced scale, enlarged key positions, checked the right broadside, head-on, reverse and seated views, and verified the saved file and all 242 frame records. The fresh right-side run resolves the earlier hold. No obvious contact, glazing jump or new visible issue was found. The fixed bow stayed put and the rim seated in both closed views. The new edge read closer to the installed footage. The open position, hidden join and continuous clearance remain uncertain. P5-r04, DCS and export decisions are unchanged.
