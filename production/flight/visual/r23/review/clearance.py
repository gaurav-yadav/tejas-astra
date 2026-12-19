"""Add both fixed tapers to the 11 motion sweep and the mixed tail poses.
Sample each decorative underside and check for unintended skin contact.
Run on a closed parked file in background, with -- plate or -- mixed.
"""
import sys,hashlib,struct,bpy
from pathlib import Path
base=Path('production/flight/visual')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
mode,=sys.argv[sys.argv.index('--')+1:]
if mode=='plate':
    source=base/'r11/review/motion_check.py'
    assert sha(source)=='8e646becf8f16ec0a96c4de7634e1966a9eb4ced717835a29e7ee961b79ed868'
    script=source.read_text().replace("('AftStrip','AftStripEdge'", "('AftTaper','AftStrip','AftStripEdge'")
    code="""
assert len(fixed)==16
results.update(original=sha(source),tapers={})
for side in 'LR':
    name='AftTaper_'+side
    ob=item(name)
    assert ob.parent==root and not ob.animation_data and not ob.constraints
    verts,tree=mesh(name)
    assert len(verts)==58
    hits={k:len(tree.overlap(v)) for k,v in fixed.items()if k!=name and tree.overlap(v)}
    assert not hits,(side,hits)
    ob.data.calc_loop_triangles()
    points=verts+[sum((verts[i]for i in t.vertices),Vector())/3 for t in ob.data.loop_triangles]
    offsets=[]
    for p in points:
        near,normal,ix,dist=fixed['Body'].find_nearest(p)
        assert normal.dot(p-near)>0 and .0002<dist<.008,(side,ix,dist)
        offsets.append(dist)
    if side=='L':left=verts
    else:assert max((a-Vector((b.x,-b.y,b.z))).length for a,b in zip(left,verts))<.00001
    results['tapers'][side]=dict(points=len(points),skin_offsets=[min(offsets),max(offsets)])
original=json.loads(Path('production/evidence/mac-visual-r23/study.json').read_text())if doc['revision']!='mac-visual-r23'else doc
target=original['changes']['mask']
data=item('Body').data.attributes[target['attribute']].data
assert hashlib.sha256(b''.join(struct.pack('<f',e.value)for e in data)).hexdigest()==target['after']
results['tint_mask']=target['after']
"""
    script=script.replace("previous = 0\nframes",code+"\nprevious = 0\nframes")
elif mode=='mixed':
    source=base/'r16/review/combined.py'
    assert sha(source)=='57cf0e016f5e17054da98e180af10d5a4784bf24a03842c6b5f569ea2d24ce2f'
    script=source.read_text().replace("fixed=['Body'","fixed=['AftTaper_L','AftTaper_R','FinCap','CapStrip_L','CapStrip_R','FinGlint_L','FinGlint_R','Body'")
    script=script.replace("record=dict(sha256=","record=dict(original_challenge=digest(source),sha256=")
else:raise ValueError(mode)
assert 'AftTaper'in script
exec(compile(script,str(source),'exec'))
