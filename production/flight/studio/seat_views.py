"""Optional C09 camera angles for a single isolated Studio process."""
from viewport import C08

# The original viewport uses C08 as its aircraft-space camera registry.
# Fit the 16:9 Workbench frame at a little more distance than the stills.
SEAT_VIEWS = {
    'Centre grip': ((3.017, .044, 2.488), (3.228, 0, 2.314), 39.0),
    'Stick travel': ((3.181, -.162, 2.348), (3.214, 0, 2.281), 17.8),
    'Lap straps': ((3.184, .008, 2.711), (3.033, 0, 2.270), 22.0),
    'Vacant seat': ((3.293, -.012, 2.644), (2.940, 0, 2.421), 8.85),
}


def register(rig):
    if (rig.scene.get('C09 revision') != 'V82'
            or rig.scene.get('C08 revision') != 'V81' or C08.keys() & SEAT_VIEWS.keys()):
        raise ValueError('Expected a fresh Studio process and the V82 controls')
    C08.update(SEAT_VIEWS)
