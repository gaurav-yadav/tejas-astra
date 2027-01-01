# Tejas Mk1 | DCS exterior production specification

**Exterior art specification · research recorded 16 December 2026 · aligned to P5-r04 on 17 December 2026 · Mac air-brake addendum on 19 December**

[Project guide](README.md) · [P5 review](production/evidence/P5-r04/review.md) · [Photo comparisons](production/evidence/P5-r04/review.html) · [Revision history](production/PROGRESS.md)

This is the working visual brief for the single-seat Mk1 seen from outside. The [original draft](Tejas%20Mk1%20DCS%20Visual%20Specification.txt) remains a historical record. The [accessories and animation supplement](Tejas-Mk1-accessories-and-animation.md) covers the tank pair, gear, doors, canopy and pose studies. The [P5 brief](production/exterior/BUILD_SPEC.md) explains how the final shoulder, wing and tank corrections were chosen. Use the [P5-r04 findings](production/evidence/P5-r04/review.md) to check which proposals made it into the reviewed file.

**Subject.** The accepted aircraft wears a fictional IAF identity, **LA-5097**, with **97** on the numbered gear covers. LA-5022 at Tarang Shakti on 9 September 2024 anchors the comparison in A–D. V01–04 appear to show LA-5021. Cuts, glint and colour shifts limit identification elsewhere. Preserve source identities in the evidence record. Avoid transferring unit-specific paint to the generic skin.

