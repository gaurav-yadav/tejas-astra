# Phase 7 · Phone review

[Research and references](RESEARCH.md) · [Reproduce the studies](../../flight/visual/cockpit-07/README.md) · [Phase 6](../cockpit-06/README.md)

## Daylight · Lower controls

Tap either image to inspect the fluting, red moulding and metal rings. The white index marks stay clear. The change is subtle in this light. Both views use the same camera and light on a checked copy of V80.

**Revised**

[![Revised dials in sunlight](controls/index.sun.jpg)](controls/index.sun.jpg)

**Previous finish**

[![Previous dials in sunlight](before/index.sun.jpg)](before/index.sun.jpg)

[Capture comparison](controls/captures.json) · [Original captures](before/captures.json)

## Work outside the pilot view

- The [distance trial](distance.json) temporarily hid 16 small cockpit meshes. The evaluated scene fell from 1,069,023 to 681,427 triangles and returned to its starting count after restoration. Canopy visibility and actual simulator performance still need review.
- The [material inventory](materials.json) found 96 of 140 visible cockpit surfaces without UV layers. Materials using solid colours may need none. Review texture needs before assigning UV work.
- The [motion check](../../flight/visual/cockpit-07/motion/README.md) compared the archived 193-frame sequence with the Lua sweep. [Recorded results](../../flight/visual/cockpit-07/motion/results.json) cover visible movement. The main gear alone is ambiguous late in travel. The nose bay provides another view.
- The [Windows preflight](../../flight/visual/cockpit-07/handoff/README.md) checks the local baseline and identifies missing evidence. The viewer, simulator, reload and distance views and runtime log are outstanding.

These are Mac studies. The exterior registry and V80 master are unchanged.
