# Tejas Mk1 · Current state and revision history

[Project guide](../README.md) · [Working aircraft](../Tejas-Mk1.blend) · [P5-r04 viewer](evidence/P5-r04/review.html) · [Independent findings](evidence/P5-r04/review.md) · [Archive](history/index.html#P5-r04)

**17 December 2026 · The user selected P5-r04 as the single working exterior.** The root file is the reviewed aircraft, with a closed canopy, empty seat, fictional LA-5097 paint and the optional tanks off at frame 1. Both the clean and paired appearances use the same scene. The [pose viewer](evidence/P5-r04/review.html#poses) uses r04 renders. The older studio film shows r02.

| Question | Current answer | Evidence |
| --- | --- | --- |
| Which exterior passed? | P5-r04 passed independent visual review across 19 required groups. The user accepted it as the foundation. | [Registry](COMPONENT_REGISTRY.json) · [Reopen check](evidence/P5-r04/reopen.json) · [Motion checks](evidence/P5-r04/gear-checks.json) |
| What still needs proof in DCS? | P6 is open. None of its 21 required groups has runtime acceptance. Viewer, simulator, reload, LOD and performance evidence are outstanding. | [Gate definitions](QUALITY_GATES.md) · [Handoff requirements](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#7--dcs-handoff-and-verification) |
| What is proposed next? | Review a seated cockpit with a complete panel blockout and two instruments using labelled test values. Separately test player control and live indications in DCS on Windows before converting the Tejas. | [Flight roadmap](flight/ROADMAP.md) · [Reuse research](flight/README.md) · [Acceptance checks](flight/FIRST_FLIGHT.md) |

**How to read the numbers.** P1–P7 are exterior production passes. Within a pass, `r` identifies a saved revision. An intermediate study can inform a later build without changing the registered pass. The proposed v0.1–v0.3 versions describe playable features. No seated cockpit, export or simulator work has started.

## What changed on the accepted aircraft

- **Wing, shoulder and body.** Compare [V08](evidence/P5-r04/review.html#v08), [V09](evidence/P5-r04/review.html#v09) and [high rear quarter D](evidence/P5-r04/review.html#event). The upper grille sits on the raised body. The shallow slot below it is separate. The front root turns under the rear of the glass. The rear fixed ledge sits lower and reaches the collar. The exact heights remain visual estimates.
- **Close views.** The [r02 to r04 comparisons](evidence/P5-r04/review.html#changes) cover the nose accents, cheeks, canopy, vacant seat, rear lining, wheel faces and covers. The [tank comparisons](evidence/P5-r04/review.html#tank) isolate the narrower shared transition from r03 to r04. The shell positions stayed fixed.
- **Open questions.** Main hubs read lower than in the [runway view](evidence/P5-r04/review.html#nw) and closer in the [climb](evidence/P5-r04/review.html#pf). The two camera fits do not justify another tyre or overall height change. Preserve the approved nose gear. Revisit the stance with a clearer ground line and both tyre edges. Lesser uncertainties include the lower intake creases, shoulder slot contrast, door seams and upper tank transition.

## How the file reached P5-r04

These entries describe the decision at each stage. The [QA record](QA_REPORT.md) preserves the dated verdicts, including reopened reviews. The [decision log](DECISIONS.md) explains the changes in scope. The [archive index](history/index.html) identifies the exact files.

| Stage | Decision and consequence | Evidence |
| --- | --- | --- |
| P1 · Blockout | After r02 was held, r04 established the airborne and parked silhouettes. | [Checklist](P1_TODO.md) · [r04 review](evidence/P1-r04/review.md) |
| P2 · Primary shapes | r02 needed clearer lips, edges and doors. The user accepted r03 as a blockout. r05 continued the shape study. The height question stayed open because the photographs differ in pose and equipment. | [Checklist](P2_TODO.md) · [r02 hold](evidence/P2-r02/review.md) and [views](evidence/P2-r02/comparison.html) · [r03 review](evidence/P2-r03/review.md) and [views](evidence/P2-r03/comparison.html) · [r05 views](evidence/P2-r05/compare.html) |
| P3 · Secondary forms | After r03 was held, r04 passed the registered secondary review. Close views later exposed a wing-root and body-vent problem. | [r03 hold](evidence/P3-r03/review.md) and [views](evidence/P3-r03/compare.html) · [r04 review](evidence/P3-r04/review.md) and [views](evidence/P3-r04/compare.html) |
| P3 · Shoulder study | r10, r11 and r12 branched from r09. The r12 report describes the r11 criticism. r12 became the basis for motion preparation. | [r09 views](evidence/P3-r09/compare.html) · [r11 views](evidence/P3-r11/compare.html) and [archive note](evidence/P3-r11/review.md) · [r12 review](evidence/P3-r12/review.md) |
| P4 · First motion review | The preparation file was neutral. r07 was held for empty-looking wells. r08 passed initially, then the user caught reversed wheel movement and missing opening and cover relationships. **That approval was reopened.** | [Preparation](evidence/P4-prep-r02/review.md) · [r07 hold](evidence/P4-r07/review.md) and [stills](history/index.html#P4-r07-views) · [original r08 review](evidence/P4-r08/review.md) and [film](evidence/P4-r08/Tejas-P4-r08.mp4) · [archived decision](evidence/P4-gear-review/archived-r08-review.json) |
| P4 · Corrected motion | r09 showed the nose pair moving forward and up through two stepped openings, and the mains aft, inward and up with moving leg plates beside separate body slots. The user approved the front only. r10 reduced the main tyre diameter by about 7.8% and narrowed the plates. Review passed after clearer contact views. | [Gear research](../References/Gear-17/README.md) · [r09 hold](evidence/P4-r09/review.md), [close-ups](evidence/P4-r09/review.html#both) and [film](evidence/P4-r09/Tejas-P4-r09-gear.mp4) · [r10 review](evidence/P4-r10/review.md) |
| P5 · Paint and packaging | r01 was held for packaging. r02 passed the original visual scope with eight packed sheets and a 601-frame study. Its film predates the exterior corrections and optional pair. | [r01 hold](evidence/P5-r01/review.md) · [r02 review](evidence/P5-r02/review.md), [viewer](evidence/P5-r02/review.html) and [studio film](evidence/P5-r02/Tejas-Mk1.mp4) |
| P5 · Extended exterior | r03 integrated the shape and detail corrections plus an optional pair of tanks. The reviewer held it for broad joins. Only the common tank blend changed in r04. Reinspection passed and the user selected this revision. | [Brief](exterior/BUILD_SPEC.md) · [r03 hold](evidence/P5-r03/review.md) · [r04 decision](evidence/P5-r04/review.md) · [checkpoint](history/index.html#P5-r04) |

For future work, follow the [production plan](MASTER_PLAN.md) and [process notes](../PROCESS.md). Keep the root file intact until review of a replacement. Historical checklists and films describe their own revisions.
