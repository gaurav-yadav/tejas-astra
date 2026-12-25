# Mk1 exterior edits

Use the [current save](../../../../Tejas-Mk1.blend), [exterior log](../../../evidence/mk1-exterior/README.md) and [visual comparisons](../../../evidence/mk1-exterior/review.html). These scripts work on copies in background Blender 5.1.1. They do not update the live scene. Keep the exact parent for each study.

## Lower skin and doors

The V2 parent is [the reviewed V1c save](https://github.com/gaurav-yadav/tejas-astra/blob/24dc24aaeca729922eccb7c67348fcf2b84ce00f/Tejas-Mk1.blend). Its [SHA-256 and context](../../../evidence/mk1-exterior/BASE.md) are separate from H01.

1. From the repository root, use the local `.research/mk1-exterior` directory with subdirectories `models`, `art`, `proofs` and `tests`. Place a byte-identical copy of the starting revision at `models/v1c.blend` inside it. A different source should fail the parent check.
2. Run `.venv/bin/python -B production/flight/visual/mk1-exterior/belly_paint.py` in the project environment. It calls `surface_art.py` to create the original non-colour texture. It reads no photography. Red modulates the coating, green the roughness and blue the surface relief.
3. Start a new background process from the repository root for each operation. Use a fresh lowercase tag for a trial. In the example below substitute the path of the existing Blender executable and the exact V1c digest. A save under the same tag is never replaced.

```sh
A=production/flight/visual/mk1-exterior
W=.research/mk1-exterior
"$BLENDER" -b --disable-autoexec "$W/models/v1c.blend" --python-exit-code 1 \
  -P "$A/build.py" -- trial "$PARENT_SHA256" cutline belly_rear chin_plate forward_cut underlay
```

`cutline.py` remaps the two pairs of cover grids in their closed pose and retains the original return seats. `belly_rear.py` and `chin_plate.py` fit fixed details. `forward_cut.py` adjusts the forward joins and relocates the small blade. `underlay.py` refits the lower marks and uses `coating.py` to attach the packed layer in the closed pose. Each moving face carries its own coordinates.

## Review a trial

Reopen the saved trial for every check. Use the same background flags, with `"$W/models/trial.blend"` as input. The following are the arguments after `-P`.

| Check | Script and arguments |
|---|---|
| Reopen state, UVs, geometry, materials and actions | `"$A/audit.py" -- trial` |
| Sample moving groups near the lower skin | `"$A/motion_test.py" -- clean full trial` and `"$A/motion_test.py" -- pair full trial` |
| Inspect nominated surface contacts and support seats | `"$A/interfaces.py" -- trial` |
| Example comparison captures | `"$A/photos.py" -- trial 1400 13 well 'well^' gates front returnL returnR keel studL studR chinRim 'belly+'` |

Run the same audit, motion and image captures on the starting copy with its own tag. Keep V1c audit and motion results for the inherited controls. Run `.venv/bin/python -B "$A/verify.py" trial v1c` on the reports. The local comparison packer `gallery.py` takes a shot list and verifies camera, lighting, frame, configuration and source hashes before making review copies. The [published records](../../../evidence/mk1-exterior/log/) identify the exact captures used. A new Blender save can have a different file hash even with the same visible changes.

Inspect both sides and the contacts in the actual renders. Sampling cannot test every instant. The gear sweep treats parts of the same support as a group. The separate interface check covers only the nominated pairs. Thin surface accents include open edges. No export or simulator validation is implied.

## V3 · Nose gear

Start from a copy of [V2](../../../evidence/mk1-exterior/log/V2.md) with its recorded digest. Use `lamp_fit nose_leg yoke sleeve stroke collar` in that order in the build command. All six modules use the deployed pose for placement. `weather.py` supplies local paint breakup. Helpers in `nose_leg.py` also provide the turned rim and the support details. The photographed highlights and overlap inform the external form only.

The [V3 record](../../../evidence/mk1-exterior/log/V3.md) indexes the actual comparisons. For steering, use `stems@157 stems@181` and `front@157 front@181`. For retraction, use `travelL` and `travelR` at frames 241, 265, 277, 289, 301, 313 and 337. Run `clearL` and `clearR` at those same frames in separate disposable processes for the diagnostic cutaway. Only in those captures are the well and doors transparent and the rest of the airframe hidden. A full aircraft rendering needs a fresh process. Each pose and setup is recorded with its frame in the [capture log](../../../evidence/mk1-exterior/log/V3.json).

## V4 · Main legs and wheel faces

Use `main_face main_return main_post` in that order on the [V3 save](../../../evidence/mk1-exterior/log/V3.md). The outer disc rotates with the original wheel. The inner relief remains with the original carrier. The revised post follows the deployed pose and all three modules retain existing controls and curves. The [V4 log](../../../evidence/mk1-exterior/log/V4.md) separates open stance questions from the revised close geometry.

For the tight door corner, `cover_check.py` runs in a fresh background load just like `photos.py`. Example arguments are `-- isolated 840 7 L310h R310h L495h R495h L310hw R495hw`. Suffix `h` adds half a frame. Suffix `w` shows the isolated group in context. The tighter views use orthographic near and far clipping planes just either side of the old contact. Only the diagnostic capture hides unrelated mesh surfaces and substitutes colours. No model or animation is saved. Compare with the [recorded checks](../../../evidence/mk1-exterior/log/V4-clearance.json).

## V5 · Air-brake surfaces

Use the V4 save and its digest with `build.py`, followed by `brake_shaft brake_plate rear_detail well_dress` in that order. The first two edit existing animated meshes. The next two add the underside bands, the wall and line detail in model-local space. Their owner assignments keep each part with its own moving or fixed surface. `interfaces.py` checks the trim contacts, both sleeve ends and the selected moving clearances. The same captured V4 and V5 views include `silverR troughR coverL returnface brakeL@645 'doorplate!'`. The exclamation mark uses the open tail cap without fabric in a temporary render setup. The [pose comparison](../../../evidence/mk1-exterior/log/V5.md) records a disposable rotation study as well as the saved result.

## V6 · Spine, flanks and fin base

Start from V5. Run `.venv/bin/python -B "$A/hood_marks.py"` once for the local ink mask. Use the parent digest with `build.py` and the sequence `scoops fin_fairing shoulder hood_marks strip_surround`. The fin base gets a denser patch only on the left. The rolled edges and small fixed details retain the original object and mesh data names. Four open sheets are now closed returns with explicit thickness. The verifier checks that exact change. The [V6 log](../../../evidence/mk1-exterior/log/V6.md) records reference and lighting limits.

Useful paired views include `'fortyEight+' 'finRun+' 'finFly+' peakL peakR browN finLipL 'backFairL^' coverL coverR lampStripL lampStripR slotGlance`. The first three views are closed at 337. Use the raised `slotGlance` to judge relief behind the plate.

## V7 · Rear wing

Use `build.py` with the V6 digest and `planform`. This applies a shared displacement to the fixed skin, cap and tip assembly, separately fits both moving panels and turns the four static parent frames. It also carries the upper dots and separates the roundel projection from the original painted lines. The inherited artwork is packed in the parent. There is no offline drawing step. See the [photo comparison and limitations](../../../evidence/mk1-exterior/log/V7.md).

In addition to the earlier checks, reopen each of the two saved copies with `-P "$A/wing_test.py"` in background Blender. Keep each model and its build record together in `models`. The test writes `tests/<tag>-wing.json` once. It checks the deflected surfaces against one another and selected fixed neighbours, including both lower grilles. `verify.py` checks the exact new transforms and inherited controls. Compare `aeroPlan`, `practice`, `'lowPlan+'`, `rollPlan`, `wingPort`, `wingStar`, `joinL@373`, `endBelowL@373`, `grilleR@421` and `grilleBack@421`.

## V8 · Lower covers and moving ends

Generate the original wing paint with `.venv/bin/python -B "$A/wing_ink.py"`. Start `build.py` from V7 with the V7 digest and `painted_edge underwing wing_ink`, in that order. The first module changes the panel division and edge finish. The second makes the paired shells in the closed rest pose and the last module registers the paint on the edited surfaces. See the [comparison and review notes](../../../evidence/mk1-exterior/log/V8.md).

Repeat the V7 checks including `wing_test.py` on the reopened candidate. It checks the eight new pieces against their owners, static neighbours and moving panels. Compare `flatRoll`, `'sunDetail+'`, `aeroPlan`, `innL@373`, `innR@421` and the four tanked combinations of `pastTankL`, `pastTankR` at 373 and 421. A plus sign follows the frame override as in `'pastTankR@421+'`. The short-lens `pastInnerL` and `pastInnerR` views are for inspection of the gap.

## V9 · Optional tank fairings and finish

Run `.venv/bin/python -B "$A/tank_paint.py"` to draw the two original packed maps. Use the V8 save and digest with `build.py` and modules `tank_wall tank_print`, in order. Repeat the saved-file checks including `wing_test.py`. It checks the shared shell and its seating with the tank collection enabled. See the [sources and review](../../../evidence/mk1-exterior/log/V9.md).

Compare `'nearApron+'`, `'broadside+'`, `'panel25+'`, `'rear54+'`, `'sgpWall+'`, `'tankSun+'`, `'sidewallR+^'` and `'floorBadge+'`. The full and cropped Jodhpur views refer to the local file `References/Exterior-25/USAF-8634217-LA5025.jpg` from the DVIDS link in the review. Original photographs stay local.

## V10 · Aft surface finish

In isolated background Blender run `plate_paint.py` on the V9 copy once to write the plate coordinates under the local art directory. Draw the maps with the project interpreter using `base_paint.py`, `plate_paint.py`, `aft_paint.py` and `aft_marks.py`. Run `build.py` on V9 with modules `base_paint plate_paint aft_paint aft_marks` in that order. Repeat the V9 checks. The reopened audit also records which materials refer to each packed image.

Compare `'flashL+'`, `'flashR+'`, `'fortyEight+'`, `'buttonsR^'`, `rubL`, `'upLeafL@589'`, `upLeafR` and `topsR`. See the [art choices and review](../../../evidence/mk1-exterior/log/V10.md).

## V11 · Crown, rudder and cover

Draw the two sheets offline with `fin_coat.py` and `end_ink.py`. Run `build.py` on the V10 save and digest with modules `crown_detail fin_coat end_ink`. The rear cap takes the existing fin through the new shell and retains a tapered lip. The movable bright returns are parented to the existing rudder control. No new action is required.

Run `fin_test.py` in background Blender on the reopened copy in addition to the V10 checks. It writes the named parts, fixed contacts, moving samples, strip and return checks to the local tests directory. Inspect `afpCrown`, `portCrown`, `sgCap`, `usCap`, `lowFinL`, `'lowFinR@409'`, `endOn`, `postR`, `chuteSkinL` and `'chuteSkinL!'` beside the [photo notes](../../../evidence/mk1-exterior/log/V11.md).

## V12 · Main covers in the fly-under

Use V11 as input. Draw the center sheet offline with `keel_detail.py`. In a new background Blender process run `build.py` with a fresh tag, V11 digest and modules `door_profile keel_detail`. The first module fits the moving parts at frame 337, the second seats the new relief and paints each cheek in that same pose. Retain the inner lining and action tracks. The original V2 artwork still carries the markings on the plates. See [V12](../../../evidence/mk1-exterior/log/V12.md) for the section boundaries, held trials and camera offset.

Reopen for the regular saved-file, contact and both motion checks. Pay particular attention to 259, 309, 496.5, 498.5 and 547. Inspect `'cut15+'` against the unshifted reference first, then `'row15+'`, `shade15`, `mcDetail`, `meet15L`, `meet15R`, `insideL`, `insideR`, `revealL`, `revealR`, `inSet`, `inOpen`, `studUp`, `studOut` and `trackwidth`. Keep the single tip accent visible in both poses. The edge treatment cannot demonstrate the real moving boundary.

## V13 · Nose cover sequence and lowered plates

Draw the V13 sheet offline with `chin_coat.py`. Run `build.py` on the V12 save, providing its digest and modules `chin_breaks chin_coat`. The mesh edit works in the folded pose and preserves the original parents. The print uses local coordinates across eight surfaces. Blank rules stand in for unresolved values. Do not interpret these markings as service data.

Reopen for both full sweeps, the wing test, interface checks and audit. The faster check now includes the short closure overlap found around 329–332.5 and 473.5–477 in the seventh trial. Inspect `'nose36+'`, `'leaf36+'`, `'dot36+'`, both `'keelL^'` and `'keelR^'`, `'small36+'`, `'block36+'`, `platestepR`, `platestepL`, `fairLow` and `fairOut`. Keep [the forward-end alignment and whole aircraft fit](../../../evidence/mk1-exterior/log/V13.md) separate.

## V14 · Visible nose diagonal

Draw the door lining with `nose_lining.py` in the project environment. Use `build.py` on the saved V13 file and its digest with `return_frame nose_lining brace_profile chin_blade`. The frame change preserves the original actions and closed alignment. It alters the visible path of the two narrow rear returns and lifts the lowered marked plates slightly. The contact test now checks the 12 connected brace pieces across the 31 gear poses in `interfaces.py`. In addition to exact saved transform checks, `verify.py` predicts the four revised control matrices at every sampled pose in both sweeps.

Compare `'portLink+'`, `'starLink+'`, `'starMark+'`, `afpShort`, `plainSide`, `'plainSide+'`, `linkSwing`, `linkSwingR`, `braceCove`, `turnRim` and `'leaf36+'` against the [three sight lines](../../../evidence/mk1-exterior/log/V14.md). Use `'sideL@330'`, `'sideL@337'`, `'takeflat@330'`, `'takeflat@337'`, `'studL@1'` and `'studR@1'` to distinguish the stationary blade from the moving covers and check the two small ties from below.

## V15 · Upper wing finish and shoulder transition

Take the saved V14 file and its digest. Run `upper_field.py` and `upper_graphics.py` with the project Python for the three original images. Use `build.py` with modules `step_ink root_blend upper_finish` in that order. The first uses the old unsplit mesh, the two previous print maps and the H01 clipping helper. The second softens a pair of upper chords. The last packs the images and registers the large dots against the evaluated surface. Preserve the two UV gutters for all lower faces. The camera rig now accepts zero lens for the earlier orthographic Ministry bank.

Reopen for the normal audit, both motion sweeps, wing test and interface checks. Compare `upperML`, `upperMR`, `mistL`, `mistR`, `mediaWing`, `stepML`, `stepMR`, `lampSweepL^`, `lampSweepR^`, `lidL`, `lidR`, `jogL`, `jogR` and `belly` against [V14 and the photographs](../../../evidence/mk1-exterior/log/V15.md). Inspect both lid centres at full size. The narrow line seen between the two discs should stop at each rim.

## V16 · Swept edge

Generate the original wear and recess map with `strip_paint.py` in the project environment. Use `build.py` on the saved V15 file and its digest with modules `swept strip_ink`. This is a fixed three-panel treatment. Keep the original upper and lower UV fields on the new faces. The last UV slot on each main wing belongs to the wrap around the rolled edge. The new shader masks the earlier line, sheen and relief inside it.

Run the audit, interface checks, wing test and both full sweeps. Compare `'awStrip+'`, `'awTooth+'`, `aeroL`, `aeroR`, `modStrip`, `modNotch`, `sunSlot`, `'edge15tip+'`, `aroundTipL`, `aroundTipR` and both `cornerUnder` views against [V15 and the source photographs](../../../evidence/mk1-exterior/log/V16.md). Check the two turns under a low light with `'lapFirstL^'`, `'lapFirstR^'` and both `lapLast` views. Inspect for faceting at the light housings as well as proper seating of each curve.

## V17 · Lower wing paint

Start at [V16](../../../evidence/mk1-exterior/log/V16.md). Run `under_wash.py` and `under_detail.py` from the project root in the project environment. Then run `build.py` on the saved file and its digest with `under_finish`. The shader uses `UV_V7_Registration` for all three plates and shifts only the lower mark in the original artwork. The ink and relief borders keep the return separate from the eighth UV channel used for the V16 edge.

After the usual saved-file tests, confirm a single changed material and no changes to mesh geometry or UVs. Compare `dubWingL`, `dubWingR`, both `dubDot` views, `turn20`, `turnLow`, `'cross21+'`, `'dot21+'`, `'rule21+'`, `rule21`, `'lip21+'`, `'dustL^'`, `'dustR^'`, `cornerUnderL`, `cornerUnderR`, `top` and `aeroL/R` to [the photographic evidence and V16](../../../evidence/mk1-exterior/log/V17.md). Check the restored three-line print and single angular lamp seam on both sides.

## V18 · Four tapered covers

Start from [V17](../../../evidence/mk1-exterior/log/V17.md). Generate the packed plate with `.venv/bin/python -B "$A/cover_marks.py"`. Branch the saved V17 file with `build.py` using `cover_shape cover_satin` in that order. The eight pieces reuse the underlying fixed and moving parents. Four forward parts reuse the V8 map coordinates for staggered patches. Keep the plate out of the fuselage scheme.

After the standard checks, compare `roll18a`, `roll18b`, `roll18L/R`, `cloud18`, `cloudJoin`, `dubWingL/R` and `glintL/R`. Compare both `inn` close-ups at frames 373 and 421, then the tanked views such as `'pairGapL@373+~'` and `'spanGapR@421+'` on both sides at both poses. Check that the outer joint is visible as well. See the [source readings and limits](../../../evidence/mk1-exterior/log/V18.md).

## V19 · Tank spacing and rear return

Use `build.py` with the [V18](../../../evidence/mk1-exterior/log/V18.md) file and digest, module `pair_profile`. This reuses the V9 shared wall and shell. The six optional objects move together. Use the new paired centres in the saved-file checks. The original shell and end graphic must still match the earlier mesh.

Run the usual audits, interface and wing checks and both full sweeps. Inspect `'run182+'`, `'run184+'`, `'flat19+'`, `'return841+'`, `'broadside+'`, `'dusk25+'`, `'sgpFront+'` and both sides of `aftGap`, `lipGap`, `nearTyre` and `pastTank` with the pair enabled. Compare the [projected readings and caveats](../../../evidence/mk1-exterior/log/V19.md). Verify the clean configuration separately.

## V20 · Stance and main wheel pose

Use `build.py` with the [V19](../../../evidence/mk1-exterior/log/V19.md) file and digest and module `stance`. Reopen the result for the standard tests. Also run `stance_check.py` with the result tag and the V1c audit available, before `verify.py`. This checks the original curves and the wheel against its own support on both sides. Use the V20 action digests for later saves and rerun the wheel test for any change near the hubs.

Compare `taxi19`, `digits19`, `run04`, `roll04`, `'run182+'`, `'run184+'`, `yard18`, `road09`, `sideL/R` and `'lock20@337+'`. In the fold use both sides of `floatWide20`, `cord20` and `seat20` at 257 and 267, along with both `turn20L/R` close-ups. Keep the ground hidden when the aircraft changes attitude. See the [working pixel estimates and limitations](../../../evidence/mk1-exterior/log/V20.md).

## V21 · Numbered covers and casts

Start from the [V20](../../../evidence/mk1-exterior/log/V20.md) saved file. Generate the packed data with `.venv/bin/python -B "$A/door_satin.py"`. Run `build.py` on the parent and digest with `door_corner gear_cast door_print`. The rim is measured from the curved boundary. The 97 stays in `UV_Covers`. Its local wear depends on the livery's opacity.

Inspect `step20L`, `step20R` and both `curl21` views for a single clean edge. Check the number in `digits19`, `pass19`, `cheek21L/R` and `'row15+'`. Use both `fold21` close-ups at 266, 267 and 268, then the closed `joint21` views. Repeat the V20 saved wheel test and standard sweeps. See [evidence and rejected trials](../../../evidence/mk1-exterior/log/V21.md).

## V22 · Central underside finish

Generate the single map with `.venv/bin/python -B "$A/keel_marks.py"`. Use `build.py` on the [V21](../../../evidence/mk1-exterior/log/V21.md) file and its digest with `keel_coat`. The original images remain packed. Check the `UV_V22_Keel` layer on the body, the packed data channels, the older line mask and the light falloff into the surrounding skin.

Compare `'strip22+'`, `'fore22+'`, `'bridge22+'` and `'ridge22+'` with the three `belly78` views. Use both `tile22` sides in daylight and grazing light, then `ring22` and `diamond22` at close range. See the [two local registrations and open points](../../../evidence/mk1-exterior/log/V22.md).

## V23 · Radome contour

Run `build.py` on the [V22](../../../evidence/mk1-exterior/log/V22.md) file and digest with `nose_round`. The section adjustment keeps the tip, length and width. Only the small pale patches need new edges. Check their clearance and the coincident 40-point nose join during the build.

Compare `hal08cut`, `taxiCut`, `runCut`, `bendCut`, `yardCut` and `roadCut` with their wider views. Use `nose23top`, `glance23L/R`, `chine23` and `'nose23low+'` to confirm the screen footprint and both lower squares. Check the seam in both rakes, then `tip23` and `horizon23`. Run the standard checks and sweeps. See [pixel readings and limitations](../../../evidence/mk1-exterior/log/V23.md).

## V24 · Intake shoulders

Use `build.py` with the [V23](../../../evidence/mk1-exterior/log/V23.md) file and digest and the single module `inlet_shape`. It adjusts the unanimated sides, rolls the edge of the inner coating back into shadow, resamples the two lower returns and seats the four existing small marks on each side. Run `intake_check.py` once in background Blender on the reopened save in addition to the usual checks. The verifier needs the resulting `-joins.json` beside the audit.

Compare `taxiCut`, `hal08cut`, `runCut` and their wider views. Use `'arm14+'`, `'arm25+'`, `meena14` and `ramp22` for the shoulder. Check the return in `'bridge22+'`, `'belly78match+'`, `heel24` and both sides of `sweep24`, `cove24`, `tongue24` and `door24`. The [V24 review](../../../evidence/mk1-exterior/log/V24.md) records the limits of the comparison.

## V25 · Pale nose finish

Generate the 2048² channel map with `.venv/bin/python -B "$A/cone_paint.py" "$W/art"`. Build on the [V24](../../../evidence/mk1-exterior/log/V24.md) file and digest using `cone_coat`. The added material uses the nose alone. Its angular UV wraps below the cone. Red holds a neutral-centred wash, green the roughness adjustment, blue the fine ink and alpha the discs. `CHANNEL_PACKED` preserves the colour information wherever alpha is zero.

Compare `line273`, `line46`, both `disc` angles, `low270` and `taxiCut` first. Use both sides of `rad25` in grazing light, then `tip23`, `rim25` and `base25`. Check the prior materials and all existing texture hashes with the standard tests. See the [source comparison and fit limits](../../../evidence/mk1-exterior/log/V25.md).

## V26 · Stepped warning faces

Build on the [V25](../../../evidence/mk1-exterior/log/V25.md) file and digest with `warning_step`. Use the same Blender release for the constrained triangulation. Preserve the parent beside the candidate in `$W/models`. Run both `step_check.py` and `intake_check.py` in separate background sessions on the new save before verification. The first loads the parent meshes in memory for comparison. Neither saves the scene.

Inspect `'ink31+'`, `'ink34+'`, `meena14`, `'arm25+'`, both `inkLow26` and both `inkAft26` rakes first. The [V26 comparison](../../../evidence/mk1-exterior/log/V26.md) covers the earlier shading hold and the follow-up review.

## V27 · Rear underside

Generate `V27-lower.png` with `.venv/bin/python -B "$A/lower_paint.py" "$W/art"`. Build from the [V26](../../../evidence/mk1-exterior/log/V26.md) file and digest with `lower_strip lower_finish`. The two underside maps have disjoint footprints. The material uses the V22 lower-body projection for both, with an offset and scale for the new strip.

Compare `'local27+'` with `'field27+'` and `'other27+'` with `'far27+'`. The framing changes in each pair. Check the joins, touches of colour and relief at both ends of the roll, then both `row27` views and the three close rakes. See the [landmarks and camera limits](../../../evidence/mk1-exterior/log/V27.md).

## V28 · Upper contour

Build on the [V27](../../../evidence/mk1-exterior/log/V27.md) file and digest with `spine_row`. This changes original mesh rows and an existing local ink weight. It adds three closed mesh objects with the fittings and their bases. It requires the original V6 lip station order and 40-point sections at the fin join.

Compare `'spine22+'`, `spine19`, `'spine21+'` and `mod28a`. Look at both `sky28Wing` rakes, `sky28Tops`, `sky28Rise`, `sky28Set`, `sky28Plate` and `sky28Rim` before accepting the lower edge of the spine and the seating of the small parts. See the [V28 reference limits and follow-up review](../../../evidence/mk1-exterior/log/V28.md).

## V29 · Dorsal panels and metal

Run `.venv/bin/python -B "$A/spine_paint.py" "$W/art"` and `.venv/bin/python -B "$A/fairing_grain.py" "$W/art"` to produce the two original maps. Use the [V28](../../../evidence/mk1-exterior/log/V28.md) save and digest, then build with `spine_finish spine_wedge` in that order. Run `spine_check.py` in background Blender on the saved copy with the parent still in the models directory. This compares retained faces, UVs and normals and checks the local patch.

Check `'wedge22+'`, `wedge19`, `wedge18`, `wedgeOther` and both `low29` views, then `'join29+'`, `'metal22+'`, `'metal21+'`, `metal19` and the two `glint29` close-ups in the [V29 review](../../../evidence/mk1-exterior/log/V29.md).

## V30 · Rear wing outline

Build on the [V29](../../../evidence/mk1-exterior/log/V29.md) model and digest with `shelf`. The module expects the same wing section indices and the original eight UV layers on each side. It changes eight vertices per side on the fixed wings only.

Compare `'local27+'` with `'field27+'` and `'other27+'` with `'far27+'` before judging the projection. Use `ledgeI`, `ledgeA`, `ledgeM`, `'ledgeRear^'`, both `ledgeUnder` rakes, `'ledgeL@601'`, `'ledgeR@601'` and `'ledgeRear@601'` for the opposite angles. See the [V30 photos, limits and revised review](../../../evidence/mk1-exterior/log/V30.md).

## V31 · Two lower grilles

Build with `aft_grilles` from the [V30](../../../evidence/mk1-exterior/log/V30.md) save and digest. The new shells replace the geometry inside the two existing grille objects. The six earlier slots are retained and the small frame ends reuse the nickel finish. The individual UV tiles support the current solid finishes only.

Read both `grid33` crops and compare both sides at `grid30`, `grid35` and `grid78` with tanks. Use `'local27+'` to judge spacing. Check `'cell31L^'`, `'cell31R^'`, `cellForeL`, `cellForeR` and both `cellBelow` rakes for the transition beside the rim. See [V31 observations and limitations](../../../evidence/mk1-exterior/log/V31.md).

## V32 · Lower flanks

Start at the V31 save. Run `aft_flank_art.py` and `aft_rule_art.py` with the project Python for the two original packed sheets. Pass `aft_flank aft_pockets aft_rule` in that order to `build.py`. The body uses a left and right arc chart. The paired shallow cut-ins follow the old triangulation. The wing has eight UV layers already, so four lower corners on each side are reprojected on the existing registration chart. Rerun `flank_check.py` in background Blender on the saved result with its recorded parent beside it before `verify.py`. This compares all retained face assignments, UVs, normals and positions and checks local intersections in the rest pose. See the [reference limits and review](../../../evidence/mk1-exterior/log/V32.md).

## V33 · Stepped rear metal

Pass `petals` to `build.py` with V32 as the parent. The H01 sheet ID remains for compatibility. Its twenty atlas regions now supply twelve separate faces. The twenty old seam curves now form twelve runs behind the joins. Run `metal_check.py` with both the local parent and the new save before verification. The local check compares the evaluated sheet, recessed strips and folded lining to one another and selected neighbouring meshes. Inspect both sets of notch crops, `'close33!'`, `'rim33!'` and `'noz33+'` at full size. The open cup override applies only to the captures. See [V33 evidence and compromises](../../../evidence/mk1-exterior/log/V33.md).

## V34 · Warm lining and worn edges

Run `petal_inside_art.py` and `petal_edges_art.py` with the project Python, then pass `petal_inside` to `build.py` with the V33 save and digest. The lining sheet uses twelve strips. The edge sheet follows the twelve selected tiles in `petals.py`. Both are original non-colour data. Keep the dark ring on the existing inset face. For review, compare `'close33!'`, `'rim33!'`, the two `lining33` and `sheet33` views, and both raking turns. See [V34 finish and source notes](../../../evidence/mk1-exterior/log/V34.md).

## V35 · Empty rear cap

Use `leaf_primer_art.py` for the original non-colour data, then `cup_leaves` with the V34 file and digest. Reopen the save with `cup_check.py` in background mode before verification. The hidden alternative uses the authored parent transform. Check both closed doors as well as the temporarily visible open leaves. The [visibility study](../../../evidence/mk1-exterior/log/V35.md) compares the same side cameras with and without the opposite leaf. The lower pads meet the housing. The trim, return thickness, head count and mirror treatment are estimates and the open pair needs separate LOD treatment.

## V36 · Fixed surround

Use `cup_centre` on V35. The existing housing retains its outer shape and UV layers. The lower frame is a child of the housing in the same root space. Run `cup_check.py` and `sill_check.py` with the saved model open in background Blender. These check that the open leaves still meet the rim and the new details have a chain of contacts to the base while clearing both cap options. In `photos.py` compare `'detail36!'` and `'mouth36!'` with the fixed surround in V35. Also check the underside of `cover35` and both `shut35` views. See [V36 evidence](../../../evidence/mk1-exterior/log/V36.md).

## V37 · Right closed cap

Run `cup_mark` on V36 and reopen for `sill_check.py` alongside the normal checks. The narrow return uses the two existing UV layers on the closed right leaf. No new map and no switch in the open state. Compare `right37` and `aft37` with `sky37`. The extra `lit37`, `litAft37` and `litSide37` views use a low reflected light on the whole scene. They are controlled tests. [V37 evidence and the discarded paired opening](../../../evidence/mk1-exterior/log/V37.md) explain the choice.

## V38 · Stepped underside panels

Run `ventral_field_art.py` and then `ventral_panel_art.py` after the V12 web art. The first reproduces the old texture in memory and changes the centre. The second packs only the difference plus the new stepped-panel art. Apply `ventral_panels ventral_finish` on V37 and reopen for `ventral_check.py` before verification. The two welded halves of the amber mark use one shell. The plate and backing share boundary samples. The door-tip bands are neutral in the difference map. Compare `field38+`, `taper38+`, `cut38+`, `join38^` and `park38@303`. See the [review and trials](../../../evidence/mk1-exterior/log/V38.md).

## V39 · Upper wing reflection

Run `rim_light_art.py` with project Python, then apply `rim_light` to V38. It reads the existing wing registration on both sides. Check `'right39+'`, `'left39+'` and `'early39+'` against the [reference notes and trial](../../../evidence/mk1-exterior/log/V39.md). Compare the fixed bank in `'sun39+'` and `'not39+'`, `'dim39~'` and both `bay39` views at 373 and 421. The thin line is a reflection and should fade in shade.

## V40 · Shoulder grilles

Run `shoulder_grille` on V39, then reopen with `grille_check.py` alongside the usual checks. The script reads the parent mesh locally and checks all retained faces, both ends of each blade, the tips, the surrounding surfaces and three samples through each gap. In `photos.py` compare `'port40+'`, `'flight40+'`, `sun40`, `hot40` and both `aft40` views. See [the V40 notes](../../../evidence/mk1-exterior/log/V40.md) for the photo limits, blade trials and the distinction between the body opening and the low relief below it.

## V41 · Shoulder stencils

Use project Python for `shoulder_stencil_art.py`, then apply `shoulder_stencil` on the V40 save in background Blender. The forward window of `UV_V6_Shoulder` supplies two independent regions on the new sheet. Compare `mark41R`, `red41L`, `spark41R`, `spark41L`, `run41L`, `land41L` and the grazing `face41` views. See [the V41 reference and overlap checks](../../../evidence/mk1-exterior/log/V41.md).

## V42 · Left shoulder circle

Generate `port_stamp_art.py` with project Python. Apply `port_circle port_stamp` together on the V41 save. Reopen with `circle_check.py` and the regular checks. Compare `profile42L`, `circle41L`, `dot41L`, `body41R`, `spark41R`, `tip42L` and `rake42L^`. [The V42 notes](../../../evidence/mk1-exterior/log/V42.md) distinguish the port colour and starboard fitting from the estimated centre, flecks and stencil detail.

## V43 · Wing-root strips

Apply `shoulder_ledge` to the V42 save. Reopen with `ledge_check.py` as well as the standard checks. The editable surfaces retain their thin return modifiers. Check `bar43R`, `full43L`, `ramp42L`, `bank43L+` and `flight43R+`, then inspect the ends with `high43L`, `high43R`, `shade43L^` and `shade43R^`. See [the comparison notes](../../../evidence/mk1-exterior/log/V43.md) for the residual pale return and the corner contrast.

## V44 · Wing-root impressions

Run `root_patch_art.py` with project Python. Apply `root_shade root_patch` in that order on V43. Reopen the save for `ledge_check.py`, `root_check.py` and the standard checks. Compare `near44+`, `edge44+`, `root44R`, `plan44L`, `close44R`, `aft43R`, `tip43R` and `shade43L^`. The earlier wing row stays continuous through the field. [V44 notes](../../../evidence/mk1-exterior/log/V44.md) cover the photographic limits and the revision after review.

## V45 · Inboard circle and panel

Generate the packed sheet with `inboard_art.py`, then apply `inboard` on V44. Run `inboard_check.py` and `root_check.py` on the saved model with the standard checks. Compare `bank45`, `near45+`, `turn45C+`, `line45`, `pin45L`, `wine45`, `tarnish45` and the matching starboard checks. Both diagonals should meet the panel at its perimeter. [V45 notes](../../../evidence/mk1-exterior/log/V45.md) explain the left-side choice and the remaining brightness and wear estimates.

## V46 · Opening under the main doors

Apply `knee` to V45. Run `stance_check.py` as well as the standard saved-file checks. Inspect `gap46A19`, `gap46A21+` and both `cheek21` views. Check the dark wire in `cable46L` and `cable46R`, then the crosspiece in `fold21R~`, `join46R`, `under46R` and `peg46R` and their left counterparts. The joint looks different end on. Check frame 337 with tanks for closed concealment. Keep the existing V20 stance and V21 cover outline.

## V47 · Nose-wheel faces

Generate `wheel_paint_art.py` with project Python and apply `nose_rim` on V46. Use `photos.py` on the saved result for `hub47L hub47R` and both at each frame from `@597` through `@602`. Run the standard checks plus `nose_turn.py -- <proof series>` on the saved model before verification. Compare `roll47+`, `leg47+`, `sg47+`, `ramp47+`, `afp47` and the two `coin47` close views in both lights. [V47 notes](../../../evidence/mk1-exterior/log/V47.md) explain the reframing and how to distinguish the two tyre dots.

## V48 · Twin nose tyre finish

Generate the data plate with `nose_rubber_art.py` in project Python and apply `nose_rubber` on V47. Reopen the saved result for the same checks and roll captures as V47. Run `nose_turn.py -- <proof series>` once the wheel captures are present. Compare `roll47+`, `sg47+`, `afp47` and both `cast47` and `disc47` views. The [comparison notes](../../../evidence/mk1-exterior/log/V48.md) distinguish the small marks at the rim from the earlier spots farther out.

## V49 · Nose-wheel crowns

Apply `nose_tread` on V48. Reopen the saved result for the standard checks. Capture `hub47L` and `hub47R` at parked, 599 and 602 and run `nose_turn.py -- <proof series>`. The comparison checks both V49 wheel mesh signatures before using the revised 491 front-tyre bounds. Inspect `tyres49A04`, `tyres49A19`, both `cut49` crops, both `tread49` quarters and the split between the tyres at frame 157. See [the V49 study](../../../evidence/mk1-exterior/log/V49.md) for the source rows and crop offsets.

## V50 · Front wheel seating

Apply `wheel_seat` alone after V49. The axle and both hub sets change in mesh or curve data at frame one. Keep the V49 rubber, controllers and paint. As in V47–49, run `nose_turn.py` against the final paired light and camera set including hub47L and hub47R at 1, 599 and 602 before `verify.py`. The saved interface report must include the rim and tyre comparison for each side at all 31 poses.

## V51 · Paired nose reflectors

Apply `reflector` alone to V50. Each edited mesh retains its name and existing thin window. The keyed lens tree still reads `V1_LampFalloff` on each vertex for the lit pattern. `V51_Silver` feeds the angle-dependent base colour. Inspect both attributes when converting materials. `verify.py` requires a single closed reflector per side, the same brightness keys, a seat on each plate and 31 checks against each existing window.

## V52 · Nose leg in flight

Apply `slide` alone on V51. Run `slide_check.py` on the saved result before `verify.py`, in addition to the wing, interface and motion checks. The original upper and steering curves stay, with X and Z offset channels in those same actions. Check the three upper-end hooks when changing any fork or shaft topology. Inspect `side52AJ`, `side52PF`, `air52AW+`, both `link52` views and partial poses 205, 217, 275, 281 and 529. The extra Blender deformation needs explicit review when converting the asset for a game.

## V53 · The small tab behind the nose leg

Apply `brace_clip` once after V52. The retained sleeve and upper line on `FrontBrace` carry the existing paint attribute, UVs and original action. The single rolled lip replaces the earlier four nested shells. Compare the free end against f01134, `portSpur+`, `clip52R@217`, `bar52R@217` and `post53B`. Check the 14 connected pieces in all 31 sampled gear poses before approving the visual change.

## V54 · Forward opening

Apply `long_bay` once to V53. Inspect `leaf36+` against `nose36+`, both `twist54` rakes and `plane54` at 303, 316, 324, 329, 483, 494 and 502. The pivot change is in the parent matrices. All action curves must remain unchanged. `verify.py` tests the two translated controls in both full motion reports. Pay particular attention to both raised wheel surrounds near 303–304 and 502–503. The original quick sample skips those short intervals.

## V55 · Fin base and spine

Generate `rise_art.py` and `base_heads.py` with the private art directory as the argument. Keep `V29-spine.png` and `V10-base.png` there for the packed byte checks. Apply `aft_ridge` once to V54. Inspect `line55AW+`, `edge55AW+`, `bend55`, both `cap55` angles and `tip55RV+` in addition to the complete `side55AW+` fit. Run `fin_test.py` on the reopened file. Keep the contact with the stationary fin unchanged and inspect the stroke against the seat rim from both ends.

## V56 · Airbrake steps

Use `tab_heads.py` on the art directory containing `V10-quarters.png`. The file `V56-tabs.png` must be new. Apply `brake_tabs` once on V55. The new tabs, rim, inner return and forward section share the existing panel basis at frame 1. Check `edge56AW`, `field56PF`, `iron56RV`, both `park56` cameras and the complete `flip56L` and `flip56R` movement on the saved file. The offending lower corner in the first trial began to cross the old rim near 589. Check the V10 paint coordinates and a single seam in front of the tabs in both `touch56` views.

## V57 · Inside the raised airbrake

Generate `recess_art.py` with the private art directory as its argument. Apply `well_face bright_arm` once in that order to V56. Inspect `inner57UV`, `band57UV`, `wide57UV` and `peak56UP` together. Check the two `eye57` views for all ten small heads, both `arc57` rakes for the clearance below the two cuffs and `brakeL` and `brakeR` at 589 and 645. The broad internal wall is an interpretation of a starboard crop. The far side and concealed turns remain uncertain.

## V58 · Optional tank finish

Use `shell_bands.py` with the private art directory containing `V9-shell.png`. Keep `V9-tank-print.png` for verification. Apply `shell_finish` to V57. Inspect `cap58RV+`, `band58RV+`, `tip58AW+`, both `pin58` rakes and both `upper58` soft views. Recheck `sgpWall+`, `broadside+`, `nearApron+` and both versions of `bank36`. The new art replaces the packed finish of the optional pair in place. All six existing channel bindings still share it. The marking layer must match V9 exactly.

## V59 · Wing undersides

Run `trailing_satin.py` and `fixed_satin.py` with the private art folder as argument. Keep `V8-rear-wing.png` and `V17-lower-wash.png` for input and verification. Apply `wing_satin` to V58. The V8 UVs use absolute span at frame 1. Measure from the saved layer on both moving skins, since the object axes are angled. Compare `field59A33+` and `field59A35+` to both `glint59` views, then check `low59R~`, `low59L~`, `step59` at 373 and 421, `roll18a`, `roll18b` and the two `high59` controls. The illumination in the alternate pair is intentionally different from the local estimate.

## V60 · Main door fairings

Run `return_ink.py` with the private artwork folder containing `V12-web.png` and `keel.png`. It also calls the V2 generator with the obsolete marks suppressed, leaving the existing seeds in place. Apply `door_tips` on V59. The relief of the plate under the fairings now follows the selected cover marking. Check `fork60A33+`, `fork60A35+`, both `brim60` rakes, the `bead60` and `hump60` close-ups, and both gear-down `mark60` views. A faint crease can still appear beside the main arc at high magnification.

## V61 · Reshape the main door join

Apply `door_join` to V60. The folded surfaces share row indices and the linear travel of each row diminishes toward the outside corner. Preserve the three seat planes on each liner. Check `fork60A33+`, `fork60A35+`, `seam61A78+`, `digits19`, `pass19`, `line61L^`, `line61R^` and `mark60L/R` with the gear down. Check the main door edge and lining against both the joint on their own support and the separate rear panel through the fold. The light from the opposite direction in `flare61A78+` and the diffuse `pale61A78+` are diagnostic controls.

## V62 · Broader rear cover reflection

Run `leaf_sheen.py` with the private artwork directory containing `V60-feet.png`, then apply `soft_cheeks` to V61. Check `flare61A78+` against `seam61A78+` and `pale61A78+`, then compare both `hollow62` views, `high62A35+`, `low62A35+` and the `rear62` and `edge62` rakes. The centre web and the four slots are fixed. The altered area is inside the loop of the moving rear cover on each side. Use the same frame and load for the before and after views.

## V63 · Main door edge paint

Run `rim_breaks.py` against the original `V21-main-face.png` in the art directory. Apply `door_fleck` to V62. Inspect both `tip63` views against the sky, both `cut63` views with the gear up, the reverse lights and the wider `mark60R/L`, `angle63R/L` and `line61L/R` views. Compare the real thickness of the exposed side wall at the end of the plate with the short strokes further inboard on its painted face. Keep the 97 in its existing livery layer.

## V64 · Four central insets

Keep `V38-satin.png` in the private art directory. Run `slot_satin.py` with that directory as its argument. Apply `slot_inset` to V63. It follows the existing 16 exterior quads and their diagonals, removes the eight V1 decal islands inside the footprints and sets a matte base inside each return. Run `slot_check.py` on the reopened candidate in a separate background process before `verify.py`. It reads the parent meshes and samples both sides of the centre panel in the model coordinate system.

Compare `strip64A33+`, `strip64A35+` and `seam61A78+` at normal size. Then inspect `slots64A33+`, `slots64A35+`, both `oblique64` angles and their rakes, `black64`, `shallow64`, `shelf64` and `inside64`. Preserve the dip in the host skin unless a better match establishes a different shape.

## V65 · Worn finish forward of the central strip

Generate `V65-patina.png` with `keel_patina.py` on the private art directory with `V22-keel.png`. Apply `keel_replace` to V64. Compare `points65A33+` and `points65A35+`, the wider `keel65` views, `sides65A33+`, `pin65L/R` and the `cross65` and `gloss65` rakes. The earlier `belly78match+` preserves the V22 shift for a different bank. Check the interruptions in the glints, the raised profile of the two tapers, and the subdued corners of the square fields. This revision keeps the side strips in the original paint layer.

## V66 · Broken wash under the pale nose

Run `cone_wash.py` on the private art directory containing `V25-cone.png`. Apply `cone_touch` to V65. It replaces colour and roughness near the wrapped lower edge of `UV_V25_Cone` and adjusts only the three ochre faces around the short lower projection. Leave the side line and amber discs in the separate channels of the same image.

Inspect `chin66A33+`, `chin66A35+`, the tighter `pins66` and `cone66` views, and the wider `field36+` from the earlier fit. Check `arc66L/R`, both rakes, `lit66`, `top66`, `line46`, `line273` and `line841` for excessive coverage, an abrupt centre crease or a change to the side markings.

## V67 · Small panels below the two flanks

Run `patch_satin.py` with the working art directory after V65 to generate `V67-fields.png`. Apply `panel_lustre` to the verified V66 save. It adds three profile shapes using existing finishes and replaces the V65 image at the existing binding. Run `patch_check.py` against the reopened file alongside the normal interface, pose, wing and audit passes before `verify.py`. [Photo comparisons and review](../../../evidence/mk1-exterior/log/V67.md).

## V68 · The slanted openings in #48

Generate `V68-numbers.png` and `V68-step.png` with `hood_ink.py` on the working art directory containing `V6-shoulder.png` and `V56-tabs.png`. Apply `hood_profile hood_paint` to the checked V67 file. The two `BackInlet` objects reuse the UV strip of each existing shell. Keep the dark opening, tapered side, right circle and numeral in view together. Compare `hood68AW+`, `hood68FW+`, `hood68BR+`, `hood68RV+` against the `wide68` group and `shelf68L/R` in both lights. [Framing and limits](../../../evidence/mk1-exterior/log/V68.md).

## V69 · Opening on the spine

Generate `V69-spine.png` with `rise_satin.py` on the private directory containing `V55-rise.png`. Apply `crown_shape` to V68. Keep the hidden cap and the first two rings of the existing brow. The code changes the normal field across the rise, the width and finish of the upper opening and one packed image. Inspect `peak69AW+`, `peak69FW+` and `peak69RV+` with `level69`, the corresponding `fold69` wider views and `shine69` for the moving highlight. [Comparison notes](../../../evidence/mk1-exterior/log/V69.md).

## V70 · Tank wall profile

Apply `wall_edge` to V69. The two optional sides share `TankBlend`. The local coordinates assume the V19 display transforms. Inspect `side70SG+`, `side70JO+` and `side70AW+` with the `join70` unshifted crops, both `trail70` corners, `flare70SG+` and `rear54+` for overlap. Check the clean `bank36` control and rerun the wing tests with the optional pair. [Evidence and uncertainty](../../../evidence/mk1-exterior/log/V70.md).

## V71 · Folded side strips

Generate `V71-strip.png` with `fair_ink.py` on the private art directory containing `V58-bands.png`. Apply `side_trim` on V70. Only the side strips and their dedicated UV corners move. Inspect `rail71SG+`, `rail71JO+` and `rail71AW+` with the corresponding `flash71` views. Check `inner71`, `out71`, `end71` on both sides and `out71L+^` and `out71R+^` for a diagonal on the face or marks resembling flat ink. [Study and review](../../../evidence/mk1-exterior/log/V71.md).

## V72 · Inside the raised plates

Run `inside_fold_art.py <art-directory>` with the existing V10 plate outlines. Apply `inside_fold` on V71 and reopen the result. Compare both 72AX and 72BX crops against the prior save, then examine `slot72`, `core72`, `ramp72`, both covers and frames 589 and 645. Keep the separate [V71 angle study](../../../evidence/mk1-exterior/log/V71-pose/index.html) outside the animation. The [V72 notes](../../../evidence/mk1-exterior/log/V72.md) record the different camera fits and remaining uncertainties.

## V73 · Upper wing returns

Run `field_dabs.py <art-directory>` and `wing_pin_art.py <art-directory>` in project Python using the V15 master images. Apply `root_wash` to V72 and reopen. Check `stepML`, `stepMR`, the paired `twice73`, `dots73`, `field73` and `end73` views, and the lower control. The [notes](../../../evidence/mk1-exterior/log/V73.md) distinguish the 62 small faces from the V15 painted covers and the V44 root patch.

## V74 · Upper shoulder inscriptions

Run `shoulder_source.py` on the saved V73 file in background Blender to recover our packed R04 matte. Run `shoulder_text_art.py <art-directory>` in project Python, then apply `shoulder_text` to V73. Compare both `type74` and `aft74` views, the starboard `row74RV+` and the older whole-wing fit. Use the [camera limitations](../../../evidence/mk1-exterior/log/V74.md) before changing placement.

## V75 · Intake depth under sunlight

Apply `inner_rim` on the checked V74 save. Run `intake_check.py` on the reopened file as well as the standard saved-file comparisons. In each `Mouth` the old base UV stays active. The shared material reads `UV_V75_Return`. Inspect `meena14`, `arm14+`, `arm25+`, `taxiCut` and the paired `in24` cameras in the studio. The [V75 record](../../../evidence/mk1-exterior/log/V75.md) includes six additional views under the temporary First Light outdoor rig and describes the rejected short fade. The key check is the narrow, continuous grey turn under both lips.

## V76 · Dorsal join

Generate `V76-edge.png` and `V76-shoulder.png` with `dorsal_edge_art.py <art-directory>` from the V69 and V68 images. Apply `dorsal_edge` to V75. The old V10 chart stays put. The working coordinates for the lower strip come from the existing mapped intersection of the two surfaces. Inspect `run76AW+`, `run76BR+`, `drop76RV+`, the three tight `drop76` views, `flare76AW+`, `flare76BR+` and the left and right `break76` and `curve76` close-ups. See [V76 notes](../../../evidence/mk1-exterior/log/V76.md) for the two interpretations of the photo fit.

## V77 · Fin-base metal surrounds

Apply `insert_metal` to V76. It samples `FinBase` on both sides using the shared `Surface` helper, adjusts only the lateral fit of each `AftInset` and `AftLip`, assigns the flat centre faces to `Seat` and revises three metals. Check the upper front corner in `foot77L` and `foot77R`, the rear turn in `rear77L` and `rear77R` and the moving reflection in `plate77AW+`, `plate77BR+`, `plate77RV+` and their `satin77` counterparts. See the [port and starboard comparisons](../../../evidence/mk1-exterior/log/V77.md).

## V78 · Transverse line on the spine

Run `dorsal_line_art.py <art-directory>` against `V76-edge.png` to produce `V78-cross.png`, then apply `dorsal_line` to V77. Check `line78AW+`, `line78BR+`, the two `sun78` variants and `line78RV+`. Inspect the previous stripe location on the two `rise78` and overhead `over78` views in both lights. The [frame readings](../../../evidence/mk1-exterior/log/V78.md) document the port-side fit and uncertainty on the other side.

## V79 · Shape of the raised strips on 97

Apply `door_crowns` to V78. The module brings the two existing fairings on each door into the folded pose, samples the same skin triangles as `door_tips` and reduces height and width toward both ends. Use `row15+`, both `fork60` frames, `brim60L/R` in both lights, `mark60L/R` and the two `fold21` shade views. The [V79 notes](../../../evidence/mk1-exterior/log/V79.md) describe the extra fill lighting on the two frame 1 close-ups. The marks at the forward ends are still the painted V60 arcs.

## V80 · Closed parachute cover

Start from V79. Apply `cap_profile` and then `cap_turn` in the same isolated build. The first module pushes the lower part of both closed shells aft with the strongest change below the inset. The second inserts four intermediate rings per side between the existing first and fifth rows. Run `sill_check.py` on the reopened candidate alongside the regular tests. Compare `low37`, `bank37`, `sky37`, both `level37` sides and the rear split at `cover35^`. The [study](../../../evidence/mk1-exterior/log/V80.md) includes the discarded sharper outline, projection limits and the open control view.
