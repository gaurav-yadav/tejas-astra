# QA history

[Current findings](evidence/P5-r04/review.md) · [Revision history](PROGRESS.md) · [Decision log](DECISIONS.md) · [Acceptance rules](QUALITY_GATES.md) · [Registry](COMPONENT_REGISTRY.json)

**How to read this record.** Reviews describe the evidence available at the time. P4-r08 was reopened after user feedback. P4-r10 superseded it. P5-r02 passed the earlier scope. P5-r04 passed the expanded exterior review and is the current handoff. No runtime or [first-flight test](flight/FIRST_FLIGHT.md) has passed.

## Setup rehearsal · 16 December 2026

**P1 UNVERIFIED** — No integrated model, revision captures or acceptance review exist. This was a read-only test of the work packets, not a failed asset inspection.

- Artist packet covers ten required groups in four dependent sweeps. See the [P1 checklist](P1_TODO.md).
- Independent reviewer found a process risk. A single ready flag could mask a missing side on a paired group. Require left and right sign-off on both wings, cheeks, main gear and corresponding doors.
- P1 evidence required before acceptance includes six views for each of the airborne and parked proxies. No visual defects have been inferred from absent evidence.
- Defer surface polish until all required components are present.

## P1-r02 · HOLD

James (Terra) reviewed both looks against V01–03, V05–06 and V10. Both cheek gaps and the upper rear overhang needed a clearer silhouette. Closed doors lacked an underside view. The coordinator changed the opening profiles and rear separation in r03, added underside views and conformed the closed panels to the body in r04.

## P1-r04 · PASS

James independently confirmed both sides, all ten groups and the corrected shapes across 16 captures. [Review and deferred refinements](evidence/P1-r04/review.md).

## Phase 2 · 16 December 2026

- r01 · Coordinator rejected a broad erroneous triangular material assignment on one wing and corrected the mirrored face selection.
- [r02 · HOLD](evidence/P2-r02/review.md) · Beauvoir flagged edge visibility, cockpit depth and cheek shape.
- [r03 · PASS](evidence/P2-r03/review.md) · Beauvoir accepted the retest including the corrected contact view. Carry simplified dark openings and blocky cockpit masses into P3.

## Phase 3 · 16 December 2026

Pascal (Terra) held [r03](evidence/P3-r03/review.md) for the cheek transitions, landing gear and surface detail. Coordinator revised the shoulder returns, framing, gear, door faces and panel breaks. Pascal passed [r04](evidence/P3-r04/review.md) after retest. Close-view refinements remain on the visual backlog.

**Follow-up evidence.** The [r12 report](evidence/P3-r12/review.md) covers the subsequent shoulder study, including the criticism of [r11](evidence/P3-r11/review.md). The [P4 preparation record](evidence/P4-prep-r02/review.md) names r12 as its parent. The registered P3 approval remains r04.

## Phase 4 · 16 December 2026

