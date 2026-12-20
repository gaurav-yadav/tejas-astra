"""Locked 20 profile registrations with the visual roller ground at world Z=0.
A separate process. Usage in Blender -- stance 1152 9 runR runL hal nw pf
"""
from pathlib import Path
import math,sys,hashlib
saved=sys.argv[:]
directory=Path('production/flight/visual')
origins={directory/'r14/review/track.py':'4f18ebb3855acfd1db74d505d5f28ab572eb09c4bf1042bf5cd8464a29d92de9',
         directory/'r20/review/matched.py':'41d21de7c482659798cdb257d06ade202b345386c798e81eb18346e943383fb7'}
# Use the exact earlier capture functions. A single disposable surface is added.
for (script,value),stop in zip(origins.items(),('for job in jobs:','for key in jobs:')):
    assert hashlib.sha256(script.read_bytes()).hexdigest()==value
    sys.argv[:]=saved
    exec(compile(script.read_text().split(stop)[0],str(script),'exec'))
assert c.info['revision'].startswith('mac-visual-r') and r.resolution_percentage==100
for k in jobs:
    assert k in ('runR','runL','hal','nw','pf')
    track.hide_render=k=='pf'
    bpy.context.view_layer.update()
    assert abs((track.matrix_world@mesh.vertices[0].co).z)<.000001
    f=241 if k=='pf'else 1
    file=c.out/f'{k}-{f:04}.json'
    if not file.exists():snap(k)
    else:
        snapdata=json.loads(file.read_text())
        assert snapdata['capture']==sha(__file__) and snapdata['source']==c.info['sha256'] and snapdata['samples']==s.cycles.samples
        assert snapdata['image']==sha(file.with_suffix('.png'))
        continue
    d=json.loads(file.read_text())
    assert d['frame']==f and d['capture']==sha(__file__) and d['image']==sha(file.with_suffix('.png'))
    w,h=d['grid']
    def pt(point):
        x,y,z=world_to_camera_view(s,cam,point)
        assert z>0
        return [round(x*w,4),round((1-y)*h,4)]
    def tyre(axle,side):
        wheel=s.objects['CTRL_TJ_'+axle+'Wheel_'+side]
        ob=s.objects['SM_TJ_'+axle+'_'+side+'Tyre']
        vertices=[ob.matrix_world@v.co for v in ob.data.vertices]
        points=[pt(p) for p in vertices]
        u,v=zip(*points)
        centre=wheel.matrix_world.translation
        low=min(x.z for x in vertices)
        if not track.hide_render:assert abs(low)<.0006
        return dict(centre=pt(centre),box=[min(u),min(v),max(u),max(v)],base=low,
                    ground=pt(Vector((centre.x,centre.y,0))) if not track.hide_render else None,
                    height=round(max(v)-min(v),3))
    d.update(tyres={a+q:tyre(a,q) for a in ['Front','Main'] for q in 'LR'},
        floor=None if track.hide_render else 0,helpers={str(a):b for a,b in origins.items()})
    file.write_text(json.dumps(d,indent=1)+'\n')
    print('PROFILE',k,d['tyres']['FrontR'],flush=True)
assert sha(c.source)==c.info['sha256']
