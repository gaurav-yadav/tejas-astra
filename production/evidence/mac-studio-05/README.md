# Phase 5 · Mac studio checkpoint record

[Launcher and verification steps](../../flight/studio/README.md)

## 02h · Cockpit and cameras

The browser drives the live V80 copy. Choose a camera without leaving the browser. The images below are actual local captures from the reviewed revision. The master is protected by the recorded V80 SHA-256 and a separate-file check. Each checkpoint records source digests and the read-only bench check.

| Test | Captures |
| --- | --- |
| Camera and browser layout | [Desktop](02h/camera.jpg) · [Narrow](02h/narrow.jpg) |
| Stick and flight display | [Pilot](02h/Pilot.jpg) · [Panel](02h/Panel.jpg) · [Right roll](02h/Roll.jpg) |
| Power cycle of the three main displays | [Dark](02h/Cold.jpg) · [Restored](02h/Restart.jpg) |
| Exterior framing | [Chase](02h/Chase.jpg) · [Port wing](02h/Port-wing.jpg) · [Starboard wing](02h/Starboard-wing.jpg) · [Exterior](02h/Exterior.jpg) |

Independent visual review passed all 11 captures for this Mac preview. The upper centre square, patterned upper side panels and empty HUD glass remain open. The review covers the displayed images only. No physical controller or DCS session was tested.

The first check caught a visible lag after power-off despite correct texture packets. The revised viewport invalidates the affected mesh and material and refreshes the textures. The screenshot test samples the three main screens after settling. See [pixel checks](02h/pixels.txt).

The [108-minute run](02h/endurance.json) completed 1,296 headless Chrome cycles against the Blender background session. Each cycle changed a camera, applied a key, checked the linked grip, surface and texture, then checked the return. Every 15th cycle exercised the display restart. The [matrix test](02h/matrix.json) compared 5,800 rounds of 15 poses. It preserved the initial digest of each pose and checked every subsequent round against it. The saved logs are summaries, not 87,000 individual frame captures.

A separate review found that an already open second tab could acquire only part of the preview. Studio now reserves all channels for the owning connection. The final HTTP test passed independent tabs, a delayed upload across handover, invalid requests, a new owner and the ordinary preview. The long tests predate the final ownership guard. A short Chrome and Blender integration run passed after that change.
