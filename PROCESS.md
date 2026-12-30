# Making the Tejas Mk1 exterior

**Production retrospective · 17 December 2026 · P5-r04**  
[Open the project guide](README.md) · [Inspect the aircraft](production/evidence/P5-r04/review.html) · [Read the independent review](production/evidence/P5-r04/review.md)

The most useful direction on this project was to bring the whole aircraft up together. A convincing canopy could coexist with a wing root that ended in the wrong place, or wheels that disappeared neatly while travelling the wrong way. At the distances we care about, either mistake mattered more than another hour on the seat.

The goal was **roughly 80% finish across the whole approved exterior**. That helped us decide when to move to the next region. Only the saved views and review findings show what worked.

## How the work actually happened

We started with a written visual specification and a numbered guide to real frames. The first builds put the complete outline, cockpit volume and parked stance on screen together. The [blockout review](production/evidence/P1-r04/review.md) and [primary comparisons](production/evidence/P2-r03/comparison.html) exposed problems while they were still cheap to move. Secondary forms, motion and paint followed. Later photo comparisons reopened some of those early decisions.

The most productive change was to make the **last accepted Blender file** the starting point for each correction. In [P3-r12](production/evidence/P3-r12/review.md), three local trials all started from the same r09. It was possible to compare how much shoulder rise was enough without inheriting the previous trial's mistakes. In P5, the packed r02 became r03 and the reviewed correction went directly from r03 to r04. The [final study](production/evidence/P5-r04/study.json) records the immediate parent and its digest.

| Part of the work | How we did it |
| --- | --- |
| Visual decisions | Chose source frames, identified single-seaters, picked corresponding landmarks by eye, compared highlights, read user corrections and decided which visible discrepancies justified changes. |
| Mesh edits | Blender Python in isolated background sessions. Targeted existing loops for the [cheek and shoulder](production/exterior/shoulder.py) and retained the existing wing while [adjusting its level](production/exterior/sweep.py). These were direct mesh edits made through code. |
| Repeatable detail | Small procedural routines produced forms such as [cabin folds](production/exterior/cabin.py), [rear lining](production/exterior/aft.py) and [optional tank shells](production/exterior/tanks.py). Original graphics came from [paint.py](production/assembly/paint.py). Curves and separate meshes remain editable. |
| Assembly and verification | The coordinator integrated the parts, adjusted their joins, set up comparisons and reopened the saved file. A different reviewer judged the resulting images. No mouse modelling or live-scene edits were used for the consolidated exterior. |

A script preserves exactly what we asked it to do. It will also repeat a wrong assumption on both sides with perfect consistency. Three decisions illustrate where the review process earned its time.

## 1. The wing root and vent needed a common reference

| P5-r02 · earlier shoulder | P5-r04 · retained shoulder |
| --- | --- |
| [![Earlier shoulder with a bright oval surround and diagonal inlet edge](production/evidence/P5-r04/old_v08_001.png)](production/evidence/P5-r04/old_v08_001.png) | [![Revised shoulder with the smaller grille, lower recess and straighter inlet edge](production/evidence/P5-r04/new_v08_001.png)](production/evidence/P5-r04/new_v08_001.png) |

The user's observation about the grille changed the question. Where did the wing finish relative to the back of the glass, and which surface carried the opening? The [V08 comparison](production/evidence/P5-r04/review.html#v08) and the [high oblique photograph](References/Exterior-17/D.jpg) separate the oval on the raised body from a long shallow recess below. A stronger painted oval alone would have reinforced the wrong reading. The shoulder, lip, sill and recess needed to agree in the same view. The images above show accumulated changes between two finished builds.

