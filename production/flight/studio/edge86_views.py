"""Inspect the tray, left return and both seat tapers in the V86 preview."""
from viewport import C08
import detail85_views

EDGE_VIEWS = {
    'Tray edge': ((3.229, -.083, 2.345), (3.199, -.225, 2.268), 23.8),
    'Left shelf': ((3.110, .112, 2.457), (3.340, .220, 2.310), 31.6),
    'Left bolster': ((3.045, .137, 2.644), (3.112, .202, 2.295), 21.6),
    'Right bolster': ((3.045, -.137, 2.644), (3.112, -.202, 2.295), 21.6),
}


def register(rig):
    if any(rig.scene.get(tag+' revision') != 'V86' for tag in ('C17','C18')):
        raise ValueError('Expected the V86 cockpit details')
    detail85_views.register(rig)
    if EDGE_VIEWS.keys() & C08.keys():
        raise ValueError('Duplicate inspection camera')
    C08.update(EDGE_VIEWS)
