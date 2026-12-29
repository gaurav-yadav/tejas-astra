# V88 · Cushion and footwell finishes

[Aircraft and checks](../cockpit-21/README.md) · [Paint driver](../cockpit-21/seat_wear.py) · [Visual review](../../../evidence/cockpit-21/README.md) · [Windows](../cockpit-21/WINDOWS.md)

V88 keeps the V87 UV layout. The [2019 high-angle photograph](https://x.com/delhidefence/status/1088737396886302725) gives a useful contrast order from dark floor to raised pedal edge. The centre pan carries fine texture and short runs of stitches. The image has blown highlights, and the cushion is partly covered. Exact colours, thread pitch, gloss and scuff directions are art choices. The photos do not identify a service finish.

| Region | Local edit | Protected detail |
| --- | --- | --- |
| [Both toe pads](tread.py) | Darken the face and vary the sheen across the existing rubbing pattern. | Rounded rims, outline, separate left and right marks and complete C08 height image |
| [Both heel plates](tread.py) | Suppress the broad reflection and preserve the broken scuffs. | Polished cuts, upper and lower boundaries and the surrounding tray |
| [Cushion](pan_stitch.py) | Reduce regular bands, pick up short stitch beds and follow the angled seam across the front. | Edge bindings, large dye changes, metal channel and all other seat swatches |

The paint script edits the C08 colour sheet and **green roughness only** on `tj_c08_rm`. It edits the C09 colour sheet, **red height and green roughness** on `tj_c09_surface`. No light map changes. The C08 and C09 red channels have different meanings. Keep the conversion rules in the [material guide](../cockpit-12/WINDOWS.md#transfer-the-right-surfaces).

The [manifest](../../../evidence/cockpit-21/manifest.json) keeps PNG and decoded RGB hashes separately. It records 3,676,048 unaffected pixel positions per C08 page and 3,678,208 per C09 page outside the selected regions. More pixels within each region stay unchanged. [The tests](../cockpit-21/test_stitch.py) compare the old and new weave at different scales. Check both [the panel and controls](../cockpit-21/README.md#how-to-inspect-the-differences) in the complete aircraft to judge the result.
