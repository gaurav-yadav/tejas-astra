"""Exterior-readable, provisional empty-cabin dressing in root coordinates.

Existing seat, webbing, canopy and cockpit remain untouched. The coordinator
must inspect clearance and shading in all canopy poses after integration.
"""


def _ribbon(api, name, stations, material):
    """Make a softly folded strip from paired edge points."""
    verts = [point for pair in stations for point in pair]
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)
             for i in range(len(stations) - 1)]
    api.mesh(name, verts, faces, material, smooth=True)


def build(api):
    # The central head cushion already exists: these low side wings layer its
    # shoulder silhouette without a crossbar or a new overhead contour.
    for sign, suffix in ((1, "L"), (-1, "R")):
        def p(x, y, z):
            return (x, sign * y, z)

        _ribbon(api, "CabinShoulder" + suffix, [
            (p(2.785, .143, 2.610), p(2.776, .191, 2.601)),
            (p(2.815, .145, 2.574), p(2.802, .194, 2.559)),
            (p(2.850, .153, 2.504), p(2.837, .195, 2.489)),
            (p(2.872, .159, 2.440), p(2.864, .196, 2.430)),
        ], "SoftEdge")

        # An outer draped strip avoids the existing central seat web; its
        # slight changes of width and direction suggest soft folded fabric.
        _ribbon(api, "CabinDrape" + suffix, [
            (p(2.813, .164, 2.568), p(2.807, .192, 2.562)),
            (p(2.844, .164, 2.514), p(2.837, .193, 2.503)),
            (p(2.876, .171, 2.456), p(2.868, .198, 2.447)),
            (p(2.910, .174, 2.393), p(2.901, .201, 2.386)),
            (p(2.929, .164, 2.347), p(2.922, .193, 2.338)),
        ], "SeatTextile")

        # Loose, short lap fold; asymmetric station offsets avoid a rigid bar.
        _ribbon(api, "CabinLapFold" + suffix, [
            (p(3.015, .183, 2.278), p(3.034, .182, 2.280)),
            (p(3.058, .150, 2.278), p(3.071, .157, 2.282)),
            (p(3.090, .114, 2.274), p(3.105, .125, 2.277)),
            (p(3.117, .086, 2.270), p(3.134, .098, 2.273)),
        ], "Harness")

        # On the inward-facing tub wall, safely below the moving canopy rail.
        _ribbon(api, "CabinSide" + suffix, [
            (p(2.98, .270, 2.272), p(2.98, .270, 2.307)),
            (p(3.15, .269, 2.256), p(3.15, .269, 2.292)),
            (p(3.32, .269, 2.245), p(3.32, .269, 2.278)),
            (p(3.42, .268, 2.236), p(3.42, .268, 2.265)),
        ], "Liner")

        # Small facets follow the sloping aft deck, offset above its surface.
        _ribbon(api, "CabinAftLayer" + suffix, [
            (p(2.255, .100, 2.592), p(2.255, .153, 2.582)),
            (p(2.310, .103, 2.565), p(2.310, .154, 2.554)),
            (p(2.366, .104, 2.549), p(2.366, .150, 2.539)),
        ], "Graphite")

    # A small, shallow centre overlay follows the existing forward brow.
    _ribbon(api, "CabinBrowLayer", [
        ((3.538, -.11, 2.576), (3.538, .11, 2.576)),
        ((3.565, -.11, 2.583), (3.565, .11, 2.583)),
        ((3.592, -.10, 2.591), (3.592, .10, 2.591)),
    ], "SoftEdge")
