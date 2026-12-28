# Mac 09 · Fin and front strips

[Side by side](review.html#runR/day/three) · [Height check](height.html) · [Overview](overview.png) · [Blender](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r09/Tejas-Mk1-visual-r09.blend) · [Brief](brief.md) · [08 inspection](../mac-visual-r08/review.md) · [Checklist](../../flight/MAC_TODO.md#09--18-h--correct-the-agreed-priorities)

**Recommendation.** Retain the three changes. The fin still looks short above its fairing, especially beside LA-5021. The aircraft as a whole stands close to the photographed height. Another change to the crown alone would make the parked outline taller than the published envelope.

[This copy](study.json) starts from the selected 06 study. Both 07 and 08 inspected 06. The accepted [P5-r04 exterior](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) and every earlier Blender file remain unchanged. The coordinator chose the shape, colours, photo landmarks and comparisons by eye. Blender Python edited the existing meshes, added the backing and saved the branch. There was no hand edit in a live scene.

## Three corrections

1. **Fin silhouette.** In [port](review.html#riseL/day/wipe) and [starboard](review.html#riseR/day/wipe), compare the crown against the fixed foot and the metal opening. The mesh gains 0.086 model units at the top, tapering to zero near the foot. The lift follows the existing inclined rudder axis and carries the cap, fin flashes and nearby marks. Both pale fin inserts follow the skin. Parked tyre contact to the top is 4.400 in the artwork, up from 4.314. There is no change to the stance or the main body.
2. **Rudder boundary.** The six edging meshes have a slimmer section and a lighter finish. A small fixed 44-triangle return sits behind the opening. Compare the [low sun at the left extreme](review.html#riseL373/sunset/wipe), [opposite side](review.html#riseR421/sunset/wipe), [centre](review.html#riseR397/day/pair) and [view from behind](review.html#back421/day/pair). The former sliver of sky is much quieter. A dark line remains, particularly at the lower corner and in the shadows. A first trial exposed daylight and the first returns touched the moving trim. Those trials were discarded.
3. **Front inserts.** The [port](review.html#beakL/rake/pair) and [starboard](review.html#beakR/reverse/pair) pale inserts and dark backings sit lower and follow the narrowing skin. They moved down by 0.131 artwork units at the original lengthwise positions. The roundels, lettering, stencils and aft inserts stayed in place. Check the small lettering close to the top border at full resolution. The photographic horizontal mismatch remains.

All three dimensions above are choices in the game artwork. Only the [overall envelope](../../../References/Finish-19e/README.md#dimension-sources-checked-on-19-december-2026) has documentary support. The published figures for length, span and height are 13.20, 8.20 and 4.40 m. The master artwork runs 13.18 from opaque nose to rim, 13.456 with the fine point and 8.20 across the wing or 8.212 with the caps. Ground load, tyre compression and reference endpoints are uncertain.

## Reassessing the low crown

[Open the three-camera check](height.html) · [Raw picks](height.json) · [Registration](../mac-visual-r08/near/registration.json) · [Primary and alternate projections](profiles.json)

R21 and L21 show opposite sides of the same LA-5021. The 08 fit uses the solid nose, metal rim and difference between the two main hub positions. The fin, roundels, forward strips and absolute wheel heights do not drive the primary fit. Its secondary solution adds several other features. H is a separately fitted perspective view of HAL’s LA-5018. The photographed wing, external fit, pitch and weight on wheels differ. The recorded cameras did not move to suit this change.

| Display grid | Crown short above foot, 06 → 09 | Front strip high below roundel, 06 → 09 | Crown to contact, photo → 09 | Rim to near hub, photo → 09 |
| --- | ---: | ---: | ---: | ---: |
| [R21 · 1,365 × 540](review.html#runR/day/three) | 31 → 23 | 13 → 1 | 404 → 403 | 126 → 147 |
| [L21 · 1,200 × 414](review.html#runL/day/three) | 27 → 21 | 10 → 0 | 340 → 345 | 103 → 125 |
| [H · 1,152 × 420](review.html#hal/day/three) | 25 → 19 | — | 321 → 320 | 109 → 122 |

These are approximate **screen pixels**, measured vertically. The tyre marker on the registered renders is a proxy below the near hub. HAL picks are by eye. Allow roughly 3–4 px per endpoint, and more for shadows, foreshortening, the rim obscured by the wing and slight changes of fit. A zero after rounding is not exact agreement. The sensitivity fits of R21 and L21 still put the crown about 25 and 22 px low relative to its foot. Comparing perpendicular to the solid nose–rim line keeps the same pattern. The height above the exhaust looks short, while the exhaust sits high over the wheel. The discrepancy therefore concerns several parts of the silhouette. Further changes need matched evidence on stance and fuselage depth together.

Copernicus independently read the images on an inclined axis. His crown-to-contact pairs were about 398 → 396, 332 → 338 and 318 → 313 px. His crown-above-foot readings were about 175 → 151, 150 → 130 and 135 → 116. The small differences reflect the picks and axis. The airborne [V02](review.html#tankV02/day/reference) and [PF](review.html#pf/day/reference) still show a short exposed fin. The landing-gear load alone cannot explain it.

## How the comparison was checked

- [57 views, 83 matched pairs](pictures.json) include 12 photo comparisons from 11 files. The [port](review.html#wholeL/day/after) and [starboard](review.html#wholeR/day/after) quarters, [plan](review.html#plan/day/pair), [front](review.html#front/day/pair), [rear](review.html#back/day/pair) and [belly](review.html#belly/day/pair) use the same saved lens and pose within a pair. A small group differs in sampling or resolution. Some older records omit lamp colour. Compare whole shapes before fine edges.
- The [coverage map](coverage.json) associates the changes and regression checks with all 19 established visual groups. The [pilot eye](review.html#pilot/day/pair), [open seat](review.html#openSeat/day/pair), [shoulder](review.html#v08tanks/day/three) and [two wells](review.html#wellR/day/pair) keep the existing work. The dark door opening near closure and uncertain main-gear proportions remain. Keep the chosen 03 front panel. Extra console switches await installed evidence.
- [Reopening](reopen.json) confirms the selected file with 36 packed images, the original 25 actions and optional pair excluded. The [fin check](edge-check.json) sampled 385 poses at quarter-frame intervals between 349 and 445. No triangle overlaps appeared in 32,340 tested pairs. A clearance sample near the top is about 0.0027 model units. That is a discrete test of the checked parts. It cannot certify continuous clearance. Skin samples on the inserts and backings stayed above the evaluated shell.
- The [viewer](viewer-check.json) and [height comparison](height-check.json) ran at desktop and narrow widths. Use the reduced display option to judge silhouette, with full size for gaps and stencil edges. None of these checks establish DCS behaviour, LOD acceptance or real-world dimensions.

## Independent decision

**Initial HOLD.** Euclid verified 166 rendered image digests and 11 source images, reviewed the corrected panels on both sides at rest and in held poses, and checked the whole aircraft, gear, shoulder and pilot view. He supported keeping the return and both front inserts. His remaining concern was the short upper fin across R21, L21 and H. The three-camera reassessment above addresses the question without making a further mesh change.

**Retest PASS · 15:12:32 UTC.** Euclid rechecked the three marked pairs against their original pixels and confirmed the saved hashes and embedded data. Retain 09 and carry the distribution of height as a medium-priority open issue. The alternate measurement axis tests the reading only. It does not simulate a change in aircraft pitch. This checkpoint took 34 min 24 s from the selection of the three changes at 14:38:08 UTC.

**Later finding.** The user identified a separate raised air brake in R21. The earlier [marks and outline](review.html#rearJoinR/day/after) are built into the fixed appearance at this checkpoint. The next copy uses the [opposite sides and landing footage](../../../References/Airbrakes-19/README.md) for a separate visual study.
