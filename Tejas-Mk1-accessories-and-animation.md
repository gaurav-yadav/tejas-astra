# Tejas Mk1 · Exterior accessories and animation

**Exterior supplement · source study 16 December 2026 · aligned to P5-r04 on 17 December 2026**

[Project guide](README.md) · [Main visual specification](Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) · [Numbered photo guide](Tejas-Mk1-photo-guide.html) · [P5 poses](production/evidence/P5-r04/review.html#poses) · [Review findings](production/evidence/P5-r04/review.md)

**V94 leading edges · 1 January 2027.** [The complete aircraft](production/art/Tejas-Mk1/Tejas-Mk1-V94.blend) adds two independent Blender actions to the 32 retained below. Each carries three rigid, textured panels. Scrub 349–445 with a side camera. The panels lower together, hold through the existing rear elevon poses at 373, 397 and 421, then close. The takeoff and approach poses use less travel. [View evidence and limits](production/evidence/wing-94/README.md) · [Inspect the rig](production/flight/visual/wing-94/README.md) · [Windows checklist](production/flight/visual/wing-94/WINDOWS.md#conversion-checklist). Travel, joint positions, sequencing and the concealed lining are visual estimates. No control law or game argument is implied.

**Motion baseline.** [V80](Tejas-Mk1.blend) retains the [32 named actions](production/flight/windows/MOTION.md) and the 673-frame [presentation](README.md#open-the-aircraft). The [motion record](production/flight/MAC_MOTION.md) covers the later gear and canopy changes, moving upper brakes, cockpit test screens and outer wing tips. On rollout the plates rise at 577–601, hold through 625 and close by 657. The final parked frame is 673. For new art follow the [current parent and review process](production/MASTER_PLAN.md).

**P5 archive.** P5-r04 has a 601-frame visual study at 24 fps. The tank pair is hidden by default. The empty seat remains visible through the glass. Frame numbers describe this presentation. They give no real aircraft timings or simulator argument values.

The saved poses and original proposals below refer to P5-r04 unless a separate study is named. See the [Mac addendum through 15](#mac-addendum--19-december-2026) for the later animation and cockpit artwork.

| Frames | What to compare |
| --- | --- |
| 1 and 601 | Parked contact at both ends, canopy closed |
| 73 | Open canopy, fixed forward pane, empty seat and sill |
| 145, 169, 217 | Roll, change in the lamp study and unloaded stance |
| 241, 289, 337 | Gear extended, part way through travel and stowed |
| 349–445 | Illustrative wing-edge and fin movement |
| 469, 517, 565 | Return from the stowed pose through mid-travel to extended |

Use the guide numbers below to compare an artist’s work with the original frames. This is a visual brief for the generic IAF single-seater. The reference aircraft differ. Match the overall form first, then retain only details consistent with the approved exterior.

**Observed** describes a visible projection. **Proposed** describes game art, including every hierarchy, clip name and preview fraction below. **Open** means that the source cannot establish the detail. The animation values are unitless positions on an artist’s review slider. They carry no information about real travel, elapsed time, physical mechanisms or DCS argument assignments.

## 1 · Required looks

“Clean” describes the optional pair being off. It applies equally to parked and airborne views. The table gives review targets. Forced LOD changes and host behaviour belong to [P6](production/QUALITY_GATES.md) and remain untested.

| Review preset | Exterior appearance | Pass condition |
|---|---|---|
| Clean flight | Closed canopy, smooth lower shell, wheels hidden, optional tank artwork absent | No residual shadows, duplicate surfaces or openings where the optional artwork was visible |
| Tank study | Same camera and pose with optional tank artwork visible | A second, lower curved silhouette reads separately from the fuselage. The clean shell remains unchanged. |
| Ground, closed | Tyres in contact, doors in the supported ground pose, shut canopy | All tyre contacts share the ground. Matching two-digit door and fin suffixes remain legible. |
| Ground, open | Same stance with raised canopy and visible sill | Forward glazing stays fixed. A dark inner rim and recessed cockpit separate clearly against sky and ground. |
| Motion review | Independent pose controls for each group, fixed root and camera | Scrubbing one group leaves unrelated geometry unchanged. Every intermediate state survives a forced LOD switch. |

Keep the clean appearance as the default. Keep optional artwork in its own collection and use a separate visibility control. If the host supplies the same visual item, disable the duplicate in the authored exterior. The following scope covers the external tank appearance and general accessory visibility. Weapon mounting hardware, its identification and its interfaces are excluded.

## 2 · External fuel tank appearance

**Evidence.** Compare [18 · forward quarter](References/AviationWall/AW_00-25.jpg), [19 · side](References/AviationWall/AW_03-34.jpg), [04 · underside](References/AviationWall/AW_03-00.jpg) and [02 · opposite side](References/AviationWall/AW_02-49.jpg). For general context see the [Vayu Aerospace 2016 Tejas photo feature, p. 75 of the PDF](https://vayuaerospace.in/Issue/vayu-issue-Vayu-Issue-V-Sep-Oct-2016.pdf#page=75). The footage shows a pair of prominent grey forms with rounded ends. Use their visible contours for this optional tank study. Their exact type, physical size, unseen surfaces and fit on any particular aircraft remain unverified.

| Visible region | Proposed representation | Check against the guide |
|---|---|---|
| Forward end | Round the end gradually into the broad body. Use a low-contrast editable end mask. | In 18 the dark end sits within a larger light curved surface. It should retain a highlight when the camera turns. Avoid a flat black cap. |
| Long body | Smooth, nearly straight middle silhouette with a subtle convex lower arc. Allocate more loops to the shoulder than to the middle. | In 19 the lower line has no abrupt step. Inspect the silhouette under a moving strip light. |
| Rear end | Draw the contour back into a slimmer tail with a soft upward turn in profile. Keep the obscured upper return editable. | Compare 02 and 19 before accepting the taper. The two projected outlines overlap. Avoid tracing both into one body. |
| Surface breaks | Restrained circumferential seams and sparse dark markings only where visible across frames. Use normal detail before cutting geometry. | Compare the broad body in 08 with 18. Do not paint shadows, the green cast or the bright sky reflection into the skin. |
| Paint and wear | Matte to satin grey, dielectric, slightly different value from the body. Keep end contrast, faint seams and grime on separate masks. | Under neutral light, maintain a distinct shape without outlining it. With the pair hidden there must be no baked dark patch on the airframe. |

**Saved pair.** Enable **10 | Tank pair** under **01 • Tejas Mk1**. The pair adds six objects sharing three mesh data blocks for the shells, transitions and graphics. Check both sides after an edit. The [r03 to r04 comparison](production/evidence/P5-r04/review.html#tank) shows the tapered transition that resolved the hold.

**Proposed runtime treatment.** Preserve the complete visible lower contour at LOD1. At LOD2 merge the end treatment into the shell material. At LOD3 preserve the second silhouette while it spans enough pixels to read. Give the optional pair its own triangle and material count in performance captures. Keep it static relative to the exterior in the study. No attachment or release animation is specified.

## 3 · Landing gear part sheets

Use [05 · front](References/AviationWall/AW_00-14.jpg), [06 · quarter](References/AviationWall/AW_00-25.jpg), [10 · rear quarter](References/AviationWall/AW_00-41.jpg) and [17 · parked](References/IAF_2024_LA5022_open.jpg). The first three come from a moving ground sequence. Use 17 as the parked comparison. The foreground person hides much of the forward gear in 17.

| Part | Observed read | Proposed split and finish |
|---|---|---|
| Nose tyres | Two small dark tyres with visible space between them in 05 and 06 | Two tyre meshes with rounded shoulders and a deliberately readable central gap. Keep the ground flattening subtle and stationary relative to the ground, never rotating a flat spot with the wheel. |
| Nose hubs and support | Lighter circular hubs, narrow central structure and bright rectangular faces above | Separate the rotating hub/tyre pairs from the steering group. Shape the fork silhouette and a simplified upper support. Keep small faces on an independent lens material. No speculative flash pattern. |
| Main wheels | One larger dark wheel visible per side, with different inner and outer hub readings in 10 | Distinguish recessed centre, rim highlight and tyre sidewall. Keep tyre colour consistent across sides. Use normal detail for fine circular breaks. Check wheel centres in motion for wobble. |
| Main supports | Angled silhouettes with visible light and dark overlaps against the tyres | Use rigid upper and lower visual pieces. Keep a narrow specular accent on exposed bright surfaces. Omit internal equipment. Retain the open space between leg and door at normal viewing distance. |
| Main doors | Broad, angled hanging faces, with 21 on the near door in 06 and 22 in 17 | Separate left and right panels. Give each a visible inner wall, edge thickness, softer interior reflection and local numeral mask. Parent the digits to the painted face. The accepted skin uses 97. |
| Nose doors and wells | Some open panel edges are visible in 06–08. Deep shape and exact door divisions are obscured. | Use provisional panels on a continuous lower-skin master. Carry the exterior normal across the shut seam. Give exposed cavities a dark backing and a rim. Do not manufacture visible plumbing to fill a gap. |
| Ground contact | Small forward pair and widely separated main contacts. Perspective and pitch affect apparent height. | Record front and profile contact screenshots. Settle all tyres without sinking hubs or skewing the body to fit a single photo. Check shadows at close and distant LODs. |

### What the accepted study shows

The [gear register](References/Gear-17/README.md) records the sources and choices for P4-r09. The [r08 review was reopened](production/QA_REPORT.md) after the user identified the reversed directions. Use the [r09 paired views](production/evidence/P4-r09/review.html#both) to see the correction, the [r10 review](production/evidence/P4-r10/review.md) for the smaller mains and the [current pose viewer](production/evidence/P5-r04/review.html#poses) for P5-r04.

- The nose pair moves forward and up. Two stepped openings meet through a narrow passage. Preserve the approved front group.
- The mains move aft, inward and up. Each large plate travels with its leg beside a separate body slot. The user’s observations helped resolve the visual interpretation where footage was unclear. Exact aft travel, door overlap and timing remain uncertain.
- The [runway](production/evidence/P5-r04/review.html#nw) and [climb](production/evidence/P5-r04/review.html#pf) projections disagree on the main hub height. Check tyre outline separately from wheel position before proposing another size change.

### Gear motion reference

[Praneeth Franklin · Intense LCA Tejas Takeoff!](https://www.youtube.com/watch?v=4y6Wn_BEPbA), published 3 March 2023. The creator describes SP-23 at Aero India 2023. This is a separate visual example. Sampled at four points in the same shot from the 1920 × 1080 video. Perspective changes as the subject recedes. Source speed may differ from real time.

| Guide and clip time | Visible change | Artist’s proposed retraction pose |
|---|---|---|
| [13 · 00:08.5](References/Franklin/PF_8.5.jpg) | Both main tyres and the nose group project below the body. | **0%** Wheels extended and unloaded. Preserve the clearly separated dark circles. |
| [14 · 00:10](References/Franklin/PF_10.jpg) | Wheel shapes begin to overlap the lower contour. | **40%** Break up the negative space through rigid motion. Keep round tyres, never scale them down. |
| [15 · 00:11](References/Franklin/PF_11.jpg) | Only partial dark arcs remain. Several boundaries disappear into shadow. | **70%** Check that the remaining arcs narrow by occlusion. No transparency fade or instantaneous disappearance. |
| [16 · 00:12.5](References/Franklin/PF_12.5.jpg) | Distinct circular tyre silhouettes no longer resolve. Some lower projections remain. | **100%** Review a wheels-hidden state. Use a separate flush-door study for the clean endpoint. This image alone cannot certify final door closure. |

**Open.** The four poses describe screen-space progress. They cannot establish which door moves first, the exact inward path, left/right delays or an extension sequence. Keep each wheel group and door independently adjustable. Use a reversed preview for intersection testing only. Mark any reverse playback as provisional until there is an uninterrupted extension reference. Do not connect the airborne pose to a compressed ground pose with a single key.

## 4 · Canopy and exterior cockpit

**Evidence.** Compare [07 · closed](References/AviationWall/AW_00-30.jpg) and [08 · rear sill](References/AviationWall/AW_00-34.jpg) with [17 · open](References/IAF_2024_LA5022_open.jpg). The parked photograph shows the shell offset to aircraft right, with its dark edge raised above the cockpit. A [secondary Tejas variant reference](https://warplanedata.com/tejas_versions.html) also describes a starboard opening. Use that side as the working interpretation. A continuous single-seat opening shot, precise sweep and end angle remain unverified.

| Group | Proposed contents | What must remain visible |
|---|---|---|
| Fixed surround | Forward windscreen, fixed border, sill, exterior shoulder, recessed tub and coaming | The forward outline and base stay put in every pose. Avoid assigning the same bow to both moving and fixed groups. |
| Moving shell | Rear glazing, surrounding painted lip, dark inner edge and attached seal detail | Glass and rim retain a constant relationship and thickness. There is one coherent arch in the shut view. A dark interior return becomes readable when raised. |
| Interior reveal | Simplified seat back, headrest, sidewalls and dark floor | No open bottom seen through the raised shell. No pilot, floating helmet or baked glass reflection. |
| Transparent material | Smooth curvature, light neutral tint, controlled reflection and an explicit inside/outside strategy | Test a sky background and a dark apron from both sides. Avoid doubled panes, abrupt opacity jumps and highlights that stay behind when the shell moves. |

### Canopy pose sheet

These are **proposed visual review poses**, independent of the gear track. No real opening duration is assigned.

- **0% · shut.** Match the rear rim to the spine and the lower seal to the sill. Check for a bright slit at the base and a duplicated dark line at the forward bow.
- **25% · first separation.** In the preview, lift the free edge into a narrow wedge. The opposite edge stays close to the starboard sill. Keep the forward pane stationary. Do not invent a slide or separate latch action.
- **50% · middle.** Show the dark inner rim and part of the seat surround. Inspect front, rear and overhead to catch intersection with the seat, spine or forward frame.
- **75% · approaching open.** Preserve the same shell radius and seal alignment. Check that reflections follow the glass and that the upper edge stays well defined against a bright sky.
- **100% · open.** Match the displaced silhouette in 17 from a comparable camera. Check the gap between raised rim and fixed screen. Hold without bounce. Use the reverse arc only as a proposed closing study.

Keep the preview transform editable. Use stepped poses before smoothing, then clamp the endpoints to prevent overshoot. Until the motion is verified, the two static looks are acceptable for review while the intermediate clip remains a study.

## Upper air brakes · Mac visual study

The original exterior treated the upper breaks as static. The [19 December evidence](References/Airbrakes-19/README.md) shows a raised plate on LA-5021 and four pairs of dark openings on both flanks of other production Mk1s. The [landing short](https://www.youtube.com/shorts/7BURXIhxDmM) turns from a bright starboard face to an almost edge-on view. The [Dubai sequence](https://www.youtube.com/watch?v=4owkriuLwHg&t=389s) supports the port-side reading. The video serials are uncertain.

The [separate Mac 10 study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r10/Tejas-Mk1-visual-r10.blend) has a matching opening in the body under each curved panel. Check the [closed and raised silhouettes](production/evidence/mac-visual-r10/brakes/review.html#pass19/day/three) and [rear quarter](production/evidence/mac-visual-r10/brakes/review.html#pass22/day/reference). The pale strip remains on the aircraft. The perforations move with the face. Keep the panel easy to miss when it sits flush.

On a disposable copy, use the two named panel objects and [inspection settings](production/evidence/mac-visual-r10/brief.md#saved-selection). The stills use 0°, 24° and 50° as visual choices. The new objects have no timeline keys. The apparent attachment, inside finish and opening angle remain estimates. No new motion has been assigned to the accepted exterior.

## 5 · Animation handoff

These eight names describe proposed motion groups for planning. The [saved timeline and sampled checks](production/evidence/P5-r04/gear-checks.json) document the actual study. Do not assume eight Blender actions with these names or any verified mapping to DCS. The [animation guide](https://github.com/arjun988/blender-skills/blob/7b6c2b12b00c9774d4e504f785db32ce9761f250/.cursor/skills/animation/SKILL.md) informs the stepped review and interpolation pass.

| Proposed group | Preview domain and parent | Interpolation and test |
|---|---|---|
| `AN_TJ_Canopy` | Closed → open, moving shell relative to body | Rigid arc with clamped ends. Inspect the five poses above. |
| `AN_TJ_GearRetract` | Extended → concealed, separate nose and main groups relative to body | Block against 13–16. Maintain rigid wheel size. Check uninterrupted travel from below. |
| `AN_TJ_Doors` | Individual panel poses relative to body or approved moving group | Independent preview controls. Do not bind to a final sequence until door motion is visible. Check rear faces and printed digits. |
| `AN_TJ_Roll` | One repeatable revolution of each tyre/hub about its own centre | Linear for the loop test, with matching initial and final orientation. Check for reverse jumps and spinning forks. |
| `AN_TJ_NoseTurn` | Centred → small left/right test poses on front wheel carrier | Preserve roll beneath the turning group. Keep paired wheels aligned. Real steering limits are open. |
| `AN_TJ_Settle` | Unloaded → parked on each support group | Separate pose blend with no change to tyre diameter or body scale. Avoid floor penetration and visible support separation. |
| `AN_TJ_Lens` | Unlit and illuminated material studies | Compare 05 and 06. No global skin emission or timing assumption. |
| `AN_TJ_SurfaceReview` | Independent neutral and illustrative displaced edge panels | Defer final motion. Check ends and neighbouring skin for holes. Do not assign coordinated movement from static photographs. |

**LOD policy.** At close range keep rim thickness, tyre gaps, hubs, inner door faces and visible recesses. At medium range merge small fixed details into their nearest rigid group. At distance preserve the raised canopy outline, deployed gear and optional tank silhouettes while they remain visible. Replace thin details with painted values before dropping a whole visible state. Test each level at the same review fraction. A switch must never close the canopy, deploy a wheel, reset wheel orientation or restore a hidden accessory.

**DCS acceptance.** For each approved action record reference keys, visible parent, neutral pose, export copy, tested host argument, input range, direction, LOD coverage and known uncertainties. Keep host fields blank until verified against the target build. On the supported export host compare Blender, viewer and simulator at rest, mid-travel, endpoints, after reload and during a level transition. Confirm that one action never animates an unrelated object. Report an unresolved sequence as an open issue, not a passing test.

**Remaining evidence priorities.** First seek a continuous single-seat canopy opening and closing view, a clear lower view of the doors during extension and an unobstructed parked profile. Then check tyre settling and the hidden tank contours. No measured travel, physical dimensions or animation seconds are inferred from these clips.

**Attribution.** Guide 13–16 uses Praneeth Franklin’s video linked above. Guide 17 uses the [Indian Air Force photograph, 9 September 2024](https://commons.wikimedia.org/wiki/File:Air_Marshal_AP_SIngh_posing_with_HAL_Tejas_%28LA5022%29_of_18_squadron_during_Ex_Tarangshakti_2024.jpg), [IAF source](https://x.com/IAF_MCC/status/1833141935051096195), listed under [Government Open Data License – India](https://www.data.gov.in/government-open-data-license-india). Guide 01–12 and 18–19 use [Aviation Wall, 1 July 2023](https://www.youtube.com/watch?v=og2wUpurALo). Annotations are separate overlays. Exclude all reference images and media from the distributable asset.

## Mac addendum · 19 December 2026

The original [P5-r04 poses](production/evidence/P5-r04/review.html#poses) predate these changes. This addendum follows the Mac studies through 15. Later work carried the presentation through [r45](https://github.com/gaurav-yadav/tejas-astra/blob/7c5f028fcdb93625bd0c1e638cced18bea993146/Tejas-Mk1.blend) to the selected [H01 build](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend). Frame numbers and angles are visual choices.

- **10 → 11 · Air brakes.** The [10 study](production/evidence/mac-visual-r10/brief.md#saved-selection) records the unkeyed static poses described above. [11](production/evidence/mac-visual-r11/review.md) adds a separate keyed curve for each plate, rising during the 577–601 settle, holding through 625 and returning flush at 657. The 673-frame presentation and keyed brakes carry through 15. The pale strips remain fixed. Exact angles, synchronisation, recess details and timings remain provisional.
- **12 · Canopy.** The [open and closing comparisons](production/evidence/mac-visual-r12/review.html#A73) use the [additional motion sources](References/Motion-19/README.md#canopy), including the LA-5014 closing view. The [12 study](production/evidence/mac-visual-r12/review.md) retains the rigid glazing and revises the moving rims, pivot and separate opening and closing curves. The artist's 79° open pose at 73 still appears high in several comparisons. The sampled clearance checks do not establish continuous clearance or actual travel limits.
- **14 · Gear and roll.** The [13-to-14 revision](production/evidence/mac-visual-r14/review.md) eases intermediate main support and separate flap curves, preserves the nose group and endpoint poses, and adds visible wheel roll in both ground phases and the return lamp appearance. The [near-closure view](production/evidence/mac-visual-r14/review.html#wellR306) shows a narrower dark slit, with a seam still visible during transit. The [departure and extension references](References/Motion-19/README.md#gear-extension) and [LIMA fit](production/evidence/mac-visual-r14/review.html#L495) support broad silhouette changes. Small crops, loading, lens and pose differences leave precise wheel positions and timing uncertain. The chosen spin is illustrative and subtly visible against the dark tyres. The lamps can clip at their brightest. The [link check](production/evidence/mac-visual-r14/link-check.json) and [clean](production/evidence/mac-visual-r14/surface-check.json) and [paired](production/evidence/mac-visual-r14/tank-check.json) surface samples cover the authored poses and tested surfaces. Physical ground travel, locks, continuous clearance and the in-game appearance remain open.
- **13 and 15 · Cockpit presentation.** [13](production/evidence/mac-visual-r13/review.html#film/1) introduces the packed synthetic main-display playback. [15](production/evidence/mac-visual-r15/review.html#panel/373) adds the upper-face exercise to the same layout and carries the 14 motion. See the [cockpit addendum](production/flight/cockpit/RESEARCH.md#mac-only-follow-up--19-december-2026) for the source limits and [15 display verification](production/evidence/mac-visual-r15/display-check.json).

Use the [Mac motion handoff](production/flight/MAC_MOTION.md) for the current visual checklist. Photographic discrepancies, exact travel, native simulator bindings, LOD transitions, export and runtime acceptance remain open. The original P5 decisions and proposed runtime treatment above retain their historical scope.
