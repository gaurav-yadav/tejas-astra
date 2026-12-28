# Phase 7 · Approved cockpit

[Build the complete aircraft preview](ASSEMBLY.md) · [Six aircraft views](ASSEMBLY.md#six-aircraft-views) · [Verification record](assembly.json) · [Windows start](../../../WINDOWS_START.md)

The selected finish is frozen at `6f1636a3`. The root V80 file stays unchanged. Use the optional full copy to see the finish on the aircraft.

[Research and references](RESEARCH.md) · [Reproduce the studies](../../flight/visual/cockpit-07/README.md) · [Phase 6](../cockpit-06/README.md)

## Full-size daylight review

**[Keypad](firstLight/closeup.noon.jpg) · [Left MFD](firstLight/screen.noon.jpg) · [Centre stack](firstLight/vertical.noon.jpg) · [Night](controls/panel.night.jpg)**

[![Centre stack in daylight](firstLight/vertical.noon.jpg)](firstLight/vertical.noon.jpg)

These [3,024-pixel studies](firstLight/captures.json) retain the selected yellow and black warnings and the lighter keypad scratches. The switch positions, indicators and screen pages are illustrative.

## Daylight · Lower controls

Tap either image to inspect the fluting, red moulding and metal rings. The white index marks stay clear. The change is subtle in this light. Both views use the same camera and light on a checked copy of V80.

**Revised**

[![Revised dials in sunlight](controls/index.sun.jpg)](controls/index.sun.jpg)

**Previous finish**

[![Previous dials in sunlight](before/index.sun.jpg)](before/index.sun.jpg)

[Capture comparison](controls/captures.json) · [Original captures](before/captures.json)

### Additional matched views

| View | Previous | Revised |
| --- | --- | --- |
| Test switches | [Previous](before/test.shade.jpg) | [Revised](controls/test.shade.jpg) |
| Indicator lens | [Previous](before/adjust.noon.jpg) | [Revised](controls/adjust.noon.jpg) |
| MFD wheel | [Previous](before/wheel.sun.jpg) | [Revised](controls/wheel.sun.jpg) |
| Keypad fastener | [Previous](before/post.warm.jpg) | [Revised](controls/post.warm.jpg) |
| Lower row | [Previous](before/lower.noon.jpg) | [Revised](controls/lower.noon.jpg) |
| Rotary controls | [Previous](before/rotary.sun.jpg) | [Revised](controls/rotary.sun.jpg) |
| Retaining screw | [Previous](before/keeper.shade.jpg) | [Revised](controls/keeper.shade.jpg) |
| Night panel | [Previous](before/panel.night.jpg) | [Revised](controls/panel.night.jpg) |

The night panel matched pixel for pixel. On the daytime controls the change is easiest to see at the rings and hand-contact edges. The stronger scratches on the numbered buttons already existed in the previous finish.

## Separate cockpit

[Open the split comparison and test record](SPLIT.md). The pilot file reopens independently. It retains the display attachments and grip movement. The wider view still depends on its surroundings.

## Work outside the pilot view

- The [36-image distance study](../mac-distance-07/README.md) shows why the full controls stay. Hiding [16 meshes](distance.json) left blank key strips visible even through the closed canopy. The evaluated scene fell from 1,069,023 to 681,427 triangles and returned to its starting count in every trial. Runtime performance and LOD transitions remain open.
- Use the [face assignments, UVs and packed images](mapping/README.md) for conversion planning. The [initial material inventory](materials.json) predates the correction to named UV tracking. Both counts show that 96 of the 140 dedicated cockpit surfaces have no UV layer. Solid colours may need none.
- The [motion check](../../flight/visual/cockpit-07/motion/README.md) compares 193 Lua samples with four views. Use the [rechecked playback](../mac-live-04/recheck/README.md). The [original results](../../flight/visual/cockpit-07/motion/results.json) cover movement and predate the check for local dark areas. The main gear alone is ambiguous late in travel. The nose bay provides another view.
- The [Windows preflight](../../flight/visual/cockpit-07/handoff/README.md) checks the local baseline and identifies missing evidence. The viewer, simulator, reload and distance views and runtime log are outstanding.

These are Mac studies. The exterior registry and V80 master are unchanged.
