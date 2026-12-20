"""T01 optional shell finish, in the shared r45 tank object coordinates.

Guide 18 (AW_00-25) shows dark reflective ends and restrained face marks.
Guide 19 (AW_03-34) shows a mostly quiet satin body with two visible returns.
The inherited artwork and normal inputs remain the basis of all three layers.
"""


def tanks(Layer, amount):
    g = Layer('Tank shell satin')
    x, _, _ = g.sep(g.coords)
    broad = g.noise(1.65, 3., 'Quiet paint variation')
    mist = g.noise(12., 2.5, 'Uneven satin')
    tone = g.mad(broad, .20, g.mad(mist, .07, .865), 'Paint value')
    col = g.tint(g.pigment, tone, label='Retain grey paint')

    # Local X runs from -3.36 to 1.99 in the saved art. The aft and
    # forward returns use the existing artist seam centres from
    # production/exterior/tanks.py. Their correspondence to guide 19 is
    # approximate; the intermediate join at -.35 has weaker photo evidence.
    islands = g.noise(7.2, 2.3, 'Scattered deposit')
    patches = g.calc('MINIMUM', 1., g.calc('MAXIMUM', 0., g.mad(islands, 5., -2.55)))
    deposits = []
    for centre, width, strength in ((-2.111, .115, .55), (.420, .155, .80)):
        dist = g.calc('ABSOLUTE', g.add(x, -centre), label=f'Return at {centre:g}')
        fade = g.calc('MAXIMUM', 0., g.mad(dist, -1. / width, 1.))
        envelope = g.mul(fade, fade)
        deposits.append(g.mul(envelope, strength))
    dirt = g.mul(patches, g.add(*deposits))
    col = g.tint(col, (.89, .87, .83, 1.), dirt, 'Light dirt near returns')
    rough = g.mad(g.rough, .55, g.mad(broad, .16, g.mad(mist, .08, .08)), 'Shell satin')
    rough = g.add(rough, g.mul(dirt, .07))
    g.finish(col, rough, g.normal).place('TankGrey', amount)

    # A smooth dark cap with a broad, moving highlight as in guide 18.
    g = Layer('Tank cap satin')
    haze = g.noise(16., 2., 'Minor finish variation')
    col = g.tint(g.pigment, g.mad(haze, .10, .96), label='Dark cap paint')
    rough = g.mad(g.rough, .64, g.mad(haze, .075, .035), 'Cap sheen')
    g.finish(col, rough, g.normal).place('TankCap', amount)

    # TankJoin serves the shell lines and the small upper blend. Use only
    # mild local variation here so the inherited transition stays restrained.
    g = Layer('Tank join satin')
    patch = g.noise(9.5, 2.5, 'Uneven return finish')
    col = g.tint(g.pigment, g.mad(patch, .14, .97), label='Soft return value')
    rough = g.add(g.rough, g.mad(patch, .10, -.05))
    g.finish(col, rough, g.normal).place('TankJoin', amount)
