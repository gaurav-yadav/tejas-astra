# Tejas Mk1 · Production desk

**Working baseline.** Match the complete [V93](art/Tejas-Mk1/Tejas-Mk1-V93.blend) to its [manifest](evidence/cockpit-31/manifest.json) before starting new artwork on a separate copy. Keep [V80](../Tejas-Mk1.blend) pinned for the [exterior log](evidence/mk1-exterior/README.md), earlier builders and Windows control case. The [game module](flight/windows/phase7/README.md) is V80 Phase 7 R3. See the [project guide](../README.md), [V93 comparisons](evidence/cockpit-31/README.md) and [archive](history/index.html#mac).

**What the passes mean.** The single-seat exterior passed P5. P6 remains open for runtime evidence, including LODs, reloads, viewer and simulator checks. P7 covers selective polish. The [flight roadmap](flight/ROADMAP.md) proposes a separate series of playable versions starting at v0.1. Neither a plan nor a cockpit preview advances an exterior gate. Follow the [project rules](../AGENTS.md) and work only within the requested scope.

From the project root run `.venv/bin/python -B production/check.py` on the original Mac or `py -3 -B production/check.py` on [Windows](flight/WINDOWS.md). This read-only command shows the next gate and incomplete IDs. Add `--gate 5` to require P5 acceptance or substitute the intended pass number. Exit codes are 0 for success, 1 for a pending gate and 2 for invalid records or arguments. See [progress](PROGRESS.md), [registry](COMPONENT_REGISTRY.json), [gates](QUALITY_GATES.md), [style](STYLE_GUIDE.md), [decisions](DECISIONS.md) and [QA](QA_REPORT.md).

## Three roles, one scene owner

| Project agent | Default | Responsibility |
|---|---|---|
| [aircraft_director](../.codex/agents/aircraft_director.toml) | Astra 6.3 High | Advise on scope, dependencies, conflicting evidence and readiness |
| [aircraft_artist](../.codex/agents/aircraft_artist.toml) | Sol 6.2 High | Prepare a visual proposal or code in assigned isolated files |
| [aircraft_reviewer](../.codex/agents/aircraft_reviewer.toml) | Terra 6.1 High | Audit sources or independently inspect the candidate, package or saved runs |

The main session normally directs, resolves conflicts and integrates. Only it handles shared records, Git writes and authorized Blender work. A delegated director advises only. Profiles configure delegates without switching the main chat model. These rules rely on the people and agents following them.

If discovery misses a profile or skill, read its linked file. Give the same bounded assignment to an available delegate and identify who actually reviewed it. If no independent reviewer is available, label any solo check as self-review and leave approval open. Anyone who helped make the candidate is ineligible to approve it.

## Operating cycle

1. **Identify the decision.** Read the current request and relevant [progress entry](PROGRESS.md). Pin the input and protect other revisions. Run the production checker before assigning exterior work. For a whole pass cover every due ID before polishing one area.
2. **Split only independent work.** Use up to two concurrent assignments plus the coordinator. A single bounded task often needs no delegate. Prefer an economical reviewer for source triage or an offline check. An artist can work on a separate, already specified part meanwhile. Resolve material evidence gaps before dependent edits.
3. **Give each assignment a short brief.** Use the fields below. Write paths must be disjoint. Flag missing inputs and continue checks that do not depend on them. Respect the user’s time limit and review stops. Report elapsed wall time for parallel work without adding up agent hours.
4. **Integrate and verify.** Recheck the parent before integration. Freeze the candidate, then have an independent reviewer inspect that version. Recheck affected evidence after a change. Store only project-owned results in Git. Keep local references, private logs and scratch files out.
5. **Close the requested task.** Name the actual changes, evidence, remaining gaps and next decisive check. For an exterior gate follow [the recording rules](QUALITY_GATES.md#recording-a-pass). Other work leaves the registry alone. For authorized milestones inspect the staged diff, describe the change in the commit, integrate the reviewed revision on `main` and verify `origin/main` against the remote tip after pushing.

### Assignment and return

- **Question and target** — Decision, component IDs or scenario, file path and revision. For artwork identify the binary by its manifest or SHA-256. For a log identify the build, mission file and run.
- **Scope** — Read-only by default. Name any allowed output files, protected parts, source views, expected result, checks and stop condition.
- **Return** — Cite the artifact inspected, observed difference and uncertainty. Report changed files and method, tests run and skipped, and the smallest useful fix or retest. Identify each capture's actual revision and view. Inherited images give context only.

## Prompt examples

- “Check the seated view and both sill ends on V93. Identify what the supplied views establish about the side controls. Read-only.”
- “Audit the published figure against its original source and the game setting. Preserve variant and configuration limits.”
- “Check the R3 repository copy and list the runs in the supplied log. Say what remains unknown before a reload test. Keep all logs local.”

## Local guidance by task

Start with [aircraft-director](../.agents/skills/aircraft-director/SKILL.md) for planning or a pass decision. Choose the guide for the actual question. Imported art guides supply techniques only. Follow project review criteria and scope throughout.

| Question | Project skill | Start here |
| --- | --- | --- |
| Which source supports this claim? | [reference-analyst](../.agents/skills/reference-analyst/SKILL.md) | [Photo guide](../Tejas-Mk1-photo-guide.html) · [Published figures, pilot accounts and game settings](../WINDOWS_START.md#flight-research-and-tests) |
| What can the seated pilot see? | [aircraft-cockpit](../.agents/skills/aircraft-cockpit/SKILL.md) | [Integrated cockpit](flight/visual/cockpit-31/README.md) · [Preserve the complete cockpit](flight/visual/cockpit-31/WINDOWS.md#preserve-the-complete-cockpit) |
| What changed in the saved artwork? | [aircraft-qa](../.agents/skills/aircraft-qa/SKILL.md) | [Visual gates](QUALITY_GATES.md) · [Current captures](evidence/cockpit-31/README.md) |
| Does the R3 copy match? What does the log show? | [dcs-evidence](../.agents/skills/dcs-evidence/SKILL.md) | [Package and log checks](flight/windows/LOG_CHECK.md) · [Windows test card](flight/windows/VALIDATION.md) |

| Exterior pass | Project skill | Start here |
| --- | --- | --- |
| P1–P2 · Silhouette and primary forms | [aircraft-modeler](../.agents/skills/aircraft-modeler/SKILL.md) | [Scale and proportions](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#2--scale-proportions-and-shape-approval) |
| P3 · Secondary forms | [aircraft-detailing](../.agents/skills/aircraft-detailing/SKILL.md) | [Exterior part sheets](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#3--exterior-part-sheets) |
| P4 · Motion | [aircraft-animation](../.agents/skills/aircraft-animation/SKILL.md) | [Accessories and poses](../Tejas-Mk1-accessories-and-animation.md) |
| P5 · Materials and complete exterior | [aircraft-materials](../.agents/skills/aircraft-materials/SKILL.md) | [Surface plan](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#4--surface-colour-and-texture-plan) · [P5 findings](evidence/P5-r04/review.md) |
| P6 · Runtime art | [dcs-export](../.agents/skills/dcs-export/SKILL.md) | [LOD trials](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#6--lod-and-performance-trials) · [Handoff and verification](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md#7--dcs-handoff-and-verification) |

For P7 use only the guide needed to resolve an approved finding.

Both Windows Git selections include the profiles and skills. See [flight testing](flight/WINDOWS.md#fresh-checkout) and [V93 artwork](flight/visual/cockpit-31/WINDOWS.md#choose-the-right-checkout) for what each omits. Some links require the [optional images](flight/visual/cockpit-31/WINDOWS.md#optional-review-images), full checkout or original research Mac. A missing local copy cannot support a visual verdict.
