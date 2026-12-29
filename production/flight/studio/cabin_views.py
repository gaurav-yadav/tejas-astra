"""Inspection positions on an isolated V83 copy. Never move the normal eye."""
from viewport import C08
import seat_views

CABIN_VIEWS = {
    'Head pad': ((3.246, .013, 2.667), (2.786, 0, 2.607), 24.8),
    'Shoulder web': ((3.040, -.065, 2.658), (2.832, .143, 2.552), 20.3),
    'Left ledge': ((3.148, .04, 2.606), (3.21, .348, 2.343), 22.7),
    'Right ledge': ((3.148, -.04, 2.606), (3.21, -.348, 2.343), 22.7),
}


def register(rig):
    if (rig.scene.get('C10 revision') != 'V83' or rig.scene.get('C11 revision') != 'V83'
            or CABIN_VIEWS.keys() & (C08.keys() | seat_views.SEAT_VIEWS.keys())):
        raise ValueError('Expected a fresh Studio process and the V83 cabin')
    seat_views.register(rig)
    C08.update(CABIN_VIEWS)
