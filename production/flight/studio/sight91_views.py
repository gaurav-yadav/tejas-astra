"""Inspect the right pad and both outer pedal returns on the complete V91."""
from viewport import C08
import arch90_views

SIGHT_VIEWS = {
    'Dial clearance': ((2.877, -.004, 2.655), (3.169, -.221, 2.297), 36.4),
    'Crown seam': ((3.306, -.101, 2.448), (3.120, -.196, 2.332), 34.7),
    'Left pedal fold': ((3.304, .134, 2.254), (3.449, .172, 2.201), 22.6),
    'Right pedal fold': ((3.304, -.134, 2.254), (3.449, -.172, 2.201), 22.6),
}


def register(rig):
    if any(rig.scene.get(tag+' revision') != 'V91' for tag in ('C27','C28')):
        raise ValueError('Expected V91 seat and pedals')
    arch90_views.register(rig)
    if SIGHT_VIEWS.keys() & C08.keys():
        raise ValueError('Duplicate inspection camera')
    C08.update(SIGHT_VIEWS)
