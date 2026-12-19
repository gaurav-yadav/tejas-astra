"""Lower camera studies. Floor follows the established main-wheel illustration."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
stage=Path('production/flight/visual/r20/review/studio.py')
src=stage.read_text().split('for entry in jobs:')[0]
exec(compile(src,str(stage),'exec'))
for v,t in [('L',1),('R',-1)]:
    c.lenses['roll'+v]=((.277,t,.026),(2.39,0,.68),2.94)
    c.lenses['low'+v]=((.081,t,-.324),(2.405,0,.794),3.68)
    c.lenses['wide'+v]=((.558,t,.09),(2.5,0,.807),4.465)
    c.lenses['quarter'+v]=((-.79,t,-.68),(2.879,0,1.15),3.546)
    c.lenses['case'+v]=((-.102,t,-.737),(2.78,0,1.19),3.812)
c.lenses.update(under=((.01,.003,-1),(3.055,0,1.34),3.34),
                cross=((1,.029,.052),(2.621,0,.65),3.18))
for item in jobs:
    view,steps=item.split(':')
    key=view.rstrip('!+')
    grounded=key.startswith(('roll','wide','cross'))
    c.cam.parent=None if grounded else root
    for step in steps.split(','):
        n=list(map(int,step.split('-')))
        for f in range(n[0],n[-1]+1):
            s.frame_set(f)
            track.hide_render=not grounded
            ang=s.objects['CTRL_TJ_MainWheel_R'].rotation_euler.y
            track.location.x=-.347594*ang
            bpy.context.view_layer.update()
            assert abs((track.matrix_world@mesh.vertices[0].co).z)<1e-6
            c.capture(view,f)
            file=c.out/(view.replace('+','Pair').replace('!','Rake')+f'-{f:04d}.json')
            info=json.loads(file.read_text())
            assert info['source']==c.info['sha256'] and info['image']==c.sha(file.with_suffix('.png'))
            if 'anchor'in info:
                assert info['wrapper']==c.sha(__file__)
                continue
            info.update(wrapper=c.sha(__file__),stage=c.sha(stage),anchor='floor'if grounded else 'body',
                world_camera=[list(row)for row in c.cam.matrix_world],field=c.lenses[key],
                root_z=root.location.z,angle=ang,floor=0 if grounded else None)
            file.write_text(json.dumps(info,indent=1)+'\n')
assert c.sha(c.source)==c.info['sha256']
