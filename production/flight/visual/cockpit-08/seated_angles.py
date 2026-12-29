"""Additional C08 angles with a fixed pilot eye and the R3 angular range.

Use the same CLI as render.py. These diagnostic orientations do not imply
a tracked head position, in-game projection, or physical travel limits.
"""
from pathlib import Path
import re
import sys

SCRIPT = Path(__file__).resolve()
ROOT = SCRIPT.parents[4]
VIEWS = ROOT / 'production/flight/windows/phase7/Mods/aircraft/TejasV80/Views.lua'
# Positive yaw looks left in art coordinates. Pitch is positive up.
# Horizontal FOV is interpreted as a rectilinear lens for this Blender study.
ANGLES = {
    'snap': (0., -15., 93.),
    'limitWide': (0., -40., 140.),
    'portIdle': (33., -37.6, 45.),
    'portFull': (33., -37.6, 45.),
    'limitTight': (31.2, -42.1, 20.),
    'starboardBank': (-31., -37.6, 45.),
    'limitDown': (0., -80., 93.),
}


def parameters():
    text = VIEWS.read_text(encoding='utf-8')

    def numbers(key):
        body = re.search(r'\b' + key + r'\s*=\s*\{([^}]*)\}', text).group(1)
        return tuple(float(x) for x in body.split(','))

    def scalar(key):
        return float(re.search(r'\b' + key + r'\s*=\s*([-.\d]+)', text).group(1))

    eye = numbers('CockpitLocalPoint')
    angles = numbers('CameraAngleLimits')
    zoom = numbers('CameraViewAngleLimits')
    snap = tuple(scalar(k) for k in ['hAngle','vAngle','viewAngle'])
    if (eye != (2.875,1.690,0.) or angles != (200.,-80.,90.) or zoom != (20.,140.) or
            snap != ANGLES['snap'] or numbers('EyePoint') != (0.,0.,0.) or
            any(scalar(k) for k in ['x_trans','y_trans','z_trans','rollAngle'])):
        raise ValueError('Review the R3 pilot viewpoint and limits')
    for key,(yaw,pitch,fov) in ANGLES.items():
        if not (abs(yaw)<=angles[0] and angles[1]<=pitch<=angles[2] and zoom[0]<=fov<=zoom[1]):
            raise ValueError(key)
    return eye,angles,zoom


def main():
    sys.path.insert(0,str(SCRIPT.parent))
    from mathutils import Vector
    import bpy
    import render
    eye,_,_ = parameters()
    root = bpy.context.scene.objects['TJ • Root']
    local = root.matrix_world.inverted() @ Vector((eye[0],0.,eye[1]+.70))
    if (local-Vector(render.PILOT['lap'][0])).length>1e-5:
        raise ValueError('Expected the parked V81 aircraft frame')
    render.JOBS = tuple(name+'.day' for name in ANGLES)
    render.PILOT.update({k:(tuple(local),yaw,-pitch,0.,fov) for k,(yaw,pitch,fov) in ANGLES.items()})
    render.POWER['portFull'] = 1.
    render.main()


if __name__=='__main__':
    main()
