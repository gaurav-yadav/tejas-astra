"""New metal crops in existing reference projections. Shoot both bands on
each side and two additional lighting angles. All changes are transient.
"""
from pathlib import Path
import sys,json,bpy
from mathutils import Matrix,Vector
i=sys.argv.index('--')+4
shots=sys.argv[i:]
sys.argv[i:]=['stern:349']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import cam,r,s,root,sha
r.use_persistent_data=False
prior=Path('production/evidence/mac-visual-r23/captures.json')
old=json.loads(prior.read_text())['cameras']
cuts={'M':[2930,1148,578,388],'P':[1400,1610,577,422],'V':[400,600,1664,824],
    'L':[905,249,220,135],'R':[240,1610,900,512]}
for k in shots:
    ref=k in cuts
    meta={}
    glow=k.startswith('graze')
    f=(next(row['frame']for row in old.values()if row['lens']==k)if ref else
       (601 if k.startswith('land')else 349))
    s.frame_set(f)
    c.light(False,glow)
    s.camera=cam
    cam.data.type='ORTHO'
    cam.data.shift_x=cam.data.shift_y=0.
    r.resolution_x=c.width
    r.resolution_y=c.width*9//16
    if ref:
        data=old[f'{k}-{f:04d}']
        x,y,w,h=data['crop'];u,v,a,b=cuts[k]
        cam.matrix_world=Matrix(data['transform'])
        cam.data.ortho_scale=data['span']*a/w
        sx,sy=data['shift']
        cam.data.shift_x=(sx*w+u+a*.5-x-w*.5)/a
        cam.data.shift_y=(sy*w+y+h*.5-v-b*.5)/a
        r.resolution_y=2*round(c.width*b/a/2)
        assert abs(r.resolution_y-r.resolution_x*b/a)<=1
        assert sha(Path('References')/data['photo'])==data['photo_digest']
        meta.update(previous=sha(prior),crop=cuts[k],photo=data['photo'],photo_digest=data['photo_digest'])
    else:
        side=1 if k.endswith('L')else -1
        back,focus,span=((-1,side*.79,.242),(-.37,0,2.136),12.891)if k.startswith('land')else (
            ((-.14,side,.164),(-5.684,0,2.036),2.527)if k.startswith(('broad','graze'))else
            ((-.85,side*.729,-.276),(-5.806,0,2.028),3.871))
        normal=Vector(back).normalized()
        cam.data.ortho_scale=span
        cam.rotation_euler=normal.to_track_quat('Z','Y').to_euler()
        cam.location=Vector(focus)+normal*35
    bpy.context.view_layer.update()
    path=c.out/f'{k}-{f:04d}.png'
    r.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    rec=dict(source=c.info['sha256'],lens=k,image=sha(path),frame=f,size=[r.resolution_x,r.resolution_y],
        transform=[list(q)for q in cam.matrix_world],light='rake'if glow else 'day',
        samples=s.cycles.samples,span=cam.data.ortho_scale,shift=[cam.data.shift_x,cam.data.shift_y],
        capture=sha(__file__),base=sha(c.__file__),**meta)
    path.with_suffix('.json').write_text(json.dumps(rec,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
