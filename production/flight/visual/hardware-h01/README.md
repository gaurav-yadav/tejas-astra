# H01 · How the cockpit hardware study was made

Open the [visual comparison](../../../evidence/hardware-h01/review.html#panel/used/original) locally or read the [findings and source notes](../../../evidence/hardware-h01/README.md). The [H01 snapshot](https://github.com/gaurav-yadav/tejas-astra/blob/b2aadf53ec62604c36fd749a8816184ac1500183/Tejas-Mk1.blend) predates the [current V80 root](../../../../Tejas-Mk1.blend). Its [reopen record](../../../evidence/hardware-h01/reopen.json) covers the selected chart revision. The [T01 finish study](../../../evidence/texture-t01/README.md) remains independent.

## Authoring decisions

I reviewed the source frames, chose the profiles, adjusted local coordinates, drew the marks, tuned finishes and inspected the results. All mesh edits, masks and materials were made with code. No vertices were moved by hand in a live Blender session. The scripts ran locally on saved copies, with no add-on, linked library, online service or running scene required.

The initial pair used the same nine key centres on r45. A has the lower crown. B has a taller rim and a rounder shoulder. Both are preserved in [matching early profiles](../../../evidence/hardware-h01/review.html#studyprofile/Aclay/Bclay). The centre panel photo establishes the shapes and spacing more strongly than depth. A gave the cleaner transition into the surrounding panel. The full study carries that choice across all 38 positions.

The same two files include early display-corner studies. The [front comparison](../../../evidence/hardware-h01/review.html#studybezel/Aclean/Bclean) changes the insert tone and button profile. [Grazing clay](../../../evidence/hardware-h01/review.html#studyrake/Aclay/Bclay) removes the colour variable. These studies retain seven controls along the upper edge. Subsequent photo review led to five square keys and separate corner controls. The selected display surround uses the lower projection, a narrower insert and a revised finish.

The selected geometry was integrated with an access panel and rear metal sample, saved and reopened before extending the cockpit. That intermediate file had SHA-256 `07b9ac64017489f1b7ade7285b76acc5497839367a26a0941e216cf5a23835d6`. The control pass retained the selected nine crowns, reassigned their atlas coordinates, added the remaining 29 and retired the superseded objects inside the study. The nine-key comparison predates the new illumination and display treatments. The three original screen planes, their UVs, the moving test films and the action curves remain intact.

| Location | How the edit works | Where to look |
|---|---|---|
| [Base hardware](hardware.py) | Build small closed mesh sections in the saved aircraft's local coordinates. Remove only whole connected sections of an existing mesh when replacing a part. | [Key profile](../../../evidence/hardware-h01/review.html#profile/used/original) |
| [Caps](keypad.py) and [layout](layout.py) | Loft different outlines through the gasket, narrow rolled rim and shallow face. Set glyph position by key. | [Cap cluster](../../../evidence/hardware-h01/review.html#keys/used) |
| [Lighting](backlight.py) and [key artwork](key_art.py) | Separate the legend mask and its soft falloff from the key colour, fixed panel printing and LCD. | [Night panel](../../../evidence/hardware-h01/review.html#panel/dark) |
| [Lower row](controls.py) and [screw heads](fasteners.py) | Form the flutes and slot walls as actual geometry. Build the indicator with a raised cover and grid shader. | [Lens](../../../evidence/hardware-h01/review.html#grip/check/dark) |
| [Display frames](displays.py), [first corner](bezel.py) and [adjacent controls](auxiliary.py) | Replace the early corner study and individual rails with a continuous flange, key wells, separate rotary and rocker-like shapes, ears, screws and subdivided windows. | [Left display](../../../evidence/hardware-h01/review.html#glass/used/original) |
| [Optics](optics.py) | Reframe the existing three test sequences within their current animated image tiles. Add a switchable static test border and vary surface roughness with handling. | [Original framing](../../../evidence/hardware-h01/review.html#pilot/used/wide) |
| [Fuselage panel](panel.py) | Project a local finish into the existing aircraft UV space and fit each small circular head to the curved skin. Hide the old crossing curve in the copy. | [Painted seam](../../../evidence/hardware-h01/review.html#plate/used/original) |
| [Rear metal](nozzle.py) | Fit folded sheets to the inherited rim stations. Retain the existing internal lining. | [Rear lip](../../../evidence/hardware-h01/review.html#lip/used/original) |

The numerical dimensions in these scripts describe the mesh. No physical button diameter, travel, torque, emission, glass thickness or flight setting is inferred from them.

## Study controls

The three controls below are shared Blender shader node groups. The value nodes inside them are already connected. Their values are scene-relative art controls. In a copy of the study, adjust a group's named value node to change every affected material. Use a rendered preview to evaluate the result.

- **H01 • Surface condition** contains **Condition**. Zero shows fresh surfaces and one shows the selected service finish.
- **H01 • Cockpit illumination** exposes six independent values. **Key legends** changes the illuminated characters. **Lightplate** changes the fixed lettering, outlines and knob marks. **Keypad LCD** controls the central test menu. **Other screens** covers the adjacent test displays. **Bezel marks** controls selected surround marks and ancillary printing. **Lamp test** controls only the single amber lens. The preset values are defined in [backlight.py](backlight.py).
- **H01 • Test framing** contains **Framing**. One fits the original test films inside the optional calibration artwork. Zero restores their full extent on the H01 optical covers. Neither position adds a new display sequence.

To compare the appearance presets in a copy, the six values below are in the same order as the corresponding group outputs. They are unitless preview values. The matching camera and ambient-light recipes are separate.

| Render | Key legends | Lightplate | Keypad LCD | Other screens | Bezel marks | Lamp test |
|---|---:|---:|---:|---:|---:|---:|
| Unlit or All dark | 0 | 0 | 0 | 0 | 0 | 0 |
| In use | 0.346 | 0.025 | 0.697 | 0.654 | 0.027 | 0 |
| Bright | 1.574 | 0.103 | 1.167 | 0.715 | 0.082 | 0 |
| Night | 0.633 | 0.279 | 0.698 | 0.263 | 0.205 | 0 |
| Dim | 0.227 | 0.114 | 0.249 | 0.106 | 0.089 | 0 |
| Keys only | 0.633 | 0 | 0 | 0 | 0 | 0 |
| Plate only | 0 | 0.279 | 0 | 0 | 0.205 | 0 |
| Lamp test | 0.633 | 0.279 | 0.698 | 0.263 | 0.205 | 0.872 |

Unlit and All dark differ in the ambient lighting. Plate only includes the fixed surround marks. Night and Lamp test differ only in the last column. To see the differences without opening Blender, try the [lettering comparison](../../../evidence/hardware-h01/review.html#panel/light-test/zones/text) and [indicator comparison](../../../evidence/hardware-h01/review.html#panel/light-test/zones/lamp).

The saved study opens on frame 1 in the day preset. Review lights, night ambience, comparison cameras and the clay material exist only in the separate photography process. The saved camera and lighting remain r45's. These RGB values describe no certified luminance or night-vision response.

## Rebuild on this Mac

The finished file is already packed. These historical scripts expect r45 at the root. For reproduction, run the examples only at the root of a separate checkout of [the pre-promotion commit](https://github.com/gaurav-yadav/tejas-astra/tree/ab28925ea51f6b15cdb1405a0b88cf677cc99fc9), where `Tejas-Mk1.blend` is still r45. Leave the current H01 master intact. Use unused trial tags, with one lowercase letter and up to three digits. The scripts refuse to replace an existing study binary.

```sh
project_study=production/flight/visual/hardware-h01
blender=/Applications/Blender.app/Contents/MacOS/Blender
work=.research/hardware-h01
mkdir -p "$work/tmp"
export TMPDIR="$PWD/$work/tmp" PYTHONDONTWRITEBYTECODE=1
tejas_hardware_blender() {
    local source="$1" script="$2"
    shift 2
    "$blender" -b --factory-startup --disable-autoexec --offline-mode "$source" \
        --python-exit-code 2 -P "$project_study/$script.py" -- "$@"
}
tejas_hardware_blender Tejas-Mk1.blend build x301 A keypad bezel
tejas_hardware_blender Tejas-Mk1.blend build x302 B keypad bezel
tejas_hardware_blender Tejas-Mk1.blend build x303 A keypad bezel panel nozzle
tejas_hardware_blender "$work/x303/Tejas-Mk1-hardware-h01.blend" focus x304 dials displays aux optics
trial="$work/x304/Tejas-Mk1-hardware-h01.blend"
tejas_hardware_blender Tejas-Mk1.blend audit master
tejas_hardware_blender "$trial" audit x304
tejas_hardware_blender Tejas-Mk1.blend photo x304/before 1552 25 panel.original pilot.original
tejas_hardware_blender "$trial" photo x304/after 1552 25 panel.used panel.dark panel.low panel.keys panel.print panel.check pilot.used
```

Use another fresh photo destination for exterior views. A single call to [photo.py](photo.py) uses either interior or exterior lighting. For example, use `plate.used rivet.used metal.used` as another batch. The [reopen audit](audit.py) checks transforms, original and edited mesh names, UV scope, animation and timeline, screen assignments, packing and new mesh connectivity. Hidden original objects have their transform recomposed from the saved basis and parent because Blender can return identity matrices for unevaluated hidden objects. A pass here does not establish visual fidelity. Rebuilt .blend bytes can differ between saves. The raw mesh digest includes edge order, which varied in a [separate rebuild check](../../../evidence/hardware-h01/QA.md#rebuild-and-reopen). Compare the vertex pairs after sorting edges if this field differs.

## Original texture sources

The [authoring images](../../../art/Tejas-Mk1/Hardware/) are separate from the livery. Each data image is sampled as non-colour. The generators require the existing project Python with Pillow and NumPy. Some type treatments use the Mac's installed Arial fonts. No font binaries are included. These commands create a scratch comparison set.

```sh
maps="$work/x304/maps"
mkdir -p "$maps"
.venv/bin/python -B "$project_study/legends.py" "$maps/caps.png"
.venv/bin/python -B "$project_study/frame_field.py" "$maps/frame.png"
.venv/bin/python -B "$project_study/key_art.py" "$maps"
.venv/bin/python -B "$project_study/edge_masks.py" "$maps"
.venv/bin/python -B "$project_study/registration.py" "$maps"
.venv/bin/python -B "$project_study/plate_field.py" "$maps"
.venv/bin/python -B "$project_study/grain.py" "$maps/grain.png"
```

The first two masks preserve the original A/B experiment. The key mould atlas stores glyph coverage, pressure polish and small wear marks. The light guide holds three falloff radii. The plate, dial and display masks isolate fixed typography, fascia wear and optional test artwork. The access-panel pair separates erase area, ink and relief from wear. The metal atlas separates tone, roughness and warm tint. No reference pixels were used as maps.

## Review package

[Evidence assembly](evidence.py) is for the original local capture set under `.research/hardware-h01/proof`. It verifies the SHA-256 of each PNG against its sidecar and checks the parent, lens, pose, framing, lighting category, sample count and exposure. It encodes full-size WebP copies at quality 96 and records both hashes. The early A/B files use the original local tags d4 and d5. The 84 unaltered H01 captures use the first saved copy. The 22 retakes and four additional H01 inspection renders use the packed chart revision. The manifest records the originating Blender file for each frame. The added inspection angle uses the updated camera script, identified separately. The [viewer](../../../evidence/hardware-h01/review.html) itself needs no build tools or web server.

The [centre chart](registration.py) uses a little more clearance between its synthetic corner marks and the labels at the edge of the screen. Rebuilding from the current maps includes this revision. The [original captures](https://github.com/gaurav-yadav/tejas-astra/tree/6931f51e7d244bb06d86af4b10dbdf265c6a5204/production/evidence/hardware-h01) preserve the first layout. For the additional [inspection close-up](../../../evidence/hardware-h01/review.html#chart/used/original), pass `chart.original` with r45 or `chart.used chart.dark chart.black chart.print` with the revised copy. Its short lens fits between the stick and the centre frame and exaggerates depth. Use the pilot view for visibility at the seat.

A local photo, if available, is cropped only in the browser. Otherwise the source panel links to its publisher. No third-party screenshot is copied into the review package. See the [production record](../../../PROGRESS.md) for the separate pass status.
