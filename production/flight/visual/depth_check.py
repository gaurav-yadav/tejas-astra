"""Offline visual attachment checks for the r05 details in the saved pose reel.
Usage in background Blender: <file> -P depth_check.py -- fresh-report.json
All positions are artist coordinates. Contacts describe surfaces on triangulated
meshes in sampled frames. These are neither engineering tolerances nor proof of fit.
"""
from pathlib import Path
import hashlib,json,sys
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path.cwd()
file=Path(bpy.data.filepath)
report=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert bpy.app.background and file.is_relative_to(root)
assert report.is_relative_to(root) and not report.exists() and report.suffix=='.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
study=json.loads((file.parent/'study.json').read_text())
s=bpy.context.scene
assert sha(file)==study['sha256'] and sha(root/study['direct_parent'])==study['direct_parent_sha256']
assert s['Mac study']==study['revision'] and s.frame_current==1 and s.frame_end==601
air=s.objects['TJ • Root']
layer=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert layer.exclude
layer.exclude=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
allobj={o.name[6:]:o for o in s.objects if o.type in ('MESH','CURVE') and o.name.startswith('SM_TJ_') and not o.hide_render}
edits=[n[6:]for key in ('new','changed')for n in study['delta']['shapes'][key]]
decor=['V05_DoorFairing_'+side for side in 'LR']
support={k:'MainDoor_'+k[-1] for k in decor}
for k in decor:
    assert allobj[k].parent==allobj[support[k]] and not allobj[k].animation_data
result=dict(file=file.name,sha256=study['sha256'],direct_parent_sha256=study['direct_parent_sha256'],script=sha(Path(__file__)),
    units='Model coordinates, rendered assembly including optional tanks. Surface intersections, sampled frames. No guarantee between frames or for enclosed faces.')
shapes,topo={},{ }
for n,o in allobj.items():
    obj=o.evaluated_get(dg)
    m=obj.to_mesh()
    m.calc_loop_triangles()
    pts=[v.co.copy() for v in m.vertices]
    tri=[t.vertices[:] for t in m.loop_triangles]
    shapes[n]=(pts,tri,[Vector(p)for p in obj.bound_box])
    if n in edits:
        bm=bmesh.new()
        bm.from_mesh(m)
        bvh=BVHTree.FromPolygons(pts,tri,all_triangles=True)
        collisions=[(a,b)for a,b in bvh.overlap(bvh) if a<b and not set(tri[a]).intersection(tri[b])]
        topo[n]=dict(triangles=len(tri),open_edges=sum(not e.is_manifold for e in bm.edges),
            tiny=sum(t.area<1.e-12 for t in m.loop_triangles),signed_volume=bm.calc_volume(signed=True),
            nonadjacent_crossings=len(collisions))
        bm.free()
    obj.to_mesh_clear()
result['objects']=len(shapes)
result['triangles_with_tanks']=sum(len(v[1])for v in shapes.values())
result['edited_meshes']=topo
print('EDITED',json.dumps(topo),flush=True)
mat,box,trees={},{},{}
def pose(i):
    s.frame_set(int(i),subframe=i-int(i))
    inv=air.matrix_world.inverted()
    for k,o in allobj.items():
        m=inv@o.matrix_world
        if k not in mat or mat[k]!=m:
            mat[k]=m
            box[k]=[(min(q),max(q)) for q in zip(*(m@p for p in shapes[k][2]))]
            trees.pop(k,None)
def surface(k):
    if k not in trees:
        pts,tri,_=shapes[k]
        trees[k]=BVHTree.FromPolygons([mat[k]@v for v in pts],tri,all_triangles=True)
    return trees[k]
def hit(a,b):
    if any(i>l or k>j for (i,j),(k,l) in zip(box[a],box[b])):return False
    return bool(surface(a).overlap(surface(b)))
pose(1)
record={}
for k in edits:
    if k not in decor:
        record[k]=[b for b in sorted(allobj) if b!=k and hit(k,b)]
result['static_contacts']=record
print('STATIONARY',record,flush=True)
relative={a:mat[support[a]].inverted()@mat[a] for a in decor}
contacts={k:[] for k in decor}
max_err={k:0. for k in decor}
bad={}
frames=sorted(list(range(1,602))+[f+.5 for f in (*range(241,337),*range(469,565))])
for f in frames:
    pose(f)
    for a in decor:
        parent=support[a]
        cur=mat[parent].inverted()@mat[a]
        max_err[a]=max(max_err[a],max(abs(q)for row in cur-relative[a] for q in row))
        for b in allobj:
            if a==b or not hit(a,b):continue
            if b==parent:contacts[a].append(f)
            else:bad.setdefault(a+' / '+b,[]).append(f)
result['covers']=dict(attached_to=support,sampled_frames=frames,maximum_relative_transform_error=max_err,
    missing_backing_intersection={a:sorted(set(frames)-set(v))for a,v in contacts.items()},
    other_crossings=bad)
print('FRAME TEST',len(frames),{k:len(v) for k,v in contacts.items()},max_err,{k:(len(v),v[:5]) for k,v in bad.items()},flush=True)
pose(1)
layer.exclude=True
with report.open('x') as stream:
    json.dump(result,stream,indent=2)
    stream.write('\n')
