# Tejas Astra production rules

Start with [current work](production/PROGRESS.md) and the [task and skill guide](production/MASTER_PLAN.md#local-guidance-by-task). Confirm whether the request concerns the Blender aircraft, a DCS build, published evidence or an exterior gate. Those have separate baselines and checks.

- Before assigning exterior work, read [the production plan](production/MASTER_PLAN.md) and run `.venv/bin/python -B production/check.py` from the project root on Mac or `py -3 -B production/check.py` on [Windows](production/flight/WINDOWS.md). The registry and review evidence govern progress. The 80% finish is an art target, never a measured score.
- No live Blender access, geometry, animation, asset generation or export until the user requests that phase. Keep work here, with no project uploads, installs, settings changes or external handoffs. Treat references as local evidence. Exclude weapons, weapon hardware and functional engineering.
- Use `$aircraft-director` for planning and pass transitions. The coordinator owns shared files, integration, Git writes and any authorized Blender work. Delegates never touch Blender. Give them [disjoint assignments](production/MASTER_PLAN.md#operating-cycle). Without explicit file ownership they work read-only.
- Cover the complete approved exterior at the current pass before local polish. Independent review must inspect the actual integrated revision. Missing evidence stays open. Project rules take precedence over generic tool, setup and verdict examples in imported guides.
- Prefer the current production specification and supplement to the original draft. Use the numbered photo guide and original frames for visual comparisons, never the illustrative SVG. Label estimates, variants and unknowns.
