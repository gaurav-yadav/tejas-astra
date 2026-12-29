"""V88 · matched pilot, gaiter, webbing and pedal views. No scene saves."""
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import vacant as spec
from vacant import require
import flank_views as parent

station=parent.parent.v85
prior=station.prior
study=prior.study
SHARED={k:parent.GROUPS[k] for k in ('pilot','seated','outside')}
for key,angles in [('light',('lap.night','seatGuide.day')),('shade',('stick.night',))]:
    SHARED[key]=(*parent.GROUPS[key][:2],angles)

# V87 has no full-size "after" for these four groups. Recapture each side.
RECOVER={k:station.GROUPS[k] for k in ('feet','toes','centre','cloth')}
DETAIL={
    'lapNear':((3.133,-.082,2.322),(3.079,.048,2.266),.16,1.47),
    'lapLow':((3.140,.152,2.341),(3.094,.025,2.267),.163,1.45),
    'padBack':((2.939,.018,2.636),(3.049,0.,2.255),.432,1.32),
    'strap':study.DETAIL['strap'],
    'boot':study.DETAIL['boot'],
}
FRESH={
    'belt':(1552,36,('strap.day','lapNear.day','lapLow.day','padBack.day')),
    'graze':(1552,36,('strap.graze','lapNear.graze','lapLow.graze','boot.graze')),
}
GROUPS={**SHARED,**RECOVER,**FRESH}
REPEAT=tuple(job for _,_,jobs in SHARED.values() for job in jobs)
ADDITIONS=tuple(job for _,_,jobs in FRESH.values() for job in jobs)
NEW=tuple(job for _,_,jobs in RECOVER.values() for job in jobs)+ADDITIONS
JOBS=REPEAT+NEW

# Short strip light, close to the surface, to reveal hard creases, cracks and
# false continuity. Coordinates are in the same root space as the cameras.
STRIPS={
    'strap':((3.145,-.15,2.312),.66),
    'lapNear':((3.153,.13,2.299),.32),
    'lapLow':((2.997,-.09,2.297),.29),
    'boot':((3.195,.052,2.253),.20),
}


def shoot():
    import bpy
    from mathutils import Vector
    import render
    args=sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args=args[:-2]
    jobs=args[3:]
    require(bpy.app.background and jobs and len(jobs)==len(set(jobs))
            and set(jobs)<=set(ADDITIONS),'Use the original view script for existing angles')
    out=Path(args[0]).absolute()
    require(out.resolve()==out and out.is_relative_to(spec.ROOT/'.research') and
            all(not (out/(job+ext)).exists() and not (out/(job+ext)).is_symlink()
                for ext in ('.json','.png') for job in jobs),'fresh project outputs')
    study.setup(render)
    render.DETAIL.update(DETAIL)
    scene=bpy.context.scene
    camera=render.camera
    order=iter(jobs)
    lamps=[]

    def with_strip(view):
        key,light=next(order).split('.')
        require(view==key,'Camera order')
        if lamps:
            lamps[-1].hide_render=True
        if light=='graze':
            at,watts=STRIPS[key]
            data=bpy.data.lights.new('C21 • Fabric inspection','AREA')
            obj=bpy.data.objects.new('C21 • Strip',data)
            scene.collection.objects.link(obj)
            obj.parent=scene.objects['TJ • Root']
            data.shape='RECTANGLE'
            data.size,data.size_y=.15,.016
            data.color,data.energy=(1.,.917,.816),watts
            obj.matrix_basis=render.look(at,Vector(DETAIL[key][1])-Vector(at))
            lamps.append(obj)
        return camera(view)

    render.camera=with_strip
    render.JOBS=study.JOBS=ADDITIONS
    try:
        study.capture(render)
    finally:
        for obj in lamps:
            data=obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.lights.remove(data)
    for job in jobs:
        path=out/(job+'.json')
        data=json.loads(path.read_text(encoding='utf8'))
        data['views']=render.sha(Path(__file__))
        path.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
