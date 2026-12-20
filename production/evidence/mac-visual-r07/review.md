# 07 · Last light on the ramp

[Overview](overview.png) · [Lighting viewer](review.html) · [Same 06 study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r06/Tejas-Mk1-visual-r06.blend) · [Previous decision](../mac-visual-r06/review.md) · [Checklist](../../flight/MAC_TODO.md#07--14-h--check-lighting-and-existing-poses)

**Keep the finish. Recheck the tail and the forward strips before closing.** The same saved aircraft is shown in every model frame. Use *Side by side* for changes in light. *Photo + result* and *Photo overlay* show the camera estimates. Turn the landmarks off to judge the contour without the pins.

## What stands out

- At the [right quarter](review.html#wholeR/sunset/pair), the wing root reads as a continuous shoulder. The dark intake remains open, even with very little light. At [V08](review.html#v08tanks/sunset/three) the grille is on the fuselage above it. The root projects slightly farther forward on this camera. The position of the glass drifts as well. Hold both pending a better fit. The [paired tanks](review.html#tanksL/dusk/pair) add considerable depth below the wings. Compare the [clean underside](review.html#throughL/night/pair) before judging the thickness of the body.
- The nozzle interior catches a warm reflection from the low light on the [left](review.html#engineL/sunset/pair). The [other side](review.html#engineR/sunset/pair) is dark. The rim stays readable. There is no new glow in the saved artwork. The wing edge, dark centre of the rim and thin line of the fin are easiest to lose in the [rear view](review.html#back/night/pair).
- The [nose lenses](review.html#nose145/night/pair) are bright at 145 and unlit at [169](review.html#nose169/night/pair). The spill in S is stronger. U shows a saturated wingtip and colour on the concrete. The model carries passive tip surfaces. The lights, exposure and ground are artistic approximations. No photometric or simulator conclusion follows.
- At the [selected eye](review.html#pilot/night/pair) the bright test cards dominate. The large test readings remain distinct. Darker switches and small legends recede. Check [level](review.html#level-eye/sunset/pair), [left](review.html#leftEye/night/pair), [right](review.html#rightEye/night/pair), [above](review.html#upperEye/night/pair) and [below](review.html#lowerEye/night/pair). The headrest still interrupts the [left](review.html#turn-L/shade/pair) and [right](review.html#turn-R/shade/pair) shoulder views. That matters more than a slight change in sheen. The proposed eye is an estimate. Keep the selected panel and defer unverified switch layouts.
- [Open left](review.html#archLRaised/shade/pair) and [open right](review.html#archRRaised/shade/pair) retain the empty seat and raised rear arc. Both [closed left](review.html#archLClosed/shade/pair) and [closed right](review.html#archRClosed/shade/pair) views keep the dark inner liner. The precise height of the raised rim still needs installed evidence.

### Gear review

Bernoulli checked both sides of the actual 06 study in the 07 views. In the HAL, NW and PF crops the main tyres occupy roughly five to six hundredths of the projected nose-to-rim length in both photo and render. This is a visual estimate. The support looks longer in some model views, with loading, perspective and occlusion unresolved.

The darker roof and stepped cuff show more in the [left](review.html#edgeWellL274/shade/pair) and [right](review.html#edgeWellR274/shade/pair) inspection views. The opening above the number is conspicuous at [306](review.html#downR306/shade/pair) and settles into a narrow joint at [337](review.html#downR337/shade/pair). Both sides show the same change. The reviewer recommended keeping the gear and giving the persistent tail silhouette and markings priority. The stills sample existing poses. They cannot establish clearance throughout travel.

## Proportion check

The [Mk1-specific table in DRDO’s August 2016 bulletin](../../../References/Finish-19e/README.md#dimension-sources-checked-on-19-december-2026) lists 13.20 m length, 8.20 m span and 4.40 m height. The indexed text is available. The original host returned 404 on retest. The [Department of Defence Production](https://www.ddpmod.gov.in/en/resources/products/lca-tejas) corroborates the values. The [HAL product page](https://hal-india.co.in/product/lca) gives 13.2 m long, 8.2 m span and 4.4 m high for the family. The [HAL brochure](https://hal-india.co.in/backend/wp-content/uploads/2022/12/LCA.pdf) labels the illustrated aircraft Mk1A. Exact extremities, tyre load and this single-seat Mk1 configuration are uncertain. The [06 mesh at rest](measurements.json) spans 13.180 model metres between the opaque nose and metal rim, about 13.456 with the fine point, 8.200 across the wings or 8.212 including caps, and 4.314 from tyre contact to the crown. Use the contact plane. Reading the local maximum alone adds the root offset.

I picked landmarks by eye in the [five local views](proportions.json). The table gives **photo → 06**, in pixels on the indicated crops. Heights are perpendicular to the line joining the solid nose tip and nozzle rim. The last column measures down from the roundel centre to the strip centre. A blank means the photo did not support the reading.

| View | Crop width | Crown above rim | Crown above fin foot | Forward strip below roundel |
| --- | ---: | ---: | ---: | ---: |
| [H · LA-5018](review.html#hal/day/reference) | 1152 | 187.7 → 167.5 | 135.3 → 110.5 | 33.3 → 22.0 |
| [U · LA-5025](review.html#nightPair/night/reference) | 1078 | 199.4 → 172.7 | 143.2 → 113.3 | 31.6 → 20.5 |
| [NW · runway](review.html#nw/sunset/three) | 930 | 151.6 → 128.6 | 104.8 → 82.8 | 24.4 → 15.3 |
| [PF · climb](review.html#pf/sunset/three) | 940 | 167.3 → 146.0 | 119.9 → 94.2 | — |
| [V02 · airborne](review.html#v02/sunset/three) | 632 | 120.3 → 107.4 | 87.7 → 67.8 | 18.9 → 12.4 |

Allow roughly 3–4 px per pick before unknown roll, lens compression, stance, occlusion and changes of aircraft. The decimals come from projection. They imply no subpixel accuracy. The crown is low repeatedly, even relative to the fin foot. The forward strip sits high in every usable case and has too much space below it. The [aft strip](review.html#v09/sunset/three) has less space above the wing in the model yet sits high compared with the nozzle. Hold that strip. Do not scale the whole aircraft from these crops.

## Evidence limits

[Credits and original files for S, T and U](../../../References/Finish-19d/README.md) · [Daylight sources](../../../References/Finish-19/README.md) · [Runway photographs](../../../References/Gear-17/README.md) · [Numbered video guide](../../../Tejas-Mk1-photo-guide.html)

The [estimated camera fits](registration.json) use an orthographic approximation on [S](review.html#sunPair145/sunset/three) and [U](review.html#nightPair/night/three), and perspective on [T](review.html#bluePair/dusk/three). Root mean square residuals of the chosen anchors are about 4.8, 10.2 and 14.4 image pixels respectively. Independent points can drift much farther. S has a raised nose and no readable serial. T and U show LA-5025 from different sides with different external fit and illumination. The far main in T is at the image edge. Avoid stance or size estimates there.

I selected photographs, lighting directions and image landmarks by eye. [Blender Python](../../flight/visual/lighting.py) set temporary lights, background and cameras for stills. The [saved file](study.json), cockpit layout, surface artwork and existing poses are unchanged. [Frame records](pictures.json) tie the comparisons to the file. Neither the lighting nor any of the display imagery establishes a game response.

## Independent decision

**HOLD for a second profile fit · 14:23:58 UTC.** Euclid verified the 06 file, the image and source-frame records of all 229 stills, the viewer and ten local reference hashes. The first 80 views supply 149 lighting pairs and 10 photo comparisons. [Desktop and narrow checks](viewer-check.json) also exercised the overlays. The raised glass in several lights, both shoulder views, test cards and offsets, gear at 241, 274, 306 and 337, the nose lamp states, clean and tanked ground and airborne views were inspected. The reviewer distinguished the limited level-eye framing from the readable downward eye. The rear cover opening closes in the sampled stowed poses.

The reviewer's three concerns are the recurring low crown across H, U, NW and PF, the lesser discrepancy below the roundels and the inherited headrest obstruction in both shoulder views. The hold calls for a further near-side comparison with the crown and foot excluded when fitting the camera. The separate [whole-aircraft inspection](../mac-visual-r08/review.md) uses the same unmodified file while that evidence is gathered.

**Additional evidence · 14:32 UTC.** The [two LA-5021 profiles](../mac-visual-r08/near/review.html) and [eye-turn study](../mac-visual-r08/near/review.html#crossL/day/pair) are separate from the original 80 views. The [fit method](../mac-visual-r08/near/review.md) withholds both the crown and the foot. Another reader picked the same landmarks independently. The initial pair with a repeated camera offset is retained and excluded.

**Retest PASS · 14:38:08 UTC.** Euclid checked both corrected LA-5021 renders against the frozen registration, including world position, orientation, shift, span and frame. The earlier pair with the repeated camera offset was excluded. Both photographs still favour a higher crown. A shallower turn exposes more of the horizon on both sides, and the 144° view remains substantially obstructed even at a wider field. This closes the request for independent comparison evidence. The shape question goes to [09](../../flight/MAC_TODO.md#09--18-h--correct-the-agreed-priorities).
