# 08 · Whole-aircraft review

[Overview](overview.png) · [Interactive comparisons](review.html) · [19 exterior groups](coverage.md) · [Selected 06 Blender study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r06/Tejas-Mk1-visual-r06.blend) · [Lighting](../mac-visual-r07/review.md) · [Checklist](../../flight/MAC_TODO.md#08--16-h--test-whether-we-can-finish-early)

**Coordinator recommendation** · One more focused exterior trial. The outline of the upper fin and the heavy border immediately below it stand out in the full profile. The pale strip below the cockpit also has consistent evidence on both sides. Keep the rest of the aeroplane as it is.

The first set includes both quarters, nose, rear, pilot, plan, underside, profile and airborne. Try **320 px** on the [left quarter](review.html#wholeL/day/after), then use the full-width option on the [left fin](review.html#riseL/day/after). The close view explains the dark triangle under the cap. The [complete register](coverage.md) includes both sides of the wheels, closed belly, glass, markings, tips and clean and fitted underwings.

## Shape decisions

1. **Height of the fin.** The [direct Mk1 listing and family sources](../../../References/Finish-19e/README.md#dimension-sources-checked-on-19-december-2026) give 13.20 m length, 8.20 m span and 4.40 m height. The [model](checks.json) is 13.180 from the opaque tip to the metal rim, 13.456 with the fine point, 8.200 across the wings and 8.212 with the caps. From tyre contact the crown stands at 4.314. Its coordinate in the aircraft frame is 4.400. The offset is the difference between the tyre bottoms and the aircraft origin. Moving the entire aircraft would move the contact plane with it. All [five projected comparisons](../mac-visual-r07/review.md#proportion-check) favour a taller fin. Try a modest local rise and keep the stance fixed. Flight angles and loading remain uncertain.
2. **Weight of the rear edge.** The [starboard bank](review.html#p21/day/overlay), [port bank](review.html#bank/day/three) and [HAL profile](review.html#hal/day/reference) have a finer separation at the back of the fin. The art carries a physical slot and dark edging on three sides. Test a quieter boundary without making the moving surface disappear. Inspect the [left](review.html#riseL373/day/after) and [right](review.html#riseR421/day/after) in both directions. No new pose or controller is needed.
3. **Forward pale inserts.** [H](review.html#hal/day/reference) and [U](review.html#nightPair/night/reference) agree with NW and V02 on a lower position. Preserve the painted outline, small markings and local skin fitting. The horizontal difference varies with the camera. Keep that coordinate. The aft insert sits close to the visible wing edge yet high relative to the collar. One move would trade one discrepancy for another.

### Camera evidence

[LA-5020](../../../References/Finish-19e/README.md) supplies a high bank on the other side from [LA-5018](../../../References/Finish-19/README.md). The [estimated camera](bank.json) uses eleven anchors in a 2,200 × 2,100 crop. Their residual is about 33 px RMS. Both aft wing tips lie within 8 px. Withheld points still miss. The roundel is about 18 px right and 32 px up, the crown 46 px right and 17 px up and the grille about 101 px right and 45 px up. The bright edge, roll and uncertain station of the vent contribute. Use this photograph to compare the banked impression, aft markings and relative weight of the seam. It cannot settle an exact grille or wing-root shift. The tighter [V08 shot](review.html#v08tanks/day/three) shows a much closer local fit. Keep the grille on the body and hold the existing wing shoulder.

The shaded and daylight comparisons label **Cockpit r04** for the unpolished starting file and **Visual 02** for the first dedicated stance, plan and well cameras. Opening and ending poses, close views and photographs without a matching start are shown separately. Blender pairs use fixed camera, frame and light. Render sampling and resolution can differ. The photographs are unaltered local evidence. Landmark pins and overlays are optional.

## Other areas

- [Gear](review.html#stance/day/pair) · The four wheel bottoms meet the floor at the beginning and [end](review.html#return/day/after). Wheel faces have more depth, with the same tyre sizes. The [nose well](review.html#frontWell/day/pair) retains the two-part opening. Compare the [left](review.html#wellL289/day/pair) and [right](review.html#wellR289/day/pair) main covers while travelling. The dark gap at 306 resolves by 337. The narrow step inside the well and the visible height of the support are still estimates. Keep this size.
- [Cockpit](review.html#pilot/day/pair) · The approved front-panel arrangement is intact. The [shoulder view](review.html#turn-L/day/after) still loses space to the headrest. Seat drape and rear rim height are inferred. Leave the side switches for a reliable installed close view.
- [Display test](review.html#level/day/after) · [Level](review.html#level/day/after) reads 245 KT and zero. [Climb](review.html#climb/day/after) shows 286 and +1500 FT/MIN. [Descent](review.html#descent/day/after) shows 312 and −1000. [Valid zero](review.html#zero/day/after) differs from [unavailable](review.html#lost/day/after). [Restored](review.html#restored/day/after) returns 268 and +500 with one pointer. The centre is deliberately unavailable. The [day](cards/day.json) and [shade](cards/shade.json) sets reproduce the [offline test cards](../mac-cockpit-r04/browser.json) through the glass, without connecting to an aircraft. Only the level cards are stored in the model.

## File and inspection

[Reopen record](checks.json) · [Image records](pictures.json) · [Coverage](coverage.json) · [Viewer test](viewer-check.json)

I reopened the same 06 file in background Blender 5.1.1. The checks covered 630 objects, 36 packed images, 25 actions, 22 inspection frames, a clean opening configuration and no external dependencies. Both endpoint poses returned to contact. The largest difference in selected returning pose bounds was about one millionth of a model unit. This catches changes in the file. It cannot establish visual accuracy, flight behaviour or an animation free of contact between samples.

All cameras and display substitutions were temporary and scripted. I chose the photo anchors and made the visual judgements by eye. No object, pose, material or saved display was changed for 07 or 08. No duplicate Blender file was created.

## Additional reference checks

[Opposite sides of LA-5021](near/review.html) · [Camera assumptions and rear sightlines](near/review.md) · [Fin seam at the existing poses](near/edge-check.json)

The near-side evidence keeps both fin landmarks outside the camera fit. The front insert reads high relative to the roundel. The rim and fin foot agree more closely than the crown. On these same lenses the main wheels sit low and the forward glazing drifts towards the nose. Neither the whole crown discrepancy nor the wheel displacement should be converted into an exact physical correction. A wider rear view still contains the headrest. A shallower turn exposes more of the outside scene.

The original moving fin trim comes very close to the fixed fin, especially at frame 373. The baseline comparison of 385 evenly spaced poses between frames 349 and 445 found no intersecting triangles between the moving group and the checked fixed parts. The smallest sampled vertex distance on the right trim was about 0.000036 model units. Treat that as a warning when considering a thinner-looking seam. The geometry of the dark border can be reduced. Moving the panel closer risks a new overlap.

## Independent decision

**HOLD for early finish · 14:38:08 UTC.** Euclid verified all 19 groups with linked evidence and image and reference hashes. The 91-view inspection includes 34 starting pairs, 14 comparisons to photographs and 162 model stills. The independent reviewer opened the six static states in both light sets, checked clean and fitted appearances, both wells and main covers at 241 and 289, closure at 306 and 337 and the return to contact at 601. The original comparison lacked intermediate stills while lowering. The recorded bounds alone cannot verify paint attachment or clearance in those views.

The major issue is the low crown across the new side views and earlier photographs. The second priority is the dark boundary at centre and on both sides of travel. The forward strips are a lesser discrepancy. The [09 brief](../mac-visual-r09/brief.md) restricts the work to those three. The gear is held. Keep the selected front panel. Defer further rear-view geometry and extra switches until there is better cockpit evidence.

## Follow-up evidence

[Opposite directions at matched phases](return/review.html) · [Independent return check](return/review.md#independent-decision)

Copernicus checked the 26 additional raising and lowering comparisons of the original 06 file. The dark main-door opening is visible at 306 and 500. The missing comparison evidence is now available. The model itself was unchanged during this review.

The user subsequently identified the raised starboard air brake in [the R21 photograph](near/review.html#runR/day/reference). The small paired marks and partial perimeter in the inspected model are fixed to the skin. There is no separate panel or recessed opening. Keep this distinct from the moving rudder and the three corrections in 09.
