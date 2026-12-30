"""Keep both V92 control groups visible beyond the front-panel framing."""
from viewport import C08
import sight91_views

DECK_VIEWS = {
    'Key clearance': ((3.250, .160, 2.445), (3.343, .232, 2.301), 38.4),
    'Left end': ((3.246, .130, 2.330), (3.343, .248, 2.311), 34.0),
    'Front inserts': ((3.153, -.189, 2.356), (3.226, -.231, 2.278), 32.2),
    'Rear inserts': ((3.194, -.217, 2.385), (3.229, -.230, 2.277), 32.0),
}


def register(rig):
    if any(rig.scene.get(tag+' revision') != 'V92' for tag in ('C29','C30')):
        raise ValueError('Expected V92 left upright and right tips')
    sight91_views.register(rig)
    if DECK_VIEWS.keys() & C08.keys():
        raise ValueError('Duplicate inspection camera')
    C08.update(DECK_VIEWS)
