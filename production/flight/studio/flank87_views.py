"""Inspect the V87 cockpit liners and the two corners below the outer displays."""
from viewport import C08
import edge86_views

FLANK_VIEWS = {
    'Left liner': ((3.078, .113, 2.435), (3.251, .309, 2.310), 27.5),
    'Right liner': ((3.078, -.113, 2.435), (3.251, -.309, 2.310), 27.5),
    'Left corner': ((3.189, .168, 2.361), (3.351, .242, 2.302), 25.4),
    'Right corner': ((3.189, -.168, 2.361), (3.351, -.242, 2.302), 25.4),
}


def register(rig):
    if any(rig.scene.get(tag+' revision') != 'V87' for tag in ('C19','C20')):
        raise ValueError('Expected the V87 cockpit liners')
    edge86_views.register(rig)
    if FLANK_VIEWS.keys() & C08.keys():
        raise ValueError('Duplicate inspection camera')
    C08.update(FLANK_VIEWS)
