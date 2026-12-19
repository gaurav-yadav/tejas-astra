"""Second view of actual r21 turnout at the same world floor as shoot.py.
Use -- feet 896 8 L R X . No extra dots, projected shadows or altered tyres.
"""
from pathlib import Path
import hashlib,sys,json,bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
stage=Path('production/flight/visual/r14/review/track.py')
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(stage)=='4f18ebb3855acfd1db74d505d5f28ab572eb09c4bf1042bf5cd8464a29d92de9'
exec(compile(stage.read_text().split('for job in jobs:')[0],str(stage),'exec'))
assert c.info['revision']=='mac-visual-r21'
c.cam.parent=None
c.lenses.update(L=((-0.305,1,.064),(-1.535,1.362,.395),1.76),
                R=((-0.305,-1,.064),(-1.535,-1.362,.395),1.76),
                X=((-1,.086,.115),(-1.54,0,.518),4.113))
for view in jobs:
    for f in (577,589,601,657,673):
        s.frame_set(f)
        track.hide_render=False
        track.location.x=-.347594*s.objects['CTRL_TJ_MainWheel_R'].rotation_euler.y
        bpy.context.view_layer.update()
        earlier=json.loads((c.out.parent/'whole'/f'settle-{f:04}.json').read_text())
        assert earlier['frame']==f and earlier['source']==c.info['sha256']
        assert earlier['travel']==track.location.x and earlier['root_height']==root.location.z
        assert earlier['floor']==0 and abs((track.matrix_world@mesh.vertices[0].co).z)<1e-6
        c.capture(view,f)
        p=c.out/f'{view}-{f:04}.json'
        d=json.loads(p.read_text())
        assert d['image']==digest(p.with_suffix('.png')) and d['source']==earlier['source']
        if 'check'in d:
            assert d['check']==digest(Path(__file__))
            continue
        assert not d['tanks'] and d['projection']=='ORTHO'
        markers={}
        for side in ('LR'if view=='X'else view):
            obj=s.objects['SM_TJ_Main_'+side+'Tyre'].evaluated_get(bpy.context.evaluated_depsgraph_get())
            pts=[obj.matrix_world@v.co for v in obj.data.vertices]
            low=min(p.z for p in pts)
            feet=[p for p in pts if p.z<=low+1e-5]
            mid=sum(feet,Vector())/len(feet)
            def project(point):
                x,y,z=world_to_camera_view(s,c.cam,point)
                assert .01<x<.99 and .01<y<.99 and z>0
                return [round(x*r.resolution_x,4),round((1-y)*r.resolution_y,4)]
            markers[side]=dict(low=low,tread=project(mid),floor=project(Vector((mid.x,mid.y,0))))
            assert abs(low)<.0006
        d.update(check=digest(Path(__file__)),stage=digest(stage),master=earlier['image'],
            feet=markers,travel=track.location.x,root_height=root.location.z,field=c.lenses[view])
        p.write_text(json.dumps(d,indent=1)+'\n')
assert digest(c.source)==c.info['sha256']
