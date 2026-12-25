"""V78 · Move a painted break on the dorsal fairing, preserving its shape."""
import bpy
from cutline import get
from aft_ridge import change


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    return change('V29 • Dorsal strip','V76-edge.png','V78-cross.png',get('Spine'))
