# P3-r04 · PASS · 16 December 2026

Pascal (Terra) independently reviewed all 14 groups in both poses and found no major visible holes or disruptive shading at normal viewing distance. The updated shoulder separation, gear and skin breaks resolved the r03 hold. Remaining minor issues are heavy framing and cheek lips, simplified doors and supports, and uneven prominence of fine surface breaks.

Coordinator authored [P3-r04 archive record](../../history/index.html#P3-r04) from P2-r05. [Photo comparison and scale notes](compare.html) · [earlier review](../P3-r03/review.md). Both looks are static. References are the local Aviation Wall LA-5021 frames in the numbered guide.

## Thickness

In V01 at 800 pixels wide the visible aircraft spans roughly 750 pixels. The vertical distance near the canopy crown to the exposed lower skin is about 97 pixels. In the equally wide [perspective render](profile.png) the corresponding distances are about 755 and 89 pixels. That puts the apparent depth near 13% and 12% respectively. The tip reaches the photo boundary. V02 gives a softer opposing view. The tank obscures the centre belly, and a heavy underwing shadow changes the apparent depth. A single scaling factor would also change the exposed nose and crown. Keep full height and revisit with a clean, level side photo.

The [source register](../../../Tejas%20Mk1%20DCS%20Visual%20Production%20Specification.md) quotes 13.2 × 8.2 × 4.4 m for the HAL family. The variant, attitude and endpoints remain uncertain. Parked mesh vertices span 13.18 × 8.20 × 4.40 m. Evaluating all visible geometry including curve bevels gives 13.185 × 8.212 × 4.400 m. These describe the model. No physical dimensions were derived from photos.

## Visual decisions

Compare the [airborne](reduced.png) and [parked](parked_reduced.png) reduced views with the details below. Thin accents are allowed to disappear at distance.

| Groups | Evidence | Decision |
|---|---|---|
| body, profile | [Starboard](side.png), [port](opposite.png), V01–02 | Keep taper and asymmetric accent. Check the fine tip at final finish. |
| glass, interior | [Close](close.png), [cockpit](cockpit.png), V07 | Keep the slimmer bow, sill seal, seat and coaming. The empty seat is a simplification. |
| cheeks, wings | [Front](front.png), [lips](lips.png), [bank](bank.png), V03, V05–06 | Keep both thin returns and paired recesses. The projection of the lips and wing thickness depend on camera height. |
| tail, rear | [Back](back.png), V09 | Keep the stepped crown and tapered segments. Segment count and seam widths are artistic. |
| nosegear, maingear, doors | [Wheels](wheels.png), [parked front](parked_front.png), [lower](parked_underside.png), V05–06, V10 | Keep separate door shells, paired nose wheels, hub layers and supports. Well shadows are shallow placeholders. Defer movement checks. |
| edges, small, panels | [Upper](upper.png), [underside](underside.png), [close](close.png), V03, V08–09 | Keep separate closed rear panel shells over inset backing, shoulder ovals and daylight strips. Fine skin breaks are editable surface studies. Their placement and symmetry are provisional. |

Port and starboard wings and cheeks read in both front views. The angled upper view foreshortens the port edge. The opposing side view confirms its outline. Both main wheels and doors are visible in parked front, rear and underside. The far door is partly masked in the wheel close-up. Both closed door outlines read in flight.

## File check

Blender reopened 95 airborne and 132 parked mesh objects, including a hidden cockpit cutter. Both poses share the exterior. Mesh validation found no data repairs. All four new rear wing panels have closed manifold edges and each tyre minimum is at Z = 0. This check does not certify every intersection. Wire captures show mesh cages. Editable curves are shown as shaded detail. No animation, livery or export was attempted.
