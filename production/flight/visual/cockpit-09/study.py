"""Capture matched V81 / V82 seat views. Angles are art inspection cameras."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
C08 = HERE.parent/'cockpit-08'
sys.path.insert(0,str(C08))
import seated_angles

# Eye, look target, field width at target and aspect ratio in the local art frame.
DETAIL = {
    'centre': ((3.017,.044,2.488),(3.228,0,2.314),.174,1.51),
    'knuckle': ((3.114,-.145,2.428),(3.224,-.005,2.329),.166,1.40),
    'boot': ((3.166,.146,2.325),(3.28,0,2.232),.226,1.52),
    'lapTab': ((3.062,-.061,2.497),(3.071,-.040,2.265),.301,1.52),
    'pad': ((3.184,.008,2.711),(3.033,0,2.27),.587,1.35),
    'web': ((3.327,-.015,2.624),(2.942,0.,2.379),.55,1.2),
    'seat': ((3.295,-.012,2.641),(2.934,0,2.448),.832,1.0),
    'edgeL': ((3.108,.029,2.476),(3.31,.207,2.265),.32,1.46),
    'edgeR': ((3.108,-.029,2.476),(3.31,-.207,2.265),.32,1.46),
    'shoulderL': ((3.211,-.011,2.574),(2.796,.107,2.559),.431,1.14),
    'shoulderR': ((3.211,.011,2.574),(2.796,-.107,2.559),.431,1.14),
    'strap': ((2.994,.04,2.472),(3.090,.038,2.266),.195,1.43),
    'hip': ((3.082,.019,2.472),(3.057,-.095,2.267),.221,1.43),
    'skirtL': ((3.208,.111,2.278),(3.292,.194,2.262),.155,1.62),
    'skirtR': ((3.208,-.111,2.278),(3.292,-.194,2.262),.155,1.62),
    'clearance': ((3.181,-.162,2.348),(3.214,0,2.281),.30,1.36),
    'face': ((3.002,.038,2.391),(3.227,0,2.32),.136,1.53),
    'sillL': ((2.889,.01,2.652),(3.04,.36,2.366),.64,1.72),
    'sillR': ((2.889,-.01,2.652),(3.04,-.36,2.366),.64,1.72),
}
ANGLES = {
    'stick': (0., -43., 27.),
    'lookOverL': (129., -25., 91.),
    'lookOverR': (-129., -25., 91.),
    'lookBack': (180., -5., 96.),
}
# Normalised preview pitch/roll. All five views share one camera, including neutral.
STICK = {'clearance':(0.,0.),'pull':(1.,0.),'push':(-1.,0.),'rollL':(1.,-1.),'rollR':(1.,1.)}
JOBS = ('lap.day','stick.day','face.day','centre.day','knuckle.day','boot.day',
        'clearance.day','pull.day','push.day','rollL.day','rollR.day',
        'pad.day','strap.day','hip.day','web.day','seat.day','limitDown.day',
        'sillL.day','sillR.day','edgeL.day','edgeR.day','skirtL.day','skirtR.day',
        'stick.night','lap.night','open.day')


def setup(render):
    _,angles,zoom = seated_angles.parameters()
    poses = {**seated_angles.ANGLES,**ANGLES}
    for k,(yaw,pitch,fov) in poses.items():
        if not (abs(yaw)<=angles[0] and angles[1]<=pitch<=angles[2] and zoom[0]<=fov<=zoom[1]):
            raise ValueError(k)
        render.PILOT[k] = (render.PILOT['lap'][0],yaw,-pitch,0.,fov)
    render.DETAIL.update(DETAIL)
    render.DETAIL.update({key:DETAIL['clearance'] for key in STICK})
    render.POWER['portFull'] = 1.
    render.JOBS = tuple(dict.fromkeys((*render.JOBS,*JOBS,*(k+'.day' for k in (*DETAIL,*poses)))))


def capture(render):
    """Use C08's renderer with the same altered bounce and grip pose on both aircraft."""
    import bpy
    from mathutils import Matrix
    from math import radians
    import json
    sys.path.insert(0,str(HERE))
    from geometry import MOVING

    original,look = render.camera,render.look
    scene = bpy.context.scene
    root = scene.objects['TJ • Root']
    scene.frame_set(241)
    reference = root.matrix_world.copy()
    scene.frame_set(1)
    parts = [scene.objects[k] for k in MOVING]
    rest = [obj.matrix_world.copy() for obj in parts]
    positions = {}

    def card(at,direction):
        # Shift the two footwell lights clear of the panel. In the old position
        # the boundary between the two sides of each light crossed the return.
        if at[0]==3.275 and tuple(direction)==(.13,0,-.093):
            at,direction = (3.181,.88*at[1],2.340),(.2,0,-.113)
        return look(at,direction)

    def pose(view):
        pitch,roll = STICK.get(view,(0.,0.))
        pivot = Matrix.Translation((3.282,0,2.19))
        turn = (pivot @ Matrix.Rotation(radians(13*roll),4,'X') @
                Matrix.Rotation(radians(-11*pitch),4,'Y') @ pivot.inverted())
        # Studio applies the gesture at frame 241. Map it into the parked
        # aircraft frame before applying it to a grip in the render copy.
        transform = root.matrix_world @ reference.inverted()
        motion = transform @ turn @ transform.inverted()
        for obj,base in zip(parts,rest,strict=True):
            obj.matrix_world = motion @ base if (roll or pitch) else base
        bpy.context.view_layer.update()
        positions[view] = {obj.name:[list(row) for row in obj.matrix_world] for obj in parts}
        return original(view)

    args = sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args = args[:-2]
    out = Path(args[0])
    jobs = args[3:] or list(JOBS)
    if not args[3:]:
        render.JOBS = JOBS
    render.camera,render.look = pose,card
    render.main()
    for job in jobs:
        view = job.split('.')[0]
        dest = out/(job+'.json')
        rec = json.loads(dest.read_text(encoding='utf8'))
        rec.update(study=render.sha(Path(__file__)),moving=positions[view],
                   input=STICK.get(view,(0.,0.)))
        dest.write_text(json.dumps(rec,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    import render
    setup(render)
    capture(render)
