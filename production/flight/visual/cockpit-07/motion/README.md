# V80 motion review

Run from the repository root with the existing Python environment, NumPy, Pillow,
FFmpeg, ffprobe, Node and Lua. Both commands are read-only.

```sh
.venv/bin/python -B production/flight/visual/cockpit-07/motion/motion_pixels.py
.venv/bin/python -B production/flight/visual/cockpit-07/motion/test_motion.py
```

The first command prints JSON and exits nonzero on a failed check. It runs the
local Lua sweep via `live3d/scrub.mjs` and decodes the archived Phase 4
`mac-live-04/motion.mp4`. An optional movie argument accepts another recording
with the same four cameras, crop, lighting, frame order and encoding settings.
The recorded movie digest identifies the exact file tested. The source ID is
checked against the V80 and Phase 4 records. A replacement movie needs its own
source provenance.

- Compare four separate trailing-edge strips against the pitch endpoint stills.
  Check direction, correlation with the Lua sweep, sudden changes and return.
  Follow the dark fin edge independently.
- Compare each brake's visible dark area at seven matching fractions. Opening
  and closing take different numbers of preview frames.
- Check canopy, main gear and nose bay against five matched stills each,
  compare every outbound frame with its return, and check for pauses in
  visibly moving stretches. The last two main-gear views are too similar
  to distinguish reliably. The nose bay supplies a separate late-motion check.

The thresholds allow for image compression in this framing. Scores describe
pixels only. They do not measure hinge angles, timing on a real aircraft,
clearances, or whether the current Blender rig still renders these frames.
The tests inject nine faults into measured traces in memory. No gate is advanced.
