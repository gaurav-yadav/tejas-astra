# P3-r12 · Visual review of the wing root

[Open the comparison](compare.html) · [P3-r12 archive record](../../history/index.html#P3-r12) · [Measured values](checks.json) · [Blender Python source](../../visual_pass_r10.py)

## Scope and provenance

The coordinator opened Tejas-P3-r09.blend in isolated background Blender, checked its SHA-256 and saved a new file. The r10 and r11 trials also branched directly from r09. Each trial covers the same three corrections. Earlier revisions and their evidence remain in place. No viewport hand edits, new animation, export or project settings changes. The review cameras are local to the new scene. Lighting changes for grazing renders are temporary.

## Scale first

The project [source register, H](../../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) records the HAL family envelope as 13.2 × 8.2 × 4.4 m. Variant, measurement endpoints and ground attitude are uncertain. Parked mesh bounds remain 13.18 × 8.20 × 4.40 m. Including curve bevels gives 13.185 × 8.212 × 4.400 m at both endpoints of this study. No scaling was applied. All local values below describe this asset only.

## Three edits

1. **Inner leading edge.** Targeted vertex edits through Blender Python. Kept the forward reach close to r09 while making a short rise under the back of the canopy. At the sampled row, 0.626 m off centre, the leading edge moved approximately 23 mm aft and 36 mm up. The first trial raised this row by about 59 mm. The final pass reduced the rise and rounded the underside in response to the independent critique. Check [V08 before](before_root.png) and [after](after_root.png).
2. **Shoulder transition.** A local, code-driven smoothing pass on the existing upper fuselage rings reduced the bulge aft of the grille. The effect tapers away at the original surface breaks. Compare [grazing before](before_grazing.png) and [after](after_grazing.png) and the [plan view](after_top.png). The body and wings remain separate meshes.
3. **Vent seating.** Procedural surface projection in code. Both r09 vents were already above the wings on the body. Kept the centre at the same longitudinal and vertical coordinates and let it follow the revised body laterally. Replaced the coarse face with a finer conforming patch and reduced the rim and bar weight. The patch's sampled lateral offset from the body changed from 7 to 2.5 mm. It is an exterior visual inset. The simulated depth and left-side match remain provisional. Compare [port](after_left.png) and [starboard](after_right.png).

## Photographic limits

Kant (Luna) selected the [local footage](../../../Tejas-Mk1-photo-guide.html) of LA-5021. V08 at 00:34 is strongest for the shoulder and rear canopy frame. V07 at 00:30 supports the glazing and sill. V01 at 03:34 shows the starboard profile with the nose clipped. V02 at 02:49 is a softer port view. V05 and V06 at 00:14 and 00:25 show shoulder rise and front-quarter overlap, with an off-centre camera and attached items. V03 at 02:52.5 is banked with a cropped near tip. No calibrated clean overhead view was available.

The 14 pairs use identical camera transforms, projection and lighting within each comparison. Reference framing is approximate. The orthographic views are symmetry checks. Focal lengths, roll, crop, lighting, loading and relative depth remain uncertain. LA-5021 is the main photo subject. The generic single-seat model is not a serial-specific reconstruction. Detail differences between batches or variants cannot be resolved here. The measurement checks protect scale and placement. Visual judgement comes from the images.

## Independent critique and checks

Pascal (Terra) compared the r09 and r11 images and then reviewed the r12 captures on both sides. The final forward reach looks plausible and the overall silhouette remains consistent across front, top, side and quarter views. The broader highlight is more continuous in grazing light. The root tip still reads sharper than V08 on both sides, with a darker crease underneath. The change from r11 is subtle. A low ridge and prominent vent bars remain. The reviewer could not judge precise flushness from images.

The coordinator reopened r12 and sampled the centres and edge midpoints of the grille faces against the body. Across 608 samples per side, the lateral offsets were positive, about 0.8–2.6 mm. These samples indicate a close-fitting surface patch, not an actual cutout or a guarantee of no intersections. All four tyre minima remain on the ground plane. The source file hash was unchanged.

## Time and handoff

16 December 2026, 12:11:56–12:18:34 UTC through the independent retest (6 min 38 s). This includes reference review, edits, trial renders and QA. Final evidence packaging followed. No phase advancement. Awaiting user review.
