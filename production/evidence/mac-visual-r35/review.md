# Tejas Mk1 · Keys and outboard windows

[Open visual 35](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r35/Tejas-Mk1-visual-r35.blend) · [Frontlines left](review.html#port/three/marks) · [Frontlines right](review.html#star/three/marks) · [LIMA right](review.html#lima/three/marks) · [Vacant left](review.html#vacantL/three/marks) · [Vacant right](review.html#vacantR/three/marks)

**Keep the closer key spacing.** Notice the gap between the first square cap and the corner of the screen. On both outer displays, 34 crowded the outermost caps towards the corners. The new pattern leaves more room and the printed marks now lead to the revised cap positions. The small adjacent windows sit higher, with a lighter three-part divider between them. The main image openings stay fixed. No change was made to the lower centre display.

## What the pictures support

* In the [2017 Frontlines frame at 208.6 s](https://www.youtube.com/watch?v=aneh4XkzOgY&t=208s) both rows of five small caps group towards the middle of the outer bezels. The [LIMA view at 198 s](https://www.youtube.com/watch?v=osG6GuHuBPg&t=198s) exposes the right end. The [vacant cockpit](https://x.com/delhidefence/status/1088737396886302725) gives a different projection. Both side groups appear more compact than the old version. The right windows show a short light shape flanked by two narrow ones at about mid-height.
* Reuse the [camera estimates from 34](../../flight/visual/r34/review/register.py). One estimated camera covers both sides in Frontlines. Another covers both sides of the vacant photograph. LIMA has its own camera. These are five crops of **three frames**. [Local originals and uncertainties](../../flight/cockpit/RESEARCH.md#outer-bezel-spacing-and-window-height--20-december-2026) stay separate from the public model renders.
* I picked the key and divider centres by eye in the reference crops. The [comparison script](../../flight/visual/r35/review/compare.py) projects each saved model's own landmarks. The camera fit already used the centre keys and round columns. The row ends and divider are useful cross-checks within those views. They cannot calibrate the real instrument.

## Proportion check

The ratio below is the distance from the first to the fifth lower cap centre divided by the gap between the centres of the two **round side columns**. The last column gives the vertical offset of the window divider in the source crop, with positive numbers below the photograph. All picks are approximate. These ratios can easily vary by several percentage points.

| Crop | Photograph | 34 | 35 | Divider offset, 34 → 35 |
| --- | ---: | ---: | ---: | ---: |
| Frontlines left | 0.50 | 0.64 | 0.53 | +15 → +1 px |
| Frontlines right | 0.50 | 0.63 | 0.53 | +26 → +12 px |
| LIMA right | 0.49 | 0.61 | 0.51 | +12 → +3 px |
| DDR left | 0.47 | 0.59 | 0.49 | +17 → +8 px |
| DDR right | obscured | 0.59 | 0.49 | +10 → +1 px |

Read the [alignment record](alignment.json) alongside the [captures](captures.json). All four visible spans move in the same direction. The right divider is still low in Frontlines and the horizontal offsets reach about 18 source pixels in LIMA. The side strips look narrower in some captures than others. Camera tilt, lens distortion, shadow, the hidden column on the DDR right and unverified airframe fit limit any further correction. The upper rows use the same spacing as their lower partners. Exact dimensions, labels, contents and centre-display layout remain open.

## How the copy was made and checked

I used [Blender Python](../../flight/visual/r35/pass_art.py) on a direct copy of [34](../mac-visual-r34/study.json). I selected the reference points and judged the materials by eye. All mesh, paint-coordinate and material edits were scripted. Twenty caps move or change width across four rows. The key borders now use an explicit UV layer so they stay on the caps. The nearby printed lines reuse the existing image. The two pairs of small windows are a little wider and shorter. I kept the housings clear of the shade by moving the faces within their surrounds. Raising the whole assembly in an exploratory fit crowded the upper fixings and ran into the shade.

[Reopening the selected file](reopen.json) reproduced the [study](study.json) with 634 objects, 32 actions and 48 packed images. The [local fit check](fit-check.json) inspected the altered parts against neighbouring pieces with bevels evaluated. It excludes the intended panel and cap contacts. [Seven display surfaces](display-check.json), [upper paint](paint-check.json), [canopy](canopy-check.json), [brakes](motion-check.json), [trailing edges](wing-check.json), [front linkage](link-check.json), [door edges](join-check.json), [rear supports](brace-check.json), [clean](surface-check.json) and [paired](tank-check.json) geometry, [combined poses](mixed-check.json) and both playback directions [without tanks](scrub-clean.json) and [with tanks](scrub-pair.json) were checked again. The [viewer test](viewer-check.json) covers the desktop and narrow layouts. The pictures remain a local art study. The displays use illustrative data. DCS projection, lighting and interaction have not been tested.

## Independent review

Euclid inspected all 24 pairs at reduced size, enlarged the key views and checked the five marked comparisons against the three local sources. The reviewer passed the closer rows, paint alignment and clearer dividers. The seated, forward, offset and dim views revealed no obvious new obstruction. The right pair still appears low in Frontlines and LIMA is the least precise comparison. All 48 image hashes and the selected model hash matched the records.
