"""Close inspections of the V85 pilot controls. Keep the fitted flight eye unchanged."""
from viewport import C08
import station_views

DETAIL_VIEWS = {
    'Throttle shell': ((3.050, .151, 2.486), (3.210, .243, 2.390), 40.0),
    'Right dials': ((3.185, -.196, 2.453), (3.204, -.244, 2.271), 23.0),
    'Right pedal': ((3.235, -.101, 2.276), (3.377, -.121, 2.194), 18.5),
    'Boot folds': ((3.368, -.107, 2.306), (3.275, 0., 2.235), 22.3),
}


def register(rig):
    if any(rig.scene.get(tag+' revision') != 'V85' for tag in ('C14','C15')):
        raise ValueError('Expected the V85 cockpit details')
    station_views.register(rig)
    if DETAIL_VIEWS.keys() & C08.keys():
        raise ValueError('Duplicate inspection camera')
    C08.update(DETAIL_VIEWS)
