"""T01 material study for the r45 main and nose gear.

Gear-17/AW21_0242 and AW04_015 show dry running faces and darker
recesses between the light wheel rims. Finish-19f/AFP-LA5021 also
shows strong rim/centre separation, though light and motion blur
limit colour judgement. The r45 gallery main and leg views retain
the established V06 wear, wheel artwork and metallic highlights.
The added deposit distribution and strength are visual estimates.
"""


def _unit(g, value):
    return g.calc('MINIMUM', 1., g.calc('MAXIMUM', 0., value))


def gear(Layer, amount):
    g = Layer('Tyre shoulder sheen')
    # Both tyre sizes use the same slots. The normalized XZ profile
    # follows the inherited V06 shoulder field on each moving wheel.
    x, _, z = g.sep(g.node('TexCoord', 'Wheel profile').outputs['Generated'])
    dx = g.add(x, -.5)
    dz = g.add(z, -.5)
    radius = g.calc('SQRT', g.add(g.mul(dx, dx), g.mul(dz, dz)))
    shoulder = _unit(g, g.mad(radius, 1. / .11, -.37 / .11))
    dry = g.noise(42., 2.5, 'Broken shoulder sheen')
    rough = g.add(g.rough, g.mul(shoulder, g.mad(dry, .105, .008)))
    # The packed sidewall printing enters unchanged with the pigment.
    g.finish(g.pigment, rough, g.normal).place('Tyre', amount)

    g = Layer('Dry running band')
    _, y, _ = g.sep(g.node('TexCoord', 'Wheel width').outputs['Generated'])
    distance = g.calc('ABSOLUTE', g.add(y, -.5))
    centre = _unit(g, g.mad(distance, -2.75, 1.15))
    road = g.noise(28., 2.5, 'Broken road film')
    grain = g.noise(145., 2., 'Fine dry variation')
    film = g.mul(centre, g.mad(road, .60, .40))
    col = g.tint(g.pigment, g.mad(road, .26, .87), label='Rubber value')
    col = g.tint(col, (1.38, 1.32, 1.25, 1.), film, 'Muted dry road film')
    col = g.tint(col, g.mad(grain, .16, .92), label='Fine surface variation')
    rough = g.add(g.rough, g.mad(film, .085, g.mad(grain, .05, -.025)))
    g.finish(col, rough, g.normal).place('ContactBand', amount)

    # Actual main-disc users have the V01 material override. Keep its
    # packed relief and the nose wheel artwork as the starting inputs.
    g = Layer('Wheel face deposits')
    patches = g.noise(21., 2.5, 'Broken surface deposits')
    speckle = g.noise(106., 2., 'Fine deposit variation')
    film = g.mul(_unit(g, g.mad(patches, 3.2, -1.25)),
                 g.mad(speckle, .45, .55))
    col = g.tint(g.pigment, (.69, .67, .64, 1.), film, 'Quiet hub grime')
    rough = g.add(g.rough, g.mul(film, .085))
    hubs = g.finish(col, rough, g.normal)
    hubs.place('V01_MainDisc', amount)
    hubs.place('WheelFace', amount * .65)
    hubs.place('V02_MainOuterRecess', amount * .60)

    g = Layer('Cast paint patina')
    # The Cast slot is shared by the painted supports and forks on
    # both gear groups. Object-space breakup travels with the art.
    patches = g.noise(38., 2.5, 'Uneven painted finish')
    grain = g.noise(230., 2., 'Fine paint variation')
    film = _unit(g, g.mad(patches, 2.8, -1.04))
    col = g.tint(g.pigment, (.82, .80, .76, 1.), film, 'Light surface deposit')
    rough = g.add(g.rough, g.mad(film, .055, g.mad(grain, .07, -.025)))
    g.finish(col, rough, g.normal).place('Cast', amount * .80)
