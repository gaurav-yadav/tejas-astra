# One cockpit, two working views

[Phone review](README.md) · [Build and test](../../flight/visual/cockpit-07/README.md) · [Pilot manifest](Pilot07.json) · [Seat test](Pilot07-seat.json)

The approved finish is frozen at `6f1636a3`. The small pilot file is for isolated inspection. Use the [complete saved aircraft](ASSEMBLY.md) to check sight lines, lighting, reflections and seams.

**Installed in the full aircraft**

[![Installed cockpit](installed/pilot.day.jpg)](installed/pilot.day.jpg)

**Cockpit alone**

[![Cockpit without surrounding scenery](separate/pilot.day.jpg)](separate/pilot.day.jpg)

The surroundings become pale when the review background disappears. The extra light is most apparent by the two standby displays. **Separate cockpit with review scenery restored**

[![Cockpit with temporary scenery](scenic/pilot.day.jpg)](scenic/pilot.day.jpg)

Restoring eight backdrop meshes and the studio sweep in memory brought mean absolute RGB difference from 8.219 to 0.164 on a 0–255 scale compared with the installed view. At a threshold of 10 or more in any channel, 228,230 pixels differed without scenery and 4,583 with it. This threshold only describes the image data. The [MFD](scenic/screen.noon.jpg) also became closer. The [throttle](scenic/power.shade.jpg) changed very little. The [capture record](scenic/captures.json) preserves these comparisons.

| View | Installed | Separate |
| --- | --- | --- |
| Keypad | [Installed](installed/closeup.noon.jpg) | [Separate](separate/closeup.noon.jpg) |
| MFD | [Installed](installed/screen.noon.jpg) | [Separate](separate/screen.noon.jpg) |
| Pilot | [Installed](installed/pilot.day.jpg) | [Separate](separate/pilot.day.jpg) |
| Night | [Installed](installed/panel.night.jpg) | [Separate](separate/panel.night.jpg) |
| Centre stack | [Installed](installed/vertical.noon.jpg) | [Separate](separate/vertical.noon.jpg) |
| Stick | [Installed](installed/grip.sun.jpg) | [Separate](separate/grip.sun.jpg) |
| Throttle | [Installed](installed/power.shade.jpg) | [Separate](separate/power.shade.jpg) |

The [installed](installed/captures.json) and [separate](separate/captures.json) images share Blender 5.1.1, Metal, 64 samples, camera settings and light placements. Surrounding geometry differs by design. Each image is a static lighting study. The instrument pages are synthetic.

## What can run independently

| Work | Start with | Recheck together |
| --- | --- | --- |
| Panel and cabin art | 22.4 MB pilot study | Full 90.3 MB source copy with appearance scripts |
| Display artwork | Synthetic image packets and test fixtures | [Full-aircraft placement](ASSEMBLY.md#six-screens-in-the-complete-aircraft) checked in the background. Review upper glass, screen edges and HUD in the running application. |
| Stick, throttle and indicators | Seated Blender test | Input hardware and running simulator |
| Inputs, systems, displays, motion | [Four concurrent test groups](../../flight/visual/cockpit-07/lanes/README.md) | Browser and Lua integration |
| Exterior visibility | [Matched exterior views](../mac-distance-07/README.md) · [Original visibility list](distance.json) | Keep full controls. A runtime transition needs new evidence |
| Playback and Windows review | [Archived motion](../../flight/visual/cockpit-07/motion/README.md) and [preflight](../../flight/visual/cockpit-07/handoff/README.md) | Fresh captures and Windows runtime evidence |

The saved pilot study keeps 216 cockpit and canopy objects plus the camera, root and canopy controller. After reopening, the checks matched 16 sampled frames, effective material assignments, UV data and 32 packed image digests. Seven Studio image buffers matched the expected [mapped output within tolerance](ASSEMBLY.md#six-screens-in-the-complete-aircraft) across 311,296 pixels in each of three patterns. Six movable grip parts and five indicator windows responded to the isolated tests. This does not verify display placement in the simulator or the live exterior rig.
