"""Verify the right outer trim follows the moving rim and faces down as it opens."""
import bpy,sys,json,hashlib
from mathutils import Vector
from pathlib import Path
C=Path(__file__).resolve().parent
E=C.parents[2]/'evidence/h01-v1'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
file=Path(bpy.data.filepath)
ref=json.loads((E/'reopen-c.json').read_text())
assert bpy.app.background and sha(file)==ref['sha256']
s=bpy.context.scene
trim=s.objects['SM_TJ_V1_SillBreaks_R']
rim=s.objects['SM_TJ_CapRim_R']
glass=s.objects['SM_TJ_Canopy']
other=s.objects['SM_TJ_CapRim_L']
fixed=s.objects['SM_TJ_V1_Shoulder_R']
root=s.objects['TJ • Root']
assert trim.parent==rim and rim.parent==other.parent==glass.parent==s.objects['CTRL_TJ_Canopy']
assert fixed.parent==root
positions={}
def centre(o):
    return sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
def pos(m,o):
    return [round(v,6) for v in m@o.matrix_world@centre(o)]
def delta(m,n):
    return max(abs(m[i][j]-n[i][j]) for i in range(4)for j in range(4))
largest=0.
sample=json.loads((E/'tests/v1c-interfaces.json').read_text())['frames']['sill']
for f in sorted(sample):
    s.frame_set(int(f),subframe=f%1)
    bpy.context.view_layer.update()
    inv=root.matrix_world.inverted()
    relative=[a.matrix_world.inverted()@b.matrix_world for a,b in [(rim,trim),(glass,trim),(root,fixed),(glass,other)]]
    if f==1:
        initial=relative
        start=(inv@trim.matrix_world).to_3x3().inverted()
    largest=max(largest,*[delta(m,n)for m,n in zip(initial,relative)])
    normal=(inv@trim.matrix_world).to_3x3()@start@Vector((0,-1,0))
    assert all(o.visible_get() and not o.hide_render for o in (trim,glass,rim,other,fixed))
    positions[str(f)]=dict(right_rim=pos(inv,rim),left_rim=pos(inv,other),trim=pos(inv,trim),
                        shoulder=pos(inv,fixed),starting_outboard_direction=[round(v,5)for v in normal])
assert sha(file)==ref['sha256'] and largest<.00002
with (E/'tests/v1c-rim.json').open('x') as f:
    json.dump(dict(sha256=sha(file),script=sha(Path(__file__)),max_relative_matrix_delta=largest,
                   method='Centroids in root space. Direction tracks the original outward axis, not any face normal. Visibility flags do not guarantee a clear sight line.',poses=positions),f,indent=2)
print(len(positions),largest)
