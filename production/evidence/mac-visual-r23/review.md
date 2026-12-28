# The skin below the brakes · Mac visual 23

[Selected aircraft](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r23/Tejas-Mk1-visual-r23.blend) · [Source comparison](review.html#M-0337/three) · [Paint and clearance trials](diagnosis.html) · [Left side](review.html#plateL-0601/change) · [Right side](review.html#plateR-0601/change) · [Motion record](../../flight/MAC_MOTION.md)

**Keep the two small tapers and the cleaner seam.** The fixed mark appears below the moving panel, ahead of the pale strip. It stays visible at the wing edge on the selected copy. Its lower edge is closer to the brake than the photo estimates, particularly on the left. Its contrast and sharpness are still an interpretation.

## What changed

I started from the saved [22](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r22/Tejas-Mk1-visual-r22.blend). I picked reference points by hand and reviewed the renders. All scene edits were made with [Python in background Blender](../../flight/visual/r23/pass_art.py). The first paint tests started at 01:26 IST on 20 December 2026. I selected the new file at 01:33 and received independent review by 01:39. The wider movement checks finished by 01:41. Work overlapped cockpit and movie tests.

1. I modelled a small tapered recess as shallow relief on each side, with a dark centre, a muted edge and a short highlight. The meshes use existing materials and follow the evaluated body. Their styling and apparent depth are approximate. The images do not establish what the marks do.
2. The [raking view](review.html#plateRRake-0001/wipe) exposed a faint second return under the closed plate. I temporarily suppressed the old local tint and sheen in a separate render. Suppressing the height input as well made little further difference. I extended the existing paint mask at ten body vertices in total. It softens some adjacent weathering. The packed artwork stays unchanged. See [the controlled test](diagnosis.html) and [its crops and readings](paint-test.json).

There are no edits to the brake leaves, cavities, wing, cockpit, existing mesh coordinates, animation channels or camera. The initial taper crossed the wing and skin on the left. I rejected that copy and reduced the height and raised the accent slightly. I sampled the outer surface of both sides for the same mirrored placement. The camera, geometry and material tests are documented in the [study](study.json), [reopen](reopen.json), [clearance script](../../flight/visual/r23/review/clearance.py) and [image records](captures.json).

## What the photographs support

I used the earlier [lower seam picks](../mac-visual-r10/brakes/spacing.json) and the same orthographic framing on both files. The grounded cameras follow the body adjustment in 20. The LA-5021 rollout now shows a raised brake on both copies. The camera estimates do not remove perspective. The actual angle of view, body depth, local curvature, variant and lighting all affect the result. The photo guide and the originals remain local.

| Image and public source | Forward along lower edge · photo / 23 | Below seam · photo / 23 |
| --- | --- | --- |
| [M · LA-5018 left](review.html#M-0337/three/marks) · [Ministry of Defence](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5018%29_of_Squadron_18_Flying_Bullets.jpg) | 0.63 / 0.67 | 0.18 / 0.12 |
| [P · LA-5020 right](review.html#P-0337/three/marks) · [Ministry of Defence](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5020%29_of_SQ18_Flying_Bullets_during_Air_Force_Day_2021.jpg) | 0.62 / 0.59 | 0.19 / 0.16 |
| [V09 · right](review.html#V-0001/three/marks) · [Aviation Wall at 00:39](https://www.youtube.com/watch?v=og2wUpurALo&t=39s) | 0.58 / 0.60 | 0.23 / 0.20 |

These fractions are image estimates. Start at the aft lower corner of the brake. The first coordinate uses the lower edge toward the front. The other uses the aft edge extended downward. The axes need not be perpendicular. The [calculation and corner perturbations](placement.json) include uncertain picks and the wider frame for V09. They omit parallax, lens error and uncertainty in interpreting a soft mark. No physical measurement follows. The earlier version lacks the taper, so it has no fourth pin. Turn the pins off to see the surface.

The [left LA-5021](review.html#L-0001/pair) mark is only a few pixels across. The [right LA-5021](review.html#R-0601/pair) shows a raised plate and dark space below. The [two published photographs](../../../References/Finish-19f/README.md) are different moments on one serial. The [user-supplied short](https://www.youtube.com/shorts/7BURXIhxDmM) contributes [19.4 s](review.html#A-0601/pair) and [21.4 s](review.html#B-0601/pair) from a single pass. The model's open pose is illustrative. These images cannot settle timing, the hidden details, actual travel or full configuration. Exhaust collar spacing is still generous in the model. The plate outline and simplified cavity remain strong. A clearer rear-quarter source showing the wing transition would help more than another small change to this accent.

## Checks on the selected file

| Check | Scope |
| --- | --- |
| [Brake motion](motion-check.json) | 218 sampled poses plus four overrides, with both fixed tapers included. 170 vertex and face samples per side check separation from the body. The diagonal still meets the decorative lining by design. |
| [Combined tail and wing](wing-check.json) | 620 sampled combinations, including both new meshes. |
| [Clean gear](surface-check.json) and [paired tanks](tank-check.json) | 491 samples per configuration. No flagged crossings in the tested pairs. |
| [Wheel and door links](link-check.json), [canopy](canopy-check.json) and [display selection](display-check.json) | 673 timeline frames, 248 canopy samples and the 673-frame display repeat respectively. |
| [Viewer](viewer-check.json) and [paint test](test-viewer-check.json) | 23 camera pairs, seven source crops and the separate paint detail sheet at two widths. |

These tests cover the stated samples. They cannot prove continuous clearance or visual fidelity. The [full aircraft study](../mac-combined-21/poses.md) uses 21. No DCS export or in-game test was performed. The [accepted master](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) is unchanged.

## Independent review

Euclid inspected the 23 pairs, all seven local source crops, the selected and parent identities, both rear check records and all 46 image hashes. The taper stayed fixed through both sides of the opening and closing sequence. There was no visible new crossing in the samples, including the two wide views. The old painted return was less visible. The plate and cavity were visually unchanged. The still review passed with one reservation. The model reads as a clean triangle where M and V show a softer, irregular feature. The photos support its presence more strongly than its depth or exact shape.
