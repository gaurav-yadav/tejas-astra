"""Separate true occlusion, framing and source size on the three lower
test cues. Repeat for actual keyed cards and displaced eyes. Read-only
on the model. Pixel centres are a diagnostic, not a legibility measure.
"""
from pathlib import Path
import sys,math,hashlib,json,bpy,numpy as np
from collections import Counter
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]/'cockpit'))
import views
src=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
study=json.loads(src.with_name('study.json').read_text())
assert sha(src)==study['sha256'] and bpy.app.background
s=bpy.context.scene
cam=s.camera
assert cam.name=='Review • Eye' and s.frame_current==1
s.render.resolution_x=1280
s.render.resolution_y=720
s.render.resolution_percentage=100
root=s.objects['TJ • Root']
display=s.objects['SM_TJ_In_Display_centre']
tree=display.material_slots[0].material.node_tree
img=tree.nodes['Study 02 • Film'].image
manifest=Path('production/evidence/mac-visual-r13/manifest.json')
deck=json.loads(manifest.read_text())['displays']['centre']
assert hashlib.sha256(img.packed_file.data).hexdigest()==deck['sha256']
w,h=img.size
assert list(img.size)==deck['extent']and deck['tile']==384
data=np.empty(len(img.pixels),np.float32)
img.pixels.foreach_get(data)
data=data.reshape((h,w,4))
face,=display.data.polygons
for j in face.loop_indices:
    i=display.data.loops[j].vertex_index
    expected=((0,0),(1,0),(1,1),(0,1))[i]
    assert max(abs(a-b)for a,b in zip(display.data.uv_layers['Face'].data[j].uv,expected))<1.e-6
offsets=dict(centre=(0,0,0),lower=(0,0,-.028),higher=(0,0,.028),
        low=(0,0,-.052),left=(0,.067,.012),right=(0,-.067,.012),
        lowL=(0,.067,-.052),lowR=(0,-.067,-.052))
samples={1:['down']*3,289:['transit']*3,373:['up']*3}
sights={}
views.LOOKS['cue']=(0,-17,92)
views.aim(cam,'cue')
for f,states in samples.items():
    s.frame_set(f)
    col,row,_=tree.nodes['Study 02 • Offset'].inputs[1].default_value
    x,y=round(col*w),round(row*h)
    # Independently resolve the tile from the packed cue record.
    k=next(num for at,num in reversed(deck['frames'])if at<=f)
    cols,rows=deck['grid']
    m=deck['margin']
    assert (x,y)==(k%cols*(384+2*m)+m,(rows-1-k//cols)*(384+2*m)+m)
    base=data[y:y+384,x:x+384,:3][::-1]
    ink=(base.max(axis=2)>.10)
    # Y from the top of the texture. Sample the three rows separately.
    groups={}
    for name,cx in [('left',68),('nose',192),('right',316)]:
        for label,a,b in [('name',261,289),('icon',289,316),('word',316,351)]:
            x0=cx-59
            jj,ii=np.nonzero(ink[a:b,x0:cx+59])
            assert len(ii)
            groups[name+'_'+label]=np.stack((ii+x0,jj+a),axis=1)
    v=[display.matrix_world@p.co for p in display.data.vertices]
    poses={}
    for key,offset in offsets.items():
        cam.location=V(views.EYE)+V(offset)
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        eye=cam.matrix_world.translation
        box={}
        for g,points in groups.items():
            hits=Counter()
            for i,j in points.tolist():
                t=(i+.5)/384
                a=1-(j+.5)/384
                target=v[0].lerp(v[1],t).lerp(v[3].lerp(v[2],t),a)
                delta=target-eye
                ok,hit,_,_,other,_=s.ray_cast(graph,eye,delta.normalized(),distance=delta.length+.001)
                assert ok
                if other!=display:hits[other.name]+=1
            low=points.min(axis=0);high=points.max(axis=0)+1
            outline=[]
            for i,j in [(low[0],low[1]),(high[0],low[1]),(high[0],high[1]),(low[0],high[1])]:
                t=float(i/384)
                a=float(1-j/384)
                pos=v[0].lerp(v[1],t).lerp(v[3].lerp(v[2],t),a)
                u,b,depth=world_to_camera_view(s,cam,pos)
                assert depth>0.
                outline.append([round(u*1280,2),round((1.-b)*720,2)])
            corners=all(0<=px<=1280 and 0<=py<=720 for px,py in outline)
            box[g]=dict(printed=len(points),blocked=sum(hits.values()),by=dict(hits),box720=outline,inside=corners)
        poses[key]=box
        print(f,key,{g:v['blocked']for g,v in box.items()if v['blocked']},[g for g,v in box.items()if not v['inside']],flush=True)
    sights[f]=dict(state=states[0],tile=k,poses=poses)
out=dict(source=study['sha256'],script=sha(Path(__file__)),views=sha(Path(views.__file__)),baseline=views.EYE,
    offsets=offsets,frame_size=[1280,720],angles=views.LOOKS['cue'],art=deck['sha256'],results=sights,
    note='Three real frames of a synthetic sequence. A full scene ray to each lower cue texel centre above 0.10 linear RGB maximum. Printed pixels are texture samples, not screen pixels. Framing is reported separately. These offsets are test viewpoints, not measured eye travel. Mixed states and visual readability are not inferred.')
assert study['sha256']==sha(src)
src.with_name('readout-check.json').write_text(json.dumps(out,indent=1)+'\n')
