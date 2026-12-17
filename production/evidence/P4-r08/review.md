# Tejas Mk1 · P4-r08 exterior motion review

> **Archive note · 17 December 2026.** User feedback reopened the original pass below. This film shows the earlier, reversed wheel directions. See the [r09 correction](../P4-r09/review.html#both), [accepted r10 motion review](../P4-r10/review.md) and [current P5-r04 poses](../P5-r04/review.html#poses). The [revision history](../../PROGRESS.md) explains the sequence.

[Watch and compare](review.html) · [P4-r08 archive record](../../history/index.html#P4-r08) · [MP4](Tejas-P4-r08.mp4) · [Numbered photo guide](../../../Tejas-Mk1-photo-guide.html)

**1920 × 1080 stills** · [Parked](hero_001.png) · [Open canopy](hero_073.png) · [Clean rear quarter](hero_446.png)

**P4 · PASS for visual review** · 16 December 2026 · Coordinator authored and integrated the model. Kant reviewed the reference projections. Pascal reviewed the saved candidate independently.

The parked and closed looks now share one continuous exterior. The animation is an editable visual study. Camera framing, panel travel, well depth, movement paths, timing and light intensity are artistic choices. The photos support broad silhouettes and a progression of visible wheel shapes. They leave the sequence of the doors and the precise opening arc unresolved.

## Where to look

Use camera view in Blender and play frames 1–601 at 24 fps. The text block `START HERE • P4 visual study` describes the shot order. The timeline has 22 markers. Search for `CTRL_TJ_` to find the 24 handles. The 24 named `AN_TJ_` actions cover the airframe, wheel and lens studies. The presentation camera is separate. The movie adds temporary floor and studio lighting.

| Frames | Study | Compare |
|---|---|---|
| 1 and 337 | Parked and concealed, matched quarter camera | [Parked](quarter_001.png) · [Clean](quarter_337.png) · [Prior parked model](../P4-prep-r02/after_parked_quarter.png) |
| 25–73 and 97–145 | Framed shell to aircraft right and back. Fixed bow, screen, seat and sill | [Shut](port_025.png) · [Mid](port_049.png) · [Raised](port_073.png) · [Opposite](starboard_073.png) · [Overhead](openTop_073.png) |
| 105–169 | Only the paired light faces change brightness | [Unlit](lamps_105.png) · [Lit](lamps_115.png) |
| 145–193 | One wheel revolution and a separate left/right front-carrier study | [First turn](turn_157.png) · [Other turn](turn_181.png) · [Main wheels](roll_169.png) |
| 193–217 and 577–601 | Subtle change in stance at constant tyre diameter | [Unloaded](settle_577.png) · [Return](settle_601.png) · [Front](contact_601.png) |
| 241–337 | Three support groups and eight independent door leaves | [Start](lower_241.png) · [Quarter](lower_265.png) · [Middle](lower_289.png) · [Three quarters](lower_313.png) · [End](lower_337.png) |
| 349–445 | Two panels on each wing and the separated fin edge | [Neutral](rearLevel_349.png) · [First](rearLevel_373.png) · [Other](rearLevel_421.png) · [Fin](finEnd_421.png) |
| 469–565 | Reverse clearance check using the same visual path | [Start](reverse_469.png) · [Mid](reverse_517.png) · [End](reverse_565.png) |

The [interactive gallery](review.html#poses) has five samples per study, paired cameras, bright and dark glazing checks, and direct links to the images. The MP4 is a silent presentation cut. Shot changes are intentional.

## What changed

All model edits were made through Blender Python in isolated background sessions. The coordinator inspected the images and chose the changes visually. There were no hand mesh edits, live scene changes or uploads.

1. **Lower body.** Removed the two mutually exclusive lower-skin looks. Cut the current visible shells, trimmed hidden overlap inside the wells and sampled the original contours for the shut door faces. The model now has continuous liners, rim returns, tapered panel splits and inset door backs. The tyres, hubs, light housings and support silhouettes stay in the file through the full sweep. The wheels disappear behind geometry.
2. **Glass and exposed cockpit.** Trimmed the moving edges clear of the fixed screen and rear spine. Added a dark inner arch, a layered rim, shaped coaming, recessed sidewalls and simplified seating. The cockpit is intended for external views. It contains no functional equipment.
3. **Wing and tail.** Adjusted the edges of the four existing wing panels, added recessed returns and relieved the lower fin join. The existing broad planform, forward root and body-mounted oval vents were retained.

[First trial](../P4-r01/allBays_337.png) showed both tyre crowns through the shut doors. Compare [r08 from below](below_337.png). [P4-r07 was held](../P4-r07/review.md) because the open wells read as black voids. Compare [r07](../P4-r07/lowerLeft_289.png) and [r08](lowerLeft_289.png), then [r07 late closure](../P4-r07/lastOpening_329.png) and [r08 late closure](lastOpening_329.png). The final correction adds inner-wall panels, borders and a restrained static camera-only shading contribution for the clay preview. It does not light adjacent skin. Replace that shading when developing the production materials. No motion channel was changed during this retest.

## Proportions and references

The [project’s source register, H](../../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) records a **13.2 × 8.2 × 4.4 m** family envelope from HAL. Variant, tip endpoints and stance are ambiguous. The [evaluated parked art](audit.json) spans **13.185 × 8.212 × 4.400 m** including its visible edge details. Its vertical extent without exposed wheels is about **3.078 m**. This is a digital bounding box. It does not establish real fuselage thickness. Nothing was stretched to match the table.

- **Shoulder and profile.** [LA-5021, V08](../../../References/AviationWall/AW_00-34.jpg) and [the same crop ratio](shoulder_025.png) place the oval vent behind the leading shoulder and above the wing. The forward root falls under the rear glazing. The forebody below the sill looks shallower in the model, while the central band beneath the wing still reads deep. [V01](../../../References/AviationWall/AW_03-34.jpg) includes extra lower shapes. Camera pitch, overlapping items and the partially hidden contour make a vertical correction uncertain. Compare [port](opposite_337.png), [starboard](side_337.png), [top](top_337.png) and [grazing](grazing_337.png).
- **Glass.** Compare [closed V07](../../../References/AviationWall/AW_00-30.jpg) with [open LA-5022, guide 17](../../../References/IAF_2024_LA5022_open.jpg). The [fitted model camera](guide17_073.png) uses the nose, fixed bow, wheel centres, fin and wingtip. The free rim still reads more circular and high. The foreground person obscures the original. The reference cannot certify a precise opening or closing path.
- **Gear and light faces.** [V05](../../../References/AviationWall/AW_00-14.jpg) and [V06](../../../References/AviationWall/AW_00-25.jpg) support the ground silhouette. Compare [near front](guide05_145.png) and [front quarter](guide06_145.png). Glare, external items and viewpoint affect the comparison. Face divisions, small trim and brightness are provisional.
- **Wheel silhouettes.** The [Franklin sequence](../../../Tejas-Mk1-accessories-and-animation.md) is attributed to a different aircraft. A fixed model camera was fitted to [guide 13](../../../References/Franklin/PF_8.5.jpg) only. Follow [exposed circles](franklin_241.png), [partial arcs](franklin_289.png), [concealed with panels visible](franklin_321.png) and [closed](franklin_337.png). At [frame 308](franklin_308.png) the wheels are more concealed than in [guide 15](../../../References/Franklin/PF_11.jpg). [Guide 16](../../../References/Franklin/PF_12.5.jpg) retains lower projections. The shut surface is an extrapolation. No timing was measured from the video.

### Shoulder close-up

[Open the V08 overlay](review.html#shoulder) and drag the slider from photo to model. The following positions were picked by eye in equal 16:9 frames, rounded to whole percentages of width from the left and height from the top. They describe only this crop. The crop was chosen to match the shoulder, so agreement there is partly a result of framing.

| Visual landmark | V08 photo (x, y) | r08 frame 25 (x, y) |
|---|---|---|
| Centre of body vent | ≈ 37%, 40% | ≈ 37%, 42% |
| Forward tip of wing root | ≈ 66%, 47% | ≈ 66%, 48% |
| Lower outline just ahead of the hanging door | ≈ 88%, 76% | ≈ 88%, 70% |

The first two points support retaining the extension of the shoulder and the vent on the body. The lower outline in this view sits about six percent of the image height higher in the model. A second clear side view at a comparable pitch would help establish whether to deepen the local contour. This difference cannot be converted into a change in overall height.

[Photo overlays](review.html#photos) keep the original images intact. The labels are visual landmarks, with no claim of photogrammetric accuracy. Attribution and the local source links remain in the [motion supplement](../../../Tejas-Mk1-accessories-and-animation.md).

## Independent assessment

Pascal independently inspected r08 after the r07 hold. Both sets of recesses now read as bounded surfaces during travel and reverse. No further major visual issue was reported. The review was of saved-candidate captures. It does not certify physical accuracy, real motion, continuous clearance, animation export or simulator behaviour.

Reviewed IDs were `body`, `glass`, `cheeks`, `wings`, `tail`, `rear`, `profile`, `nosegear`, `maingear`, `doors`, `interior`, `edges`, `small`, `panels`, `motion` and `state`.

| Side | Wings and cheeks | Main gear and doors |
|---|---|---|
| Port · left | [Overall](overallL_001.png) and [edge detail](wingL_373.png) retain the outline. The edge join remains conspicuous against the light face. | [Intermediate](lowerLeft_289.png) and [late](lastOpening_329.png) show defined backing. The layered panels still have simplified inner faces. |
| Starboard · right | [Quarter](quarter_001.png) and [edge detail](wingR_373.png) retain the silhouette. The shoulder tip looks sharper than the V08 photograph. Dark panel seams vary with the light. | [Intermediate](lower_289.png) and [reverse](reverse_517.png) show the outer wheel and a separate inner wall. The actual door arrangement remains unknown. |

Pascal checked the parked and closed pairs from both profiles, top, front, rear, quarter, opposite quarter, aft and grazing views. The reviewer also checked the wing and fin poses, both sides of the glass in normal, bright and dark lighting, the five-point roll, turn, lens and ground-contact strips, and the lower sequence from both sides, front, underneath and in reverse. Kant compared the references separately. Both the wing-root depth and the shape of the raised rim remain limited by perspective. The independent verdict covers stills, with movie playback verification assigned to the coordinator.

## Files and checks

[Study manifest](study.json) · [Geometry audit](audit.json) · [Overlap and reverse checks](checks.json) · [Motion authoring](../../motion.py) · [Well correction](../../motion_liners.py) · [Saved-file tests](../../motion_checks.py) · [Review cameras](../../motion_views.py) · [Studio](../../motion_studio.py)

The branch chain is [P3-r12](../../history/index.html#P3-r12) → [P4-prep-r02](../../history/index.html#P4-prep-r02) → [P4-r07](../../history/index.html#P4-r07) → [P4-r08](../../history/index.html#P4-r08). The earlier files and evidence remain intact. Reopening the saved candidate confirmed one art root, no external images or linked libraries and no animated visibility or scale on the moving groups. The material study is confined to `M_TJ_LensStudy`.

The coordinator checked the evaluated meshes against selected neighbours for 49 canopy frames, 97 rear-panel frames and 170 lower-body frames. The tested pairs returned no surface overlaps. The check excludes members of the same rigid group and adjoining support, carrier, light and wheel parts. It cannot rule out contact between samples, fully enclosed geometry or shading defects. The 24 sampled door, inset, wing and fin shells had no non-manifold edges. This does not assert the entire artwork is watertight.

In the eleven sampled ground and unloaded poses, all four tyre bottoms stayed within 0.000001 scene metres of zero. The first and last handle transforms matched within floating-point precision. These checks support continuity only. The reviewer’s r07 hold is an example of why image evidence still matters.

**Capture quality.** A long background render batch produced opaque black glass on some later stills. The final gallery replaces the last 55 captures from that batch with fresh renders from the identical file. The `diagnostic-glass` folder records the superseded previews. It is excluded from the review and acceptance evidence. The movie was rendered in short runs to permit separate frame checks.

### Movie and handoff verification

The timed session began at 12:30:55 UTC on 16 December 2026. The movie and in-browser chapter checks were complete at 13:28:38 UTC, 57 minutes 43 seconds into the hour. This includes image generation in Blender and the independent stills review.

- The silent [H.264 preview](Tejas-P4-r08.mp4) runs for 25.042 seconds at 24 fps, 1024 × 576. It contains 601 frames and 11 embedded chapters. Each chapter starts on a keyframe.
- The coordinator decoded the entire file, compared every decoded frame to the corresponding PNG at reduced resolution and inspected representative images from each shot. The ten large transitions matched the ten planned cuts. There was no repeat of the opaque glass fault in the checked shots.
- The page test exercised 14 pose sets, 25 comparisons and 170 unique local media and link targets. A temporary instrumented copy of the page reached all 11 chapter positions with the actual movie loaded in headless Chrome. The browser reported a shutdown watchdog timeout after returning the results. The standalone decoder completed without errors.

No LOD switching, livery, export, DCS ModelViewer or simulator validation was performed. The optional tank and occupant remain outside this clean study. This handoff stops at visual review.
