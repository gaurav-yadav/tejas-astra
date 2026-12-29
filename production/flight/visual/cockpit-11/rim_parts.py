"""C11 side trim in the same V82 root frame used for the upper seat."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
C10 = HERE.parent/'cockpit-10'
sys.path[:0] = [str(HERE),str(C10)]
import upper
from forms import Shape,Part
import seal,ledge

SILLS = tuple('SM_TJ_In_SillLiner_'+side for side in 'LR')
NAMES = SILLS


def source(scene):
    root = scene.objects['TJ • Root'].matrix_world.inverted()
    result = {}
    for name in NAMES:
        obj = scene.objects[name]
        matrix = root @ obj.matrix_world
        result[name] = [tuple(x*1000 for x in matrix@v.co) for v in obj.data.vertices]
    return result


class Trim:
    def __init__(self,baseline):
        if set(baseline)!=set(NAMES):
            raise ValueError('C11 requires both original liners')
        self.parts = {}
        for key,count in zip(SILLS,(133,154)):
            points = baseline[key]
            if len(points)!=count:
                raise ValueError('Check V82 liner '+key)
            item = self.parts[key] = Shape(key)
            part = Part(item,lambda x,y,z:(x,y,z))
            seal.build(part,key[-1],points)
            ledge.build(part,key[-1],points)

    def tiles(self):
        return {key for s in self.parts.values() for key in s.patches}
