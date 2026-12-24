"""A1 closed underside study. All coordinates are provisional image proportions.

References/Mk1-fZs1dI_lHNo/detail/f20533.jpg (14:16.40), viewed as stored.
Look up at the belly, nose RIGHT, tail left. U increases toward the nose
from the painted skin / rear metal join (0) past the forward edge of the
numbered covers (.91) to the end of the small offset group (1).
V increases down the picture from the upper cover's
outer edge (0) through the centreline (.5) to the lower outer edge (1).
Use the span at the digits as a constant width guide even aft of the doors.

Fit in sections. The wide aft corners of the cover pair are at u=.63,
the narrow throat at .78 and the wavy join beside the digits at .84.
The inner edges at the row are v=.32 and .68. Align to the corresponding
closed 97 outlines before fitting individual marks. The older under.png
has a much narrower centre gap. Clip at actual joins and assign each
fragment to its own skin. The photo cannot resolve panel ownership.

f17478 (12:08.98) confirms order and offset. frames/0521 and 0640 confirm
the main row and rectangle at distance. Keep these broad marks first.
Use the grille lips for shallow relief if needed. Drop lattice and tiny
accents first at distance. Existing amber and pale centre marks in the
r45 belly view are registration cues only (roughly u=.16 and .21).
"""

# Suggested sRGB paint swatches. Lip response should follow local lighting.
TONES = {
    "seam": "#59656c",
    "panel": "#78858d",
    "lip": "#98a2a6",
    "liner": "#47545d",
    "well": "#232e37",
    "facet": "#364550",
    "rib": "#56636b",
    "amber": "#b98b44",
}


def _box(left, top, right, bottom, cut=0):
    """Clip the corners equally in the roughly 3.2:1 study frame."""
    if not cut:
        return ((left, top), (right, top), (right, bottom), (left, bottom))
    rise = 3.2 * cut
    return (
        (left + cut, top), (right - cut, top),
        (right, top + rise), (right, bottom - rise),
        (right - cut, bottom), (left + cut, bottom),
        (left, bottom - rise), (left, top + rise),
    )


def _grille(v):
    # A short taper toward the nose. Omit the long sunlight shadow.
    layers = [
        ("panel", ((.123, v-.040), (.193, v-.040), (.237, v-.021),
                   (.242, v), (.230, v+.024), (.191, v+.040), (.123, v+.040))),
        ("liner", _box(.119, v-.043, .191, v+.043, .003)),
        ("lip", _box(.121, v-.037, .189, v+.037, .002)),
        ("well", _box(.125, v-.029, .185, v+.029, .001)),
    ]
    # Simplified cadence. Individual cell count varies in apparent clarity.
    for u in (.135, .145, .155, .165, .175):
        layers.append(("rib", _box(u-.0007, v-.029, u+.0007, v+.029)))
    for y in (v-.010, v+.010):
        layers.append(("rib", _box(.125, y-.002, .185, y+.002)))
    return tuple(layers)


def motifs():
    """Return {name: ((tone, ((u, v), ...)), ...)} in back-to-front order.

    Each polygon is filled, implicitly closed and clockwise in the photo.
    Each name stands alone in the same UV frame. Upper/lower refer to the
    image. Omit optional marks independently. No side mirroring is implied.
    """
    marks = {}
    for index, u in enumerate((.871, .887, .903, .919), start=1):
        marks[f"slot_{index}"] = (
            ("liner", _box(u-.003, .411, u+.003, .589, .002)),
            ("well", _box(u-.002, .416, u+.002, .584, .0015)),
        )

    # The divider lies just below the midpoint of the offset field.
    marks["divided"] = (
        ("liner", _box(.747, .471, .775, .693, .002)),
        ("well", _box(.749, .477, .773, .687, .001)),
        ("rib", _box(.749, .580, .773, .595)),
        ("lip", _box(.751, .580, .771, .584)),
    )
    marks["inset_upper"] = (
        ("seam", _box(.581, .173, .681, .407, .003)),
        ("panel", _box(.583, .179, .679, .401, .002)),
        ("liner", ((.597, .268), (.650, .315), (.597, .349))),
        ("facet", ((.599, .278), (.646, .315), (.599, .341))),
        ("well", ((.599, .278), (.646, .315), (.599, .312))),
    )
    marks["inset_lower"] = (
        ("seam", _box(.581, .472, .681, .644, .003)),
        ("panel", _box(.583, .478, .679, .638, .002)),
        ("liner", ((.597, .505), (.650, .554), (.597, .594))),
        ("facet", ((.599, .516), (.646, .554), (.599, .584))),
        ("well", ((.599, .516), (.646, .554), (.599, .551))),
    )
    marks["grille_upper"] = _grille(.074)
    marks["grille_lower"] = _grille(.953)

    # Close-only, provisional. The small wedge occurs in the upper frame
    # in both detail views. The short group is clearest in f20532/20533.
    marks["optional_wedge"] = (
        ("facet", ((.629, .240), (.650, .257), (.629, .274))),
    )
    marks["optional_tick"] = (
        ("amber", _box(.647, .277, .655, .297, .002)),
    )
    # Extend the drawing past the cover edge for this one-sided cluster.
    marks["optional_forward"] = tuple(
        ("facet", _box(u-.0015, .267, u+.0015, .304, .0007))
        for u in (1.049, 1.056, 1.067, 1.079, 1.086)
    )
    return {
        name: tuple(
            (tone, tuple((u * .91, v) for u, v in polygon))
            for tone, polygon in layers
        )
        for name, layers in marks.items()
    }
