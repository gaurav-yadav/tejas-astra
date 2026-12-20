"""Check rigid sleeve, wheel and short edge behaviour in the actual scene.
The lower diagonal end is measured against the visible upright using the
two ring centres in the meshes. This is an appearance check in model space.
"""
from pathlib import Path
import bpy,math,hashlib,json,sys
from mathutils import Vector as V
s=bpy.context.scene
path=Path(bpy.data.filepath)
read=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
study=read(path.with_name('study.json'))
assert s.frame_current==1 and study['sha256']==sha(path)
assert study['revision']=='mac-visual-r28'and bpy.app.background
obj=lambda tag:s.objects['SM_TJ_'+tag]
ctrl=lambda tag:s.objects['CTRL_TJ_'+tag]
leg,diag=obj('FrontLeg'),obj('FrontBrace')
def ends(part):
    assert len(part.data.vertices)==32
    return [sum([v.co for v in part.data.vertices[j:j+16]],V())/16 for j in (0,16)]
legends,diagends=ends(leg),ends(diag)
def radius(part,c):
    ds=[(v.co-c).length for v in part.data.vertices[:16]]
    return min(ds)
radius_leg=radius(leg,legends[0])
radius_brace=radius(diag,diagends[0])
width=radius_leg+radius_brace
saved={}
frames=sorted(set(range(1,674))|{.5*i for a,b in [(145,337),(469,657)]for i in range(2*a,2*b+1)})
items={}
for side in 'LR':
    door=ctrl('FrontDoor_'+side)
    lip=ctrl('FrontReturn_'+side)
    wheel=ctrl('FrontWheel_'+side)
    fork=obj('Fork_'+side)
    assert lip.animation_data.action==door.animation_data.action
    assert lip.animation_data.action_slot==door.animation_data.action_slot
    assert obj('FrontShoulder_'+side).parent==s.objects['TJ • Root']
    assert obj('FrontReturn_'+side).parent==lip
    items[side]=door,lip,wheel,fork,ends(fork)[0],lip.delta_location.copy()
length=(diagends[1]-diagends[0]).length
drift=rim_error=hinge=0
samples=[]
for f in frames:
    s.frame_set(int(f),subframe=f%1)
    a,b=[leg.matrix_world@v for v in legends]
    i,j=[diag.matrix_world@v for v in diagends]
    d=b-a
    at=d.dot(i-a)/d.length_squared
    gap=(a+min(max(at,0),1)*d-i).length
    drift=max(drift,abs((j-i).length-length))
    tilt=math.degrees(math.atan2(j.z-i.z,i.x-j.x))
    samples.append((gap,f,tilt))
    for side,(door,lip,wheel,fork,centre,shift)in items.items():
        rim_error=max(rim_error,(fork.matrix_world@centre-wheel.matrix_world.translation).length)
        hinge=max(hinge,(lip.matrix_local.translation-door.matrix_local.translation-shift).length,
            max(abs(lip.matrix_local[u][v]-door.matrix_local[u][v])for u in range(3)for v in range(3)))
    if f in [1,157,181,193,205,217,241,265,279,289,298,306,315,325,337,469,491,500,517,527,541,565,577,589,601,642,657,673]:
        saved[f]=dict(bottom=list(i),top=list(j),gap=gap,angle=tilt)
s.frame_set(1)
mx=max(samples)
print('POSES',len(frames),'max centre distance',mx,'visual radius sum',width,'length drift',drift,'fork',rim_error,'door',hinge)
pairs=[]
for start,end,sense in [(193,217,1),(265,315,-1),(491,541,1),(577,601,-1)]:
    a=[t for g,f,t in samples if start<=f<=end]
    bad=[round((v-u)*sense,5)for u,v in zip(a,a[1:])if (v-u)*sense<-.01]
    pairs.append([start,end,a[0],a[-1],len(bad)])
print('ANGLE',pairs)
assert max(drift,hinge,rim_error)<.00001
assert mx[0]<width and all(e[-1]==0 for e in pairs)
assert sha(path)==study['sha256']
result=dict(source=sha(path),script=sha(__file__),poses=len(frames),frames=saved,angle_runs=pairs,
        largest_lower_distance=mx[0],frame=mx[1],sum_of_visible_radii=width,barrel_length=length,
        worst_barrel_change=drift,largest_centre_offset=rim_error,largest_return_error=hinge,
        note='All integer frames plus half steps on 145–337 and 469–657. The lower end is screened against the visible upright centre line. Hidden upper support, exact shapes, strength and real behaviour cannot be determined.')
with path.with_name('brace-check.json').open('x')as fd:json.dump(result,fd,indent=1);fd.write('\n')
