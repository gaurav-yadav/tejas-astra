# Visual 04 · Lettering and visible markings

[Overview](overview.png) · [46 views](review.html) · [Blender study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r04/Tejas-Mk1-visual-r04.blend) · [Visual 03](../mac-visual-r03/review.md) · [Mac checklist](../../flight/MAC_TODO.md#04--8-h--make-the-markings-readable)

**19 December 2026 · Single-seat IAF Mk1 · Fictional LA-5097.** The panel layout, window stack and seated eye from 03 are retained. The keypad now has individual legends. Both fin strips are visible, the curved intake warnings read on both sides and the rear wing words face the same way when viewed from aft. The existing two 97s agree with the fictional serial.

## Front panel

| Check | Decision | Limits |
| --- | --- | --- |
| [Seated](review.html#pilot/day/wipe) and [shade](review.html#pilot/shade/pair) | Keep the two outer readings and the horizon dominant. The dark central window, HUD, console positions and static test cards remain unchanged. | The grip masks the bottom of the centre card. The real eye position and grip dimensions remain provisional. |
| [Keypad](review.html#keypad/day/three) and [raking view](review.html#keysHigh/day/three) | Retained the 38 key faces. Replaced 49 block segments used for digits with artwork on the existing tapered faces. Kept the raised arrows and signs, added small housing legends and removed a double rule that crossed the first alphabet group. | [DELOPT D3](https://www.delopt.co.in/wp-content/uploads/2022/10/up-front-control-panel.jpg) and [H1](../../../References/Cockpit-19/README.md) are product and exhibit evidence. They support many legends, with incomplete proof for the exact installed lettering, glyphs, colours and spacing. The faint emissive component is a readability choice. |
| [Right display](review.html#bezelR/day/three), [left](review.html#bezelL/day/reference) and [lower](review.html#bezelC/day/reference) | Kept five keys above and below each. Re-spaced the side keys to four ringed keys on each edge. Pale short leader lines distinguish the upper and lower controls. | [A2](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) shows the outboard right side and part of the lower row. H1 and E1 help compare the other two. Applying identical counts where obstructed is an estimate. |
| [Forward left](review.html#shelfL/day/pair) and [right shelves](review.html#shelfR/day/pair) | Two existing plates received thin, unlabelled grouping strokes. No new switches, moves or function names. | Side switches are deferred per the user. The [selected 09 and 10 design](../../flight/cockpit/RESEARCH.md) is retained. |

The [reopened lens check](marks.json) found the same display intersections as 02. All 441 rays per outer card reached it at each eye position. The grip hid 16 of 441 samples on the centre card from the nominal eye and 40 from the low eye. A visible face alone does not establish legibility or a true pilot view.

## Skin, fin and gear

- **Below the sill.** Compare [J](review.html#noseMarksL/day/three), [K](review.html#noseMarksR/day/three) and the [triangle](review.html#triangle/day/three). Reworked the nested warning triangle, roundel rings, script, arrow and type. [J](../../../References/Finish-19/README.md) is SP05. The [open-aircraft K photo](../../../References/Finish-19b/README.md) lacks a proven serial. Neither establishes every small stencil on the target.
- **Intakes.** [V08](review.html#v08/day/overlay) and [H](review.html#intakeL/day/three) support the nested outline, aft point and red text. The first trial let letters curl across the lip join. A separate two-sided projection on the broad cheek keeps [JET, DANGER and INTAKE](review.html#intakeR/day/three) legible. The shoulder vent stays on the body. The profile difference around the wing root is unchanged.
- **Fin.** A non-planar polygon left the old port strip inside the fin and the starboard one standing off. Projected both strips onto the actual triangulation and placed each in a dark surround. Compare [left](review.html#finL/day/three), [right](review.html#finR/day/three), [H crop](review.html#flagFit/day/overlay) and [D](review.html#event/day/overlay). The small yellow marks, serial size and flash follow H and the [IAF LA-5022 views](../../../References/Exterior-17/README.md). Green faces forward. The real jets have different numbers. Both inclined panels are decorative.
- **Wing lettering.** [M](review.html#bank/day/overlay) supports one marking on each rear upper panel. Four individually oriented projections put [NO STEP on both wings](review.html#fromAft/day/after), clear of the [underside](review.html#belly/day/after). Retained the mirrored paint and satin layers and omitted a red placeholder circle. Letter size, weight and precise station remain approximate.
- **Door and wheel checks.** The two [97](review.html#plateCloseL/day/reference) [panels](review.html#plateCloseR/day/reference) and the [seven](review.html#mainL/day/three) [recesses](review.html#mainR/day/three) are unchanged. [AW21 and AW04](../../../References/Gear-17/README.md) support lower placement on the inclined faces. The [H profile](review.html#legH/day/overlay) still places the far number about 60 image pixels away horizontally in a 420-wide crop. Several components overlap. Pose, perspective and artwork placement remain possible contributors. Retain the clear forward views. Check the shallow forms beside the digits in 05.

## Review method

The coordinator chose the photo fits, crops, labels, colours and type proportions by eye. All mesh, UV and material edits used [code](../../flight/visual/r04/pass_art.py) in an isolated copy of 03. Copernicus supplied the warning artwork. Bernoulli compared the covers and hubs. No hand edits to the live scene, no animation changes and no new systems.

The [change record](study.json) contains seven local mesh edits, sixteen added UV layers and nine new packed images. Earlier image bytes and UV layers were preserved. The [reopened copy](reopen.json) has 628 objects, 25 actions, 26 packed images and the optional tank pair off. Direct parent **eb49712046d8**, candidate **1b1861350998**.

[Mark checks](marks.json) found every sampled fin-strip face first from its own side. The sampled ink fell once on each target cheek and each upper panel, with unused faces excluded. Actual reading direction, contrast and alignment were checked in the rendered views. The seven overlay views use approximate registrations from the [previous study](../P5-r04/registration.json) and [apron and bank fits](../../flight/visual/photograph.py). The shape, lighting and exact frame differ from the source photos. Normalised landmarks are visual aids.

## Independent decision

**PASS for the inspected 04 markings and front panel.** Euclid checked both file hashes, the opposing views, installed and component evidence, both outer wheels, both numbers and the cockpit in light and shade. No conspicuous reversed or wrapped lettering or new panel obstruction was found. The intake text loses contrast at whole-aircraft scale. The white keypad groups look busy at close distance and the upper alphabet sits close to a rule. The main test values remain clear. Revisit the contrast under a low light before altering the print.

**Elapsed** · 17 min 7 s since the 03 coverage decision, 12:27:01–12:44:08 UTC. Lettering trials overlapped the preceding render queue. The selected copy was rechecked at 12:27 UTC. The coverage interval includes independent review. The supplementary oblique shade captures ran during 05 work.

[Image pairs and hashes](pictures.json) · [Desktop and narrow-screen checks](viewer-check.json)

## Supplementary angles

The [oblique keys](review.html#keysHigh/shade/pair), [left shelf](review.html#shelfL/shade/pair) and [right shelf](review.html#shelfR/shade/pair) shade pairs were added by the coordinator after the independent review at 12:50 UTC. The direction letters and numbers are clearer at an angle. The first alphabet row still sits close to the rule. The shelf lines are deliberately faint, with no inferred functions or added switches. These views use the same saved files as the main comparison.
