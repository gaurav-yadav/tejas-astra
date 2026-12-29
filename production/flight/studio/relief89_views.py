"""Close inspection of the V89 tray edge, two right plates and both pans."""
from viewport import C08
import web88_views

RELIEF_VIEWS = {
    'Tray return': ((3.194, -.118, 2.318), (3.223, -.194, 2.266), 30.6),
    'Right plates': ((3.176, -.194, 2.385), (3.279, -.225, 2.272), 29.2),
    'Left joint': ((3.227, .108, 2.276), (3.363, .114, 2.155), 25.6),
    'Right joint': ((3.227, -.108, 2.276), (3.363, -.114, 2.155), 25.6),
}


def register(rig):
    if any(rig.scene.get(tag+' revision') != 'V89' for tag in ('C23','C24')):
        raise ValueError('Expected the V89 console and floor relief')
    web88_views.register(rig)
    if RELIEF_VIEWS.keys() & C08.keys():
        raise ValueError('Duplicate inspection camera')
    C08.update(RELIEF_VIEWS)
