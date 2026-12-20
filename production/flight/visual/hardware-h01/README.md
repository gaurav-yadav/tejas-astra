# H01 · Hardware studies

These are small visual trials on the saved r45 aircraft. The work is isolated from the
production master and from the T01 finish. Nothing here starts an export pass.

## Cockpit samples

`A` gives nine keys a low crown and keeps the light border of the left display's
upper row. `B` raises and rounds the crown and uses a smoke-grey border. Both keep the
arrangement of the [DELOPT keypad](https://www.delopt.co.in/wp-content/uploads/2022/10/up-front-control-panel.jpg)
and the existing display artwork. The UFCP and display belong to the same visual study.
The controls remain static. Dimensions in the code fit this mesh and are provisional.

Run from the repository root with the project's Python and Blender 5.1 in background
mode. The packed input is `Tejas-Mk1.blend` at repository root. Builds check its SHA-256.
Use a fresh trial tag, one letter followed by digits, to protect earlier versions.
The two original masks are already included. To reproduce them, use the existing
project Python with `legends.py <destination.png>` and `frame_field.py <destination.png>`
and compare the results with `production/art/Tejas-Mk1/Hardware/`.

```sh
study=production/flight/visual/hardware-h01
blender=/Applications/Blender.app/Contents/MacOS/Blender
trial=x301
"$blender" -b --factory-startup --disable-autoexec --offline-mode Tejas-Mk1.blend \
  --python-exit-code 2 -P "$study/build.py" -- "$trial" A keypad bezel
"$blender" -b --factory-startup --disable-autoexec --offline-mode \
  ".research/hardware-h01/$trial/Tejas-Mk1-hardware-h01.blend" \
  --python-exit-code 2 -P "$study/photo.py" -- "$trial/photos" 1200 18 \
  keys.clay keys.clean keys.used profile.used bezel.clean bezel.used screw.used glass.used
```

The photo process discards its cameras and lights on exit. A separate run on
`Tejas-Mk1.blend` with `keys.original` or `bezel.original` uses the same rig. Review
the cap depth from the side and check the alignment at normal seat distance.
The node group **H01 • Surface condition** exposes one design control called
**Condition**. The values 0 and 1 select clean and used respectively. Clay is
a separate full-scene material override for photography.

The numerical masks are original. Red on `caps.png` is hand-drawn lettering,
green controls local polish and blue is fine abrasion. The frame channels carry
worn paint, dust and handling. They use non-colour sampling. The printed carrier,
screen data and basic airframe retain their existing mappings. All new meshes and
materials are created by Blender Python. No live scene editing is required.
