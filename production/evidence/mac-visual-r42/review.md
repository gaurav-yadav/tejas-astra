# Visual 42 · The ledge under the keypad

[Installed photo comparison](review.html#frontBridge/three/marks) · [LIMA angle](review.html#limaBridge/three/marks) · [Seated view](review.html#returnFace/pair) · [Whole panel](review.html#panel/42/native) · [Blender study](https://github.com/gaurav-yadav/tejas-astra/blob/54b56d28126e970ca5aa0c3308176cb81ed074c1/production/evidence/mac-visual-r42/Tejas-Mk1-visual-r42.blend)

**Keep the shallow fitting and satin edge.** The recess immediately above the five upper keys of the lower display was empty on 41. A grey edge alone works from higher up. At a shallower angle the edge slips out of view, leaving a dark gap where the earlier installation shows a short, lighter plate and round highlights.

## What the sources support

* In [Frontlines at 03:28.6](https://www.youtube.com/watch?v=aneh4XkzOgY&t=208s) a dark keypad housing projects above the pale ends of a separate ledge. A shorter central fitting and two larger round highlights are discernible. An [unidentified oblique panel](../../../References/Cockpit-18/panel-oblique.jpg) corroborates that visual grouping.
* In the [IAF LIMA sequence](https://www.youtube.com/watch?v=osG6GuHuBPg&t=185s), compare [03:05.5](../../../References/Cockpit-19/LIMA-03m05s5.png), [03:07.5](../../../References/Cockpit-19/LIMA-03m07s5.jpg) and [03:18](../../../References/Cockpit-19/LIMA-03m18s.png). Direct sunlight makes a pale line conspicuous. The same area becomes subdued in the later frames. The nearby helmet obscures some of the installation.
* Confidence is high in the lighter horizontal break on the photographed configurations. The short plate is clearest in Frontlines. Depth, sheen, precise width, number and symmetry of smaller circular shapes are estimates. These earlier views and a repost with uncertain identity cannot settle later FOC fit. See [the reference notes](../../flight/cockpit/RESEARCH.md#centre-fitting--20-december-2026).

**Camera limits.** Both comparisons reuse the [34 key-based estimates](../../flight/visual/r34/review/register.py). The visible outer key groups anchor the fitted view. The centre fitting did not drive the fit. Frontlines used both outer displays, with key errors of 2.2–19.5 original pixels. LIMA used the right display alone, with errors of 0.4–7.9 pixels. The separate window checks miss by 23.9–29.7 and 19.1–22.7 pixels respectively. Those discrepancies matter at this size. The real grip also covers more of the lower Frontlines view. The overlays use hand-picked locations for each column, including the corresponding blank region in 41. No real measurements follow from them.

## Three trials

[Compare the twelve audition renders](options.html). Each trial started on the saved 41. The lower angle and higher angle are particularly useful together.

| Trial | Change | Decision |
| --- | --- | --- |
| A | Lighter material on the existing frame's top face | A readable edge from the seat. The shallow view still lacks the fitting. |
| B | Add a shallow assembly with a darker centre and retain the dark frame | Better silhouette under the housing. Weak separation in the lower and shadowed views. |
| C | Add the fitting, use a lighter central face and a quieter satin grey on the narrow upper land | Selected. Gives the short light break, dark ends and smaller round glints without hiding any of the five keys. |

The [low view](review.html#returnLow/pair), [left light](review.html#portInsideSun/wipe), [opposite light](review.html#starInsideSun/wipe) and [subdued view](review.html#returnFaceDim/pair) show how the same materials respond. At [forward distance](review.html#forward/42/native) this detail reads mainly as separation between the housings. Fine lettering still demands a closer look. The [42 display in transit](review.html#retract/42/native) carries the [40 synthetic layout](../mac-visual-r40/review.md).

An independent visual reviewer checked both selected file hashes, all seven close and fitted pairs, the panel in two lighting states, both wider head offsets, both photo crops and all 12 auditions. They preferred C and saw no obstruction of the keypad, caps or display lettering. The remaining six saved pairs add low, parked, open-canopy, transit, return and wide-forward context to the review. [Matched cameras and image hashes](captures.json) · [Viewer checks](viewer-check.json) · [Landmarks and auditions](guide-check.json).

## Implementation

The coordinator used [Blender Python](../../flight/visual/r42/pass_art.py) in a background copy, with manual reference reading and visual selection. The new static object is removable. It contains the land, dark seat, short plate and small round details. One face on the original centre frame changes material. The existing frame coordinates, polygon winding and corner normals match the parent. The fitting uses existing materials. No live or hand mesh edits were made.

The [local fit test](return-check.json) checks the ten pieces and 118 neighbouring cockpit meshes and curves at frame 1. The new form overlaps its two supporting surfaces, the fascia and centre frame. No other sampled intersection was reported. This is a visual seating check in the model.

[Study](study.json) · [Reopen](reopen.json) · [Playback](display-check.json) · [Combined controls](mixed-check.json) · [Clean scrub](scrub-clean.json) · [Paired scrub](scrub-pair.json).

The reopened file has 640 objects, 48 packed images and 32 actions. The keypad, screen, grip, eye, light rig, display artwork and animation curves carry over. The [36 moving study](../mac-flight-36/opening.md) still shows its own earlier aircraft. The [Windows test plan](../../flight/WINDOWS.md#2-establish-the-windows-control-case) remains necessary for in-game viewing and live display behaviour.
