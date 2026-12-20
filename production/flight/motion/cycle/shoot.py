"""Visual 30 in one sequence. Run Blender offline on the selected
source -- integrated 960 5 1-673. Camera cuts and the moving studio floor
exist only in this render process. No geometry, key or file edits."""
from pathlib import Path
import sys,json,bpy,hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from path30 import shot,FRAMES
stage=here.parents[1]/'visual/r14/review/track.py'
assert hashlib.sha256(stage.read_bytes()).hexdigest()=='4f18ebb3855acfd1db74d505d5f28ab572eb09c4bf1042bf5cd8464a29d92de9'
exec(compile(stage.read_text().split('for job in jobs:')[0],str(stage),'exec'))
assert c.info['sha256']=='082d19aad674be1caae5887606605acf5652f5b3441b0f7914056bbe2fd02aea'
assert (s.frame_start,s.frame_end,r.fps,r.fps_base)==(1,673,24,1)
frames=[]
for opt in jobs:
    for group in opt.split(','):
        limits=list(map(int,group.split('-')))
        frames.extend(range(limits[0],limits[-1]+1))
assert set(frames)<=set(FRAMES) and len(set(frames))==len(frames)
provenance=dict(wrapper=c.sha(__file__),script=c.sha(here/'path30.py'),stage=c.sha(stage),optics=c.sha(c.views.__file__),capture=c.sha(c.__file__))
for f in frames:
    name,anchor,field=shot(f)
    ground=anchor=='ground'
    seat=anchor=='seat'
    if seat:
        assert name not in c.lenses and name not in c.views.ORTHO
        c.views.LOOKS[name]=field
    else:
        assert name not in c.views.LOOKS
        c.lenses[name]=field
    s.frame_set(f)
    c.cam.parent=None if ground else root
    track.hide_render=not ground
    angle=s.objects['CTRL_TJ_MainWheel_R'].rotation_euler.y
    track.location.x=-.347594*angle
    bpy.context.view_layer.update()
    assert abs((track.matrix_world@mesh.vertices[0].co).z)<1.e-6
    p=c.out/f'{name}-{f:04d}.json'
    existed=p.exists()
    c.capture(name,f)
    data=json.loads(p.read_text())
    assert data['source']==c.info['sha256'] and data['image']==c.sha(p.with_suffix('.png'))
    assert data['frame']==f and data['lens']==name and not data['tanks'] and data['light']=='day'
    assert data['size']==[c.width,c.width*9//16]and data['samples']==s.cycles.samples
    if existed:
        assert all(data[k]==v for k,v in provenance.items())
        continue
    assert (s.camera==c.cabin)==seat and c.tanks.exclude
    assert data['projection']==('PERSP'if seat else 'ORTHO')
    data.update(**provenance,field=field,anchor=anchor,floor=0 if ground else None,
                travel=track.location.x if ground else None,angle=angle,root_z=root.location.z,
                eye=c.views.EYE if seat else None,world_camera=[list(row)for row in s.camera.matrix_world])
    p.write_text(json.dumps(data,indent=1)+'\n')
assert c.sha(c.source)==c.info['sha256']
