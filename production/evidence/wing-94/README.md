# Tejas Mk1 · Six moving leading-edge slats

[Complete V94 Blender aircraft](../../art/Tejas-Mk1/Tejas-Mk1-V94.blend) · [Motion clip](wing-motion.mp4) · [Local comparison](review.html) · [Windows handoff](../../flight/visual/wing-94/WINDOWS.md) · [Reopen checks](manifest.json)

[![V94 at frame 397, seen from the left wing camera](frames/left-397.jpg)](frames/left-397.jpg)

## See the movement in Blender

Open the aircraft in Blender. It starts in the [pilot view](frames/eye-1.jpg). Select **V94 • Left wing** or **V94 • Right wing** as the scene camera and use **View → Cameras → Active Camera**. The **V94 • Wings** camera shows [the whole aircraft](frames/whole-397.jpg). Use **Review • Eye** to return to the cockpit. The file also contains a **V94 • Moving slats** text block.

| Frame | Leading edge | What else to check |
| --- | --- | --- |
| [1](frames/whole-1.jpg) | Closed | Parked with tanks hidden. Compare the [V93](frames/park-modStrip-V93.jpg) and [V94](frames/park-modStrip-V94.jpg) seams. |
| [349](frames/right-349.jpg) | Closed | Gear retracted. The rear elevons are neutral. |
| [361](frames/right-361.jpg) | Halfway out | The lettering moves with the panels. Inspect the [root](frames/motion-slantCutR-361.jpg) and [tip light](frames/motion-aroundTipR-361.jpg). |
| [373](frames/right-373.jpg) | Extended | Rear elevons down. |
| [397](frames/right-397.jpg) | Extended | Rear elevons neutral. Compare the [fixed lining](frames/modMarks.jpg) with the [far wing](frames/modFar.jpg). |
| [421](frames/right-421.jpg) | Extended | Rear elevons up. The slats hold their earlier pose. |
| [433](frames/right-433.jpg) | Halfway back | Check the [first joint on the left](frames/motion-lapFirstL-433.jpg) and [second joint on the right](frames/motion-lapLastR-433.jpg). |
| [445](frames/right-445.jpg) | Closed again | Compare with 349 in the same camera. |
| [541](frames/modStrip-541.jpg), [601](frames/closedSweptR-601.jpg) | Partial extension | Optional tanks shown for these two renders. The approach and rollout use less travel than the full sweep. |
| 657, 673 | Closed | Final parked return. |

The [silent clip](wing-motion.mp4) uses every frame from 349 through 445 at the original 24 fps, including both endpoints. It was rendered from the saved left camera in [two sessions](../../flight/visual/wing-94/README.md#re-render-the-saved-views) to avoid a transient dark inlet in the first long render. The [local gallery](review.html) lets you drag between versions, inspect both sides and step through travel. Keep the frames folder and movie beside the HTML file.

## Compare the shapes

V93 carried the leading-edge paint and surface breaks on a stationary wing. In V94, three sections on each wing lower together. Their rolled edges, painted skins and end faces move. The metal strip, six recessed details per wing and each tip light stay fixed. No old painted line crosses the open gap.

| Frame 397 | V93 | V94 |
| --- | --- | --- |
| Upper face | [![V93 static leading edge](frames/compare-modStrip-V93.jpg)](frames/compare-modStrip-V93.jpg) | [![V94 extended leading edge](frames/compare-modStrip-V94.jpg)](frames/compare-modStrip-V94.jpg) |
| Head-on | [![V93 front](frames/compare-beamFront-V93.jpg)](frames/compare-beamFront-V93.jpg) | [![V94 front](frames/compare-beamFront-V94.jpg)](frames/compare-beamFront-V94.jpg) |
| Opposite side | [![V93 right](frames/compare-closedSweptR-V93.jpg)](frames/compare-closedSweptR-V93.jpg) | [![V94 right](frames/compare-closedSweptR-V94.jpg)](frames/compare-closedSweptR-V94.jpg) |

The [render record](captures.json) covers 16 matched pairs at 397, four parked pairs at 1, eight five-pose sequences, two views with tanks, two further obliques and 11 stills from the saved cameras. Each pair uses matching camera, lens, lighting, pose, image size and sample count. These stills are JPEG copies of the Blender renders. The record includes the original PNG and review JPEG hashes.

## What the references establish

- **Panel count and roles.** Narayanan and Krishnan’s [DRDO monograph](https://almashines.s3.dualstack.ap-southeast-1.amazonaws.com/assets/formsdata/1683353391_lrmVtr2WAE.pdf#page=178), printed pages 152 and 155, describes three slats and two elevons per wing. The earlier [LCA flight-test paper by Wg Cdr Vikram Singh](https://www.scribd.com/doc/78345390/Approach-to-High-Angle-of-Attack-Testing-of-Light-Combat-Aircraft-LCA-Tejas), §5, describes automatic slat scheduling. The sources are mirrored copies. The Blender poses illustrate independent front and rear movement.
- **Appearance.** The Ministry of Defence [LA-5018 photograph](https://commons.wikimedia.org/wiki/File:HAL_Tejas_%28LA-5018%29_of_Squadron_18_Flying_Bullets.jpg), especially the near wing in the original upload, supports the three sections, exposed strip, dark interruptions and NO STEP marks. Its light and view differ from the renders. The near side is better resolved. The opposite side uses a mirrored interpretation.
- **Motion cues.** [Takeoff at 0:03–0:06](https://www.youtube.com/watch?v=2BkQXDwDsfQ&t=3s) shows the edge from a changing angle. Aviation Wall’s [lower pass at 12:08](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=728s) and [upper pass at 12:51](https://www.youtube.com/watch?v=fZs1dI_lHNo&t=771s) show different faces of the wing across a cut. Foreshortening, bank, lighting and aircraft identity limit direct comparison. Do not time a deployment between those shots or transfer a later variant’s schedule.

The geometry and animation were edited with Blender Python on a full V93 copy. Reference selection, finish adjustments and visual comparisons were manual. The 19° maximum is a **local Blender rotation** chosen for the demonstration. The small slide, relative timing, hidden profiles, recess shapes and finish are artistic estimates. The model does not implement a control law.

## Review outcome

Independent review of this save found no obvious penetration, broken seam or unintended light gap in the sampled outward and return poses. Both tip lights stayed clear. The exposed metal is still smoother and more uniformly grey than the photograph. The depth of the dark inboard wedge is uncertain. The lower views conceal parts of the junction.

The [Blender checks](../../flight/visual/wing-94/README.md) compared the original actions, packed textures and inherited motion over 673 frames. The selected clearance checks found no contact. Three pre-existing zero-area triangles per fixed wing were left unchanged. These tests support the visual review. They cannot establish exact Mk1 geometry, a simulator mapping or runtime performance. Windows conversion, model viewer, simulator, reload and LOD checks remain open.
