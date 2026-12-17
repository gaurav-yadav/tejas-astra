# Tejas Mk1 · Exterior and first-flight plan

**Moving to Windows?** [Start with the DCS handoff](production/flight/WINDOWS.md) for the checkout checks, simulator control case and files kept on the original workstation.

**[Open the working aircraft](Tejas-Mk1.blend)** · [Inspect the current build](production/evidence/P5-r04/review.html) · [Read the review](production/evidence/P5-r04/review.md)

**P5-r04 is the accepted exterior.** On 17 December 2026 the user selected this single-seat aircraft as the one working build. It wears the fictional Indian Air Force identity **LA-5097**. It opens parked with the canopy closed, the seat empty and the optional tanks hidden. The exterior includes a cockpit visible through the glass. A first-person cockpit is still to come.

**Proposed next step.** Review the view from the seat, a complete panel blockout and two instruments driven by labelled test data. On an authorised Windows host, separately check player control and live indications on a test aircraft before converting the Tejas. [v0.1 is the proposed first flight](production/flight/ROADMAP.md). [P6](production/QUALITY_GATES.md) is the separate runtime review. Neither has started.

## Where to look

| If you want to… | Read |
| --- | --- |
| See what was accepted and what is still uncertain | [Progress and revision history](production/PROGRESS.md) · [Process and lessons](PROCESS.md) |
| Compare the Mk1 to photographs | [Numbered photo guide](Tejas-Mk1-photo-guide.html) · [Additional exterior views](References/Exterior-17/README.md) · [Gear references](References/Gear-17/README.md) |
| Understand the visual choices | [Production specification](Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) · [Accessories and motion](Tejas-Mk1-accessories-and-animation.md) · [P5 correction brief](production/exterior/BUILD_SPEC.md) |
| Plan or review a revision | [Production plan](production/MASTER_PLAN.md) · [Quality gates](production/QUALITY_GATES.md) · [Decision log](production/DECISIONS.md) · [QA record](production/QA_REPORT.md) |
| Evaluate the first flyable version | [Build order](production/flight/ROADMAP.md) · [Reuse options](production/flight/README.md) · [Source walkthrough](production/flight/SOURCES.md) · [Acceptance tests](production/flight/FIRST_FLIGHT.md) |

[![P5-r04 parked in the studio, starboard quarter, with the tank option off](production/evidence/P5-r04/new_qR_001.png)](production/evidence/P5-r04/review.html)

## First look

1. Open the root file in Blender. This handoff was reopened in **Blender 5.1.1**. All eight graphic sheets are packed. It needs no linked libraries, reference photos, add-ons or build scripts to display the aircraft.
2. Press **Numpad 0** for the shot camera if you are outside camera view. Scrub the main timeline at 24 fps. **F12** renders the current shot. The text block `START HERE • Tejas Mk1` holds a short guide inside the file.
3. For the paired tanks, expand **01 • Tejas Mk1** in the Outliner and tick the collection checkbox beside **10 | Tank pair**. Untick it to return to the clean aircraft. Both looks share one scene and one rig.
4. For a quick review without Blender, open the [local viewer](production/evidence/P5-r04/review.html) in a browser. Keep it in its evidence folder. The viewer starts with tanks visible. Choose **Clean** to match the opening configuration in Blender. The [pose sequence](production/evidence/P5-r04/review.html#poses) shows this build. The [older studio film](production/evidence/P5-r02/Tejas-Mk1.mp4) shows P5-r02.

| Frame | What to inspect |
| --- | --- |
| 1 / 601 | Parked stance and tyre contact at the beginning and end |
| 73 | Open canopy, rim, vacant seat and rear deck |
| 145 / 169 / 217 | Roll and lamp change, then unloaded stance |
| 241 / 289 / 337 | Gear extended, mid-travel and stowed |
| 349–445 | Moving wing edges and fin |
| 469 / 517 / 565 | Gear returning through the same three poses |

## Where to edit

| In the Outliner | Contents and dependencies |
| --- | --- |
| **01 • Tejas Mk1** | `TJ • Root` carries the aircraft. Group 00 holds the motion controls. Groups 01–05 contain the major shapes and cockpit, 06–08 the gear and lamps, 09 the surface accents and 10 the optional pair. |
| **02 • Studio and viewing camera** | One animated camera, lighting and a render-only floor. Keep them separate from the aircraft. |
| **03 • Construction** | The hidden `SM_TJ_CockpitCut` mesh forms the cockpit opening. Keep it when cleaning the scene. |

The editable meshes use `UV_Base` and a **Base sheet** property. Markings have local paint UVs. Changing the serial requires the **Fin** and **Covers** sheets together so the two door numbers still agree. Paired tank shells, transitions and graphics share mesh data across sides. Check both instances after editing either one.

## Starting the next change

- Read [progress](production/PROGRESS.md) and the [production plan](production/MASTER_PLAN.md). From the project root run `.venv/bin/python -B production/check.py --gate 5` on the original Mac or `py -3 -B production/check.py --gate 5` on Windows. This checks review records and files. It cannot judge the shape or grant approval for the next stage.
- Begin from **the current root file**, keep its digest with the new work and make edits in an isolated copy inside this project. Preserve the master until the integrated result has been reviewed. Older scripts in `production/`, `production/assembly/` and `production/exterior/` describe specific revisions. Running them from scratch can lose later corrections.
- Keep comparisons under a new revision in `production/evidence/`. Review the actual saved result on both sides, with the optional pair off and on. Promote only the approved file to the root. [The process notes](PROCESS.md) explain the checks and how to choose the next problem.

**Open visual question.** The [runway](production/evidence/P5-r04/review.html#nw) and [climb](production/evidence/P5-r04/review.html#pf) fits disagree on main-wheel height. Preserve the approved nose gear. Recheck the main stance with better matched evidence before resizing anything. Lower intake creases, cover seams, the subtle shoulder slot and the upper tank transition are smaller items.

## Handoff and recovery

The [archive index](production/history/index.html#P5-r04) identifies the frozen P5-r04 checkpoint and 35 earlier production files. The same local ZIP holds 31 trials. It stays on the original workstation along with the photographic sources. See the [Windows checkout contents](production/flight/WINDOWS.md#3-what-travels-with-the-project). Leave it closed for normal work. If you need a comparison, [recover one checkpoint](production/history/index.html#recovery) in a separate folder. Source photos, existing renders, review records and authoring code remain in the project.

The [early text draft](Tejas%20Mk1%20DCS%20Visual%20Specification.txt) and [illustrative sketch](Tejas-Mk1-visual-guide.svg) are preserved for context only. Use the production specification and numbered photographs above for visual decisions. Never take dimensions or outlines from the sketch.

The master matched the [recorded study](production/evidence/P5-r04/study.json) and [reopen checks](production/evidence/P5-r04/reopen.json) at handoff. Compare `shasum -a 256 Tejas-Mk1.blend` with the value below to identify that exact file. A later Blender save can change the digest.

```text
c22b597727600a9d73368fd9ebe55ef19679a5386745e100ab890b7847ba04c3
```
