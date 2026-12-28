# Glare-shield shoulders · Mac visual 24

[Open 24](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r24/Tejas-Mk1-visual-r24.blend) · [Right edge](review.html#shoulderR/change) · [Left edge](review.html#shoulderL/change) · [From the seat](review.html#forward/change) · [Reference crop](review.html#A3/pair/marks) · [Movement record](../../flight/MAC_MOTION.md)

**Keep the restrained edge treatment.** The highlights across the two outer corners are less broken up when viewed from above the panel. At pilot distance the change is subtle. The folded lip still looks heavier in the model than in the best installed right-hand view. The input geometry, instruments, eye point and animation remain in their earlier positions.

## Evidence and camera limits

| View | What to compare |
| --- | --- |
| [Frontlines, 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) · [lower camera](review.html#front/pair/marks) | Both sides turn down into the surround. The projection of the upper edge, keypad foot and grip differs from this older installation. Neither this low angle nor the dark outline justifies changing the display layout. |
| [Indian Air Force, LIMA 03:07.5](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) · [lit corner](review.html#A2/pair/marks) | A narrower curved outer edge catches light above the upper instrument and the right-hand strip. The left side is obscured. Shadows make the depth uncertain. |
| [Same recording, 03:36](https://www.youtube.com/watch?v=osG6GuHuBPg&t=216s) · [corner in shadow](review.html#A3/pair/marks) | The roll into the side appears continuous. The visible upper instrument is much darker than the synthetic card in Blender. These two views are a single source. |

I used the [21 camera record](../mac-visual-r21/captures.json) for both saved files. The early camera was estimated on eight display corners. LIMA uses the earlier approximate off-centre camera poses. I chose separate rectangular crops for the source and model and marked a few common landmarks manually. The two model renders share guides on the fixed lip and instruments. Select **Full frame** to see the wider contexts. Camera mount, banking, exposure, lens distortion, the two aircraft fits and the real pilot eye are uncertain. The 2019 installed cockpit remains the [layout reference](../../flight/cockpit/RESEARCH.md#layout-choice-for-views-09-and-10). Neither recording establishes a later production finish, a radius or an exact thickness.

## How I made the change

I loaded a copy of [23](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r23/Tejas-Mk1-visual-r23.blend) and made the [mesh shading and bevel changes](../../flight/visual/r24/pass_art.py) with Python in background Blender. I used the close-up cameras to identify which surfaces contributed to the silhouette. The image choices and comparisons were manual. No hand mesh work or live scene edits were involved. First shading trial at 01:34 IST on 20 December 2026. The selected copy reopened at 01:42.

- A first trial changed shading across four objects. It left an angular outer silhouette. A second narrowed the work to the brow and the folded lip. The extra bevel segment on the lip increased triangle-pair contacts between its nested pieces. I retained the old lip geometry for the final version.
- On `SM_TJ_Brow` I blended normals across shallow turns, preserved sharper folds and adjusted the existing bevel. Its width parameter went from 0.009 to 0.016 model units and the segment count from two to five. This is a visual choice. The editable points stay fixed. The evaluated surface changes by up to about 0.0051 model units in the two-way vertex sample. The brow changes from 256 to 820 evaluated triangles. The additional 564 triangles are local to that part. Runtime cost is untested.
- On `SM_TJ_In_Shade` I changed the shading across the folded return. The evaluated vertex coordinates remain identical in the two files. The front panel, combiner, coaming, screen faces, outer glazing, seat, camera and animated parts keep their earlier geometry.

## Checks and handoff

The [study](study.json), [reopen](reopen.json) and [hood check](hood-check.json) cover the selected copy. The check reconstructs the previous modifier settings on temporary copies of the earlier meshes and verifies their evaluated point records. It compares the two hood parts against 74 nearby meshes or curves, and one another. It found no new or lost neighbouring contact at frame 1. Existing intersections where the pieces join are still present. The seal and lip show the same 175 disjoint triangle-pair contacts as before. That count is sensitive to tessellation and does not measure penetration.

The [canopy test](canopy-check.json) repeated 248 samples. The [display check](display-check.json) and [leg and indication comparison](link-check.json) cover all 673 frames. The earlier [rear, gear and tank checks](../mac-visual-r23/review.md#checks-on-the-selected-file) were conducted on 23. The long [combined motion study](../mac-combined-21/poses.md) uses 21. The later copies keep the same actions. Those earlier images do not depict the new hood.

The [24 pairs](captures.json) include the low and high angles, two eye offsets, both light directions, dim light and open and closed exterior checks. [Browser tests](viewer-check.json) cover the comparisons, crops, pins, wipes and links at two widths. [Cockpit connections](../../flight/cockpit/CONNECTIONS.md) distinguishes the offline display examples from future simulator work. The [root aircraft](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) remains P5-r04. Export, pilot interaction, live display values and in-simulator appearance remain untested.

## Independent review

Euclid inspected all 24 paired views and three source crops, and checked the parent, selected file, hood record and 48 image hashes. Both close angles showed smoother outer highlights without an obvious broken join. Wide, offset, low and open pilot views showed no meaningful difference to sightlines or instrument legibility. The four exterior views showed no new glazing artifact at the sampled poses.

The still review passed by 01:51 IST. The reviewer noted the broad angular lip beside the right instrument. The two LIMA frames suggest a finer edge, but shadow, perspective and uncertain framing limit the inference. Existing nested joins remain. The images cannot prove hidden clearance.
