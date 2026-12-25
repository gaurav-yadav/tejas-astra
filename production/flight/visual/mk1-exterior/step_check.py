"""V26 • Verify both new steps against the unchanged parent cheeks.

Based on the local r46/review mesh comparison. Run in a fresh, unsaved
background process. The imported reference meshes are discarded on exit.
"""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import json,hashlib,bpy,bmesh
import numpy as np
read=lambda p:json.loads(Path(p).read_text())
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
src=Path(bpy.data.filepath)
work=Path(__file__).resolve().parents[4]/'.research/mk1-exterior'
assert src.resolve().parent==work/'models' and bpy.app.background
rec=read(src.with_suffix('.json'))
assert digest(src)==rec['sha256'] and rec['modules']==['warning_step']
d=dict(sha256=rec['sha256'],direct_parent=src.with_name(rec['parent']),
       direct_parent_sha256=rec['upstream'],changes=rec['changes']['warning_step'])
assert digest(d['direct_parent'])==d['direct_parent_sha256']
s=bpy.context.scene
assert s.frame_current==1
root=s.objects['TJ • Root']
sides='LR'
objs=[s.objects['SM_TJ_Cheek_'+k]for k in sides]
assert all(o.parent==root and not o.hide_render and not o.modifiers for o in objs)
with bpy.data.libraries.load(str(Path(d['direct_parent']).resolve()),link=False)as (old,new):
    names=[o.data.name for o in objs]
    assert all(n in old.meshes for n in names)
    new.meshes=names
def bounds(m):
    bm=bmesh.new();bm.from_mesh(m)
    ends={tuple(sorted(v.index for v in e.verts)) for e in bm.edges if not e.is_manifold}
    bm.free()
    return ends
def crossing(m):
    t=[tuple(f.vertices)for f in m.loop_triangles]
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],t,all_triangles=True)
    pairs=[(i,j) for i,j in tree.overlap(tree)if i<j and not set(t[i]).intersection(t[j])]
    return dict(count=len(pairs),affected=sum(any(q>=822 for k in ij for q in t[k])for ij in pairs))
def sample(m):
    m.calc_loop_triangles()
    return np.array([v.co[:]for v in m.vertices])
def study(k,original,obj):
    m=obj.data
    assert not original.has_custom_normals and m.has_custom_normals
    a,b=sample(original),sample(m)
    old_uv={l.name:np.array([u.uv[:]for u in l.data])for l in original.uv_layers}
    new_uv={l.name:np.array([u.uv[:]for u in l.data])for l in m.uv_layers}
    assert old_uv.keys()==new_uv.keys()
    normals=lambda q: np.array([n.vector[:]for n in q.corner_normals])
    p,q=normals(original),normals(m)
    intact={tuple(f.vertices):list(f.loop_indices) for f in m.polygons}
    kept=0;error=0.;max_p=0.
    region=[]
    for f in original.polygons:
        if tuple(f.vertices)in intact:
            kept+=1
            x,y=list(f.loop_indices),intact[tuple(f.vertices)]
            error=max(error,float(np.linalg.norm(p[x]-q[y],axis=1).max()))
            assert all(np.array_equal(old_uv[l][x],new_uv[l][y])for l in new_uv)
            idx=list(f.vertices)
            max_p=max(max_p,float(np.linalg.norm(a[idx]-b[idx],axis=1).max()))
        else:region.append(f.index)
    assert kept==681 and len(region)==44 and max_p<.000003 and error<.00035,(kept,len(region),max_p,error)
    edges=bounds(original)
    assert edges==bounds(m)
    checks=(crossing(original),crossing(m))
    assert checks[1]['affected']==0 and checks[1]['count']<=checks[0]['count'],checks
    tri=[t for t in original.loop_triangles if t.polygon_index in region]
    loops=np.array([t.loops[:]for t in tri])
    old_v=a[[t.vertices[:]for t in tri]]
    xz=old_v[:,:,[0,2]]
    inv=np.linalg.inv(np.concatenate([xz,np.ones((len(tri),3,1))],axis=2))
    old_indices={tuple(f.vertices)for f in original.polygons}
    maximum=0.;depth=0.;warning=0.;min_area=10.;min_side=1.;tiny=0;rim=0
    for f in m.polygons:
        if tuple(f.vertices)in old_indices:continue
        z=b[list(f.vertices)]
        basis=np.column_stack((z[:,0],z[:,2],np.ones(3)))
        weights=basis@inv
        idx=weights.min(axis=(1,2)).argmax()
        w=weights[idx]
        assert w.min()>-.00008
        flat=w@old_v[idx]
        delta=(flat-z)[:,1]*(1 if k=='L'else -1)
        assert delta.min()>-3e-6 and delta.max()<=d['changes']['estimated_recess']+3e-6
        depth=max(depth,float(delta.max()))
        for label in ['UV_V04_Intake','UV_Base']:
            diff=w@old_uv[label][loops[idx]]-new_uv[label][list(f.loop_indices)]
            dev=float(np.linalg.norm(diff,axis=1).max())
            if label=='UV_V04_Intake':warning=max(warning,dev)
            maximum=max(maximum,dev)
        min_area=min(min_area,f.area)
        tiny+=int(f.area<1.e-7)
        min_side=min(min_side,f.normal.y*(1 if k=='L'else -1))
        rim+=int(f.material_index==1)
    assert 0.<depth and maximum<.00001 and not tiny and min_side>0
    assert rim==d['changes']['sides'][k]['regions']['rim']
    return dict(parent_kept_faces=kept,replaced_faces=len(region),new_faces=len(m.polygons)-kept,
        same_open_edges=len(edges),maximum_displacement_on_retained_faces=max_p,
        maximum_normal_difference_on_retained_faces=error,overlap_old_new=checks,
        smallest_new_face=min_area,minimum_new_outward_component=min_side,edge_triangles=rim,
        estimated_relief_max=depth,max_warning_uv_error=warning,max_base_or_warning_uv_error=maximum)
out={k:study(k,old,obj)for k,old,obj in zip(sides,new.meshes,objs,strict=True)}
result=dict(source=d['sha256'],parent=d['direct_parent_sha256'],code=digest(__file__),sides=out,
    scope='Projected paint coordinates and local artwork. The open boundaries are inherited. Self tests omit pairs sharing a vertex. The two halves follow their own earlier triangulations. A different number of triangles per side is expected.')
print(out)
assert digest(src)==d['sha256']and digest(d['direct_parent'])==d['direct_parent_sha256']
target=work/'tests'/(src.stem+'-step.json')
if target.exists():assert read(target)==result
else:target.write_text(json.dumps(result,indent=2)+'\n')
