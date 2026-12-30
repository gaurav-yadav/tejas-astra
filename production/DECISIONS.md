# Tejas Mk1 · Decision log

[Project guide](../README.md) · [Current status and chronology](PROGRESS.md) · [Registry](COMPONENT_REGISTRY.json) · [QA record](QA_REPORT.md)

Read these decisions in date order. Later decisions supersede earlier scope and approval statements. See the [production plan](MASTER_PLAN.md) for the current art parent and Windows control. P5-r04 is the last exterior pass on record. Runtime acceptance is open.

## Original setup · 16 December 2026

| Decision | Reason | Revisit when |
|---|---|---|
| Deliver all P5 exterior groups before polishing small details | The user prioritizes complete coverage at an artistic 80% target | Explicit scope change |
| One coordinating session integrates, delegated roles stay off Blender | One shared scene and connection | Isolated scene workflow is agreed |
| Generic single-seat Mk1, clean default and optional tank study | Separates the subject from specific photographed serials and lower-body occlusions | Different livery or preset requested |
| Defer physical measurements, unknown motion and unverified variants | Reference limits are documented in the specification | Stronger evidence arrives |
| Separate P6 runtime gate | Inspected native exporter requires supported Windows validation | A verified export and target build are available |
| Setup only at this point | The initial request covered the pipeline and team | Superseded by the P1 request below |

Append date, decision, reason, evidence and affected passes when changing the baseline. Never convert a proposed study into verified evidence without a source.

16 December 2026 · The user authorized [P1](P1_TODO.md). The coordinator built an isolated editable Blender file with two linked static scenes. Economical assistants reviewed coverage and visual evidence.

16 December 2026 · The user authorized the [Phase 2 checklist](P2_TODO.md) and execution. Use the written 40% artistic milestone. Keep the P1 generator and file intact. Use separate background builds with provisional surface boundaries, a removable cockpit cutter and neutral review materials. Compare photographed perspectives qualitatively.

16 December 2026 · The [P3-r04 review](evidence/P3-r04/review.md) closed the secondary detail gate. Later shoulder trials used P3-r09 as the common source. The [r12 review](evidence/P3-r12/review.md) records the comparison and the [motion preparation report](evidence/P4-prep-r02/review.md) confirms r12 as its parent.

16 December 2026 · The user requested a time-boxed whole-aircraft pass. [P4-r08](evidence/P4-r08/review.md) succeeds the two neutral prep looks with one editable visual sequence. Keep the clean exterior and provisional movement estimates distinct from the numbered reference photos. Preserve all earlier sources and captures. Replace camera-only well shading during the future material pass. Stop before paint, export or a runtime claim.

17 December 2026 · User review reopened P4 before P5. The r08 saved art sends the front and main wheels toward one another and separates the covers from the leg silhouettes. Archive its former pass intact. Check the projected travel against independent uncut footage, keep uncertain panel boundaries open and defer paint.

17 December 2026 · [P4-r09](evidence/P4-r09/review.md) corrects the reversed wheel paths, gives the nose two stepped openings and parents the visible main plates to their legs. Use projected wheel stations and lower silhouette as visual guides. Treat the aft amount, shared nose passage, slot shape and timing as hypotheses. Independent review confirms the broad direction and both closed endpoints. Hold P4 for the user’s visual decision and preserve r08.

## 17 December 2026 · P4-r10 motion consolidation

The user requested consolidation from r09 and flagged rear size. Retain the approved front, reduce main tyres and taper the covers by photo judgement, preserve ground contact and branch directly. Keep all previous sources and evidence intact. [P4-r10](evidence/P4-r10/review.md) is the consolidated parent for the exterior finish. Presentation objects are separate from the aircraft. Stop before runtime work.

## 17 December 2026 · P5-r02 original exterior handoff

