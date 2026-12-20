"""Reopened marking and screen checks. All distances are renderer coordinates.
Inspect top-only UVs, side direction, alpha footprint on intake art, actual fin
strip exposure, and eye occlusion. No persistent scene edits.
"""
from pathlib import Path
import bpy,sys,hashlib,json
from math import degrees
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import numpy as np

sys.path[:0]=[str(Path(__file__).parent),str(Path(__file__).parents[1]/'cockpit')]
import views
from surface_check import samples,src,digest
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
study=json.loads((src.parent/'study.json').read_text())
assert bpy.app.background and digest==study['sha256'] and sha(study['direct_parent'])==study['direct_parent_sha256']
s=bpy.context.scene
air=s.objects['TJ • Root']
eye=s.camera
obj={o.name[6:]:o for o in s.objects if o.type=='MESH'and o.name.startswith('SM_TJ_') and not o.hide_render}
dg=bpy.context.evaluated_depsgraph_get()
result=dict(file=src.name,sha256=digest,script=sha(__file__),projection={},
            note='Sampler queries texel centres. First hits from the sides check actual visibility of fin strips. Handedness tests address the UV direction. Neither test validates spelling, appearance, true aircraft dimensions or cockpit fit.')
def world(o):return air.matrix_world.inverted()@o.matrix_world
def projected(o,layer,plate,kind,sign):
    image=bpy.data.images['TJ • V04 • '+plate]
    w,h=image.size
    rgba=np.empty(w*h*4,np.float32)
    image.pixels.foreach_get(rgba)
    ink=rgba.reshape(h,w,4)[:,:,3 if kind=='side' else 0]>.06
    if kind=='side':ink[(slice(h//2,h) if sign==1 else slice(0,h//2)),:]=False
    assert ink.sum()>0
    hits=np.zeros((h,w),np.uint16)
    m=o.data
    m.calc_loop_triangles()
    vertices=np.array([list(world(o)@v.co)for v in m.vertices])
    a=np.array([l.uv[:]for l in m.uv_layers[layer].data])
    parked=selected=0
    for t in m.loop_triangles:
        uv=a[list(t.loops)]
        if (uv==-1.).all():parked+=1;continue
        selected+=1
        coords=vertices[list(t.vertices)]
        axes,tex=coords[1:]-coords[0],uv[1:]-uv[0]
        normal=np.cross(*axes)
        if np.linalg.norm(normal)<1e-10:continue
        normal/=np.linalg.norm(normal)
        if kind=='upper':
            assert normal[2]>.4
            assert np.allclose(tex[:,0]*.542,-axes[:,1],atol=3e-6)
            assert np.allclose(tex[:,1]*.124,axes[:,0]-(.128 if 'Outer' in o.name else .149)*sign*axes[:,1],atol=3e-6)
        else:
            assert np.allclose(tex[:,0]*1.5,-sign*axes[:,0],atol=2e-6)
            assert np.allclose(tex[:,1]*1.5,axes[:,2],atol=2e-6)
        area=np.linalg.det(tex)
        if abs(area)<1.e-11:continue
        r=samples((uv if area>0 else uv[::-1])*[w,h],w,h)
        if r is not None:
            box,mask=r
            hits[box]+=mask
    assert parked and selected
    return dict(mapped_triangles=selected,parked_triangles=parked,ink_samples=int(ink.sum()),
           unassigned=int(np.sum(ink & (hits==0))),shared=int(np.sum(ink & (hits>1))),
           reading='from aft, left to right' if kind=='upper' else 'from outside, left to right')
for side,sign in [('L',1),('R',-1)]:
    for label in ['InnerEdge_','OuterEdge_','Cheek_']:
        o=obj[label+side]
        args=('UV_V04_Intake','Intake','side') if label=='Cheek_'else ('UV_V04_EdgeLabel','No-step','upper')
        result['projection'][o.name]=projected(o,*args,sign)
    o=obj['FinStrip_'+side]
    hits={}
    for p in o.data.polygons:
        q=o.matrix_world@p.center
        direction=air.matrix_world.to_3x3()@Vector((0,sign,0))
        ok,point,normal,face,ob,_=s.ray_cast(dg,q+direction,-direction,distance=1.15)
        key=ob.name if ok else 'none'
        hits[key]=hits.get(key,0)+1
    assert set(hits)=={o.name},hits
    result['projection'][o.name]=dict(faces_exposed=hits)
for n,layer in [('In_KeypadButtons','UV_V04_Labels')]+[('In_Keys_'+lab,'UV_V04_Surround')for lab in ['left','centre','right']]:
    m=obj[n].data
    tex=m.uv_layers[layer]
    centres=[]
    for p in m.polygons:
        a=np.array([list(tex.data[k].uv) for k in p.loop_indices])
        if np.all(a==-1.):continue
        assert np.min(a)>0 and np.max(a)<1
        if n.startswith('In_Keys') and len(p.vertices)!=14:continue
        centres.append(a.mean(axis=0))
    if n.startswith('In_Keys'):
        # Each round shell has two 14-sided caps at the same UV centre.
        assert len(centres)==16
        centres=np.asarray(sorted(centres,key=lambda c:(round(float(c[0]),4),float(c[1]))))
        assert np.max(np.abs(centres[::2]-centres[1::2]))<.00002
        centres=centres[::2]
        assert len(centres)==8 and sum(c[0]<.5 for c in centres)==4
        assert sum(p.material_index==1 and len(p.vertices)==8 for p in m.polygons)==20
    else:assert len(centres)==38
    result['projection'][n]=dict(count=len(centres),centre_uv=np.round(centres,5).tolist())
result['eye']=[list(eye.location),degrees(eye.data.angle_x)]
result['screens']={}
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
for label,y,z in [('forward',0,0),('left',.055,0),('right',-.055,0),('higher',0,.028),('lower',0,-.028)]:
    views.aim(eye,'forward')
    eye.location=Vector(views.EYE)+Vector((0,y,z))
    bpy.context.view_layer.update()
    cam=eye.matrix_world.translation
    result['screens'][label]={}
    for key in ('left','centre','right'):
        o=obj['In_Display_'+key]
        vs=[o.matrix_world@v.co for v in o.data.vertices]
        hits={}
        for i in range(21):
            for j in range(21):
                a,b=(i+.5)/21,(j+.5)/21
                target=vs[0].lerp(vs[1],a).lerp(vs[3].lerp(vs[2],a),b)
                uv=world_to_camera_view(s,eye,target)
                if not (0<=uv.x<=1 and 0<=uv.y<=1 and uv.z>0):k='outside'
                else:
                    ok,_,_,_,ob,_=s.ray_cast(dg,cam,(target-cam).normalized(),distance=2)
                    k=ob.name[6:]if ok else 'none'
                hits[k]=hits.get(k,0)+1
        result['screens'][label][key]=hits
reference=json.loads((Path.cwd()/'production/evidence/mac-visual-r02/fit.json').read_text())
result['same_screen_samples_as_02']=result['screens']==reference['screens']
print('SCREENS',result['same_screen_samples_as_02'],result['screens']['forward'])
for k,v in result['projection'].items():print(k,str(v)[:145])
assert digest==sha(src)
with (src.parent/'marks.json').open('x') as f:json.dump(result,f,indent=1)
