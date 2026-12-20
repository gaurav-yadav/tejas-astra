"""Render review tracks of the reopened 36 in an isolated Blender process.
Example arguments after -- are flight-whole 1152 7 whole:1-673 .
All cameras, pavement, review lights and tank overrides are temporary.
"""
from pathlib import Path
import sys,json,bpy,hashlib,math
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from cameras import TRACKS,REVISION,shot,filekey
stage=here.parents[1]/'visual/r14/review/track.py'
assert hashlib.sha256(stage.read_bytes()).hexdigest()=='4f18ebb3855acfd1db74d505d5f28ab572eb09c4bf1042bf5cd8464a29d92de9'
exec(compile(stage.read_text().split('for job in jobs:')[0],str(stage),'exec'))
assert c.info['sha256']==REVISION and c.info['revision']=='mac-visual-r36'
assert (s.frame_start,s.frame_end,r.fps,r.fps_base)==(1,673,24,1)
provenance=dict(wrapper=c.sha(__file__),script=c.sha(here/'cameras.py'),stage=c.sha(stage),optics=c.sha(c.views.__file__),capture=c.sha(c.__file__))
day=c.light
def set_light(inside,raking):
    day(inside,raking)
    c.sun.rotation_euler=Vector((-.65,.84,-1.02)).to_track_quat('-Z','Y').to_euler()
    c.sun.data.angle=math.radians(4)
    if anchor=='cross':
        c.sun.rotation_euler=Vector((.22,.92,.42)).to_track_quat('-Z','Y').to_euler()
        c.sun.data.angle=math.radians(9)
        c.sun.data.energy=3.25
c.light=set_light
for job in jobs:
    tag,request=job.split(':')
    assert tag in TRACKS
    paired=tag=='paired'
    frames=[]
    for part in request.split(','):
        a,*b=map(int,part.split('-'))
        frames.extend(range(a,(b[0] if b else a)+1))
    assert frames and len(frames)==len(set(frames))
    for f in frames:
        name,anchor,field=shot(tag,f)
        ground=anchor=='floor'
        seat=anchor=='eye'
        if seat:c.views.LOOKS[name]=field
        else:c.lenses[name]=field
        s.frame_set(f)
        c.cam.parent=None if ground else root
        track.hide_render=not ground
        angle=s.objects['CTRL_TJ_MainWheel_R'].rotation_euler.y
        track.location.x=-.347594*angle
        bpy.context.view_layer.update()
        assert abs((track.matrix_world@mesh.vertices[0].co).z)<1.e-6
        p=c.out/(filekey(tag,f)+'.json')
        existed=p.exists()
        c.capture(name+('+' if paired else ''),f)
        data=json.loads(p.read_text())
        assert data['source']==REVISION and data['image']==c.sha(p.with_suffix('.png'))
        assert data['frame']==f and data['lens']==name and data['tanks']==paired and data['light']=='day'
        assert data['size']==[c.width,c.width*9//16]and data['samples']==s.cycles.samples
        if existed:
            assert all(data[k]==v for k,v in provenance.items())
            continue
        assert (s.camera==c.cabin)==seat and c.tanks.exclude!=paired
        assert data['projection']==('PERSP'if seat else 'ORTHO')
        data.update(**provenance,field=field,track=tag,anchor=anchor,floor=0 if ground else None,
                    travel=track.location.x if ground else None,angle=angle,root_z=root.location.z,
                    eye=c.views.EYE if seat else None,sun=c.sun.data.energy,world_camera=[list(row)for row in s.camera.matrix_world])
        p.write_text(json.dumps(data,indent=1)+'\n')
assert c.sha(c.source)==REVISION
