"""Compare saved and mixed artwork, from identical cameras.
Run on the r21 study with -- stress 1184 6 [case names or all].
Odd pose combinations are for a clearance view only.
"""
from pathlib import Path
import sys,hashlib,json,math,bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cases
origin=Path('production/flight/visual/r14/review/track.py')
assert hashlib.sha256(origin.read_bytes()).hexdigest()=='4f18ebb3855acfd1db74d505d5f28ab572eb09c4bf1042bf5cd8464a29d92de9'
exec(compile(origin.read_text().split('for job in jobs:')[0],str(origin),'exec'))
assert c.info['revision']=='mac-visual-r21'
state=cases.Settings()
if jobs==['all']:jobs=list(cases.CASES)
for name in jobs:
    f,e,b,back,focus,width,grounded=cases.CASES[name]
    c.cam.parent=None if grounded else root
    for paired in (False,True):
        c.tanks.exclude=not paired
        for combined in (False,True):
            state.apply(name,combined)
            track.hide_render=not grounded
            track.location.x=-.347594*s.objects['CTRL_TJ_MainWheel_R'].rotation_euler.y
            bpy.context.view_layer.update()
            key=name+('Mix'if combined else 'Saved')
            c.lenses[key]=(back,focus,width)
            angles=state.check()
            c.capture(key+('+'if paired else ''),f)
            assert s.frame_current==f and angles==state.check()
            assert paired==(not c.tanks.exclude)
            path=c.out/(key+('Pair'if paired else '')+f'-{f:04d}.json')
            meta=json.loads(path.read_text())
            assert meta['source']==c.info['sha256'] and meta['image']==c.sha(path.with_suffix('.png'))
            assert meta['tanks']==paired and meta['frame']==f and meta['lens']==key
            assert meta['size']==[r.resolution_x,r.resolution_y] and meta['samples']==s.cycles.samples
            if 'case'in meta:
                assert meta['wrapper']==c.sha(__file__) and meta['poses']==c.sha(cases.__file__)
                continue
            meta.update(case=name,mixed=combined,source_frames=[f,e,b]if combined else [f]*3,
                checked_angles=angles,wrapper=c.sha(__file__),poses=c.sha(cases.__file__),
                base=c.sha(origin),world_camera=[list(row)for row in c.cam.matrix_world],floor=0 if grounded else None)
            path.write_text(json.dumps(meta,indent=1)+'\n')
assert c.sha(c.source)==c.info['sha256']