The aft junction needed a different landmark. The painted stripe and its shadow were ambiguous. In [V09](production/evidence/P5-r04/review.html#v09) the **metal rim** gave a clearer reference. The fixed ledge sat high and stopped short. The first lowering improved the side but made a bend visible head-on. Spreading the change across the wing kept the ledge at the collar and restored a smoother [front outline](production/evidence/P5-r04/new_front_001.png). The moving edges followed the new rest surface.

**Keep this test.** Judge the change in the view that suggested it, then try to disprove it from another angle. Inspect [port](production/evidence/P5-r04/grazingL_337.png) and [starboard](production/evidence/P5-r04/grazingR_337.png) under grazing light. The lower crease on each inlet and the faint slot still deserve scrutiny.

## 2. A closed gear bay hid a wrong animation

| P4-r08 · rejected travel at frame 289 | P4-r09 · corrected travel at the same frame |
| --- | --- |
| [![Original wheels moving toward each other](production/evidence/P4-r09/before/side_289.png)](production/evidence/P4-r09/before/side_289.png) | [![Corrected nose and main wheel positions](production/evidence/P4-r09/after/side_289.png)](production/evidence/P4-r09/after/side_289.png) |

We missed the direction of travel. The wheels cleared the visible skin at the end and the review passed r08. The user caught the reversal. A [fixed side camera](production/evidence/P4-r09/review.html#compare) made it obvious once the hubs were tracked relative to the aircraft. A rear view separated inward travel from apparent sideways movement as the camera turned.

In the retained visual study the nose pair goes forward and up. The mains move aft, inward and up. Two stepped openings read beneath the nose. Each marked main cover follows its leg beside a separate body slot. The [gear evidence](References/Gear-17/README.md) distinguishes what the footage shows from the user's direction and the proposed hidden path. Exact travel, timing and unseen contours remain estimates.

**Keep this test.** First name what moves, what carries it and which silhouette it should cross. Watch the [current poses](production/evidence/P5-r04/review.html#poses) in both directions, including intermediate frames 304 and 312 for the narrowing gap. Check the digits on both covers. For stance, show the floor and all visible contact points. A blocked camera caused a separate [P4-r10 review hold](production/evidence/P4-r10/review.md) that a clear view resolved without changing the model.

## 3. The tank join passed the checks and failed the picture

| P5-r03 · held | P5-r04 · accepted |
| --- | --- |
| [![Long flat dark face above the tank](production/evidence/P5-r03/opt_tankClose_241.png)](production/evidence/P5-r03/opt_tankClose_241.png) | [![Shorter tapered transition above the same tank](production/evidence/P5-r04/opt_tankClose_241.png)](production/evidence/P5-r04/opt_tankClose_241.png) |

The [r03 reviewer](production/evidence/P5-r03/review.md) saw a broad slab above each tank in the front and quarter views. The contact checks passed. They could establish that the surfaces met, while the objection was how much of the silhouette the joins occupied. We stopped the film work and [changed the single shared transition mesh](production/exterior/correct.py). Both shells and their positions stayed fixed. The [front-quarter comparison](production/evidence/P5-r04/review.html#tank) is the best way to judge that correction. The close view still shows a fairly straight upper edge.

We also compared all 151 clean renders against r03. Ninety-five matched exactly, and the [remaining 56](production/evidence/P5-r04/colour-deltas.json) differed by at most one level per 8-bit channel. That was useful evidence that the clean aircraft stayed visually stable. The reviewer still needed to inspect the 29 views with the pair fitted to decide whether the correction worked.

**Keep this test.** Define what must stay fixed before modifying a shared part. Recheck the version with that part visible and the version that omits it. Reserve expensive presentation renders until the major visual objections are closed.

## Handling measurements and contradictory evidence

The [production specification](Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) records the HAL family envelope. The [saved artwork measurements](production/evidence/P5-r04/review.md) use explicitly chosen endpoints. Treat the two columns separately.

| Dimension | Published family figure recorded in the project | P5-r04 artwork in Blender units |
| --- | --- | --- |
| Length | 13.2 m | 13.180 from opaque nose to rim, about 13.459 with fine extensions |
| Span | 8.2 m | 8.200 between wing meshes, 8.212 including end curves |
| Height | 4.4 m | 4.314 from parked tyre contact to the top. The fin reaches 4.400 relative to a root with the tyres at 0.086. |

The published endpoints, gear loading and stance are uncertain. Stretching the aircraft to force the last column to match the first would move several already plausible landmarks. For the wheel check we fitted the nose and rim and left the hub free to disagree. The [runway view](production/evidence/P5-r04/review.html#nw) puts our hubs lower than the photo. The [climb view](production/evidence/P5-r04/review.html#pf) comes closer. Neither settles the tyre size alone.

Use the [numbered guide](Tejas-Mk1-photo-guide.html) and [source credits](References/Exterior-17/README.md) to identify repeated footage, variants and viewing conditions. Views of the same event share evidence. The longer two-seat canopy in the formation photo is a poor guide for this cockpit. In V08 the forward sill missed the photo pick by roughly 55 horizontal pixels on a 1,010-pixel grid. Record a miss like that and leave the source image intact. A precise-looking overlay can still have the wrong perspective.

## How to run another exterior change

1. **Pick a visible decision.** Start with a complete aircraft at normal viewing size. Choose up to three changes that matter in a ramp, flyby or chase view. If only an extreme close-up shows the problem, give the larger shapes priority.
2. **Write the brief before editing.** Give each change a reference, a landmark, an uncertainty, a protected feature and a view that would make us reject it. The [exterior brief](production/exterior/BUILD_SPEC.md) is a worked example. An uncertain feature can stay provisional.
3. **Split independent work.** Use an economical agent for source selection or one isolated part. In the last pass Fermat supplied cabin folds and Kant supplied tank artwork. The coordinator owned the existing surfaces, shared joins and integration. Pascal reviewed the integrated result. Two artists changing the same shoulder would have made comparison and ownership much harder.
4. **Make a small comparison first.** Make an isolated copy of the [current verified art parent](production/MASTER_PLAN.md). Keep the root V80 control intact. Use matching lens, framing, lighting and pose for before and after. Check side, top, front, both quarters and the underside where relevant. Add a grazing pass for highlights. Do a reduced-size check before spending time on fine markings.
5. **Verify the saved result.** Reopen it in a separate background process. Check dependencies, artwork, hierarchy, optional states and any affected poses. Give the reviewer the actual saved revision, the matched views and the protected features. A blocked view needs a better capture. A wrong silhouette needs a geometry change.
6. **Keep one working file.** Record what changed, how it was made, remaining uncertainty and the reviewer’s decision. Promote the reviewed bytes only after checking that the original master has not changed under the work. Retire temporary copies and retain the evidence. The [revision index](production/history/index.html#P5-r04) preserves the handoff.

### Backlog · Recheck the main stance when better evidence arrives

This question was deferred during the exterior pass. See [progress](production/PROGRESS.md) for subsequent cockpit work and the current findings. Revisit the stance only with stronger photographs.

**Question** — Is the apparent rear stance error caused by wheel diameter, hub position, ground attitude or the camera fit?

**Protect** — The approved nose group, wing outline, overall scale and existing parked contact. P4-r10 already reduced the main tyre diameter by about 7.8% relative to r09. That was an art adjustment and gives no basis for repeating the reduction.

**Evidence to seek** — A near-side single-seat Mk1 with the full nose, rim, ground line and both visible tyre edges, plus an independent front or rear quarter. Compare projected hub and tyre outline separately. Take a first look within 20 minutes. If the views still disagree, leave the stance unchanged and record the uncertainty.

[Current master and controls](README.md) · [Decision log](production/DECISIONS.md) · [Review history](production/QA_REPORT.md) · [Production rules](production/MASTER_PLAN.md)
