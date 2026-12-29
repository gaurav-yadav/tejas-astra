# Tejas Mk1 · Production desk

**Working baseline.** Match the complete [V84](art/Tejas-Mk1/Tejas-Mk1-V84.blend) to its [manifest](evidence/cockpit-12/manifest.json) before starting new artwork on a separate copy. Keep [V80](../Tejas-Mk1.blend) pinned for the [exterior log](evidence/mk1-exterior/README.md), earlier builders and Windows control case. The [game module](flight/windows/phase7/README.md) is R3. See the [project guide](../README.md), [C12 comparisons](evidence/cockpit-12/README.md) and [archive](history/index.html#mac). The user requested a reviewed change on main at each milestone.

**What the passes mean.** The single-seat exterior passed P5. P6 remains open for runtime evidence, including LODs, reloads, viewer and simulator checks. P7 covers selective polish. The [flight roadmap](flight/ROADMAP.md) proposes a separate series of playable versions starting at v0.1. Neither a plan nor a cockpit preview advances an exterior gate. Follow the [project rules](../AGENTS.md) and work only within the requested scope.

From the project root run `.venv/bin/python -B production/check.py` on the original Mac or `py -3 -B production/check.py` on [Windows](flight/WINDOWS.md). This read-only command shows the next gate and incomplete IDs. Add `--gate 5` to require P5 acceptance or substitute the intended pass number. Exit codes are 0 for success, 1 for a pending gate and 2 for invalid records or arguments. See [progress](PROGRESS.md), [registry](COMPONENT_REGISTRY.json), [gates](QUALITY_GATES.md), [style](STYLE_GUIDE.md), [decisions](DECISIONS.md) and [QA](QA_REPORT.md).

## Three roles, one scene owner

| Project agent | Default | Assignment |
|---|---|---|
| `aircraft_director` | Astra 6.3 High | Coverage, shared visual choices, risk triage and pass recommendations |
| `aircraft_artist` | Sol 6.2 High | Bounded art tasks and isolated deliverables, including materials and movement plans |
| `aircraft_reviewer` | Terra 6.1 High | Local photo comparisons and independent review of integrated captures |

The main session normally performs the director's duties. Only it may integrate into Blender after the user authorizes scene work. A delegated director advises only. Agent instructions are conventions, not technical locks. Custom profiles under `.codex/agents/` configure delegated roles and do not switch the main chat model. If role discovery is unavailable, the coordinator can read the profiles and follow the same workflow. Label solo checks as self-review, never independent approval.

## Operating cycle

1. Check the current request, [progress](PROGRESS.md) and registry. Planning and documentation leave Blender and production state untouched. When the user requests scene work, branch from the verified parent for that revision in an isolated project folder. Read the relevant local skills and specification sections.
2. Identify the requested revision and its applicable gate. Give each active ID a proxy or a documented gap before a second refinement. Work in a maximum of two parallel packets plus the coordinator. A single bounded task needs no extra agent.
3. Issue each packet with **pass, revision, IDs, allowed files, source views, expected result, stop condition and verification**. Never give workers overlapping write paths. A missing write scope means read-only. Use a first sweep of at most 20 minutes per group as a planning target. Park minor issues after one correction cycle.
4. Artist and reviewer can prepare independent work concurrently, for example an isolated appearance plan and a photo evidence audit. The coordinator reconciles results into one revision. Final QA comes after integration, from a reviewer who did not author that revision.
5. Run the checker, inspect actual evidence, record the verdict and reconcile the progress note. Carry major gaps into the next correction cycle in the same pass. Defer minor issues to the polish backlog. No autonomous passage beyond the user’s current scope.

## Prompt examples

- “Use $aircraft-director to compare the P5-r04 runway and climb evidence. Have aircraft_reviewer identify camera and variant limits. No Blender or file edits.”
- “Plan the seated cockpit review against the flight roadmap. Have aircraft_artist identify the visible gaps and aircraft_reviewer audit the reference views. Return a brief only.”
- “Use $aircraft-qa to review the latest integrated revision against the current gate. Return missing evidence and the three highest-impact fixes.”

## Local guidance by task

Use [aircraft-director](../.agents/skills/aircraft-director/SKILL.md) for planning and pass transitions, [reference-analyst](../.agents/skills/reference-analyst/SKILL.md) for evidence gaps and [aircraft-qa](../.agents/skills/aircraft-qa/SKILL.md) for review. Include the handoff fields above in each assignment.

| Pass | Guide | Project reference |
| --- | --- | --- |
| P1–P2 · Silhouette and primary forms | [aircraft-modeler](../.agents/skills/aircraft-modeler/SKILL.md) | [Scale and proportions](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#2--scale-proportions-and-shape-approval) |
| P3 · Secondary forms | [aircraft-detailing](../.agents/skills/aircraft-detailing/SKILL.md) | [Exterior part sheets](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#3--exterior-part-sheets) |
| P4 · Motion | [aircraft-animation](../.agents/skills/aircraft-animation/SKILL.md) | [Accessories and poses](../Tejas-Mk1-accessories-and-animation.md) |
| P5 · Materials and complete exterior | [aircraft-materials](../.agents/skills/aircraft-materials/SKILL.md) | [Surface plan](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#4--surface-colour-and-texture-plan) · [P5 findings](evidence/P5-r04/review.md) |
| P6 · Runtime | [dcs-export](../.agents/skills/dcs-export/SKILL.md) | [LOD trials](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#6--lod-and-performance-trials) · [Handoff and verification](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#7--dcs-handoff-and-verification) |

For P7 use only the guide needed to resolve an approved finding.
