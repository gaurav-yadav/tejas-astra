"""V67. Check the three low details against the skin and their neighbours."""
from pathlib import Path
import hashlib
import sys
import json
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from interfaces import Pose,seated_islands,crossings,nearby


def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()


path=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert path.parent==w/'models' and bpy.app.background
s=bpy.context.scene
assert s.frame_current==1
name='SM_TJ_V67_BellyTrim'
host='SM_TJ_Body'
rows={}
for frame in (1,261,337,514):
    v={o.name for o in bpy.context.view_layer.objects if o.name.startswith('SM_TJ_') and o.type in ('MESH','CURVE') and not (o.hide_render or o.hide_viewport)}
    p=Pose(s,bpy.context.evaluated_depsgraph_get(),frame,v,[])
    a=p.surface(name)
    ids={i:j for j,r in enumerate(a.islands) for i in r}
    seated_islands(p,[name],[host])
    crossings(p,[name])
    other=[(i,j)for i,j in a.tree.overlap(a.tree) if ids[a.faces[i][0]]!=ids[a.faces[j][0]]]
    assert not p.review and not other,(p.review[:2],other[:2])
    assert len(a.islands)==3
    body=p.surface(host)
    hits=[0,0,0]
    for i,j in a.tree.overlap(body.tree):
        hits[ids[a.faces[i][0]]]+=1
    assert min(hits)>0,hits
    touching={}
    for n in v-{name,host}:
        b=p.surface(n)
        if nearby(a.box,b.box,.005):
            pairs=a.tree.overlap(b.tree)
            if pairs:touching[n]=len(pairs)
    print('seats',frame,hits,'nearby',touching)
    assert not touching
    rows[frame]=hits
out=dict(sha256=sha(path),seats=rows)
(w/'tests'/f'{path.stem}-seat67.json').write_text(json.dumps(out,indent=2))
