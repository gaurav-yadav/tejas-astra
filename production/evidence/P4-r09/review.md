# Tejas Mk1 · P4-r09 landing gear review

17 December 2026 · **HOLD for visual review** · [Watch and compare](review.html) · [Half-speed film](Tejas-P4-r09-gear.mp4) · [P4-r09 archive record](../../history/index.html#P4-r09) · [Original sources and image picks](../../../References/Gear-17/README.md)

## What was wrong

The r08 animation sent the nose wheels toward the tail and both mains toward the nose. The main covers were controlled from the body, so they could move separately from the legs. The previous review checked concealment without confirming travel relative to the aircraft. That was a review failure. The [archived r08](../../history/index.html#P4-r08), [captures](../P4-r08/review.html) and [archived decision](../P4-gear-review/archived-r08-review.json) are preserved.

## What to watch

1. In the [fixed-camera comparison](review.html#compare), switch from 241 to 277 to 289. Compare [r08](before/side_289.png) and [r09](after/side_289.png). The nose is to the right. The front pair goes forward and up. The mains move aft, inward and up. Check the inward component from [behind](after/rear_289.png) or [below](after/belly_289.png).
2. Look directly under the [nose at 241](after/nosePlan_241.png), [289](after/nosePlan_289.png), [304](after/nosePlan_304.png) and [337](after/nosePlan_337.png). Two differently sized cutouts retain original skin at each side of the junction. They share a narrow centre passage below a recessed crosspiece. The shorter opening surrounds the leg. The longer one forward takes the wheel pair. The front pair of broad panels lies closed in the down pose.
3. Inspect the main plate from [one side](after/coverQ_241.png) and [the other](after/reverseQ_241.png). Each plate has a fixed local transform under its own moving leg. The adjacent lined body slot has a separate panel. [Compare closing views on both sides](review.html#both). Dark shapes at 304 and 308 narrow to seams by 312. Both sides appear closed at 316 and 337.

## Evidence and decisions

| Feature | What supports it | Limit |
|---|---|---|
| Front and main direction | The user's observation, [Jane’s historical entry](https://janes.migavia.com/ind/ada/tejas.html) and [Alpha Defense](https://alphadefense.in/2026/03/10/tejas-yesterday-today-and-tommorow/) support forward nose travel and an inward component for the mains. [Franklin](https://www.youtube.com/watch?v=4y6Wn_BEPbA&t=7s), [Ajay](https://www.youtube.com/watch?v=CczojIIkQW8&t=11s) and [Woolley](https://www.youtube.com/watch?v=2BkQXDwDsfQ&t=10s) show decreasing wheel exposure. | The texts could share a source. The aft component follows the user's description. Its amount is a conservative art estimate. The turn and camera changes prevent isolating exact hidden movement. |
| Stance | [NW 3.84](../../../References/Gear-17/NW_0384.jpg) and [PF 4.17](../../../References/Gear-17/PF_0417.jpg) give approximate projected positions around 29–30% and roughly 62% of nose-to-rim length. The parked artwork changed from about 24% and 59% to 29% and 62% on that line. | These are screen-space estimates. Only the pale tip and rear rim set the profile fits. The parked body sits slightly lower on the wheels. The tyres still read slightly large and the hubs sit low against NW. No physical dimensions were deduced from pixels. |
| Main plates | [Aviation Wall at 24.2 s](../../../References/Gear-17/AW21_0242.jpg), [04](../../../References/Gear-17/AW04_015.jpg), [V06](../../../References/AviationWall/AW_00-25.jpg) and [V10](../../../References/AviationWall/AW_00-41.jpg) place a broad, stepped face beside an exposed wheel. | User guidance determines parenting. The simplified shape, backing strips and separate panel sweep are provisional. The camera cannot see through the near face. |
| Nose cutouts | [V07](../../../References/AviationWall/AW_00-30.jpg) shows the short visible face and a darker return. [V05](../../../References/AviationWall/AW_00-14.jpg) shows the front pair. | The two-cutout reading follows the user's observation. No selected image resolves a complete divider, door count, or sequence. The narrow passage is a modelling choice. |
| Closure | [Late departure](../../../References/Gear-17/PF_125.jpg) loses distinct wheel circles. The [aerial underside](../../../References/Gear-17/AI23_underside.jpg) supports a generally smooth endpoint. | Residual lower projections, exact seams and timing are unresolved. The extension is a reversed review pose, without independent evidence for the sequence. |

Two clips appear to show LA-5019. Treat them as supporting angles of the same apparent aircraft. LA-5009 in the other profile and the taxi views marked 04 and 21 may differ in finish or configuration. The generic single-seat study carries no adopted serial. Development, naval and two-seat variants were excluded from transfer.

### Camera matching and timing

- The [two profile comparisons](review.html#match) use a two-point similarity match over the same marked photos. The fore and aft wheel centres are withheld. The crop coordinates, source key, variation in attitude, and perspective caveats are recorded in the [photo log](../../../References/Gear-17/README.md).
- For [six departure pairings](review.html#flight), the estimated wingtip span supplements the nose and rear-rim anchors. The photos pan, bank and change scale. A preliminary fit to the fin made the aircraft look too end-on. The revised views leave the fin mismatch visible. No camera was solved from wheel positions. The model shows more of the underside at some angles. The pairings follow visual posture only.
- Franklin's main spacing narrows relative to the wing roundels. A fixed marking also drifts in an independent three-landmark alignment by about the same magnitude as the apparent aft displacement. Treat the small displacement cautiously. The body-relative artwork motion is directly inspectable.
- Frames 241–337 are 97 rendered poses. The [film](Tejas-P4-r09-gear.mp4) shows 12 poses per second with endpoint holds. Each panel is rendered separately with its camera locked to the aircraft. The tracking strip follows actual scene coordinates, including concealed centres. The Blender file runs at 24 fps. Its camera moves during the shot. Inspect 469–565 for the reverse check.

## Trace from the two saved files

The numbers are control centres in artwork coordinates, rounded for readability. X increases toward the nose, Z upward. Absolute Y is distance from the centre plane. Values include hidden geometry and carry no real-world travel claim.

| Revision and frame | Nose X | Nose Z | Main X | Main absolute Y | Main Z |
|---|---:|---:|---:|---:|---:|
| r08 · 241 | 3.410 | 0.169 | −1.180 | 1.353 | 0.321 |
| r08 · 289 | 2.154 | 0.776 | 0.273 | 0.647 | 0.887 |
| r08 · 337 | 1.893 | 1.758 | 0.593 | 0.467 | 1.959 |
| r09 · 241 | 2.725 | 0.255 | −1.540 | 1.353 | 0.407 |
| r09 · 289 | 3.471 | 0.733 | −1.947 | 0.718 | 1.264 |
| r09 · 337 | 3.744 | 1.715 | −1.953 | 0.505 | 1.898 |

[Original trace](centres-r08.json) · [Revised trace](centres-r09.json) · [Read-only extraction](../P4-gear-review/centres.py). All four centres were recorded. The forward centre reaches its maximum near frame 307 and eases back by about 0.008 scene unit behind the skin. Main X eases by less than 0.001 scene unit at the end. Treat the directions as net changes.

## Independent review and remaining work

Kant reviewed the source frames independently. He found upward concealment and a narrowing projection, with insufficient evidence to quantify fore–aft travel, panel connections or the hidden split. That qualification remains in force.

Pascal inspected the actual r09 stills and centre records on both sides. He confirmed the corrected broad directions, two longitudinal nose openings and leg-following covers. He flagged broad main faces and dark gaps at 304, crowding at the nose junction and missing matching intermediate angles in the first packet. The coordinator then captured opposite close views. On retest, Pascal saw the openings narrow to seams by 312 and closed surfaces at 316 and 337. No obvious side difference or major new discontinuity was visible. Occlusion still limits the nose check. The review covered stills and traces. It did not certify the movie or the hidden path.

1. Keep the broad, flat main plates and slightly uneven closing seams on the visual backlog. Examine [304 right](after/main_304.png), [304 left](after/mainOpp_304.png), [312 right](after/main_312.png) and [312 left](after/mainOpp_312.png).
2. The short nose opening remains crowded around the moving support. Compare [right](after/nose_304.png) and [left](after/noseOpp_304.png). A sustained unobstructed Mk1 view from below and slightly to one side would be the most useful new evidence.
3. Keep the runway height, tyre scale and amount of aft travel open for visual judgement. Stop here for user review. No P5 decision, animation export or runtime claim follows from this correction.

## Authorship and verification

- All edits were made in Blender through [coordinator-authored Python](../../gear_revision.py) in isolated background processes. There were no hand edits in the live scene. Image landmarks, pose selection and visual comparisons were chosen by eye. The source photos remain separate. The annotations are removable browser overlays.
- r09 branched from the saved r08 scene. Three uncut mesh datablocks from the matching P4-prep-r02 restored the surface occupied by the obsolete cuts. Vertex-set differences for the body and two cheeks stayed within the old cut regions. This checks positions only. The coordinator recut the openings, relieved buried wing overlap, shortened a crossing seam and adjusted the hidden upper leg shapes. The main plate handles, two backing strips per side, support paths, lower pose and camera framing were revised. Earlier non-gear controls and the neutral material study were retained.
- [Saved file hashes and action inventory](study.json) · [Capture script](../../gear_views.py) · [Movie labelling and assembly](../P4-gear-review/film.py) · [Evaluation script](../../gear_checks.py) · [Results](gear-checks.json). The prior check assumed a zero parked offset. This pass compares fixed and moving items in the same aircraft frame and includes opposite-side pairs for separate controls. The original check and r08 evidence remain intact.
- No selected triangle intersections were reported across 73 earlier gear frames and 193 integer and half-frame samples during retraction. No scale or visibility keys hid the motion. The paired wheel centres mirrored closely and sampled reverse poses returned consistently. The canopy and edge checks were also repeated. Same-group contacts, adjoining support and wheel pairs, enclosed surfaces, other subframes and the quality of the silhouettes require separate judgement.

## Delivery check

This correction pass took about 58 minutes, including reference work, background Blender trials, the independent retest and the final media check. The preserved r08 session is separate. The local review contains 65 r08 stills, 123 r09 stills and a 10.25-second split-screen film. A full decode recovered all 97 frame labels from 241 through 337 in order. The two camera sequences have the same number of input images. The gallery was inspected with local media and the comparison controls were exercised against the files on disk.

The project checker still reports **P4 HOLD**. This is a targeted response to the gear finding. Earlier P4 approval is archived, and the entire exterior has not been re-approved.
