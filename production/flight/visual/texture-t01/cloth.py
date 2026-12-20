"""T01 upholstery response on the existing r45 cushion and head pad.

DDR-2019-cockpit shows fine, dark cushion fabric under strong sunlight.
IAF-00m32s8 shows a dull, slightly uneven head pad. The r31 seatpan, pad
and shadeSeat views already carry the weave and fold relief. The broad
handling variation below is an art estimate; wear and exposure are uncertain.
"""


def cloth(Layer, amount):
    # The inventory gives the cushion and head pad widths as .450 and .2365 m.
    # A soft central contact field follows the existing seat centre plane.
    for name, title, half_width, scale, weight in (
        ('V31_PanCloth', 'Cushion cloth response', .20, 24., 1.),
        ('V05_HeadCloth', 'Head pad cloth response', .10, 32., .80),
    ):
        g = Layer(title)
        _, y, _ = g.sep(g.coords)
        centre = g.calc('MAXIMUM', 0.,
                        g.mad(g.mul(y, y), -1. / half_width**2, 1.),
                        label='Soft central contact')
        field = g.noise(scale, 2., 'Uneven cloth response')
        contact = g.mul(g.mul(centre, centre), field)

        # Neutral modulation retains the inherited pigment and woven pattern.
        tone = g.mad(field, .26, .87, label='Low contrast cloth variation')
        col = g.tint(g.pigment, tone, label='Quiet fabric tone')
        rough = g.add(g.rough, g.mul(contact, -.09))

        # Keep the original thread and fold normal inputs intact.
        g.finish(col, rough, g.normal).place(name, amount * weight)
