"""Vacant seat artwork on V82. Preserve the working web attachments and side warning art."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
C09 = HERE.parent/'cockpit-09'
C08 = HERE.parent/'cockpit-08'
sys.path[:0] = [str(HERE),str(C09),str(C08)]
from forms import Part, Shape
import back_pad, head_pad, neck_folds, shoulder_edges, web_sliders

LAP = tuple('SM_TJ_In_LapTab_'+side for side in 'LR')


def lap():
    import geometry,turnbacks
    kit = geometry.Kit(None)
    turnbacks.build(kit)
    if set(kit.parts)!=set(LAP):
        raise ValueError('Check folded strap ends')
    return kit


SOURCE = ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V82.blend'
V82 = 'b38bb963119a77ff51ad691a08cd0f0469d582611ef7b1998bacd4862a21bfcf'
NAMES = ('SM_TJ_Backrest','SM_TJ_HeadPad','SM_TJ_In_HeadBorder',
         *('SM_TJ_'+key+'_'+side for key in ('ShoulderPad','SeatSide','In_TrimPanel',
            'In_NeckFold','In_WebSlider','In_Adjuster') for side in 'LR'))


class UpperSeat:
    def __init__(self):
        self.parts = {}
        for module in (head_pad,back_pad,neck_folds,web_sliders,shoulder_edges):
            module.build(self)
        if self.parts.keys()!=set(NAMES) or any(not x.faces for x in self.parts.values()):
            raise ValueError('Incomplete upper seat')

    def part(self,name,frame=None):
        if name not in NAMES or name in self.parts:
            raise ValueError('Unexpected seat component '+name)
        part = self.parts[name] = Shape(name)
        return Part(part,frame or (lambda x,y,z:(x,y,z)))

    def tiles(self):
        return {k for p in self.parts.values() for k in p.patches}
