# V86 · Edge and casing studies

[Source and reproduction](../cockpit-17/README.md) · [Aircraft review](../../../evidence/cockpit-17/README.md) · [Earlier tray](../cockpit-15/dense_r.py)

## Under the right tray

In V85 the front of the skirt and the tray occupy the same plane at the same depth. This made a dark wedge from [one end](../../../evidence/cockpit-14/review.html#edgeBank/day/split) and [below](../../../evidence/cockpit-14/review.html#skirtR/day/split). Matching the mesh inventory and attachment checks alone missed it.

[Overlap test](planes.py) clips coplanar faces of different shells. The V85 faces on shells 45 and 46 share about 470 square millimetres in **model space** with their normals pointing the same way. [Skirt correction](skirt.py) moves the support face 0.8 model millimetres behind the visible surface. The plate and controls stay in place. Two opposed contacts inside the pedal assemblies are retained. This test covers planar intersections within the selected shapes. It cannot certify the scene against all possible shading faults.

## Below the displays

[Returns](returns.py) eases the incline of the left insert and turns both edges back towards the panel. The clipped corners are continuous sweeps with separate material bands. The lower mounting details, light controls and approved display surrounds remain in place. The profile is provisional. The earlier [right-hand trial](../cockpit-14/README.md) and the [2019 vacant view](https://x.com/delhidefence/status/1088737396886302725) are the main checks for placement.

## Around the seat

The same vacant view shows the side controls continuing alongside the cushion. [Bolsters](cheek.py) taper the front portions of the two sides at different rates while retaining the base seam and strap exits. A milder version still hid much of the controls. The stronger taper needed a small end-cap adjustment to keep the UV triangles valid.

The [casing](casing.py) adds overlapping plates with a recessed edge and short fastener groups. The [Ankit Meena LA-5014 frame at 05:37](https://www.youtube.com/watch?v=DehzNw_W7CA&t=337s) and the [MoD LA-5015 sequence at 01:53](https://www.youtube.com/watch?v=Drj45_2o7Fc&t=113s) help with the interrupted outer silhouette. Crew and reflections hide parts of the casing. The opposite side, head count and plate edges are estimates. Use the two outside views to judge symmetry and the shoulder views for edge breakup.

No dimension here is a measurement of a full-size aircraft.
