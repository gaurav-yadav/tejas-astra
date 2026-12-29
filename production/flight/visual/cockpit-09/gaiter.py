"""Fixed C09 grip surround, in aircraft-root model mm."""
from math import cos, sin, tau


def _plinth(part):
    # Retain the clipped corners and the step above the tub.
    def ledge(bottom, top, w, d, clip, bevel, material):
        rings = []
        for z, inset in ((bottom, bevel), (bottom+bevel, 0),
                         (top-bevel, 0), (top, bevel)):
            a, b = w-inset, d-inset
            c = clip-.58*inset
            rings.append([(3289+x, y, z) for x, y in (
                (a, b-c), (a-c, b), (c-a, b), (-a, b-c),
                (-a, c-b), (c-a, -b), (a-c, -b), (a, c-b))])
        part.rows(rings, material, smooth=False)

    ledge(2136, 2186, 60, 56.5, 9, 1.3, 'graphite')
    ledge(2185, 2192.5, 59, 55.5, 7, .8, 'oxide')
    ledge(2192, 2195.5, 56.5, 52, 6, .7, 'gunmetal')
    ledge(2195, 2197, 51.5, 47.5, 7, .45, 'gasket')
    for x in (3240, 3338):
        for y in (-45, 45):
            part.disc(x, y, 2196.4, 3.9, 2.2, 'black', n=16, b=.35)
            part.disc(x, y, 2197.5, 2.55, 1.4, 'steel', n=16, b=.32, tile='slot')


def _boot(part):
    # Broad, uneven gathers. Offset the valleys as they climb and let the
    # material bunch more on the short side of the slope.
    # z, centre x, half spans, squareness, edge rise, gather, drape
    stations = [
        (2196, 3287, 47.8, 42.8, 3.5, 0, 0, 0),
        (2197.5, 3287, 49, 44, 5, 0, 0, 0),
        (2199, 3287, 48.8, 43.8, 5, 0, .1, .2),
        (2201, 3287, 47, 42, 4.7, .2, .45, .7),
        (2203, 3286, 43, 39, 4.3, .6, .85, 1.1),
        (2206, 3285, 42, 38, 4, 1, 1, 1.4),
        (2209, 3284, 40, 36, 3.7, 1.6, .85, 1.6),
        (2211, 3283, 36, 32, 3.4, 2, .7, 1.6),
        (2213, 3282, 35, 31, 3.2, 2.3, .95, 1.8),
        (2216, 3281, 34, 30, 3, 2.9, 1, 1.6),
        (2219, 3279, 31, 27, 2.7, 3.6, .78, 1.3),
        (2221, 3277, 28, 24, 2.4, 4.6, .6, .85),
        (2224, 3276, 26, 23, 2.2, 6, .42, .5),
        (2226, 3275, 24, 22, 2, 7, .21, .3),
        # Turn under the tilted BootBand and close inside its lower lip.
        (2228, 3274, 21.5, 21.5, 2, 8, 0, 0),
        (2231, 3273, 19, 20, 2, 7, 0, 0),
        (2232, 3272.6, 10, 11, 2, 3.7, 0, 0),
    ]
    rings = [[] for _ in stations]
    for i in range(64):
        angle = tau*i/64
        u, v = cos(angle), sin(angle)
        sag = sin(3*angle+.5) + .58*cos(5*angle-.8)
        for ring, (z, x, a, b, power, rise, gather, drape) in zip(rings, stations):
            phase = angle + .009*(z-2211) + .08*sin(3*angle)
            tuck = 2.3*cos(7*phase) - .85*cos(14*phase) + 1.35*sin(4*phase+.7)
            radius = (abs(u)**power + abs(v)**power)**(-1/power)
            fold = gather*tuck*(1-.2*u)
            ring.append((x+u*(a*radius+fold), v*(b*radius+fold),
                         z+rise*u+drape*sag))
    part.rows(rings, 'rubber', side_tile='fold')


def build(kit):
    _boot(kit.part('SM_TJ_In_Boot'))
    _plinth(kit.part('SM_TJ_In_GripPlinth'))
