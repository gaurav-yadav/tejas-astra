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
