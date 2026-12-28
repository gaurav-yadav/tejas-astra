# Reading the cockpit surfaces

**28 December 2026** · [Phone review](README.md) · [Previous hardware work](../hardware-h01/README.md) · [Cockpit layout evidence](../../flight/cockpit/RESEARCH.md)

The question for this pass is how to make the keypad and the three multifunction displays look like separate physical parts. Start with identified Tejas hardware. Check what survives installation, sunlight and distance. Use other fighters for ideas about surface response only. Compare an unchanged V80 copy and the revised copy from matching positions before judging the finish.

## What the references support

| Area | Reference and observation | Confidence and choice |
| --- | --- | --- |
| Centre keypad | The [DELOPT front photograph](https://www.delopt.co.in/wp-content/uploads/2022/10/up-front-control-panel.jpg) shows round, triangular and rounded-square keys sitting in dark wells. Group lines separate the controls. The small window sits behind an inner lip. | Strong for the pictured unit. Preserve all 38 existing keys and vary the reflected light across the rolled edges. The white balance and lamp levels are unknown. |
| Installed display | [Frontlines at 03:26](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) shows a bright reflection on one display and much darker glass on the other. A partially obstructed [IAF view at 03:07](https://www.youtube.com/watch?v=osG6GuHuBPg&t=187s) shows the right frame, pale accents and round side controls. | Moderate for the contrast and silhouette. The three H01 surrounds stay in place. Small labels and the bottom unit have less supporting evidence. |
| Control faces | The [supplier documentation and alternate faces](../hardware-h01/README.md) show differences between examples. The [DELOPT avionics page](https://www.delopt.co.in/avionics-solutions-lca-tejas-aircraft-solution-cockpit-display-vme-i-o-card/) describes illumination. | Preserve separate legend, surround and screen illumination. Neither menu contents nor a specific installation on LA-5022 can be established from the supplier example. |

## Inspiration from other aircraft

- In [Alexandre Prévot’s Mirage 2000 photograph](https://commons.wikimedia.org/wiki/File:Cockpit_Dassault_Mirage_2000_(7443127844).jpg), exposed parts of the centre surround catch light while the recesses stay dark. The visible wear is very uneven. Use a small polished area on projecting edges. The heavy wear near the lower controls is specific to this example.
- In the [Polish MiG-29 cockpit](https://commons.wikimedia.org/wiki/File:Polski_mig_29_kokpit.JPG), the grip, instrument rims, fittings and painted panel remain distinguishable in the same light. Test for the same separation between dark rubber, paint and brighter fasteners while keeping the Tejas palette.
- The [F-16C frontal image](https://commons.wikimedia.org/wiki/File:F-16C_cockpit_m02006112700032.jpg) is useful for checking whether key groups are distinguishable at a small size. Its resolution and presentation make it unsuitable for matching a coating. [J-513](https://commons.wikimedia.org/wiki/File:F-16_Cockpit_(J-513)_(9685714751).jpg) is an exterior photograph, so it was excluded from the keypad comparison.

## How the study translates these observations

[Adobe’s material overview](https://helpx.adobe.com/substance-3d-modeler/desktop/interface/the-top-bar/material-panel.html) explains why a reflective part needs a lighting environment to reveal curvature. We use matching light sources in Blender Cycles. The earlier interactive session uses Solid shading, which omits much of the rendered material response. Comparing that session directly to a Cycles render would confuse changes in lighting with changes to the materials.

The finish classes are artistic hypotheses. None of the images identifies an alloy, paint chemistry, resin, rubber compound, exact glass coating or measured roughness. Existing H01 masks and newly generated procedural patterns supply the texture. No aircraft photograph is sampled into a texture or included in the published files. Screens show the existing fictional study graphics.

## Daylight revision after phone review

The owner liked the central keypad shape and night appearance. The colour review therefore holds the 38 faces, control positions, legend masks, illumination channels and exposure fixed. The trial changes reflected pigment, key shoulders and gloss. The display graphics are untouched.

- The [front photograph](https://www.delopt.co.in/wp-content/uploads/2022/10/up-front-control-panel.jpg) shows purplish number keys, blue command keys, subdued green and grey groups. The lettering is illuminated. The [installed view](https://www.youtube.com/watch?v=aneh4XkzOgY&t=206s) shows cool reflections and changes in apparent colour across the panel. Neither image is colour-calibrated.
- In the [airshow view](https://fullafterburner.weebly.com/uploads/8/4/8/6/84869598/airshow-lca-cockpit_orig.jpg) the left striped control is yellow and black. Several lower sections of the split windows have warmer colour. A divided red insert sits to the right of the upper instrument. Installation and aircraft revision are uncertain. The [2019 cockpit picture](https://x.com/delhidefence/status/1088737396886302725) also shows isolated accents on a mostly dark panel.
- The Mirage and MiG photographs above helped distinguish narrow markings, solid red surfaces and bare metal highlights. A [civil cockpit illustration on page 5](https://ulc.gov.pl/_download/ACRM_w_Lotniczym_Pogotowiu_Ratunkowym.pdf#page=5) offers a separate example of red and white on a discrete feature. It has no authority for Tejas placement. A red-white border on the right is an optional fictional paint treatment inspired by the owner's request. The earlier [right-hand surround artwork](../../flight/visual/r27/marks.js) is the local basis for the pattern.

### Matched night verification

For R4 the R3 baseline and the revised study both used 1,560 pixels across, 52 Cycles samples and seed 45. Comparing decoded 8-bit RGB gave zero changed keypad pixels. On the display 85 pixels differed by at most one code value in any channel. The [published night views](README.md) use 2,048 pixels and 72 samples. The older published R2 views predate the R3 cabin work.

## Surface wear on individual keys

The updated request calls for visible scratches and handling marks in daylight. I compared these routes.

| Source | Evidence | Decision |
| --- | --- | --- |
| [NVIDIA SimReady Central](https://huggingface.co/spaces/nvidia/simready-central) and [NVIDIA SimReady Assets](https://huggingface.co/datasets/nvidia/simready-assets) | The dataset card lists CC BY 4.0. The root listing includes a [keyboard](https://huggingface.co/datasets/nvidia/simready-assets/tree/main/computer_keyboard_a01) and [switch](https://huggingface.co/datasets/nvidia/simready-assets/tree/main/fixture_switch_old_a01). The provided links did not identify a specific scratched cockpit button. | Inspected the previews and [scratched white plastic material](https://huggingface.co/datasets/nvidia/simready-assets/tree/main/airSystem_compressor_a01/simready_usd/Textures) as visual references. Scattered scratches show up strongly in the packed surface map and less in the pale base colour. No NVIDIA asset is included. |
| [ambientCG Scratches 004](https://ambientcg.com/view?id=Scratches004) and [Surface Imperfections 004](https://ambientcg.com/view?id=SurfaceImperfections004) | Both asset pages offer CC0 maps for surface imperfections. | A reasonable trial for broad panels. A shared overlay alone would ignore each key's contact pattern. |
| [H01 mask generator](../../flight/visual/hardware-h01/key_art.py) and [new shader](../../flight/visual/cockpit-06/wear.py) | Each face already has separate lettering, touch and abrasion data. | Keep the existing masks. Break up the gloss with contact polishing, two directions of short cuts and small marks on the perimeter. Reduce the effect on the lettering. The placement is artistic and does not imply a service interval. |
