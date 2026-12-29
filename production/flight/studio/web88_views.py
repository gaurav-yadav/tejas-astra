"""Inspect the V88 turn in the lap belt, the cushion and both heel plates."""
from viewport import C08
import flank87_views

BELT_VIEWS = {
    'Low strap': ((3.140, .152, 2.341), (3.094, .025, 2.267), 25.5),
    'Over keeper': ((3.133, -.082, 2.322), (3.079, .048, 2.266), 26.0),
    'Pan cover': ((2.939, .018, 2.636), (3.049, 0., 2.255), 23.6),
    'Heel plates': ((3.285, 0., 2.460), (3.305, 0., 2.140), 24.0),
}


def register(rig):
    if any(rig.scene.get(tag+' revision') != 'V88' for tag in ('C21','C22')):
        raise ValueError('Expected the V88 seat and tread')
    flank87_views.register(rig)
    if BELT_VIEWS.keys() & C08.keys():
        raise ValueError('Duplicate inspection camera')
    C08.update(BELT_VIEWS)
