"""Original forebody warning artwork for the Mac checkpoint 04 paint plates."""


def triangle(p, x, y):
    """Ejection-seat warning, centred on the inherited fuselage paint anchor."""
    white = "f3f1e9"
    red = "c62a3b"
    text_red = "b52236"

    def placed(points):
        return [(x + dx, y + dy) for dx, dy in points]

    # J (port), WAC (starboard) and V07/08 show a pale field, narrow red
    # perimeter and a smaller red centre. Width is about 0.71 of the roundel.
    outer = [(-0.099, 0.064), (0.099, 0.064), (0.104, 0.058),
             (0.004, -0.123), (0.0, -0.126), (-0.004, -0.123), (-0.104, 0.058)]
    border = [(-0.096, 0.060), (0.096, 0.060), (0.100, 0.055),
              (0.003, -0.117), (0.0, -0.120), (-0.003, -0.117), (-0.100, 0.055)]
    p.poly(placed(outer), white)
    p.poly(placed(border), None, red, 0.0025)
    p.poly(placed([(-0.054, 0.023), (0.054, 0.023), (0.0, -0.074)]), red)

    p.label(x, y + 0.043, 0.093, 0.016, "DANGER", text_red, "body")
    p.label(x, y + 0.011, 0.081, 0.014, "EJECTION", white, "cond")
    p.label(x, y - 0.007, 0.042, 0.014, "SEAT", white, "cond")

    # Plate.px reflects the position and Plate.label applies deg * p.sign.
    # World-space slopes keep both words upright along the displayed edges.
    p.label(x - 0.041, y - 0.026, 0.085, 0.015, "DANGER", text_red, "body", -61)
    p.label(x + 0.041, y - 0.026, 0.085, 0.015, "DANGER", text_red, "body", 61)


def intake(p):
    """Outlined intake warning on the active Cheeks plate side."""
    yellow = (239, 171, 53, 235)
    red = "c62a3b"
    # V08 and SP18 H show two nested aft-facing points, with the upper and
    # lower word fields formed by the same continuous outline. The point is
    # moved forward modestly to shorten the inherited projected mark by about 14%.
    chevron = [(0.714, 1.758), (1.650, 1.992), (1.671, 1.922),
               (1.072, 1.758), (1.661, 1.572), (1.640, 1.503)]
    p.poly(chevron, None, yellow, 0.0055)
    p.rect(1.465, 1.758, 0.373, 0.090, None, yellow, 0.0055)

    # The cheek colour shows through each outlined field. Spaced caps and the
    # sloping baselines follow the observed lettering. Plate handles the side
    # reflection, so the words retain their reading direction on both faces.
    p.label(1.539, 1.924, 0.145, 0.048, "J E T", red, "cond", 14)
    p.label(1.465, 1.758, 0.303, 0.047, "D A N G E R", red, "cond")
    p.label(1.472, 1.590, 0.272, 0.048, "I N T A K E", red, "cond", -16)
