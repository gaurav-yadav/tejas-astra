"""Blender background, runs only on saved visual 27. Example with short test
    -- scout 672 3 277,333,381,443,505
Full at 1152 wide, 6 spp, -- seatpass 1152 6 277-505
"""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
from gaze import START,END,gaze
idx=sys.argv.index('--')+4
jobs=sys.argv[idx:]
# "capture" executes its initial job on import. Use a real first frame with
# the exact gaze for that point, so there is no extra unused review shot.
import importlib
sys.path.insert(0,str(here.parents[1]/'cockpit'))
import views
frames=[]
for token in jobs:
    for area in token.split(','):
        bounds=list(map(int,area.split('-')))
        assert START<=bounds[0]<=bounds[-1]<=END
        frames.extend(range(bounds[0],bounds[-1]+1))
assert frames and len(set(frames))==len(frames)
views.LOOKS['scan']=gaze(frames[0])
sys.argv[idx:]=[f'scan:{frames[0]}']
import capture as c
from capture import s,r,root,cabin,sha
assert c.info['sha256']=='fe8325460a39cd2f06ddb0d5df525cb5200765e01a73d335e5fb5c7cebf9b1bc'
assert (s.frame_start,s.frame_end,r.fps,r.fps_base)==(1,673,24,1)
assert cabin.parent==root and c.views==views
# Capture uses persistent data for the import only. Keep memory bounded for
# the remaining frames by releasing each scene after capture.
r.use_persistent_data=False
provenance=dict(wrapper=sha(__file__),path=sha(here/'gaze.py'),optics=sha(views.__file__),capture=sha(c.__file__))
for f in frames:
    look=views.LOOKS['scan']=gaze(f)
    p=c.out/f'scan-{f:04}.json'
    cached=p.exists()and f!=frames[0]
    c.capture('scan',f)
    meta=json.loads(p.read_text())
    assert meta['source']==c.info['sha256'] and meta['frame']==f and meta['image']==sha(p.with_suffix('.png'))
    assert meta['projection']=='PERSP' and not meta['tanks'] and meta['light']=='day'
    assert meta['size']==[c.width,c.width*9//16] and meta['samples']==s.cycles.samples
    if 'wrapper'in meta:
        assert all(meta[k]==v for k,v in provenance.items()) and tuple(meta['gaze'])==look
        continue
    assert not cached and s.frame_current==f and s.camera==cabin
    assert cabin.data.sensor_fit=='HORIZONTAL' and abs(cabin.data.sensor_width-36)<1.e-5
    assert abs(math.degrees(cabin.data.angle_x)-look[2])<.0001
    assert abs(cabin.data.shift_x)+abs(cabin.data.shift_y)<1e-6
    mat=root.matrix_world.inverted()@cabin.matrix_world
    assert (mat.translation-Vector(views.EYE)).length<1e-5
    x,y,z=mat.to_3x3()@Vector((0,0,-1))
    assert abs(math.degrees(math.atan2(y,x))-look[0])<.0001 and abs(math.degrees(math.asin(z))-look[1])<.0001
    meta.update(**provenance,gaze=look,eye=views.EYE,lens_mm=cabin.data.lens)
    p.write_text(json.dumps(meta,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
