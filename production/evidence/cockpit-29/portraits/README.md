# Tejas Mk1 · In the open cockpit

[Open the local photo viewer](index.html#quarter) · [Inspect V92](../inspection.html#lap/day/after) · [Move the throttle](../travel.html#4/keys) · [Compare with R3](../review.html#lap/day/game) · [Render records](captures.json)

[![Looking in from behind the left shoulder, showing both decks, the illuminated panel and the empty seat](quarter.webp)](quarter.webp)

**LA-5097** · Six views of the [same V92 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V92.blend) in low, warm light. Open any image at full size. The canopy is open at frame 73. The grip sits one quarter of the way along its visual track. The daylight displays show synthetic data. The [V93 release](../../cockpit-31/README.md) retains this cockpit and adds two short fixed ends at the sills. In the local viewer choose **Show pins** on the overview to jump to a detail, or use 1–6 and the arrow keys.

[![The instrument panel, centre grip and footwells from a level position behind the controls](pilot.webp)](pilot.webp)

**Across the seat** · The grip overlaps the lower centre display. Sunlight washes over the upper right display. The camera uses a tighter composition than the [wide R3 study](../review.html#lap/day/game).

| [Throttle and key bank](throttle.webp) | [Right console](switches.webp) |
| --- | --- |
| [![Throttle grip, its guide and the pale upright beside the display keys](throttle.webp)](throttle.webp) | [![Dark switch inserts, collars and rotary faces viewed from above](switches.webp)](switches.webp) |
| Look past the worn grip and its dark track to the six adjacent keys. | All nine highlights remain visible. The outer legends soften with focus. |

| [Centre grip and footwells](pedals.webp) | [Seat and harness](harness.webp) |
| --- | --- |
| [![Worn footwell faces on opposite sides of the grip and its centre boot](pedals.webp)](pedals.webp) | [![Shoulder belts, lap buckle, loose tongue and the striped loop across the front of the seat](harness.webp)](harness.webp) |
| The raised rims and pedal wear frame the grip. | Notice both adjusters and the separated buckle halves. |

## How the views were made

[Blender Cycles](../../../flight/visual/cockpit-29/portrait.py) used one sun, six rectangular lights and a separate camera for this series. The camera, focus and aperture vary. These are presentation renders of game art. The trim, highlights, display content and degree of wear are artistic choices. Use the [matched captures](../README.md#cockpit-inspection) for comparisons.

Recreate the views in zsh at the project root with the existing Mac setup. This works on a new local copy and leaves the saved aircraft unchanged. The first command uses the CPU for the large overview. The other views use Metal. Different render devices, versions and denoisers can change pixels.

```sh
set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
V=production/flight/visual/cockpit-29
mkdir -p .research
D=$(mktemp -d "$PWD/.research/portraits-XXXXXX")
cp production/art/Tejas-Mk1/Tejas-Mk1-V92.blend "$D/preview.blend"
"$B" -b --factory-startup --disable-autoexec "$D/preview.blend" -t 2 --python-exit-code 1 \
  -P "$V/portrait.py" -- "$D/overview" 3072 60 quarter
"$B" -b --factory-startup --disable-autoexec "$D/preview.blend" -t 5 --python-exit-code 1 \
  -P "$V/portrait.py" -- "$D/details" 2560 52 pilot throttle switches pedals harness --cycles-device METAL
```

The images here are full-resolution WebP copies at quality 96, without retouching. The records give the original PNG and published WebP hashes. `script` identifies the local capture script. `published_script` identifies the checked-in file, which omits a trailing blank line.
