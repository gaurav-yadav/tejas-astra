"""Camera study in TJ • Root local artwork coordinates.

Transform eye AND focus by the parked root's matrix_world before aiming the
Blender camera using (focus-eye).to_track_quat('-Z','Y'). Use PERSP, HORIZONTAL
fit, sensor_width=36, zero shifts/roll and square pixels, as a perspective
alternative to live3d/views.py and capture.py's 16:9 orthographic framing.
The same panel region is used with the canopy raised or closed. It estimates
framing, not visibility through glass or occlusion. The open lid can extend
out of frame on the close cameras.
"""
from itertools import product
from math import atan, ceil, degrees, floor, hypot

SENSOR, ASPECT = 36., 16/9


def unit(v):
    length = hypot(*v)
    return tuple(x/length for x in v)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def minus(a, b):
    return tuple(x-y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    i, j, k = b
    return (y*k-z*j, z*i-x*k, x*j-y*i)


def camera(focus, span, side=1, lens=72.):
    direction = unit((-1.04, side, .82))
    eye = tuple(x+d*span*lens/SENSOR for x, d in zip(focus, direction))
    return dict(eye=eye, focus=focus, lens=lens, span=span,
                hfov_deg=degrees(2*atan(SENSOR/(2*lens))))


VIEWS = {
    'canopy': camera((3.16, .035, 2.47), 2.15),
    'nose': camera((3.25, .1, 2.03), 8.23),
    'full': camera((-1.37, 0., 1.55), 15.8),
    'opposite': camera((-1.37, 0., 1.55), 15.8, -1),
    'canopyR': camera((3.16, -.035, 2.47), 2.15, -1),
    'noseR': camera((3.25, -.1, 2.03), 8.23, -1),
}


def project(cam, point, aspect=ASPECT):
    """Normalized top-left image coordinates, intentionally unclipped."""
    forward = unit(minus(cam['focus'], cam['eye']))
    right = unit(cross(forward, (0., 0., 1.)))
    up = cross(right, forward)
    delta = minus(point, cam['eye'])
    depth = dot(delta, forward)
    if depth <= 0:
        raise ValueError('Point lies behind the camera')
    scale = cam['lens'] / (SENSOR * depth)
    return (.5 + scale*dot(delta, right), .5 - aspect*scale*dot(delta, up))


def bounds(cam, points, aspect=ASPECT):
    xs, ys = zip(*(project(cam, p, aspect) for p in points))
    return min(xs), min(ys), max(xs), max(ys)


# Rounded, padded envelopes from evidence/mac-visual-r07/measurements.json
# and P4-r08/audit.json. Split by component to avoid fictitious box corners
# such as a fin-height wingtip at the nose. No backdrop, tanks or open canopy.
CANOPY = tuple(product((2.13, 3.64), (-.49, .49), (2.13, 3.06)))
NOSE = tuple(product((1.05, 4.87), (-1.22, 1.22), (1.26, 2.91))) + tuple(
    product((4.8, 6.95), (-.68, .68), (1.38, 2.94)))
AIRFRAME = CANOPY + NOSE + tuple(
    p for box in (
        ((-6.70, 4.9), (-1.25, 1.25), (1.21, 2.96)),   # body
        ((-6.62, -2.7), (-.28, .28), (2.40, 4.55)),    # fin
        ((-5.9, 2.8), (-4.20, 4.20), (1.58, 2.47)),    # wing panels
        ((-2.1, 3.1), (-1.68, 1.68), (-.04, 1.62)),    # parked gear
    ) for p in product(*box))

# Earlier root-local reference picks, not a fresh V80 mesh extraction.
# .research/mac-visual-r21/points.json, Display_left, Display_right, Display_centre
DISPLAYS = tuple((x, side*y, z) for side in (-1, 1) for y in (.09375, .20825)
                 for x, z in ((3.378330, 2.304699), (3.400177, 2.417095))) + tuple(
    (x, y, z) for y in (-.055, .055) for x, z in ((3.355832, 2.230886), (3.376821, 2.338865)))
# .research/mac-visual-r07/picks.json, from r07/landmarks.py
CABIN_POINTS = DISPLAYS + ((2.916968, 0., 2.979024), (3.531042, 0., 2.845315),
                           (2.200161, 0., 2.863919))
LANDMARKS = CABIN_POINTS + ((6.876, 0., 1.736), (-6.579995, 0., 2.02),
                           (-5.781345, 0., 4.399671), (5.852495, -.594, 2.84815),
                           (-4.849517, 4.1, 1.785465), (-4.849517, -4.1, 1.785465))


def canopy_xyxy(cam, aspect=ASPECT):
    """Conservative normalized crop. Tight close-up intentionally cuts box corners."""
    return tuple(min(1., max(0., v)) for v in bounds(cam, CANOPY + CABIN_POINTS, aspect))


def region(cam, width, height):
    """Outward-rounded xyxy, right/bottom exclusive, for distance_compare."""
    xyxy = canopy_xyxy(cam, width/height)
    return tuple(fn(v*size) for v, size, fn in zip(
        xyxy, (width, height, width, height), (floor, floor, ceil, ceil)))


if __name__ == '__main__':
    for key, cam in VIEWS.items():
        print(key, cam)
        print('canopy xyxy:', tuple(round(x, 5) for x in canopy_xyxy(cam)))
        if key in ('full', 'opposite'):
            print('airframe envelope:', tuple(round(x, 5) for x in bounds(cam, AIRFRAME)))
