"""Render day, subdued and leaned viewing checks. Only the disposable camera and light rig change.
Usage on 12/13 -- tag width samples close:1,373 leftEye:373 rightEye:373 forward:373 ...
"""
from pathlib import Path
import hashlib,sys,json
import bpy

sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
idx=sys.argv.index('--')+4
to_do=sys.argv[idx:]
sys.argv[idx:]=['panel:373']
import capture as c
from capture import s,r,cabin,views,root,sha,info,out
r.use_persistent_data=False
s.camera=cabin
views.LOOKS.update(close=(0,-35,51),leftEye=(-5.5,-31,64),rightEye=(5.5,-31,64),
                   console=(0,-41,86),high=(0,-33,66),wide=(0,-22,78))
offsets={'leftEye':(0,.058,.017),'rightEye':(0,-.058,.017),'high':(0,0,.048)}
worldlights=[n.inputs[1]for n in c.haze.node_tree.nodes if n.type=='BACKGROUND']
base=[i.default_value for i in worldlights]
ground=[n.inputs[1]for m in bpy.data.materials if m.name.startswith('Review · ') and m.use_nodes
        for n in m.node_tree.nodes if n.type=='EMISSION']
levels=[i.default_value for i in ground]
for job in to_do:
    view,frames=job.split(':')
    k=view.rstrip('~')
    level=.205 if view.endswith('~') else 1.
    assert k in views.LOOKS
    for word in frames.split(','):
        f=int(word)
        s.frame_set(f)
        c.light(True,False)
        for name,(power,_) in c.lights.items():s.objects[name].data.energy=level*power
        for slot,power in zip(worldlights+ground,base+levels):slot.default_value=level*power
        views.aim(cabin,k)
        move=offsets.get(k,(0,0,0))
        cabin.location=c.Vector(views.EYE)+c.Vector(move)
        bpy.context.view_layer.update()
        path=out/(view.replace('~','Low')+f'-{f:04d}.png')
        json_path=path.with_suffix('.json')
        if json_path.exists():
            prev=json.loads(json_path.read_text())
            assert prev['source']==info['sha256'] and prev['image']==sha(path)
            assert prev['size']==[r.resolution_x,r.resolution_y] and prev['samples']==s.cycles.samples
            continue
        r.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        meta=dict(source=info['sha256'],image=sha(path),lens=k,level=level,offset=move,
                  frame=f,projection=views.LOOKS[k],size=[r.resolution_x,r.resolution_y],
                  transform=[list(row) for row in root.matrix_world.inverted() @ cabin.matrix_world],
                  samples=s.cycles.samples,capture=sha(__file__),base=sha(c.__file__),eyes=sha(views.__file__))
        json_path.write_text(json.dumps(meta,indent=1)+'\n')
assert sha(c.source)==info['sha256']
