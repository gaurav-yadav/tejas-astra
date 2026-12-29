# C10 · Vacant seat and harness

[Complete V83 aircraft](../../../art/Tejas-Mk1/Tejas-Mk1-V83.blend) · [Evidence and source limits](../../../evidence/cockpit-10/README.md) · [Integrated build](../cockpit-11/README.md) · [V82 parent](../cockpit-09/README.md)

The V83 source combines this seat with the fixed side trim from C11. Start from the released **V82**. Use the [combined recipe](../cockpit-11/README.md) to build both sets in one save. The C10-only entry point is for experiments.

| Visible region | Source and design choice |
| --- | --- |
| Head pad | [Pad and border](head_pad.py) retain a raked side silhouette, shallow perimeter roll and dark side return. Existing warning plates remain on the parent. |
| Upper cushion | [Backrest](back_pad.py) and [shoulder edges](shoulder_edges.py) separate the soft centre, narrow side pads and rigid frame. |
| Shoulder harness | [Folded ends](neck_folds.py) sit over the two inherited web runs. [Slides and adjusters](web_sliders.py) keep a dark outer rim and a softer roller highlight. |
| Lap cloth | [Turnbacks](turnbacks.py) build the existing C09 fittings first and extend each with two folded ends. They use the existing C09 UV layout. The fittings and their printed marks keep their original faces. |
| Fabric | [Nap](nap.py) varies grain direction, short tufts and broad rub between parts. [Upper swatches](seat_atlas.py) include cloth, binding, hard trim and metal. [Lower swatches](seat_cover.py) revise only three padded regions using [lower upholstery](lower_nap.py). |

[Assembly](trim.py) fits the generated meshes in aircraft-root coordinates. The sources use millimetres as art units. The seat placement comes from the existing model. Shape, UV, surface and packing edits were made with Python. The model has no pilot and the loose webbing represents a vacant-seat pose.

Use `.venv/bin/python -B -m unittest discover -s production/flight/visual/cockpit-10` from the repository root for geometry, folded-end inheritance and swatch tests. Those tests do not load a saved model. The [reopen check](../cockpit-11/check_cabin.py) covers actual mesh data, intersections, texture regions and control movement in Blender.
