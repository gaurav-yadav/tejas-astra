"""One saved timeline. Four review tracks. Render in a separate Blender process.
    -- trial 672 3 air:1,73,165,289,373,517,601
    -- whole 1152 6 air:1-673
    -- station 1056 5 seat:1-673
    -- detail 1056 5 detail:1-673
    -- paired 1056 5 pair:1-673
The floor, studio lenses and tank override exist only for the review.
"""
from pathlib import Path
import sys,json,hashlib,bpy
from mathutils import Vector

source=Path('production/flight/visual/r14/review/track.py')
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(source)=='4f18ebb3855acfd1db74d505d5f28ab572eb09c4bf1042bf5cd8464a29d92de9'
exec(compile(source.read_text().split('for job in jobs:')[0],str(source),'exec'))
assert c.info['revision']=='mac-visual-r21' and (s.frame_start,s.frame_end,r.fps,r.fps_base)==(1,673,24,1)
assert not r.use_persistent_data and not s.cycles.use_animated_seed
# Direction to camera, centre, horizontal field in scene units. Body-relative
# for airborne tests. Fixed in the studio for contact and canopy tests.
c.lenses.update(
    parked=((1,.89,.258),(-.901,.341,2.336),12.14),
    roll=((.342,-1,.114),(.08,-.02,2.32),14.19),
    pull=((.406,1,-.545),(-.029,-.231,1.445),13.98),
    flight=((-1,-.78,.498),(-.754,.667,1.993),11.78),
    reach=((-.442,-1,-.563),(-.061,-.27,2.57),13.93),
    settle=((-1,.91,.24),(-.68,-.51,1.72),12.15),
    pivot=((-1,-.832,.295),(3.214,-.12,2.257),3.586),
    lamp=((.835,.651,.128),(2.858,-.015,.72),2.971),
    tread=((.424,-1,.176),(-1.476,-1.25,.756),3.241),
    noseWell=((.312,-1,-.39),(3.365,0,1.008),4.274),
    rearWing=((-1,.041,.344),(-3.69,0,2.739),9.474),
    mainWells=((.331,1,-.595),(-1.14,.432,.77),6.364),
    petal=((.069,-1,.457),(-4.67,-.586,2.234),2.589))
c.views.LOOKS['seatLow']=(0,-17,92)
lenses={
    'air':[(144,'parked'),(240,'roll'),(348,'pull'),(456,'flight'),(576,'reach'),(673,'settle')],
    'seat':[(145,'seatLow'),(673,'panel')],
    'detail':[(144,'pivot'),(192,'lamp'),(240,'tread'),(348,'noseWell'),(456,'rearWing'),(576,'mainWells'),(673,'petal')]}
lenses['pair']=[]
for end,key in lenses['air']:
    (x,y,z),(a,b,h),span=c.lenses[key]
    c.lenses[key+'Opposite']=((x,-y,z),(a,-b,h),span)
    lenses['pair'].append((end,key+'Opposite'))
floor={'parked','roll','settle','lamp','tread','pivot','petal'}
def record(channel,f):
    k=next(key for end,key in lenses[channel]if end>=f)
    with_floor=k.removesuffix('Opposite') in floor
    paired=channel=='pair'
    view=k+('+'if paired else '')
    name=k+('Pair'if paired else '')+f'-{f:04d}'
    path=c.out/(name+'.json')
    s.frame_set(f)
    track.hide_render=not with_floor
    c.cam.parent=None if with_floor else root
    ang=s.objects['CTRL_TJ_MainWheel_R'].rotation_euler.y
    track.location.x=-.347594*ang
    bpy.context.view_layer.update()
    assert abs((track.matrix_world@mesh.vertices[0].co).z)<1.e-6
    c.capture(view,f)
    meta=json.loads(path.read_text())
    assert meta['source']==c.info['sha256'] and meta['image']==c.sha(path.with_suffix('.png'))
    assert meta['tanks']==paired and meta['frame']==f and meta['lens']==k
    assert meta['size']==[r.resolution_x,r.resolution_y] and meta['samples']==s.cycles.samples
    if 'wrapper' in meta:
        assert meta['wrapper']==digest(Path(__file__)) and meta['track']==channel
        return
    assert (s.camera==c.cabin)==(channel=='seat') and (not c.tanks.exclude)==paired
    meta.update(wrapper=digest(Path(__file__)),stage=digest(source),track=channel,
        floor=0 if with_floor else None,travel=track.location.x if with_floor else None,
        camera=[list(row) for row in s.camera.matrix_world],root_height=root.location.z,
        field=c.views.LOOKS[k]if channel=='seat'else c.lenses[k])
    path.write_text(json.dumps(meta,indent=1)+'\n')
for job in jobs:
    channel,ranges=job.split(':')
    for part in ranges.split(','):
        ns=list(map(int,part.split('-')))
        assert 1<=ns[0]<=ns[-1]<=673
        for f in range(ns[0],ns[-1]+1):record(channel,f)
assert c.sha(c.source)==c.info['sha256']
