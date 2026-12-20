"""Evaluate the *additional* crop from each new surround. Test every
artwork pixel centre, across all the packed cards and seven eye offsets.
Geometry is static in root space. This isolates the trim. The grip and
camera field are separate issues. Does not simulate engine filtering.
"""
from pathlib import Path
import bpy,sys,numpy as np,math,json,hashlib,collections
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent),str(here.parents[2]/'cockpit')]
import pass_art as art
import views

S=bpy.context.scene
src=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
study=json.loads(src.with_name('study.json').read_text())
assert study['sha256']==sha(src) and study['direct_parent_sha256']==art.PARENT
assert S.frame_current==1 and bpy.app.background
inv=S.objects['TJ • Root'].matrix_world.inverted()
deps=bpy.context.evaluated_depsgraph_get()
manifest=Path('production/evidence/mac-visual-r13/manifest.json')
deck=json.loads(manifest.read_text())['displays']
offsets=dict(centre=(0,0,0),low=(0,0,-.052),high=(0,0,.047),
       left=(0,.067,.012),right=(0,-.067,.012),
       lowL=(0,.067,-.052),lowR=(0,-.067,-.052))

def triangles(ob):
    e=ob.evaluated_get(deps)
    m=e.data
    xf=inv@e.matrix_world
    v=[xf@p.co for p in m.vertices]
    poly=[tuple(f.vertices)for f in m.polygons]
    return BVHTree.FromPolygons(v,poly),poly

def ink(screen,side):
    card=screen.material_slots[0].material.node_tree.nodes['Study 02 • Film'].image
    d=deck[side]
    assert hashlib.sha256(card.packed_file.data).hexdigest()==d['sha256']
    assert list(card.size)==d['extent']
    data=np.empty(len(card.pixels),dtype=np.float32)
    card.pixels.foreach_get(data)
    # Blender returns linear colour and rows in order of increasing V.
    pixels=data.reshape((card.size[1],card.size[0],4))
    n=d['tile'];m=d['margin'];step=n+2*m
    signal=np.zeros((n,n),np.float32)
    cols,rows=d['grid']
    for k in range(d['count']):
        u=k%cols*step+m
        v=(rows-1-k//cols)*step+m
        patch=pixels[v:v+n,u:u+n,:3]
        assert patch.shape==(n,n,3)
        signal=np.maximum(signal,np.max(np.abs(patch-patch[0,0]),axis=2))
    # Includes small antialiasing ramps. Use a second, less sensitive
    # comparison to distinguish faint bleed from fully drawn content.
    weak=signal>0.00025
    strong=signal>.025
    assert 0<strong.sum()<=weak.sum()<n*n
    return weak,strong

def evaluate(side,name):
    ob=S.objects[name]
    screen=S.objects['SM_TJ_In_Display_'+side]
    frame=S.objects['SM_TJ_In_Frame_'+side]
    keys=S.objects['SM_TJ_In_Keys_'+side]
    assert not ob.animation_data and ob.parent==screen.parent==frame.parent
    coords=[inv@screen.matrix_world@v.co for v in screen.data.vertices]
    face,=screen.data.polygons
    for j in face.loop_indices:
        i=screen.data.loops[j].vertex_index
        expected=((0,0),(1,0),(1,1),(0,1))[i]
        assert max(abs(a-b)for a,b in zip(screen.data.uv_layers['Face'].data[j].uv,expected))<1.e-6
    normal=(coords[1]-coords[0]).cross(coords[3]-coords[0]).normalized()
    xf=inv@ob.matrix_world
    depth=[(xf@v.co-coords[0]).dot(normal)for v in ob.data.vertices]
    assert min(depth)>.00008
    panel=triangles(frame)[0]
    trim,polys=triangles(ob)
    join=len(panel.overlap(trim))
    assert join>0 and not trim.overlap(triangles(screen)[0])
    assert not trim.overlap(triangles(keys)[0])
    crossing=sum(i<j and not set(polys[i]).intersection(polys[j])for i,j in trim.overlap(trim))
    assert not crossing
    weak,strong=ink(screen,side)
    n=weak.shape[0]
    poses={}
    here=coords[0]
    du=(coords[1]-here)/n
    dv=(coords[3]-here)/n
    # The preceding frame and new edge are counted independently.
    for k,off in offsets.items():
        eye=V(views.EYE)+V(off)
        assert (eye-here).dot(normal)>0.
        total=0;extra=0;faint=0;lost=0
        for j in range(n):
            row=here+dv*(j+.5)
            for i in range(n):
                p=row+du*(i+.5)
                sight=p-eye
                if trim.ray_cast(eye,sight,sight.length)[0]is None:continue
                total+=1
                if panel.ray_cast(eye,sight,sight.length)[0]is not None:continue
                extra+=1
                faint+=int(weak[j,i])
                lost+=int(strong[j,i])
        poses[k]=dict(behind_trim=total,additionally_masked=extra,ink_touched=faint,strong_touched=lost)
    return dict(surface=screen.name,added=name,forward_depth_art=[min(depth),max(depth)],frame_contacts=join,
         key_contacts=0,display_contacts=0,self_crossings=crossing,eye=poses,
         pixels=n*n,edge=int(weak.sum()),strong=int(strong.sum()),cards=deck[side]['count'])
result={k:evaluate(k,nm)for k,nm in art.parts.items()}
out=dict(source=study['sha256'],method=sha(Path(__file__)),script=sha(here.parent/'pass_art.py'),
         eye=views.EYE,eye_offsets=offsets,angles=sha(Path(views.__file__)),deck=sha(manifest),results=result,
         limit='Rays to the centre of each source texel. Additional means unmasked by the existing frame. Ink is any linear RGB channel differing from the corner by over 0.00025 on any packed card, strong over 0.025. Excludes other blockers, filtering, field of view and simulator rendering.')
for k,r in result.items():print(k,r['frame_contacts'],r['forward_depth_art'],r['eye'])
assert study['sha256']==sha(src)
target=src.with_name('aperture-check.json')
target.write_text(json.dumps(out,indent=1)+'\n')
