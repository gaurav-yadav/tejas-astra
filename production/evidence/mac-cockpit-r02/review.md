# Tejas Mk1 · Glass retest · r02

18 December 2026 · **Coordinator check. Superseded by [r03](../mac-cockpit-r03/review.md).** This was an intermediate study. It has no independent acceptance. The [original exterior](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/Tejas-Mk1.blend) remains the master.

[Compare the views](review.html) · [Local study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-cockpit-r02/Tejas-Mk1-cockpit-r02.blend) · [Parent review](../mac-cockpit-r01/review.md) · [Glass change](../../flight/cockpit/glass.py) · [Build](study.json) · [Reopen check](reopen.json) · [Browser](browser.json) · [Viewer](viewer.json) · [Image record](captures.json)

## What improved

The inward glass treatment in [r01](../mac-cockpit-r01/ext-L.png) also lightened the far side seen from outside. The coordinator opened that saved file and changed only the study material and revision metadata in background Blender. The reduced reflection now applies near the provisional seated eye on inward faces. The response fades back to the original exterior material as the viewer moves away in pane coordinates. The panel, controls, seat, screens and all geometry survive unchanged.

Compare [original left](before-ext-L.png), [r01 left](../mac-cockpit-r01/ext-L.png) and [r02 left](ext-L.png), then [original right](before-ext-R.png), [r01 right](../mac-cockpit-r01/ext-R.png) and [r02 right](ext-R.png). The darker band at the crown and the shading of the fixed front pane return. [From the seat](forward.png) the runway, 245 KT and 0 FT/MIN remain visible. This is an artistic shader for a Blender study. It has no verified DCS or physical counterpart.

## Why a further copy was needed

[Shade](forward-shade.png) revealed a narrow pale line between the lower edge of the canopy and the stationary sill on both sides. It was also visible beside the [left](console-L.png) and [right](console-R.png) banks. The [closed-view check](sill-check.json) traced six pixels on the lines directly to the test runway. The additional sample grid found background hits on both sides, even though the prior surface-crossing check was clear. An absence of intersections cannot establish a closed visual seam.

The coordinator retained this copy and added only [two inner liners](../../flight/cockpit/sills.py) on [r03](../mac-cockpit-r03/review.html#forward-shade). That revision is the subject of the final independent check. Nothing was promoted to the root or tested in the simulator.
