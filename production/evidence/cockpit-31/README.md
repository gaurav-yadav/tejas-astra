# V93 · Complete aircraft and final cockpit fit

[Local cockpit review](review.html) · [Open the full aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V93.blend) · [Windows handoff](../../flight/visual/cockpit-31/WINDOWS.md) · [Source checks](../../flight/visual/cockpit-31/README.md) · [Inventory](manifest.json)

[![V93 at the saved pilot eye with the canopy closed](open.png)](open.png)

**[Original pilot frame](open.png)** · 1920 × 1080, Blender Cycles, frame 1. This is the default view in V93 with the [saved camera and lighting](open.json). The six displays show illustrative readings. The side controls extend past the lower edge. For a wider look at the decks, open the [V92 inspection](../cockpit-29/inspection.html#lap/day/after). V93 keeps the controls, pedals, seat and canopy from those images and closes two small gaps beside the displays.

## Six matched pairs

Look where the dark trim ends against the vertical edge of each display wall. The small white slot in the first four views shows the background under the trim. The last two views show the new ends exposed when the canopy rises. Open either image for its original resolution.

| Left elbow · V92 | V93 |
| --- | --- |
| [![Above the pale rolled end before](before-elbowL.png)](before-elbowL.png) | [![Above the pale rolled end after](after-elbowL.png)](after-elbowL.png) |

| Right elbow · V92 | V93 |
| --- | --- |
| [![At the same corner on the opposite side before](before-elbowR.png)](before-elbowR.png) | [![At the same corner on the opposite side after](after-elbowR.png)](after-elbowR.png) |

| Left post · V92 | V93 |
| --- | --- |
| [![Between the sill and the display wall before](before-postL.png)](before-postL.png) | [![Between the sill and the display wall after](after-postL.png)](after-postL.png) |

| Right post · V92 | V93 |
| --- | --- |
| [![At the mirrored edge before](before-postR.png)](before-postR.png) | [![At the mirrored edge after](after-postR.png)](after-postR.png) |

| Raised canopy · left · V92 | V93 |
| --- | --- |
| [![Follow the short tapered end below the open glass before](before-endL.png)](before-endL.png) | [![Follow the short tapered end below the open glass after](after-endL.png)](after-endL.png) |

| Raised canopy · right · V92 | V93 |
| --- | --- |
| [![Compare the end highlight and stepped joint before](before-endR.png)](before-endR.png) | [![Compare the end highlight and stepped joint after](after-endR.png)](after-endR.png) |

The closed pairs are 600 × 356 crops from matched 1512-pixel-wide renders at frame 1. The open pairs are full 1160 × 753 views at frame 73. Each [pair](captures.json) uses the same camera, lighting, sampling and pose. These are Blender comparisons of the same fictional Mk1. The [Windows R3 captures](../dcs-v80-phase7-r3/README.md) show the earlier simulator build.

## Review decision

**Accepted for visual use in Blender.** Independent inspection of all twelve originals found the slots closed on both sides. With the glass up, the taper catches a narrow highlight. A small step remains where it joins the older lining. The photographs constrain the broad junction, while the exact rubber profile and colour remain provisional.

The [visibility and clearance check](sweep.json) sampled four small windows. In each elbow view 1,073 rays had reached the background. In each post view 77 had. All four counts fell to zero. The trim overlaps the stationary liner and sill by design. Across 248 sampled poses it showed no triangle intersections with the 23 checked moving canopy parts. This covers those poses and sightlines only.

The [full aircraft](manifest.json) retains 118 packed images. Its 519 mesh objects total 1,071,173 triangles before modifiers and 1,175,087 in the evaluated frame 1 scene, including hidden parts. Both counts include 172 new triangles. Neither is a runtime or LOD budget. The [673-frame replay](motion.json) compared the inherited presentation to V80. It preserved 32 actions, 35 bindings and 6,601 keys, including the earlier signed-zero differences. The only added object is the fixed `SM_TJ_In_SillEnds`.

## Studio inspection

Choose **Sills and canopy** in the [Mac cockpit](../../flight/studio/Open%20Tejas%20Cockpit.command). The two new positions complete the 76-camera menu.

| View | Blender | Browser selection |
| --- | --- | --- |
| Left sill end | [Look above the rolled fitting](studio/left-sill-end.webp) | [Left camera](studio/selected-left-sill-end.webp) |
| Right sill end | [Look above the red band](studio/right-sill-end.webp) | [Right camera](studio/selected-right-sill-end.webp) |

[Workbench](studio/workbench.json) records 53 close inspection positions plus a second grip pose. The [selection check](studio/browser.json) covers 46 later camera choices and their matching Blender replies. Workbench uses solid shading with textures. Use the full Cycles pairs for highlights and edge shading.

**Open on Windows** · Conversion on an editable copy, the new seal material, game camera fit, reload, LOD transitions and simulator performance still need verification. Keep the playable V80 Phase 7 R3 installation intact.
