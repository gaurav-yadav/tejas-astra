"""Detail angles for C12 / C13. The pilot eye stays in its original position."""
from viewport import C08
import cabin_views

STATION_VIEWS = {
    'Pedal face': ((3.258, .078, 2.252), (3.434, .138, 2.192), 26.8),
    'Left keys': ((3.193, .120, 2.437), (3.336, .231, 2.274), 39.8),
    'Right lenses': ((3.173, -.140, 2.419), (3.338, -.225, 2.292), 40.5),
    'Grip back': ((3.329, .142, 2.357), (3.238, 0., 2.323), 23.2),
}


def register(rig):
    if (rig.scene.get('C12 revision') != 'V84' or rig.scene.get('C13 revision') != 'V84'):
        raise ValueError('Expected the V84 pilot station')
    cabin_views.register(rig)
    if STATION_VIEWS.keys() & C08.keys():
        raise ValueError('Duplicate camera')
    C08.update(STATION_VIEWS)
