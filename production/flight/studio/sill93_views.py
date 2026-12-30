"""Two fixed corner views of the V93 canopy and sill junctions."""
from viewport import C08
import deck92_views

ENDS = {
    'Left sill end': ((3.250, .147, 2.346), (3.442, .353, 2.344), 39.8),
    'Right sill end': ((3.250, -.147, 2.346), (3.442, -.353, 2.344), 39.8),
}


def register(rig):
    obj = rig.scene.objects.get('SM_TJ_In_SillEnds')
    if obj is None or obj.parent != rig.scene.objects['TJ • Root'] or 'C31' not in obj:
        raise ValueError('Expected both V93 fixed sill ends')
    deck92_views.register(rig)
    if ENDS.keys() & C08.keys():
        raise ValueError('Duplicate sill camera')
    C08.update(ENDS)
