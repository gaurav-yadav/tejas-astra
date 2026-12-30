# C30 · Right paddle highlights

[C29 build steps](../cockpit-29/README.md) · [V92 inspection](../../../evidence/cockpit-29/README.md) · [Windows](../cockpit-29/WINDOWS.md)

The pale marks on the V91 toggles read as nine long strips of the same brightness. In [the 2019 cockpit photograph](https://x.com/delhidefence/status/1088737396886302725) the small light catches vary against the much darker bodies. Exposure, viewing angle and wear all affect that reading. A painted insert is a visual approximation. The image does not establish the original material or the function of these switches.

[Surface assignment](tips.py) changes the patch and local UVs on two adjacent faces per paddle. Keep the white crown marks, coloured rings, shafts, geometry and illumination. [Artwork](satin.py) varies the reach and value of the neutral marks across nine lanes. The lower edge fades to the dark base. The two facets share their UVs along the turned edge. At night the face marks pick up light from the scene.

[Painting](../cockpit-29/paint_tips.py) puts one 126 × 126 swatch into previously blank space on `tj_c08_controls`, `tj_c08_rm` and `tj_c08_height`. The upper-left texel is at (1892, 392). A nine-pixel border duplicates the edge colours. The resulting 144 × 144 region uses 20,736 texels on each 2048 × 2048 page. The process checks the earlier tile layout and its gutters before writing. All pixels outside that square retain their V91 values. The light page is unchanged. When checking the artwork in another renderer, include a distant mipmapped view where adjacent lanes may blur.

[Tests](test_tips.py) cover assignment, continuity, isolation, lighting and repeat application. Check the artwork in Cycles in addition to the unshaded shape comparison. The exact switch pattern and insert finish remain provisional.
