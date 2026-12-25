"""V76. Wrap the new lower edge around the existing dorsal join."""
import bpy
from cutline import get
from aft_ridge import change


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    spine=get('Spine')
    shoulder=get('Body')
    assert spine.data.materials[0].name=='M_TJ_V29Spine_Airframe'
    assert shoulder.data.materials[0].name=='M_TJ_V10Quarter_V6_Airframe'
    return dict(top=change('V29 • Dorsal strip','V69-spine.png','V76-edge.png',spine),
                sill=change('V10 • Brake surround','V68-step.png','V76-shoulder.png',shoulder))