- The coordinator tested the new lower shell, independently moving doors, supports and glazing. In r01 both main tyres showed through the closed panels. The intermediate trials corrected this, the exposed trim contacts and the wing and fin returns. No intermediate trial was accepted.
- [P4-r07 · HOLD](evidence/P4-r07/review.md) · [Direct stills](history/index.html#P4-r07-views) · Pascal reviewed all 16 IDs. Both sides had dark, apparently empty well openings between poses. This was a major visual finding despite the recorded surface checks. The coordinator stopped the presentation render and branched the correction directly from the saved r07.
- [P4-r08 · PASS](evidence/P4-r08/review.md) · Pascal independently checked both sets of wings, cheeks, main gear and doors and reviewed all 16 IDs. The new cavity backgrounds and rim separation resolve the major issue. The angular root tip, edge seams, silhouette differences and simplified layered doors remain minor art concerns. Kant checked the photo matches. The glass captures affected by a render-batch fault were replaced from the unmodified r08 file. This is approval of the provisional visual study only. No claim of measured travel, door sequence, real timing, runtime readiness or independent movie review.

## P4 reopened · 17 December 2026

**P4-r08 HOLD following user review.** [Archived acceptance record](evidence/P4-gear-review/archived-r08-review.json) · [Original report and stills](evidence/P4-r08/review.md). The previous acceptance checked plausible concealment and intersections. It did not check longitudinal travel against a stable profile or establish which panels move with the legs. In the saved artwork the nose moves aft, both mains move forward and all door controls are children of the aircraft root. The user disputes the paths, front opening layout and main cover grouping. Reopen the motion gate and require visual evidence for these specific features. Keep earlier captures and all Blender files unchanged.

## P4-r09 · 17 December 2026 · HOLD for visual review

[Review](evidence/P4-r09/review.html) · [Detailed findings](evidence/P4-r09/review.md) · [Reference log](../References/Gear-17/README.md) · [Checks](evidence/P4-r09/gear-checks.json)

- The coordinator branched the saved r08 file and integrated the gear correction in an isolated Blender process. r09 SHA-256 is `144f12f8f794bdddd9aad1129a62747e421f736971a68ae7850773e9cc9c4298`. The source hash is unchanged.
- Kant found clear changes of wheel exposure and the limitations of inferring exact paths from panning views. The aft component and precise cover layout remain art choices.
- Pascal saw the requested net directions, two visible nose fields and leg-following main covers in the saved candidate. He flagged dark openings near 304, broad plate faces, crowding at the nose and incomplete matching angles. The follow-up added paired main and nose close-ups. Pascal saw the openings narrow to seams by 312 and closed surfaces at 316 and 337, with no obvious side mismatch. Uneven seams and occluded clearances remain open.
- The half-frame retest compared fixed and moving surfaces in the same aircraft frame. No selected intersections were reported. This supports review of the artwork only. This targeted recheck leaves the full P4 gate on hold.

## P4-r10 · 17 December 2026 · PASS after replacing obstructed views

[Review, limitations and evidence](evidence/P4-r10/review.md). Pascal held the first set on foreground obstruction, then checked contact_193–217 and contact_577–601, plus the steering set, on the same file. Both main plates and their closure seams are simplified. Intermediate openings, occlusion and unmeasured rear size remain visible limitations. The user endorsed the r09 nose only.

## P5-r02 · 17 December 2026 · PASS for the visual exterior

[Visual findings](evidence/P5-r02/review.md) · [Comparison page](evidence/P5-r02/review.html) · [File checks](evidence/P5-r02/reopen.json).

- **P5-r01 packaging** · The first painted branch had three fully local meshes with old Blender append-origin paths to P4-prep-r02. There were no linked libraries. The offline check flagged them. No acceptance was recorded for this intermediate branch. Its partial render set is retained for provenance.
- **P5-r02 acceptance** · Local copies removed the three obsolete references, preserving mesh and UV fingerprints. The root file and production snapshot reopen with eight packed artwork streams and no unpacked paths. Pascal (Terra) independently reviewed all 18 required IDs in the actual painted package. No blocker or major at the agreed viewing distance. His verdict covers the visual model only.
- **Minor, both sides** · Root points and intake lips remain sharp or heavy, cover profiles and closing seams are simplified, and the smallest markings still need final-size in-game review if runtime work is commissioned. Kant's photographic comparison also flags the lower canopy surround and the regular, high-contrast grille. The first close lower cameras crop a tyre at the extended endpoint. Use the wider pathL and pathR series for full-wheel comparisons.
- **Open** · Exact rear tyre scale, centre height relative to the body, the appearance of hidden surfaces and real timing cannot be resolved from the available images. No claim of measured fidelity, functional operation, UV packing suitable for a runtime bake or export acceptance.

## P5 extension · 17 December 2026

[Archived P5-r02 review entry](exterior/previous-P5.json) · [Original record](evidence/P5-r02/review.md). P5-r02 remains accepted for its original scope. The widened review covers the same groups plus visible tank artwork toggled on and off. Inspect the actual branch before promoting it. The user excluded the pilot and export.

## P5-r03 · First integrated exterior · HOLD

17 December 2026. Pascal inspected all 19 groups and both sides. The two tank joins looked like broad vertical plates at taxi distance. [Review with evidence](evidence/P5-r03/review.md). Both lip creases and some moving seams remain minor. The follow-up branches only the linked join, retaining every original clean shape and pose.

## P5-r04 · 17 December 2026 · PASS for the visual exterior

[Evidence](evidence/P5-r04/review.md) · [Photographs and poses](evidence/P5-r04/review.html) · [Correction](evidence/P5-r04/review.html#tank) · [Image checks](evidence/P5-r04/comparison.json).

Pascal independently accepted the full revision after checking both sides of all paired groups, including the optional artwork. The broad vertical transitions flagged on r03 are resolved. Remaining minor issues are the lower return crease on each inlet, simplified cover seams and the fairly straight near-side tank blend. The shoulder slot is weak in some lighting, and the forward sill is displaced in the V08 fit. Main-wheel size, stance, motion travel, timing and precise configuration remain provisional. Test status and numerical checks do not establish exact visual fidelity. The packed working file reopened and all earlier snapshots remain intact.

## 17 December 2026 · P5-r04 consolidation check

Coordinator verification of the same reviewed artwork. The [working aircraft](../Tejas-Mk1.blend) is the only standalone Blender file. Its SHA-256 still matches the [study](evidence/P5-r04/study.json) and frozen P5-r04 in the [archive](history/index.html#P5-r04). The archive passed its CRC check and all 67 model members matched their original SHA-256 values before removal of the standalone copies. A second check after cleanup confirmed all members and 2,940 unchanged reference and evidence files. The archive includes the earlier text and links for the relinked reviews.

Blender 5.1.1 reopened the root file in a separate background process after cleanup. The [reopen check](exterior/reopen.py) compared the working file and its archived parent with the recorded hashes, checked both tank states and reproduced the [existing report](evidence/P5-r04/reopen.json). The [214-image comparison](evidence/P5-r04/comparison.json) also reproduced the existing result. No geometry, motion, paint, review verdict or pass number changed.

## How to record subsequent reviews

Append revision, pass, author, reviewer, verdict, required IDs, independent left and right observations, evidence folder, comparison keys, unresolved issues by severity, correction owner and retest outcome. Write actual findings in the revision report. Keep HOLD and UNVERIFIED out of the accepted reviews list.
