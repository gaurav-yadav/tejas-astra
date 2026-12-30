# C26 · Right arch profiles

[Aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V90.blend) · [Reference times and reproduction](../cockpit-25/README.md#how-to-find-the-features) · [V90 review](../../../evidence/cockpit-25/README.md) · [Windows](../cockpit-25/WINDOWS.md)

C25 and C26 share a single saved aircraft. Inspect both additions from inside the canopy. The geometry was shaped in Python and refined by comparing local Cycles renders to the recorded frames.

## Below the right mirror

[The elbow](elbow.py) has an overlapping backplate, small bright heads and a curved stem. Its cross section tapers out of the foot, turns and flares into the shelf. Both ends of the shelf carry highlights. The inner end extends a little past the edge of the liner. One head was moved away from the shelf after the first extension brought them too close together. The bright points in the photograph support the general pattern. The head geometry, mounting and tilt are estimates.

## Between the right and centre inserts

[The channel](upper_channel.py) has two low fields and one raised transverse break. The [inner strip](inner_edge.py) unifies the fields along their lower edge. Both use the existing liner’s curvature. The ends thin before reaching the adjacent hardware. The local mapping in [arch.py](../cockpit-25/arch.py) is specific to these edge loops.

The smaller pieces share the existing bevel and normal modifiers. An early bevel limit changed the silhouette of old fasteners. The revised sections preserve the original evaluated geometry. When adjusting the underside, compare each existing shell again after reopening.

## What to inspect

Run the [source checks](../cockpit-25/README.md#repeat-the-saved-file-checks). The [fitting tests](test_elbow.py) check the support ends, screw separation and the inner edge. The [channel tests](test_upper.py) exercise the upper profiles. Those checks work on the authored sections. The separate Blender audit checks the bent, evaluated pieces together, including contact with the liner and motion past the fixed sill.