**Saved appearance.** Frame 1 is parked, wheels down, glass closed and seat empty. The canopy is open at 73. Frame 337 shows the gear stowed. “Clean” means the optional tank pair is off, independently of gear position. The angled projection beside the windscreen stays on the clean aircraft. Obscured lower surfaces remain interpretations. The [H01 cockpit](production/evidence/hardware-h01/review.html#pilot/used/original) uses synthetic indications. Its [DCS connections](production/flight/cockpit/CONNECTIONS.md) remain untested. Pilot artwork, weapons and internal engineering are outside this brief.

**Artwork and control.** Start authorized changes on a copy of the [current integrated aircraft](production/MASTER_PLAN.md). [V80](Tejas-Mk1.blend) remains the pinned exterior and Windows control. Compare the [exterior revisions](production/evidence/mk1-exterior/README.md) and [Phase 7 finish](production/evidence/cockpit-07/ASSEMBLY.md) separately from the P5 review.

**20 December · Historical selection.** [H01](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend) adds the [service panel and metal finish](production/evidence/hardware-h01/QA.md#secondary-exterior-samples) to r45 and retains the [landing evidence](References/Airbrakes-19/README.md). Both perforated upper air brakes open on rollout and return flush at frame 657. The [timeline](README.md#open-the-aircraft) covers the full 673-frame presentation. The P5 comparisons below record an earlier exterior.

**Critical export finding** — the inspected Eagle Dynamics add-on selects native bindings on Windows and explicitly stops export when they are absent [E2–E3]. Plan for a separate Windows validation stage. Blender version support alone cannot establish a working Mac export route.

**[Open the annotated photographic guide](Tejas-Mk1-photo-guide.html)** in a browser from this folder. It replaces the sketch as the working guide. Switch labels off to see the unobstructed frame, select a note to magnify the area, or open a full-size JPEG. Keep the guide beside its relative `References/AviationWall/` folder. All annotation anchors are visual judgements on a particular projection. Never trace the old illustrative SVG as geometry.

## 1 · How to read the evidence

| Mark | Meaning | Production rule |
|---|---|---|
| **V** | Visible on the proposed Mk1 subject in A–D, or explicitly documented in a cited source | Retain the observed appearance for this depiction. No fleet-wide inference. |
| **C** | Corroboration from another airframe, a family publication or an unconfirmed crop | Use for broad form and comparison. Resolve any conflict in favour of the selected aircraft and pose. |
| **P** | Proposed artistic choice, projection estimate or test budget | Keep editable. Never relabel as a measurement or DCS requirement. |
| **?** | Unseen, ambiguous or awaiting a target-tool test | Record the gap. Use a reversible placeholder only if needed to review the shape. |

Unless identified as a saved P5-r04 result, build recommendations below are **P**. Evidence marks apply to the observations that motivate them. Left and right refer to the seated occupant facing forward. In A and B the nose points right and the visible side of LA-5022 is starboard. Use the photographs themselves to check side-specific lettering.

### Source register and useful views

Keep the reference material outside the asset. The [local credits and files for A–E](References/Exterior-17/README.md) use the same keys as this table. C is also guide 17. B is the formation picture. D is the high rear quarter used in the [current comparison](production/evidence/P5-r04/review.html#event). A–D are related images from one event, so counting four images as four independent confirmations would overstate confidence. Commons provides viewable copies and credits. Inspect the original image on each file page.

| Key | Public source inspected | What to take from it and where it stops |
|---|---|---|
| A | [IAF · LA-5022 over Jodhpur](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5022%29_of_Squadron_No._18_being_flown_by_Vice_chief_AP_Singh_during_Ex_Tarangshakti24.jpg) | Best starboard paint guide. Clear serial, flash, forward lettering, glazing, dark projection, light nose and rear panel contrasts. Bank and perspective bias the outline. |
| B | [IAF · LA-5022 beside LT-5201](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5022%29_and_Tejas_twin_seat_%28LT-5201%29_during_Ex.Tarangshakti24.jpg) | Use lower right for the closed side profile and compare upper left to screen out the extended tandem canopy. Aircraft occupy different depths. |
| C | [IAF · parked LA-5022](https://commons.wikimedia.org/wiki/File:Air_Marshal_AP_SIngh_posing_with_HAL_Tejas_%28LA5022%29_of_18_squadron_during_Ex_Tarangshakti_2024.jpg) | Front quarter showing open glazing, rounded intake rim, narrow gap, thin wing edge, main wheels and numbered door. Foreground person masks the central gear and part of the nose. |
| D | [IAF via Government of India · Mk1 in flight](https://commons.wikimedia.org/wiki/File:Tejas_MK1_TarangShakti24.jpg) | High rear quarter. Serial, fin cap, upper surface divisions, broad triangular wing, small upper roundel, rear metal taper. Sun flare erases detail. |
| E | [PIB · seven years of service](https://www.pib.gov.in/PressReleasePage.aspx?PRID=1936373) and [ground photograph](https://commons.wikimedia.org/wiki/File:Tejas_MK1_in_service_for_7_years.jpg), June 2023 | Supporting opposite-side view of windscreen, rim, paired nose tyres and main stance. Different markings and attached items. |
| F | [Ministry of Defence · banked front view](https://commons.wikimedia.org/wiki/File:HAL_Tejas_FOC_variant_doing_air_manoeuvre.jpg), 3 October 2021 | Forward cross-check of twin dark openings around the pale nose, asymmetric projection and thin outer wing. Serial unconfirmed in this view. |
| G | [Ministry of Defence · LA-5018](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5018%29_of_Squadron_18_Flying_Bullets_doing_air_manoeuvre.jpg), 3 October 2021 | Opposite cheek and oblique lower body. Deep shadows and attached shapes obscure the clean surface. |
| H | [HAL · LCA product table](https://hal-india.co.in/product/lca) and [HAL · LCA brochure](https://hal-india.co.in/backend/wp-content/uploads/2022/12/LCA.pdf) | Indexed product table gives the family envelope. The live page may require JavaScript. Brochure supports delta planform. Its further-development dimensions are headed Mk II and excluded. |
| I | [Ministry of Defence · Mk1 FOC handover](https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1627268&lang=2&reg=48), 27 May 2020 | Connects No. 18 Squadron to the Mk1 Final Operational Clearance batch. This is squadron context, insufficient to certify every detail on a particular serial in 2024. E discusses Mk1A separately. |

**Local evidence.** The two supplied PNGs remain untouched. The [Aviation Wall video](https://www.youtube.com/watch?v=og2wUpurALo), published 1 July 2023, was retrieved locally in video mode. Its metadata listed no caption tracks. The 253-second video was visually sampled and twelve full-frame 3840 × 2160 JPEGs extracted at the indicated seek times using FFmpeg. Time labels are nominal to the selected instant, not claims about the original shutter time. The 00:39 and 01:59 frames match the subjects and compositions of the supplied crops, without establishing identical source frames. Apparent colour shifts, telephoto compression, motion blur and masking persist at full resolution.

### Video view index and revised art decisions

The guide groups views by subject. V01–12 are Aviation Wall frames. For later angle and motion checks use the [gear register](References/Gear-17/README.md). These are **C** observations unless corroborated by A–D. Serial readings apply to the specific visible frame. Cuts and dissolves prevent assuming every shot depicts a single aircraft.

| Guide | Source time and direct local frame | Production consequence |
|---|---|---|
| V01–02 | [03:34 starboard](References/AviationWall/AW_03-34.jpg) · [02:49 port](References/AviationWall/AW_02-49.jpg) | LA-5021 reads normally on both sides. The flash has its green edge toward the nose and saffron edge aft in both projections. Use separate text UVs. Preserve the step at the fin cap and the shallow crown. The forward tip reaches the right frame boundary in V01. |
| V03 | [02:52.5 upper bank](References/AviationWall/AW_02-52-5.jpg) | Compare the visible clipped far tip, both upper roundels, thin rear panel breaks and raised spine against D. The near tip is cut off. The triangular dark patch adjacent to the fin is consistent with cast shadow. Keep it out of permanent paint. |
| V04 | [03:00 underside](References/AviationWall/AW_03-00.jpg) | Lower roundels and an exposed central strip are visible. Restore modest tonal breaks there. Leave the obscured areas uncommitted. No clean plan or precise seam layout can be recovered. |
| V05–06 | [00:14 front](References/AviationWall/AW_00-14.jpg) · [00:25 quarter](References/AviationWall/AW_00-25.jpg) | The front tyres form a distinct pair. Light rectangles appear above them. Preserve separate dark cheek openings, a narrow gap beside the body and a rounded lip below the shoulder. The near door shows 21. Brightness and movement timing are unverified. |
| V07–08 | [00:30 glazing](References/AviationWall/AW_00-30.jpg) · [00:34 shoulder](References/AviationWall/AW_00-34.jpg) | Keep the bow darker than the shell, with a fine frame along the sill. Compare triangle, roundel, script and lower pale strip in that order. The oval grille sits on the raised body above the root. Check the separate shallow slot below the grille. Avoid permanent rainbow glass or green-grey paint sampled from this sequence. |
| V09–10 | [00:39 aft](References/AviationWall/AW_00-39.jpg) · [00:41 wheels](References/AviationWall/AW_00-41.jpg) | The painted overhang reads separately from the metal end. Maintain a thin dark collar. Two main tyre silhouettes show different hub values. Preserve lighting variation rather than painting one wheel darker. |
| V11–12 | [00:48 departing](References/AviationWall/AW_00-48.jpg) · [01:59 wide](References/AviationWall/AW_01-59.jpg) | Use the first for broad rear overlap only and the second for profile context around L1. Haze masks contacts in V11. V12 confirms how much of the lower form is obscured. |

**P · Generic paint rule.** Keep one four-digit value per livery. P5-r04 uses `LA-5097` on both fin faces and `97` on the visible numbered covers. The chosen value carries no claim about actual assignments. Keep leading zeroes in the two-digit suffix. V01/V02, V06 and A/C support this visual convention across the examples reviewed. Check both sides for readable text and retain the same value through every LOD and pose. The number should never change during a session. Keep tricolour, roundels, script, serial and door digits on individually editable layers.

**Additional references.** [Praneeth Franklin’s Aero India 2023 footage](https://www.youtube.com/watch?v=4y6Wn_BEPbA) provides a continuous comparison of the disappearing wheel silhouettes. It supplies guide 13–16. Guide 17 reproduces source C with a separate overlay. Views 18–19 reuse V06 and V01 with tank annotations. See the [supplement](Tejas-Mk1-accessories-and-animation.md) for credits and limits.

**Original crops**

- **L1** · [01:59 side](References/AviationWall_0159_side.png), 1558 × 642. The fin appears to read **LA-5021**, one digit different from A. The crown, long dorsal ridge, light nose, dark angled projection and fairing above the metal end are useful comparisons. Large attached forms conceal the belly. Ignore the cursor, watermark, blue cast and compression halos.
- **L2** · [00:39 aft](References/AviationWall_0039_aft.png), 1994 × 1102. Shows the vertical separation of the upper rounded overhang and lower metal ring, fine longitudinal divisions, a dark collar, a pale strip and small paired dark marks. Strong cyan cast, cropped fin and unreadable serial. This is an oblique detail, not a straight rear view. Do not assume L1 and L2 show the same aircraft.

**Rights.** Link to originals, retain author, dates, individual licence and attribution requirements in a future asset ledger. Recreate the artwork independently. Exclude photographs, copied pixels, logos from the video, third-party meshes and reference planes from distribution. Check permission for the intended release and insignia separately. No reuse rights are assumed.

### Variant and configuration decisions

- **V** A, B and D show a short single-seat enclosure, one upright swept fin and a broad wing without a separate horizontal tail. **C** H supports the delta description. Use those features together. There is no basis for adding a second canopy bay, a foreplane or a second fin.
- **V** B shows exactly why a search for “Tejas” can mislead. The upper-left trainer has a longer glazed run and a different roof transition. Exclude it from proportion work even though it shares paint cues.
- **C** I and the IAF captions support a No. 18 Mk1 reference. Keep the exact serial modification history open. An angled projection or a pale nose alone cannot establish batch or date. Exclude Mk1A, naval, development, trainer and Mk II references from detail transfer. File any new image under subject, event, side, state, visible serial and provenance first.
- **P** The clean review isolates the aircraft. A, B and D show projections below the wings. The saved optional pair is a separate visual choice. Compare the [same r04 with and without the pair](production/evidence/P5-r04/review.html#tank).

## 2 · Scale, proportions and shape approval

**C · H** lists **13.2 m length, 8.2 m width, 4.4 m height**. Width divided by length is about **0.62** and height divided by length about **0.33**. These are arithmetic checks derived from a mixed-variant table. HAL does not specify the relevant tip endpoints, gear condition or ground attitude in that table. Keep a provisional envelope separate from the artwork. Do not independently stretch each axis to fit it or force the parked height onto the airborne silhouette.

**P5-r04 · Model-space checks.** The [handoff comparison](PROCESS.md#handling-measurements-and-contradictory-evidence) records 13.180 m from opaque nose to rim and about 13.459 m including the fine extensions. The span is 8.200 m before edge trim and about 8.212 m with it. Parked height is 4.314 m from tyre contact to fin top. The fin’s 4.400 m root-relative coordinate includes 0.086 m below the tyre contacts. These values describe the artwork. They cannot resolve HAL’s endpoints, a particular airframe’s stance or the camera fit.

**P · Working convention.** Use metres, a longitudinal X axis, Z up and a documented centre plane. For visual comparisons use the pale nose tip excluding its hairline extension and the rear metal rim as repeatable landmarks. Track thin extensions and the highest fin point separately. Keep an independent ground plane through the visible tyre contacts for the parked study. Record the eventual export origin and orientation after testing the ED demo. A reference landmark need not be the export origin.

**P · A practical side-view check.** On the lower-right aircraft in B, imagine a ruler along the image's horizontal direction from pointed nose (0%) to metal rim (100%). By eye, the front of the glazing sits around the first fifth, the aft edge of the clear canopy around two fifths and the fin leading edge meets the back around three quarters. These broad cues describe one projection only. The camera looks down on the wing. Do not turn these fractions into metres, cross-sections or hinge positions.

| Review view | Align first | What should survive in flat black | Missing evidence |
|---|---|---|---|
| Starboard, B then A | Tip, rim, canopy base, fin cap | Slender forebody, low single arch, long shallow back, steep fin, stepped rear | True orthographic profile |
| High oblique, D | Spine, near tip and wing trailing corner | Broad root narrowing to a short tip, subtle change of leading-edge direction, no tailplane | Exact plan break, far tip, complete upper paint |
| Forward, C and F | Level the image roll visually, align canopy over nose | Rounded nose between dark cheeks, thin wings expanding from a deep centre, one offset projection | Centred same-serial view |
| Rear, D and L2 | Separate the fairing above from the metal opening below | One fin, distinct upper overhang and single lower opening | Straight rear width, rim outline and bilateral asymmetry |
| Parked, C then E | Ground contacts and apparent pitch | Small front wheel group, widely spaced mains, visible door silhouettes | Unobstructed side stance and belly |

Compare a perspective render to a perspective photograph. Match roll, camera height, framing and apparent near/far size before altering geometry. Keep an orthographic review set for symmetry and consistency. Never warp a photograph until it agrees. Where two matched views disagree, keep the discrepancy in the issue log and check variant, occlusion and lens first.

## 3 · Exterior part sheets

**Priority 1** changes the silhouette or an important hole. **Priority 2** creates depth, articulation or recognition at normal viewing size. **Priority 3** adds close-up surface information. Review in that order with markings disabled first.

| Assembly | Evidence and intended read | Production treatment and rejection check |
|---|---|---|
| **1 · Forebody and nose** | **V A–C** Long taper, pale nose with a clear circumferential colour change and a very fine tip. Upper line flows into a shallow windscreen ramp. | Shape the curvature in the mesh. Use a restrained seam and separate paint mask. Keep the fine tip removable at distance. Reject a bulbous end, heavy black seam or perfect straight cone with an abrupt shoulder. |
| **1 · Cockpit shoulder and spine** | **V A, B, D** The sill sits above a full cheek. The canopy returns into a raised narrow back which runs almost to the fin. | Carry a continuous highlight behind the glass and soften the widening into the root. Preserve the small rise before the fin. Reject a detached bubble sitting on a cylindrical tube. |
| **1 · Fixed screen and canopy** | **V A–C** Sloping front pane, dark bow, curved rear glazing, substantial lower rim. C shows an open shell displaced to one side. | Separate screen, shell, bow, rail and seal. Create a believable dark inner rim visible through glass. Check closed profile in B and open overlap in C. Avoid double images and glass intersecting the bow. |
| **2 · Interior seen from outside** | **V A, B** A dark coaming, one seated silhouette and head-height forms interrupt the sky. **?** Fine interior surfaces. | Use a recessed tub, empty seat, headrest and coaming. Keep the sightline clear of pilot artwork. Ensure the viewer cannot see the ground through the seat. Omit instrument graphics and hidden internals. |
| **1 · Paired cheek openings** | **V C**, **C E–G** Rounded outer lip beside a narrow vertical dark separation, tucked beneath the wing shoulder. Depth and the space between lip and body matter head-on. | Give the rim real thickness, a curved return, shadowed recess and a concealed opaque end. Check both at grazing angles. Reject flat black decals, circular tubes standing proud of the body or sky leaks. |
| **1 · Centre body and belly** | **V B, D** Broad wing shoulders merge into a slimmer rear barrel. **?** Continuous clean lower line is obscured. | Keep a simple rounded editable underside with separate door skins. Review the negative space below the root. Never trace the low bulges in L1 into the body. |
| **1 · Wing roots and upper blend** | **V A, D** Broad filled-in root with smooth transitions, a long diagonal leading edge and a much thinner outer section. | Turn the root beneath the aft glass. Put the oval grille on the raised body and keep the shallow ramp below separate. Check [V08](production/evidence/P5-r04/review.html#v08) and the lower fixed ledge at [V09](production/evidence/P5-r04/review.html#v09). Carry the reflection from spine to shoulder without a hard seam. Keep enough loops to avoid a crease under a moving highlight. Avoid a constant-thickness triangular slab. |
| **1 · Outer wing and tips** | **V D**, **C F, G** Broad delta, change in edge direction and short outer ends. **?** Precise sweep, tip cap and thickness distribution. | Work from a mirrored plan sketch with a movable break. Leave the cap editable. Compare high, low and edge-on. Keep attached shapes in G out of the clean contour. |
| **2 · Edge panels and underside fairings** | **V A, D** Long spanwise seams and divisions across the rear edge. **C L1** Local underside protrusions overlap other items. | Separate candidate inner and outer rear panels per side where visible. Keep forward divisions as seams until motion evidence supports a split. Recess ends so a moved edge cannot expose a hollow wing. Confirm fairings individually before adding. |
| **1 · Fin and rudder outline** | **V A, B, D** Strong swept leading line, near-upright rear boundary, stepped clipped cap, rear panel line and a long fillet at the foot. | Separate the rear panel, cap and root fairing logically. Match the top step in A before adding any markings. Look for a single thin fin head-on and avoid a featureless triangular point. |
| **1 · Aft fairing and exit** | **V A, D**, **C L2** Small rounded overhang above a darker collar and tapered metallic end. Fine divisions catch light. **?** Exact count and rear circle. | Create distinct upper and lower profiles, a rounded rim and a dark recessed interior. Use broad segmentation at close range, normal detail farther out. Reject a solid grey disc, permanent orange light or invented machinery. |
| **1 · Paired upper air brakes** | **C** [M, P21, V09, R21, A–C](References/Airbrakes-19/README.md) show the flush outer shape on both sides and a raised perforated panel over a dark opening. Two short forward steps and four pairs of slots are distinct in strong views. | Preserve the thin curved edge, narrower spacing in the middle, interruption at the front and visible dark lining. Keep the red pictogram and pale insert on the fixed skin. Compare [raised and closed](production/evidence/mac-visual-r10/brakes/review.html#r21/day/three) in matched light. Reject floating marks, an uncovered hole into the fuselage, a broad black border or a duplicate fixed plate. |
| **1 · Parked running gear** | **V C** Main tyre silhouettes, angled supports, door faces marked 22. **C E, V05–06, V10** Paired front tyres and one larger visible wheel per main side. | Group front, port main and starboard main separately. Split tyres, hubs and visible supports. Preserve the narrow forward gap. Check contact shadows, level ground, no floating hubs and no wheel clipping. Exact stance remains provisional. |
| **2 · Gear doors and wells** | **V C, E** Distinct hanging panels overlap parts of the supports. **?** Complete outlines, hidden cavities and in-between poses. | Give visible doors two finished faces and believable thickness. Use shallow shaded wells with no view through the shell. Keep closed-state seams subtle. Do not infer the entire path from parked views. |
| **1/2 · Small projections** | **V A–D** Dark bent projection to starboard of screen with lighter end, short dark dorsal blade, small fin-top shapes and fine nose projections. | Keep asymmetric features independent of the body mirror. Prioritise the large bent outline and dorsal interruption. Check side and attachment silhouette from C and F. Do not infer functions, extra copies or hidden fittings. |
| **2/3 · Strips, lenses, vents and panels** | **V A, D** Pale narrow strips at nose, rear body and fin, dark oval near shoulder and grouped rear marks. **C L2** Shallow rectangular breaks and tonal differences. | Use a small inset only where there is clear parallax. Put shallow marks in texture masks. Keep strips non-emissive in daylight until supported by separate lighting evidence. Avoid evenly spaced decorative rivets. |
| **2/3 · National and individual markings** | **V A, B, D** Starboard fin reads LA-5022 above a rectangular tricolour. Forward roundel between triangle and script, yellow accent below, small upper-wing roundel. C shows door digits. | Redraw at approved scale. Preserve the gap between serial and flash, use correct reading direction and a separate mask per side. Check the exact hyphen, script, opposite-side layout and lower wing before final paint. Omit unreadable text. |

## 4 · Surface, colour and texture plan

Judge a neutral daylight master against A and C, then use B and D to test the same paint in shade and glare. L1 and L2 disagree strongly in colour. Screen samples from either would bake the sky or grading into the asset. No absolute paint code, measured reflectance or exact tint has been established.

| Surface | Proposed response | Check |
|---|---|---|
| Painted skin and doors | Mid cool grey, dielectric, restrained satin reflection. Keep broad faces quiet. Vary roughness more than hue. | A long reflected band should cross the shoulder without faceting. Avoid blue camouflage inferred from shadows. |
| Pale nose | Lighter neutral grey, slightly softer reflection than body, restrained seam | It stays distinct in overcast light without clipping in sun. |
| Glass, seals and frame | Very light neutral tint, sharp sky reflection at grazing angles, dark matte gasket, painted frame | Check against sky and apron from both sides. No bright rim through opaque metal, doubled canopy or lost seat silhouette. |
| Cheeks, wells and cockpit | Darken with depth, keep lip, door backs and coaming readable | No pure black hole in direct sun, no painted hard shadow crossing a moving part. |
| Aft metal | Cool to subtly warm exposed bands, darker joins, roughness variation between segments | Rim catches light at three-quarter view. Avoid chrome, uniform black and painted glow. |
| Tyres, hubs, supports | Matte charcoal with broad wear, lighter hubs and supports, small metallic highlights only where visible | Read wheel spacing before tread. Maintain separation from the ground shadow. |
| Markings and wear | Colour masks under the paint response. Limited discolouration at seams and rear, subtle differences across adjacent panels. | Check A at close range, B at reduced size. No heavy outlines, repeated scratches, blanket grime or enlarged warning text. |

**UV and bake plan.** Reserve unique space for serials, writing, asymmetric features and wear. Mirror only plain matching regions. Keep seams off the canopy crown and long highlight runs. Match texel density across adjacent panels and add dilation for lower mips. Split moving pieces for baking to prevent neighbour shadows being locked into the wrong pose. Keep editable colour, roughness, metal, normal, opacity and light masks until the export material is verified. Use colour interpretation for artwork and data interpretation for masks and normals. Test a raised and recessed detail under a moving light to detect inverted normals.

**P5-r04 · Packed artwork.** The [reopen record](production/evidence/P5-r04/reopen.json) covers the eight packed graphics. Edit the Fin and Covers sheets together to keep the serial and door digits aligned. Base UV area checks leave overlap, texel density and runtime memory open.

**P · Alternative runtime budget for later testing.** Try two 4096² sheets for body and wings/tail plus one 2048² shared detail sheet, each with colour, packed material data and normal. Use a separate glass material. At one 4-bit-per-pixel and two 8-bit-per-pixel maps per sheet, the estimate is (16 + 16 + 4) × 2.5 × 4/3 ≈ **120 MiB** with a full mip chain. This excludes glass, decals, lighting, extra liveries and runtime overhead. It is a comparison baseline, not measured GPU use. Compare against half-resolution sheets, especially for fin lettering, and profile before committing.

## 5 · Object organisation and movement studies

Use the [project task guide](production/MASTER_PLAN.md#local-guidance-by-task) and [review rules](production/QUALITY_GATES.md). The imported [vehicle](.agents/skills/vehicle-artist/SKILL.md), [hard-surface](.agents/skills/hard-surface/SKILL.md), [Blender](.agents/skills/blender-modeler/SKILL.md), [retopology](.agents/skills/retopology/SKILL.md) and [QA](.agents/skills/qa-review/SKILL.md) guides supply optional techniques. Their tool setup and verdicts do not govern this project. From the [CAD guide](.agents/skills/cad/SKILL.md) use only the convention of marking disputed dimensions explicitly.

- Keep references, approved blockout, editable geometry, cutters, review cameras and export copies separate. Example names are `SM_TJ_Body`, `SM_TJ_Canopy`, `SM_TJ_Wing_L`, `SM_TJ_GearMain_R` and `M_TJ_Paint`. Use side suffixes consistently. Preserve a revision before applying modifiers.
- Mirror primary masses early. Protect the root, lip, glazing and rim with deliberate contour loops. Use local bevels where an edge catches a real highlight. Keep cutters live and out of export. Check weighted normals on flat hard panels and continuous shading on the compound shell.
- Plan independent rigid motion before joining meshes. Give each moving group an unambiguous parent and a documented rest state. Keep pivots provisional until a matched visual sequence supports them. Retain silhouette vertices where curvature changes. Triangles are acceptable on stable rigid surfaces. Check final triangulation before baking and export.
- Keep a separate integration manifest with fields for logical name, side, evidence, parent, rest pose, allowed visual states, LOD coverage, material, visibility and eventual simulator argument. Leave unknown mappings empty.

**Saved motion and original proposals.** Use the [673-frame timeline](README.md#open-the-aircraft) and [supplement](Tejas-Mk1-accessories-and-animation.md) for H01. The [601-frame pose viewer](production/evidence/P5-r04/review.html#poses) shows P5-r04. The following table preserves the evidence behind the original proposals. Motion present in the study remains artistic where range, order and timing are unverified.

| Candidate | Visual evidence | Original review proposal and limits |
|---|---|---|
| Gear and doors | C/E down, A/B airborne, guide 13–16 in motion | Block a four-pose silhouette study. Door order, close-up overlap and extension remain open. |
| Wheel roll, front turn and settling | C/E static | Keep tyres and hubs independent of supports. Test static contacts first. Defer movement amount and relative timing. |
| Canopy | C and guide 17 open, A/B and guide 07 closed | Use the proposed starboard opening study with fixed front glazing. Confirm intermediate motion and end angle before binding. |
| Wing rear panels and fin rear panel | A/D visible divisions | Keep neutral and visually flush. Validate panel boundaries in motion before setting any rotations. No guessed movement ranges. |
| Forward wing edges and other unconfirmed upper panels | D/L2 surface breaks | The [V94 leading-edge study](production/evidence/wing-94/README.md) supersedes the original seam-only treatment for three slats per side. Leave other unconfirmed panels static. A seam alone is insufficient. |
| Upper air brakes · 19 December addendum | [Runway and landing views](References/Airbrakes-19/README.md) | The [Mac pose study](Tejas-Mk1-accessories-and-animation.md#upper-air-brakes--mac-visual-study) supersedes the seam-only proposal for this pair. The evidence supports visible separation. Keep exact angle, timing and hidden construction open. |
| Metal exit and lighting | A/D/L2 differing appearance and light | Static rim and unlit lenses first. Require comparable views before adding a shape change, emission or flash. Reflections are not evidence of illumination. |
| Seat visibility | A/B occupied, C open | Preserve the empty seat in both canopy states. Check the interior against sky and ground. |

After evidence is obtained, scrub each clip at start, quarter, middle, three-quarter and end, then continuously in both directions. These are review samples, not aircraft timings. Inspect the underside and inside edges as well as the hero view. Check that markings move with their panels, glass follows its frame, and all LODs retain the same apparent state.

## 6 · LOD and performance trials

**Authoring baseline.** P5-r04 at frame 1 evaluates to 181,542 triangles clean. The pair adds 10,284, including evaluated curves and modifiers in the study. See the [recorded counts](production/evidence/P5-r04/review.md#file-and-motion-verification). Runtime LOD meshes, switching distances and measured performance remain open.

**P · Proposed profiling experiment.** [Local vehicle budgets](.agents/skills/references/polycount-budgets.md) give a broad hero starting range. The figures below are discretionary art targets for the visible clean exterior including the visible interior and down gear. They are neither Eagle Dynamics limits nor observed counts. Choose transitions by screen coverage first. Record actual distances at a fixed field of view and resolution later.

| Level | Trial triangle range | Keep | Simplify or remove |
|---|---:|---|---|
| 0 · close inspection | 100k–160k | Lip returns, frame thickness, shallow visible interior, rim divisions, hubs, door edges, major projections | Concealed geometry, fine fasteners as mesh |
| 1 · nearby | 45k–75k | Same profile, gear stance, glass silhouette, large text and moving outlines | Bake small recesses, simplify cockpit, tyre and rim segments, merge static detail by material |
| 2 · formation distance | 12k–25k | Wing break, canopy glint, fin cap, projection, dark openings, gear state, large livery blocks | Replace deep recesses with shaded caps, collapse tiny hardware and reduce materials |
| 3 · distant | 2k–5k | Distinct delta and fin, canopy value, nose contrast and coarse down-gear silhouette when visible | Drop small strips, seams, interior and individual segments. Preserve the same pivot and overall bounds. |

Review captures at approximately 1200, 600, 250 and 100 pixels of projected aircraft length as **test sizes only**. Force adjacent levels at the same camera before a moving approach and retreat. Watch for jumps in wing thickness, gear disappearance, canopy brightness, tail markings, shadows and transparency. If a thin feature shimmers, check mip behaviour and contrast before adding triangles. Test more than one aircraft in view. Log exported triangles, split vertices, material batches, draw calls where available, texture residency and frame times alongside hardware, resolution, scene and build.

## 7 · DCS handoff and verification

**P6 remains open.** The [proposed flight roadmap](production/flight/ROADMAP.md) calls for a separate Windows control case to test player input, flight behaviour and live indications before Tejas conversion. The art checks below address export correctness. [First-flight tests](production/flight/FIRST_FLIGHT.md) cover playability. Keep the accepted root file separate from export work.

**Primary tooling sources.** Reviewed against the public Eagle Dynamics repository, revision `8562a71d07707a3194ddee4ad1fcf8e4a44ab50b`. Check the actual release against these sources before production.

- **E1** [Exporter README](https://github.com/EagleDynamics/Blender-EDM-Exporter#readme) lists Blender 4.2.x, 4.5.x and 5.1.x and describes the Learning Demo, visibility, object types, material controls and animation arguments. P5-r04 was reopened locally in Blender 5.1.1. Compatibility with a particular exporter release remains untested.
- **E2** [Platform selection](https://github.com/EagleDynamics/Blender-EDM-Exporter/blob/8562a71d07707a3194ddee4ad1fcf8e4a44ab50b/io_scene_edm/pyedm_platform_selector.py#L7-L20) selects native modules for supported Windows builds and a dummy module elsewhere.
- **E3** [Export guard](https://github.com/EagleDynamics/Blender-EDM-Exporter/blob/8562a71d07707a3194ddee4ad1fcf8e4a44ab50b/io_scene_edm/__init__.py#L540-L546) rejects export without native bindings. Treat macOS as an authoring candidate only for this revision. Nothing has been moved to another host.
- **E4** [ED Blender plugin manual](https://github.com/EagleDynamics/Blender-EDM-Exporter/blob/main/MANUAL/EDM_Blender_Plugin_Manual.pdf), early model setup, layers, texture export and material sections, pp. 4–13. Check the matching demo before treating examples as project settings.

**Later integration sequence, deferred in full**

1. Agree on target DCS build, static display versus animated external shape, supported Windows export environment, and a permitted working example. Verify the exporter with its own sample before touching production data. Then validate an unrelated simple test shape with a known length, asymmetric side mark, transparent face and one moving child. Record actual orientation, scale, material response and successful viewer load.
2. On an export copy follow E4's X-axis nose alignment, Latin filenames with underscores and reset scale/rotation. Confirm direction, handedness and ground reference in the viewer. Protect animation by resolving transforms before keying and comparing the evaluated result after conversion.
3. Use a dedicated export root with sibling LOD collections and a separate collision collection if required. E4 uses names such as `LOD_0_50` with distance in metres. The number is the manual's example only. Use independent animation helpers per level. Avoid shared membership and parenting between levels. Exclude cutters, lights for look development, references and backup meshes.
4. Map to verified EDM materials. E4 describes DDS, BC1 for opaque colour, BC3 for graded alpha and BC5 for normals. Confirm normal convention, packed roughness/metal channels, alpha handling, mipmaps, filenames and livery replacement in the chosen release. Do not assume the Blender preview graph exports intact. Test glass ordering and shadow behaviour before spreading the shader across LODs.
5. Assign object types, bounding volumes, optional simple visual proxies and visibility explicitly. Keep any required connectors and damage definitions outside this art pass. Map animation arguments only from the agreed host and working example. Check them individually and combined, including rest state after reload.
6. Validate the EDM in the applicable viewer and then in a minimal DCS scene. Check model registration, file resolution, texture replacement, shadow, movement, ground contact and level transitions. Keep a dated log of tool versions, warnings, screen captures and budgets. A successful file export alone establishes neither runtime integration nor a flyable module.

## 8 · Review gates and outstanding decisions

**Exterior record.** P5-r04 is the last accepted exterior pass. Motion was reviewed as a visual study. [Formal production gates](production/QUALITY_GATES.md), [registered reviews](production/COMPONENT_REGISTRY.json) and the [P5 findings](production/evidence/P5-r04/review.md) govern acceptance. The prompts below help examine a revision. The runtime checks still need evidence.

| Review area | Evidence to examine |
|---|---|
| Reference approval | Confirm generic markings match on both sides and doors. Check the clean interpretation, closed baseline and acceptable approximations. Record exceptions by view. |
| Primary shapes | Flat silhouettes from both sides, top, bottom, front, rear and 45° intervals. Matched comparisons for A–D, plus C/E for stance. No profile changes hidden by decals. |
| Surface quality | Clay, wireframe and moving grazing light. No unintended holes, flipped normals, doubled faces, pinching, shading seams or nonuniform transforms. Check centreline joins and intentional asymmetry. |
| Appearance | Neutral daylight, low sun and dim light. Both hero quarters and close comparisons of glass, cheek, fin and rear. Legible non-mirrored text, no texture bleed, excessive contrast or transparency failures. |
| Motion and LOD | Recorded pose sweeps, close/far comparisons, stable shadows and contact, no body penetration or unsupported visible movements. Profile the most expensive approved state. |
| Integration | Repeatable export and reload, viewer plus target-build captures, performance report, clean file manifest and rights review. |

For each finding record the view, source key, pose, screenshot, discrepancy, severity, owner and retest. Use the [visual checklist](.agents/skills/references/visual-match-checklist.md) for framing, proportions, wing, glass, openings, tail, stance, shading, markings and materials. Mark blocked or obscured items **unverified**. A category count cannot establish fidelity. Retest major silhouette, clipping or shading defects in the original projection and an independent angle. Require separate runtime evidence for release.

### Settled choices and open questions

1. **Keep the accepted exterior.** Use the fictional livery, empty seat, parked opening pose and optional pair as recorded. Preserve the approved nose gear. Leave the original photographs outside the asset.
2. **Resolve shape questions with stronger evidence.** The [runway](production/evidence/P5-r04/review.html#nw) and [climb](production/evidence/P5-r04/review.html#pf) fits disagree on main-wheel height. Seek a side view with a ground line, nose, rear rim and both tyre edges plus an independent quarter. An uncropped overhead, straight rear and unobstructed clean underside would improve the remaining estimates.
3. **Separate poses from measured motion.** Seek uninterrupted, same-configuration canopy and gear sequences. The study preserves the visible relationships. It supplies no verified movement range, duration or host argument.
4. **Agree on the environment before runtime work.** Confirm a target build, supported Windows tools, permitted example, host mappings and a performance scene. The [research notes](production/flight/README.md) identify candidates. No project transfer is authorised by this plan.
