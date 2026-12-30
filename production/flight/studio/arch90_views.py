"""Inspect the right canopy lining on V90, from inside the parked aircraft."""
from viewport import C08
import relief89_views

ARCH_VIEWS = {
    'Right fitting': ((3.285, -.321, 2.533), (3.459, -.375, 2.479), 38.2),
    'Upper return': ((3.245, -.108, 2.662), (3.470, -.150, 2.757), 34.8),
    'Below mirror': ((3.136, -.094, 2.609), (3.465, -.356, 2.518), 38.3),
    'Across frame': ((2.919, 0., 2.604), (3.452, 0., 2.605), 22.5),
}


def register(rig):
    if any(rig.scene.get(tag+' revision') != 'V90' for tag in ('C25','C26')):
        raise ValueError('Expected V90 canopy fittings')
    relief89_views.register(rig)
    if ARCH_VIEWS.keys() & C08.keys():
        raise ValueError('Duplicate inspection camera')
    C08.update(ARCH_VIEWS)
