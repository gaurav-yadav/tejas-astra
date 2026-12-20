"""T01 hood finish over the inherited r45 dielectric materials.

Local visual cues: Cockpit-19 LIMA-03m36s and DDR-2019-cockpit,
Cockpit-18 panel-oblique, and the r45 gallery brow/panel renders.
Paint and elastomer identity, grain size and handling marks are estimates.
Object-space bands follow the artwork extents in texture-t01/detail.log
and the r45 lip study. All texture scales are in inverse artwork metres.
"""


def _band(g, coord, centre, width, label):
    distance = g.calc('ABSOLUTE', g.add(coord, -centre))
    return g.calc('MAXIMUM', 0., g.mad(distance, -1. / width, 1.), label=label)


def _handling(g, front, shoulder, scale):
    patches = g.noise(scale, 2., 'Broken handling patches')
    broken = g.calc('MINIMUM', 1., g.calc('MAXIMUM', 0., g.mad(patches, 3., -1.35)))
    return g.mul(g.mul(front, shoulder), broken)


def hood(Layer, amount):
    # The dash slots use aircraft-space vertices; In_Shade has its own origin.
    # Soft bands select the pilot-side shoulder regions of each shell.
    for name, title, edge_x, edge_y, width_x, width_y in (
        ('V03_Dash', 'Dash powdercoat', 3.457, .235, .024, .085),
        ('V03_Hood', 'Hood powdercoat', -.052, .225, .022, .075),
    ):
        g = Layer(title)
        x, y, _ = g.sep(g.coords)
        front = _band(g, x, edge_x, width_x, 'Pilot-side edge')
        shoulder = _band(g, g.calc('ABSOLUTE', y), edge_y, width_y, 'Outer shoulders')
        wear = _handling(g, front, shoulder, 105.)

        mottle = g.noise(58., 2.5, 'Powdercoat variation (17 mm)')
        grain = g.noise(470., 2., 'Fine stipple (2 mm)')
        col = g.tint(g.pigment, g.mad(mottle, .24, .88), label='Charcoal tone variation')
        col = g.tint(col, (1.07, 1.02, .96, 1.), label='Quiet neutral charcoal')
        col = g.tint(col, g.mad(grain, .12, .94), label='Fine pigment grain')
        col = g.tint(col, (1.32, 1.27, 1.19, 1.), wear, 'Soft edge abrasion')

        rough = g.mad(g.rough, .65, g.mad(grain, .13, .18), 'Low-sheen paint')
        rough = g.add(rough, g.mul(wear, -.13))
        height = g.mul(g.add(grain, -.5), g.mad(wear, -.35, 1.))
        normal = g.bump(height, .00024, .19, 'Shallow textured coat')
        g.finish(col, rough, normal).place(name, amount)

    # Both lip and crest have local origins near the centre of the shroud.
    # A narrow faded band at the shoulders suggests occasional contact.
    g = Layer('Shroud rubber')
    x, y, _ = g.sep(g.coords)
    front = _band(g, x, -.004, .014, 'Near rolled edge')
    shoulder = _band(g, g.calc('ABSOLUTE', y), .057, .018, 'Corner contact')
    wear = _handling(g, front, shoulder, 195.)
    film = g.noise(98., 2., 'Rubber variation (10 mm)')
    grain = g.noise(620., 2., 'Fine rubber grain (1.6 mm)')
    col = g.tint(g.pigment, g.mad(film, .20, .90), label='Muted rubber variation')
    col = g.tint(col, (1.25, 1.23, 1.20, 1.), wear, 'Handled rubber')
    rough = g.mad(g.rough, .65, g.mad(grain, .11, .23), 'Matte rubber')
    rough = g.add(rough, g.mul(wear, -.12))
    height = g.mul(g.add(grain, -.5), g.mad(wear, -.45, 1.))
    normal = g.bump(height, .00016, .12, 'Fine elastomer relief')
    g.finish(col, rough, normal).place('Study_RubberLip', amount)
