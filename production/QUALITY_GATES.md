# Whole-aircraft acceptance

[Production plan](MASTER_PLAN.md) · [Progress](PROGRESS.md) · [Registry](COMPONENT_REGISTRY.json) · [Review history](QA_REPORT.md)

**Current application.** P5-r04 passed the exterior review. Keep [V80](../Tejas-Mk1.blend) as the pinned control. The [current Blender artwork](MASTER_PLAN.md) and the [Windows player package](flight/windows/phase7/README.md) have separate evidence. P6 remains open across all 21 required groups. Its two additional groups cover profiled LODs and viewer/simulator acceptance. A [first-flight demonstration](flight/FIRST_FLIGHT.md) tests playability separately. Neither a cockpit mock-up nor a successful circuit satisfies P6 by itself.

The percentages describe artistic intent. They do not measure accuracy. The registry defines the required groups from their first pass onward. Count a group only when **all** its named parts and sides are present at the required fidelity. Optional items never hide gaps in baseline coverage. If scope expands, add the new group to the registry before work begins.

| Gate | Target | Minimum evidence and stop rule |
|---|---|---|
| P1 · Blockout | 20% | Clean airborne and parked proxies. Side, opposite side, top, front, rear and front-quarter silhouettes. All major masses, openings and gear represented. No small detail. |
| P2 · Primary | 40% | Same views plus underside and grazing light. Continuous highlights, sound joins, cockpit depth and credible stance. Hold unresolved shapes as provisional. |
| P3 · Secondary | 60% | Close and reduced-size comparisons, neutral clay and wire overview. No unintended holes or disruptive shading. Real silhouette changes take priority over marks. |
| P4 · Motion | 70% | Supported static endpoints, proposed motion clearly labelled, review at five fractions for approved clips. No clipping, moving decals left behind or invented timing passed off as evidence. |
| P5 · Complete exterior | 80% | All required areas finished together. Daylight and shaded views, both sides, glass, national markings and contact. No visible proxies. Stop here for the visual objective unless more is requested. |
| P6 · Runtime | 85% | Measured performance, LOD transitions, verified export host, viewer and actual DCS reload with the agreed build. Mac-only authoring cannot satisfy this gate. |
| P7 · Selective polish | 95%+ | Optional. Fix approved high-impact backlog entries only. Repeat affected comparisons and preserve previous acceptance. |

## Recording a pass

Only the coordinator edits `COMPONENT_REGISTRY.json`. Keep `reviews` in ascending order from 1. The active pass is the first one without a passing review. `work` maps active IDs to `started`, `ready` or `blocked`; an omitted ID is pending. Recheck earlier groups at each new pass. The checker validates records and paths. It cannot judge a screenshot or enforce roles.

For an integrated candidate, keep matching captures under `production/evidence/<revision>/`. Document the views, tested states and actual independent findings in a Markdown report in that directory. Include an explicit list of reviewed IDs. Log unresolved issues in QA_REPORT.md. A missing required view, failed check, blocker or major means HOLD. No captures means UNVERIFIED. Every PASS requires a different reviewer from the author.

For a passing review only, append an object containing `pass` (integer), `revision` (unique simple name), `author`, `reviewer`, `verdict` equal to `PASS`, `ids` (exact required set), `report` (local Markdown filename) and `captures` (object mapping the checker's view keys to distinct PNG or JPEG filenames). Include extra views as needed. Paths are relative to that revision's evidence folder. P6 also needs a local `runtime_log` filename. Clear `work` when the pass is recorded. Run the checker again. A failed or missing check never constitutes approval. Preserve previous evidence when replacing a rejected candidate.

For P1 capture both looks from both sides, top, front, rear and front quarter. Use the six view keys printed by the checker for the clean look and the same keys with a `parked_` prefix for the ground look. For P2 retain the basic views plus the underside, grazing-light and parked checks. For every pass include `sides` with keys `left` and `right`, each listing the independently inspected paired IDs `wings`, `cheeks`, `maingear` and `doors`. Record visible discrepancies per side in the report. A shared mirror modifier is insufficient evidence.

An accepted pass can be reopened by archiving its entry and later entries in the QA log, removing those entries from the active review list and rechecking affected IDs. Record why in the [decision log](DECISIONS.md). Never silently drop required IDs to make a gate green.
