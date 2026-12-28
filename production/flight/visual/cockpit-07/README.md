# Phase 7 · Mac visual studies

[Phone gallery](../../../evidence/cockpit-07/README.md) · [Research](../../../evidence/cockpit-07/RESEARCH.md) · [Archived motion regression](motion/README.md) · [Windows preflight](handoff/README.md)

Run from the repository root with the same Blender 5.1.1 environment as Phase 6. Use the [protected source copy instructions](../cockpit-06/README.md). The input must be a separate byte-identical copy of V80 beneath .research. All rendering happens in a separate Blender process. The scripts do not start the interactive studio.

```sh
renderPhaseSeven() {
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec .research/phase5/V80-live.blend --python-exit-code 1 --python production/flight/visual/cockpit-07/study.py -- "$@"
}
views="index.sun test.shade adjust.noon wheel.sun post.warm lower.noon rotary.sun keeper.shade panel.night"
renderPhaseSeven satin before 1896 60 $views
renderPhaseSeven controls controls 1896 60 $views
.venv/bin/python -B production/flight/visual/cockpit-07/review.py before satin - $views
.venv/bin/python -B production/flight/visual/cockpit-07/review.py controls controls before $views
.venv/bin/python -B production/flight/visual/cockpit-07/review.py
```

Use Bash for the example above. The satin recipe reconstructs the Phase 6 lighter wear variant and the yellow-black border. The controls pass adds a day-only finish to fourteen existing H01 materials. [Angle definitions](angles.py) extend the Phase 6 cameras. [Capture checks](review.py) compare matching source, lens and lighting recipes, resolution, seed, engine and samples. Pixel changes indicate a difference, with no implied realism score.
