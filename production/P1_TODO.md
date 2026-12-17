# Phase 1 · Tejas Mk1 exterior blockout

**Completed checklist · 16 December 2026.** P1-r04 passed independent blockout review. The instructions here describe P1 only.

[P1 review](evidence/P1-r04/review.md) · [P2 checklist](P2_TODO.md) · [Current status](PROGRESS.md) · [Working aircraft](../README.md)

**Goal.** Produce one editable exterior blockout that reads as a single-seat Tejas Mk1 in two static looks. The airborne look has a closed canopy, concealed gear and a clean silhouette. The parked look uses the same exterior and closed canopy with gear down and tyres on the ground. Every required assembly gets a simple proxy before any assembly gets a second detail pass.

## 1. Set the baseline

- [x] Record the approved revision, owner and scene path in [Progress](PROGRESS.md). Once authorized, the coordinator creates the working Blender file and sets the registry phase to `production`.
- [x] Use metres, one aircraft root, a common centre plane and a shared ground reference. Log the provisional envelope and the views used to judge it.
- [x] Select the side, front, upper bank, rear and gear reference frames from the [annotated photo guide](../Tejas-Mk1-photo-guide.html). Read the source register in the [production specification](../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) for variant and perspective limits.

## 2. Block the profile

- [x] **`body`** · Lay in the nose, fuselage, dorsal line and basic underside. Check the profile against V01 and V02.
- [x] **`glass`** · Add the fixed windscreen, single-seat canopy crown and sill as simple shapes. Check the closed profile against B and V07. Use 17 to distinguish the two glazing groups.
- [x] Compare both profiles at the same scale. Adjust the broad masses before building around them.

## 3. Build the wing and cheek volumes

- [x] **`wings`** · Block both delta wings, including the broad root blend, thin outer section and short tip. Check the upper bank against V03 and the underside read against V04.
- [x] **`cheeks`** · Block both opening lips, dark recesses and the gap between each cheek and the body. Check V05 and V06 head-on and in quarter view.
- [x] Check the left and right silhouettes separately. Flag uncertainty where the photographs crop or obscure an edge.

## 4. Complete the rear and silhouette accents

- [x] **`tail`** · Add the single fin, stepped cap and shallow fairing. Check V01 and D.
- [x] **`rear`** · Add the tapered aft body and a recessed metallic rim proxy below the upper fairing. Check V09 and V11.
- [x] **`profile`** · Add only the large asymmetric shapes that change the outline, including the angled projection beside the windscreen. Check A, C and V01.
- [x] Review the assembled clean aircraft as a flat silhouette. Correct the largest mismatch first.

## 5. Create the parked look

- [x] **`nosegear`** · Block the visible support and two front tyres with a gap between them. Check V05 and V06.
- [x] **`maingear`** · Block both main wheel groups and their supports. Check stance from front and rear using C, E and V10.
- [x] **`doors`** · Represent visible door shapes on both sides in the parked look and the closed lower contour in flight. Check C, V06 and 17.
- [x] Confirm tyre contact and pitch in the parked look. Switch back to the clean look and check that gear and open door shapes are concealed.

## 6. Capture and review the complete blockout

- [x] Save one integrated revision with neutral shading. Run `.venv/bin/python -B production/check.py` and cross-check all ten IDs against the [registry](COMPONENT_REGISTRY.json).
- [x] Capture six views of each look using the same naming convention. For airborne use `side`, `opposite`, `top`, `front`, `rear` and `quarter`. For parked use the same names with a `parked_` prefix. Save the 12 captures under `production/evidence/P1-r01/` or the corresponding revision folder.
- [x] Have the independent reviewer compare the captured revision with the photographs. Record views, mismatches and which IDs were inspected. Check both sides of the wings, cheeks, main gear and doors explicitly.
- [x] Fix missing groups and major shape or stance issues first. Recheck the whole aircraft after changes and keep the earlier evidence for comparison.

## 7. Record the outcome

- [x] Record the review in [QA Report](QA_REPORT.md) and the next action in [Progress](PROGRESS.md). If any required proxy, view or independent check is missing, keep Phase 1 open.
- [x] Once accepted under the [quality gates](QUALITY_GATES.md), record the passing revision and run `.venv/bin/python -B production/check.py --gate 1`.
- [x] Stop after the Phase 1 review. Bring major remaining gaps to the user before starting the next pass.

**Later passes** cover surface detail, finished materials and livery, moving assemblies, optional external tanks, LODs and export. Phase 1 review is about complete coverage and a convincing silhouette in both looks.