The P5-r02 copy of `Tejas-Mk1.blend` was promoted as the single working file. At that time the identical [P5-r02](history/index.html#P5-r02) snapshot identified the visual revision that passed independent review. Keep production snapshots and comparison images as history. Do not combine their meshes again.

The main wheels are smaller by photographic estimate and the existing front study remains locked. Keep the stance for review because the runway and climb views disagree on apparent hub height. Use the fictional LA-5097 skin with digits 97. Use the [paired photos and poses](evidence/P5-r02/review.html) when deciding whether to revisit stance, the cover edge or the canopy surround. The visual goal ends at P5. P6 requires separate user direction.

## 17 December 2026 · Extend the P5 exterior

The user requested shape corrections and missing visible components together and excluded the pilot and export. Reopen the visual gate to include the optional paired tank study in the review. The clean aircraft remains the default. Preserve P5-r02, its evidence and its [original acceptance](exterior/previous-P5.json). This is a scope extension. The working file stays at the accepted revision until the new file passes independent review. Keep existing animation and check its visible poses. No change to the runtime gate.

## 17 December 2026 · P5-r04 exterior acceptance

The original r02 master remained unchanged until independent review. The coordinator created [r03](evidence/P5-r03/review.md) from that snapshot. An aligned rear crop and the high IAF view supported a local change to the fixed wing ledge and its junction with the collar. The forward shoulder, vent and slot were reconciled together. A trial with a visible bend across the outer wing was discarded. The analyst's uncertainty about the height is retained. There was no global stretch or change to the tyres.

Pascal held r03 on the two tank joins. The [next branch](evidence/P5-r04/review.md) narrowed only the common blend while preserving both shell positions. It passed the focused recheck and the 19-group review on the actual r04 renders. The coordinator promoted a byte-identical copy of that snapshot to the project root after verifying the existing file still matched r02. No runtime or export work is authorized by this record.

## 17 December 2026 · One working build

The user selected P5-r04 as the foundation for future changes and requested cleanup. The root file already matched the reviewed revision and contained the complete aircraft. It was left byte-for-byte intact. The former production copies and isolated trials now share one [local recovery archive](history/index.html#P5-r04). Their review material stays at the original paths. The [project guide](../README.md) and [retrospective](../PROCESS.md) document how to continue. This decision changes storage and navigation only. The P5 verdict and its remaining uncertainties stand.

## 17 December 2026 · Planning the first flyable version

The [research brief](flight/README.md) compares a permitted reference to installed avionics with a small original panel and a separate flight provider. The [roadmap](flight/ROADMAP.md) proposes a local cockpit review and a Windows control case before Tejas conversion. The [test plan](flight/FIRST_FLIGHT.md) defines the evidence needed. No donor, simulator build or integration route has been validated. This is a planning record. P5-r04 remains unchanged and P6 is open.

## 20 December 2026 · Promote r45 to main

The user selected r45 as the milestone. The [r45 root at that point](https://github.com/gaurav-yadav/tejas-astra/blob/7c5f028fcdb93625bd0c1e638cced18bea993146/Tejas-Mk1.blend) was an exact copy of the [reviewed r45 file](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r45/Tejas-Mk1-visual-r45.blend). The cockpit, exterior and visual motion had already been integrated in that file. No resave or geometry merge was needed. The [checkpoint snapshot](https://github.com/gaurav-yadav/tejas-astra/tree/54b56d28126e970ca5aa0c3308176cb81ed074c1) retains every source file and the previous P5-r04 root. Only the working file is tracked as a Blender file on main. The [review history](PROGRESS.md) and [archive](history/index.html#mac) identify what belongs to each revision.

The [r45 review](evidence/mac-visual-r45/review.md) concerns the shroud, its sightline and checks of inherited work. This decision changes the starting file. P6, in-game indications and first flight remain untested. Later intake and deck experiments stay outside the milestone.

## 20 December 2026 · Select the reviewed H01 aircraft

The user approved the [H01 chart revision](https://github.com/gaurav-yadav/tejas-astra/blob/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9/production/evidence/hardware-h01/Tejas-Mk1-hardware-h01.blend) for main. It superseded r45 as the [working model on that date](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend). The control head, six lighting channels, three display surrounds and two exterior detail samples belong to the same packed file. Use the [reopen record](evidence/hardware-h01/reopen.json) to verify the selection and the [visual review](evidence/hardware-h01/QA.md) to check its limits.

The [T01 finish study](evidence/texture-t01/README.md) shares the r45 parent. Its paint options were never applied to H01. [Archived sources](history/index.html#mac) preserve both studies. P5-r04 remains the accepted exterior. Simulator work needs its own evidence.

## 25–29 December 2026 · Use V80 and retain the approved Phase 7 appearance

The [V80 record](evidence/mk1-exterior/log/V80.md) identifies the one packed master. [H01 and V1c](evidence/mk1-exterior/BASE.md) are comparison points. The optional [complete aircraft preview](evidence/cockpit-07/ASSEMBLY.md) reproduces the 28 December cockpit at `6f1636a3` on an isolated copy. Keep the exterior and Studio bound to V80. Stronger wear tests remain outside the selected appearance.

Start [Windows work](../WINDOWS_START.md) on main. Test the stock control first. Keep the separate player, export and first-flight checks open until each has direct evidence. The Mac preview provides no simulator result.

## 30 December 2026 · Separate the V93 artwork and V80 control

Use the [complete V93 aircraft](flight/visual/cockpit-31/README.md) for new art and the [current Studio walkthrough](flight/studio/TOUR.md). This supersedes the earlier Studio instruction. Preserve the root V80 and the [V80 Phase 7 R3](flight/windows/phase7/README.md) player package for comparison. Reviewers identify the source revision of each image. A V92 control view or an R3 screenshot cannot verify a V93 conversion.
