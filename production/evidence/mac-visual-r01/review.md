# Tejas Mk1 · Checkpoint 01 · Finish samples

[Overview](overview.png) · [Two choices in day and shade](options.png) · [Interactive review](review.html) · [Detail checks](checks.html) · [Local Blender copy](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r01/Tejas-Mk1-visual-r01.blend) · [Source register](../../../References/Finish-19/README.md) · [Checkpoint log](../../flight/MAC_TODO.md#review-log)

**19 December 2026 · Mac visual study · LA-5097.** This is a material comparison on the [cockpit r04 branch](../mac-cockpit-r04/review.md). The accepted [exterior](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) is still P5-r04. No geometry, motion, display data, export or simulator changes are included.

## Decision for this stop

**Recommend continuing after user review.** The wheel and key borders are the clearest improvements at normal size. Keep the restrained body sheen, satin surround, painted legs, tyres and seals. I would carry the two small alternatives below into the next branch if selected. Both exist only in comparison renders. In the [choice sheet](options.png), **A** is the saved file Euclid reviewed. **B** is the option we both prefer in each row.

| Decision | Compare | Reading |
| --- | --- | --- |
| Add contrast to the hub centre | [Left in shade](checks.html#recess/mainL/shade) · [Right in daylight](checks.html#recess/mainR/day) | Option B separates the two concentric rings without losing the pale face. It multiplies the outer recess and inset by 0.61 and 0.80 in linear colour. The seven marks, tyre, camera, light and geometry stay fixed. |
| Lighten the handhold | [Shade](checks.html#grip/grip/shade) · [Day](checks.html#grip/grip/day) | A lighter trial separates the handhold and thumb rest from the hard cap. It multiplies their linear colour by 1.8, preserving gloss and cap. The reflection-only trial made little difference. The evidence supports legibility more strongly than any particular rubber compound or colour. |
| Keep the surface change subtle | [Low light from left](checks.html#strip/stripL) · [From right](checks.html#strip/stripR) | Removing just the two new sheen masks makes a small difference to the reflected strip. Both sides hold up. Broader contrast would need support from less reflective views. |

**Shape question to resolve first.** Looking far back with a sideways offset reveals a [narrow view of the wing](checks.html#rear/offsetR) beside the frame. It was already present in r04. The higher external profile behind the seat deserves a closer comparison. We do not yet know how much a seated player should see through that narrow strip. Hold the geometry until the evidence can resolve it.

## What to compare

Start with the [parked jet](review.html#wholeR/day/after). Use **B** for a full-frame before and after comparison, **G** for greyscale and **Wipe** to move the boundary. Switch between daylight and shade. **Photo** shows a source alongside the new render where available. Select a numbered note to isolate it. **Overlay** is available only for fitted cameras. All photo comparisons use the daylight render.

| Check | Evidence | What changed and what remains uncertain |
| --- | --- | --- |
| Cockpit | [Frame and keys](review.html#bezel/day/pair) · [Grip](review.html#grip/day/wipe) · [Seated in shade](review.html#pilot/shade/after) · [Left](review.html#bowL/day/pair) and [right seal](review.html#bowR/shade/pair) | The display surrounds have satin graphite paint. Pale key borders with darker centres and light arcs on the sides replace the solid square appearance. The cap gives a broader reflection than the handhold. The handhold and seal lose separation from neighbouring dark shapes in shade. |
| Landing gear | [Right main](review.html#mainR/day/pair) · [Left main](review.html#mainL/shade/pair) · [Nose right](review.html#nose/day/pair) and [left](review.html#noseL/shade/pair) | A lighter outer hub, darker tyre and a short reflective return below a painted leg give the clearest change. The near main hub has seven shaded recesses. They use a colour, relief and roughness mask. No holes were cut. The original wheel graphics remain on the inner and nose faces. Lower sleeve reflections change with the angle and are weak in deep shade. |
| Exterior | [Right nose](review.html#shoulderR/day/wipe) · [Left nose](review.html#shoulderL/shade/wipe) · [Left](review.html#cheekL/rake/pair) and [right root](review.html#cheekR/rake/pair) · [V08](review.html#v08/rake/wipe) | A quieter satin response crosses the body, cheeks and lips. The nose stays pale with a softer highlight. The panel variation is easiest to see as a moving comparison. It is easy to miss at whole-aircraft scale. The wing, glass, exhaust and tanks retain their finishes. |
| Whole aircraft | [Left](review.html#wholeL/day/pair) · [Right](review.html#wholeR/shade/pair) · [Tanks left](review.html#tanksL/day/pair) and [right](review.html#tanksR/shade/pair) · [Flight](review.html#flight/day/after) · [Upper view](review.html#top/day/after) | Check whether the existing wings and tanks read as part of the same aircraft. The near tank hides most of the leg. Use the clean quarters to judge the stance. Each side was rendered separately. |

From the inherited eye, **245 KT** and **0 FT/MIN** remain visible together with the runway in [daylight](review.html#pilot/day/after) and [shade](review.html#pilot/shade/after). The centre face stays unassigned. These are the same static **TEST DATA** images as r04. The 92° field of view and 17° downward aim are artistic choices. A [level gaze](../mac-cockpit-r04/review.html#level-eye) still crops the outer readings. The grip overlaps the centre face from the offset detail camera.

## Reading the references

The [source register](../../../References/Finish-19/README.md) gives credits, publication links and limitations. The [pick record](registration.json) includes the source hashes, photo grids, camera alternatives and manual readings. No aircraft dimensions or material constants were derived from these pixels.

| Component | Observation and confidence | Production decision |
| --- | --- | --- |
| `interior`, `glass` | [IAF A2, 03:07.5](review.html#bezel/day/photo) shows pale key borders and open rings on the right. [IAF B2, 00:54.8](review.html#grip/day/photo) shows a smooth cap above a glove. [H1](../../../References/Cockpit-19/airshow-panel.jpg) supports the general contrast in an exhibition or unidentified setting. | Stronger evidence for the right surround than for the other two. The real right edge shows four clear rings in A2. The inherited mesh has five. Keep count, handhold material, window depth and the opposite strip provisional. |
| `maingear`, `nosegear` | [HAL, left](review.html#mainL/day/photo) shows seven dark marks around a pale hub and a short bright leg section. [AJ 05.2, right](review.html#mainR/day/photo) supports a similar pattern through blur on another serial. [V06, 00:25](review.html#nose/day/photo) shows the nose pair and lamp faces. | Use the same seven-mark treatment on both outer mains. The right face of this particular aircraft, exact recess profile and finish values remain inferred. Retain the approved nose shape. |
| `body`, `cheeks`, `finish` | [HAL apron](review.html#hal/day/photo) and [Defence upper view](review.html#bank/day/photo) show LA-5018 at different dates. [V08](review.html#v08/day/photo) supplies the right side. All separate the oval grille from the feature below it. | Hold the overall tone and examine the slot under more than one light. The Defence file history records a contrast edit. Check the [earlier upload](../../../References/Finish-19/MoD-LA5018-first.jpg) before judging that shadow. The two files are one photograph. No paint is colour-calibrated. |

### Main wheel and covers

[Compare the four crops with removable bars](review.html#diameter). These are approximate apparent heights near each visible hub centre. The endpoints are judgement calls at the pale outer rim and tyre edge. The native pixel counts explain the overlays. They do not imply single-pixel accuracy.

| Image | Pale face / tyre | Interpretation |
| --- | --- | --- |
| HAL LA-5018, left, parked | 66 / 101 px ≈ 65% | Best parked view. A chock and the tyre shadow meet the ground. |
| Study, left, same framing | 57 / 106 px ≈ 54% | Similar outer silhouette, visibly smaller pale face. |
| Ajay, right, airborne | 104 / 170 px ≈ 61% | Apparent LA-5019. The edges are soft. |
| Woolley, left, rolling | 36 / 65 px ≈ 55% | Apparent LA-5009. A few pixels change the result appreciably. |

The purple rings give a second comparison, independent of where the pale rim ends. The vertical span between the highest and lowest dark centres is roughly **34–35% of visible tyre height** for HAL (35/101), the study (36/106) and Ajay (59/170). This is a projected span across a rotated seven-mark pattern. It cannot supply a bolt circle or physical diameter. Wheel rotation, blur, viewing angle and the selected centres all affect it. Woolley is too soft for this check. **Look outside the dark marks first.** The pale rim and its boundary with the tyre vary more than the pattern does.

The [numbered door crop](review.html#legH/day/photo) shows why an apparent size error can be misleading. A ray through the 97 in the saved render hits the far right door. The left insert overlaps it. The photographed number lies closer to the visible leg. A still cannot settle the equivalent overlap on the real jet. Check [V06](../../../References/AviationWall/AW_00-25.jpg), the [runway](../P5-r04/review.html#nw) and the [climb](../P5-r04/review.html#pf) before changing a cover, stance or tyre. The clearest reason to investigate the hub is its painted fraction.

### Wing root and shoulder

| Fit | What was aligned | What to inspect |
| --- | --- | --- |
| [HAL profile](review.html#rootH/day/photo) | Seven reference points on the nose, exhaust, canopy, side roundel, fin, flash and near tip. Approximate perspective. Root-mean-square landmark residual about 5 px on a 1152 × 420 grid. | The root appears closer to the roundel on the study. The grille and the visible root shift together in this crop. Their separation looks similar. |
| [Defence bank](review.html#rootM/day/photo) | Nose, exhaust, side roundel, fin, flash and two wing roundels. Orthographic approximation. About 15 px on a 1000 × 667 grid. | The grille sits lower relative to the roundel in the study. The dark pocket below it is shallower in appearance. The apparent root again reaches farther toward the nose. |
| [V08 right](review.html#v08/day/photo) · [with tank](review.html#v08tanks/day/photo) | Reused the six-point [P5-r04 fit](../P5-r04/registration.json) from glazing, sill and side markings. About 29 px on the 1010-wide grid, with a larger error at the front sill. | The [leading edge](review.html#v08/day/overlay) appears nearer the roundel by roughly 25 px on that grid. That is comparable to the registration error. The lower slot is thinner even when the ring and grille are aligned by eye. |

The wheels, grille and visible forward root were excluded from these solves. Lens, roll, lighting, pose and serial differences all matter. In the HAL fit, changing the assumed camera distance shifted the far main much more than the near main. In the bank, a perspective alternative changed the sign of the grille’s horizontal residual. Use the repeated direction of the visible discrepancy to choose the next comparison. Do not translate these offsets into a mesh trim.

### Closed canopy and rear frame

Three different bright areas show up in these tests. Only one gives a direct view of the wing in a normal, unsectioned rearward turn. The seated camera position is still an art estimate.

| Location | Evidence | Interpretation |
| --- | --- | --- |
| Below the liner | [Inside left](checks.html#sills/insideL/day) · [Inside right](checks.html#sills/insideR/day) · [Outside left](checks.html#sills/railL/shade) · [Outside right](checks.html#sills/railR/shade) | The inside survey cuts away the seat and other foreground surfaces to show the full seal. The pale step near the end is visible in that section. In the [same rays with ordinary clipping](detail/sightlines.json), the aft deck blocks the sampled step on both sides. The lower liner ends before the rear post. The upper bead continues. |
| Between the aft frame and coaming | [Turn left](checks.html#rear/offsetL) · [Turn right](checks.html#rear/offsetR) · [Both builds, left](checks.html#rear/parentL) and [right](checks.html#rear/parentR) | At 144° sideways and back, 11° down, the head pad covers the sampled region with the camera centred. Move the eye 0.055 model units towards the side being inspected. On both files three neighbouring rays on each side reach the wing between the two frame edges. The same line is visible in [left](checks.html#sills/aftL/day) and [right](checks.html#sills/aftR/day) inspection views without a section cut. Its real-world counterpart is unverified. |
| High above the headrest | [Review glass control](checks.html#arch/glare) · [r04 at the same angle](detail/early/r04/A.png) | This is a strong reflection in an off-seat view. The [inherited material](../../flight/cockpit/glass.py) fades back to the exterior treatment between 0.12 and 0.30 pane-local units from the proposed eye. Camera A lies about 0.43 units away. Temporarily keeping the seated response at that lens strongly reduces the arc. A faint edge remains. The normal eye and the two sideways offsets lie inside the seated range. |

The [rear camera record](detail/closure/verification.json) locates the middle wing samples at (716, 495) and (1011, 495) on the two 1728 × 972 offset renders. The earlier [r04 test](../mac-cockpit-r04/sill-check.json) sampled the lower flange. These tests cover different areas. None validates a human eye range, clearance during opening or behaviour in a simulator.

**Exterior evidence.** [Angad Singh’s left-side photograph](checks.html#rear/singh) shows a high, light-edged form behind the seat. The full frame reads **FIGHTER - SP05** below the Tejas script. [HAL SP18](checks.html#rear/hal) shows a similar rise on a different aircraft. The study has a lower, darker sloping deck. [Aviation Wall 00:31.35](checks.html#rear/aw) and [V08](checks.html#rear/v08) show a curved rise and two thin dark runs through glare on the right. Those two frames come from one shot. Check the visible outline before adding any volume. The views leave the inner edge, symmetry and attachment uncertain.

**Interior evidence and correction.** I originally mistook the 2017 formation film for a rear-facing view. Euclid challenged the direction. The [back of the helmet](checks.html#arch/excluded) and [movement of runway stripes](checks.html#arch/motion) confirm a view forward through the windscreen. I discarded that comparison. The [2013 flight clip](checks.html#arch/confirm) genuinely faces aft. Its early date, fisheye distortion and occupied seat limit it to context. The [IAF ground view](checks.html#arch/other) shows more structure but no equivalent closed sightline. See [source notes](../../../References/Finish-19/README.md#rear-facing-film--early-aircraft-only).

The [2013 comparison](checks.html#arch/film) uses the crown and screen-right curve as rough guides. The two [inspection cameras](checks.html#arch/poses) sit forward of the seated eye. Projected points on the model’s rear bead move at most about half a pixel between these two 960 × 720 model views. At (543, 327), camera A sees shoulder trim and B sees the runway. This is a test of sensitivity to viewpoint. The half-pixel figure says nothing about accuracy against the photograph. Both the [parent](detail/early/r04/cameras.json) and [study](detail/early/v01/cameras.json) give the same surface hits.

**Decision.** Prioritise the raised outline and its relationship to the seat. Leave the size and opacity of any inner return open. Look for a closed single-seat Mk1 photographed past the head pad, with the rear hoop and lower sill in the same frame. Check the existing raised and closed poses, forward reading view and both offset rear turns if any later revision changes this area.

## Independent decision

**HOLD, then PASS for this finish comparison.** Euclid first asked for better evidence of the mapped overlaps and full seal runs. The additional inspections resolved both questions on the unchanged file. The [QA record](../../QA_REPORT.md#19-december-2026--mac-visual-r01--hold-then-pass-for-finish-samples) records the independent checks, withdrawal of a tentative rear defect classification and corrections to the film identification. The scope ends at these finish samples. The appearance of the full aircraft still needs the later reviews in the [Mac checklist](../../flight/MAC_TODO.md#work-to-review).

## Production and verification

**Authorship.** Bernoulli supplied the initial [gear treatment](../../flight/visual/gear.py) and Copernicus the [skin treatment](../../flight/visual/skin.py) as separate code contributions. The coordinator authored the [cockpit finishes](../../flight/visual/cabin.py), isolated shared slots, refined the gear and exterior maps, assembled the [branch](../../flight/visual/branch.py) and produced the [captures](../../flight/visual/capture.py). All asset changes were made through Blender Python. Photo selection, landmark picks, visual comparisons and the final material choices were made by inspection. There were no manual mesh, brush or live-scene edits.

**Discarded approaches.** A polished main band left a bright fleck where it crossed a cuff. The final transition ends below that band on both sides. The original ten-mark wheel graphic was shared by several faces. The new relief is restricted to the outer main discs. A trial roughness patch also appeared on the spine, so it was removed before selection. The three display frames and their key slots are isolated from unrelated hardware.

### Texture layout

[UV sampling report](uv.json) · [Sampling method](../../flight/visual/uv_review.py)

The raw Airframe `UV_Base` group contains 14 meshes. At a **hypothetical 4096 × 4096** resolution, none of 7,994,823 covered texel centres was counted twice. The following medians are area-weighted geometric mean pixel densities per model metre. They describe the current UV layout, independent of the material maps actually in use.

| Sample | Median density | Area above 2∶1 stretch | Consequence |
| --- | ---: | ---: | --- |
| Body and nose | 304 and 297 | 0% on each | Comparable scale across the broad panels. |
| Cheeks, left / right | 303 / 303 | 0.20% / 0.45% | The current tonal changes are broad enough here. |
| Intake lips, left / right | 334 / 336 | 11.20% / 14.01% | Test the turn into the intake before adding directional marks. |
| Narrow shoulder webs, left / right | 229 / 229 | 30.86% / 30.86% | Hold fine lettering and repeated scratches off these strips until resampled or remapped. |

The two 1024-square masks for the bezel and main discs use generated key coordinates and the inherited wheel projection respectively. Their repetition is intentional. The base UV survey alone cannot settle what appears on the aircraft. The active livery and sheen maps use separate projections.

### Where the finish actually lands

[Grazing left](checks.html#maps/cheekL) · [Grazing right](checks.html#maps/cheekR) · [Upper view](checks.html#maps/top) · [Body and spine](checks.html#layers/wholeR) · [Existing deck artwork](checks.html#layers/top)

I repeated the [coverage check](detail/maps/sheen.json) on frame-one triangles after modifiers at each map’s native size. Teal highlights a new roughness change. Amber marks neutral locations used by more than one face. Pink would mean a shared location with a new roughness change. No pink was found. The diagnostic uses nearest samples and opaque surrounding surfaces. [Camera rays](detail/sightlines.json) identify visible examples on the unchanged material study. The coverage test includes hidden faces, so a shared address can be visible on only one of the faces.

| Sheen projection | Covered changed samples | Shared neutral samples | Shared changed samples | Median pixels per model metre on eligible faces |
| --- | ---: | ---: | ---: | --- |
| Fuselage · 3072 × 1024 | 28,068 | 341,137 | 0 | Body 212, spine 204, fin base 224 |
| Cheeks · 1024 × 512 | 39,859 per side | 470 | 0 | Left 234, right 233 |

The cheek test conservatively includes the intake lips. Their separate material does not read the new cheek mask. A further 4,484 changed samples lie off those faces. The nearest multiply covered sample centre to any changed centre lies 16 native texel steps away on the fuselage and 120 on the cheeks, measuring the larger of the horizontal and vertical offsets. These counts exclude filtering between centres, mip levels, UV padding after conversion and export. Fine lines still need separate checks on the stretched projections.

Purple in the [existing artwork check](detail/maps/ink.json) shows a different issue. The [earlier layered projections](../../assembly/finish.py) share 123,309 painted sample locations on the fuselage and 172,268 on the upper surface. The cheeks share none of the painted locations. Keep unique wear away from these stacks. The broad finish samples provide no reason for a full unwrap now. Recheck the lips and shoulder webs before fine markings.

### Saved copy

| File | SHA-256 |
| --- | --- |
| [Accepted P5-r04](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) | `c22b597727600a9d73368fd9ebe55ef19679a5386745e100ab890b7847ba04c3` |
| [Direct parent](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-cockpit-r04/Tejas-Mk1-cockpit-r04.blend) | `a0ac57f81fc8da9f5ea6333de5decaa6e5e8517f73db2e457972757848294b17` |
| [Checkpoint 01](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r01/Tejas-Mk1-visual-r01.blend) | `e78f8b85e4040ab3f4dd2ea30df7de7048e7d4840fa082ac9c156d48e22a197a` |

- [Build record](study.json) and [fresh reopen](reopen.json) · Blender 5.1.1. The study edits or adds 22 materials, reassigns 51 object slots and adds four packed non-colour maps. All 11 original packed images retain their digests. No external dependencies were found. Geometry, normals, curves, mesh UVs, frame-one transforms, camera settings and action keyframes matched the parent. It still opens at frame 1 with tanks excluded, 617 scene objects, 25 actions and frames 1–601.
- [Capture checks](captures.json) · 46 matched pairs, including 25 daylight, 18 shade and three grazing-light views. The same camera and exposure (−0.27 EV) apply within each pair. Interior details receive a local fill. The pilot view uses the original rig. Lighting for the two LA-5018 fits is an interpretation.
- [Replayed baseline](detail/baseline.json) · The first 34 parent records omit explicit lens shift, sun direction and angle. I kept those originals and rendered all 34 again with the final capture script. The replay settings match the study. Fifteen frames were identical in decoded RGB. Across all 34 images, 452 of 62,739,968 pixels differed by at most one 8-bit channel level. Euclid repeated the pixel comparison. The replay cannot recover missing metadata from the original renders.
- [Additional checks](detail/verification.json) · 12 more matched sill pairs, two isolated sheen pairs, four temporary hub tests, two temporary grip tests and 11 false-colour maps. Four [rear-turn pairs](detail/closure/verification.json), two [off-seat camera pairs](checks.html#arch/parent) and a [temporary glass control](detail/early/control.json) follow separately. None was saved back into a Blender file.
- [Viewer test](viewer-check.json) and [pointer checks](landmarks.json) · Offline desktop and phone checks cover 46 pairs, three additional crops of the same images, the wheel sheet, 15 photo comparisons, seven overlays and 43 label positions. Rays locate the corresponding model objects. The photographic marks remain human estimates.
- [Detail viewer test](detail/viewer-check.json) · The 49 detail views loaded offline at desktop and mobile widths. Four other widths were checked on selected pages. The tests cover image loading, crops, mark visibility, greyscale, navigation and local records.
