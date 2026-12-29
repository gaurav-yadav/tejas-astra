"""V82 seat and centre grip. Dimensions are artwork choices in root-space mm."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
C08 = HERE.parent/'cockpit-08'
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE),str(C08)]
from forms import Part, Shape
import gaiter
import handgrip
import upholstery
import webbing

INPUT = ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V81.blend'
V81 = '2970cdb0fb44ee9822fd3e8918f89e071c492b4e1b280af6cf7059e94fa21d5c'
INSIDE = 'SM_TJ_In_'
MOVING = tuple(INSIDE+k for k in ('CentreGrip','GripCap','GripCrown','ThumbRest','BootBand'))
WEB = tuple(INSIDE+'ShoulderWeb_'+tag for tag in 'LR')
NAMES = (*MOVING,*WEB,'SM_TJ_Cushion','SM_TJ_Bolster_L','SM_TJ_Bolster_R',
         INSIDE+'CushionSeam',INSIDE+'Boot',INSIDE+'GripPlinth',INSIDE+'LapTab_L',INSIDE+'LapTab_R',
         INSIDE+'ConsoleReturn_L',INSIDE+'ConsoleReturn_R',
         INSIDE+'PanLoop',INSIDE+'LapEdge_L',INSIDE+'LapEdge_R',
         INSIDE+'SideHem_L',INSIDE+'SideHem_R')


class Kit:
    def __init__(self,seed):
        self.parts = {}
        self.seed = seed

    def part(self,name,frame=None):
        if name not in NAMES or name in self.parts:
            raise ValueError('Invalid or repeated seat object '+name)
        shape = self.parts[name] = Shape(name)
        return Part(shape, frame if frame is not None else lambda x,y,z:(x,y,z))

    def tiles(self):
        return {key for shape in self.parts.values() for key in shape.patches}


def shapes(seed):
    import surrounds
    import lap_hardware
    import pan_cord
    import lap_bands
    import side_hems
    kit = Kit(seed)
    for module in (handgrip,gaiter,upholstery,webbing,lap_hardware,surrounds,pan_cord,lap_bands,side_hems):
        module.build(kit)
    if set(kit.parts) != set(NAMES) or any(not item.vertices for item in kit.parts.values()):
        raise ValueError('Incomplete kit')
    return kit


def seed(scene):
    """Use the actual inherited attachment points and upper strap contours."""
    local = scene.objects['TJ • Root'].matrix_world.inverted()
    result = {}
    for name in WEB:
        obj = scene.objects[name]
        mx = local @ obj.matrix_world
        result[name] = [tuple((mx @ v.co)*1000.) for v in obj.data.vertices]
    return result
