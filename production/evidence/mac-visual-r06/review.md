# 06 · Wear and reflected light

[Saved Blender study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r06/Tejas-Mk1-visual-r06.blend) · [Overview](overview.png) · [Matched viewer](review.html) · [Clean parent](../mac-visual-r05/review.md) · [Mac checklist](../../flight/MAC_TODO.md#06--12-h--add-restrained-wear)

**Working choice** · Keep the grey paint quiet at aircraft scale. Put the largest change next to the exhaust, where the previous dark marks made a second edge. The aircraft represents an in-service single-seater with a fictional number. The finish is an artistic choice. No airframe ageing history is known.

## Exterior

- Look just below the base of the fin in the [V09 taxi frame](../../../References/AviationWall/AW_00-39.jpg) and the opposite side in [M, LA-5018](../../../References/Finish-19/MoD-LA5018.jpg). The [side comparison](review.html#v09/day/three) shows the change. Two long lines on the old artwork cut across four pairs of marks. Sixteen thin outline meshes now follow the curve of the skin, with short returns to the side of the marks. Their exact shape is an estimate. The small rectangles are surface artwork, with no assigned function.
- A new packed data map weakens the old crossing lines and underlying relief, gives the aft panel joins a little uneven colour and breaks up the reflected light. Earlier trials left double lines, a clipped dark corner and traces of older printing under the last pair of marks. The selected version masks the old print locally and keeps the panels legible from either direction.
- The last portion of the outer metal carries less dark print. [Opposing light](review.html#engineR/reverse/pair) tests the warmer lining. Broad bands remain grey, with a warmer lining just inside the opening. The deep centre remains dark. The real surfaces in [V09 and V10](../../../Tejas-Mk1-photo-guide.html) catch a much brighter sky. The [other rear angles](../../../References/Exterior-17/README.md) and [LA-5018](../../../References/Finish-19/README.md) help establish the broad shapes, with unknown exposure, service condition and colour grading.
- Both tank assemblies stay off on opening. The [underside with the pair removed](review.html#clearWingL/day/pair) shows the shadows of the fixed wing and body. The local occlusion above each tank appears only with [that tank present](review.html#withTankL/day/pair). No tank shadow was painted onto the aircraft.

## Gear and cockpit

Rubber picks up a slightly lighter strip across the rolling surface and a flatter finish towards the sides. Local dirt reduces the brightness of the recessed caps. The [right tread](review.html#treadR/day/pair) shows the effect more clearly than the [left wheel at normal viewing distance](review.html#mainL/day/pair). The tone is an estimate from the [gear references](../../../References/Gear-17/README.md). Tyre size, stance, doors, painted numbers and travel are unchanged. The main door gap at frame 306 still deserves a look from farther away.

The grip, thumb rest, left grip, outer sills and inside liners have small areas of smoother finish. The distribution follows accessible edges and the [occupied hand view B2](../../../References/Cockpit-19/IAF-00m54s8.jpg). Empty trim, handed wear and the amount of polishing are inferred. The left grip changes very little at normal scale. One trial wrote to a mesh material that the sill's object-level material overrode. The selected trial uses the effective material and checks it on reopening.

The three display faces have a small clear reflection over the same test cards. Their original graphic textures and light settings remain intact. Both main readings remain clear from the [original eye in shade](review.html#pilot/shade/pair). The grip still covers part of the lower centre card in some views. The [projected samples](marks.json) match 02. The approved 03 front panel layout is preserved. Additional switches are deferred until there is stronger evidence. These graphics are static examples for Blender.

## What was checked

The coordinator picked the colour balance, placement, light levels and comparisons by eye. Bernoulli supplied the rubber and recess treatment. Copernicus supplied the rear metal treatment. The coordinator checked the metal map against the actual UVs, built the aft panel and handling changes and integrated the selected trial E with [Blender Python](../../flight/visual/r06/pass_art.py). No hand edits in the live application.

- The [selected build](study.json) is **e769e4752cbe**, directly from **47ef95be50dd**. [Reopening](reopen.json) confirmed 630 objects, 36 packed images, 25 original actions, the original eye, clean parked pose and no external image dependency. The changed geometry is confined to the 16 tiny aft outlines. The shell, wing, fin, tanks, gear and their motion are unchanged.
- The [surface check](wear.json) verified seven local wear attributes, three equal glass mixes and 24 outward samples on each outline on the selected file. The view from each sample met the intended mark first. This local test cannot establish the exact placement, colour or physical height of the prototype details.
- Six low inspection angles hit the studio floor in each version. Their files stay in the evidence folder for traceability. They are excluded from the review. Two replacement contact views look from above the floor and four replacement underwing views omit the studio floor on both builds. The same poses, cameras and lights are used on both sides of each comparison.

[58 views, 87 matched pairs and 39 photo comparisons](pictures.json) · [Desktop and phone checks](viewer-check.json)

## Independent decision

**Initial HOLD for two missing pairs.** Euclid verified the parent and candidate digests, image hashes and comparison recipes. The earlier crossing strokes were resolved. The reviewer saw no new break in the travel views, wheel edges, contact patches or cabin. Shaded whole-aircraft views with both tanks installed were absent on both sides. The soft hatch outlines and inherited door opening at 306 remain visible close up.


**Supplement.** [Left shaded pair](review.html#tanksL/shade/pair) · [Right shaded pair](review.html#tanksR/shade/pair). Four additional stills from the unchanged 05 and 06 files, with the optional tanks enabled in temporary render sessions. The updated viewer and the full list of 174 images were checked again.

**Retest PASS for 06.** Euclid rechecked both file digests, all 174 listed stills, the viewer digest and the new matching recipes. The shaded tank comparisons close the evidence gap. Both sides retain the earlier tank appearance. The aft hatch perimeter still looks soft at close range, and tyre wear barely shows in shade. The replacement views cover the intended contact and local shadow comparisons. The six blocked angles per version remain unusable.

**Elapsed** · 30 min 2 s from the 05 review decision, 13:23:46–13:53:48 UTC on 19 December 2026. The model was saved and reopened at 13:14 UTC while the extra 05 evidence was being reviewed. The interval includes the initial review, supplemental pair capture and retest. Preparation of 07 overlapped.
