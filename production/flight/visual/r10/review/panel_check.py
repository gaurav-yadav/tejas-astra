"""Inspect a reopened 10 file in a disposable process. Never save geometry or poses.
Counts are checks of named visual layers, not physical clearance claims.
"""
import bpy,sys,hashlib,json,bmesh,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import Counter
from pathlib import Path
assert bpy.app.background
src=Path(bpy.data.filepath)
folder=src.parent
doc=json.loads((folder/'study.json').read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert doc['sha256']==sha(src)and sha(doc['direct_parent'])==doc['direct_parent_sha256']
s=bpy.context.scene
root=s.objects['TJ • Root']
inv=root.matrix_world.inverted()
assert s.frame_current==1 and s['Mac study']=='mac-visual-r10'
def obj(n):return s.objects['SM_TJ_'+n]
def geom(k):
    o=obj(k).evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.to_mesh()
    xf=inv@o.matrix_world
    m.calc_loop_triangles()
    pts=[xf@v.co for v in m.vertices]
    tris=[tuple(t.vertices)for t in m.loop_triangles]
    slots=[t.material_index for t in m.loop_triangles]
    tree=BVHTree.FromPolygons(pts,tris,all_triangles=True)
    o.to_mesh_clear()
    return pts,tris,tree,slots
def read_panel(k):
    o=obj(k)
    assert o.rotation_euler.length_squared==0. if hasattr(o.rotation_euler,'length_squared')else sum(abs(z)for z in o.rotation_euler)<1.e-6
    assert not o.animation_data and not o.constraints
    m=o.data;b=bmesh.new();b.from_mesh(m)
    result=dict(vertices=len(b.verts),edges=len(b.edges),quads=len(b.faces),triangles=len(b.faces)*2,
       euler=len(b.verts)-len(b.edges)+len(b.faces),boundary=sum(not e.is_manifold for e in b.edges),
       orientation_errors=sum(not e.is_contiguous for e in b.edges), area_min=min(f.calc_area()for f in b.faces),
       UVs=list(m.uv_layers.keys()),signed_volume=b.calc_volume(signed=True))
    assert result['euler']==-14 and result['signed_volume']>0 and result['area_min']>1.e-9
    assert result['orientation_errors']==result['boundary']==0 and all(len(f.verts)==4 for f in b.faces)
    b.free()
    return result
axis=lambda side:'AirBrake_'+side
panels={v:read_panel(axis(v))for v in 'LR'}
def junction(side):
    # Inserts on the underside are supposed to meet that face. An intersection
    # with the painted side or a bore would show through in the closed pose.
    face=geom(axis(side));pads=geom('AirBrakeReturn_'+side)
    hit=face[2].overlap(pads[2])
    assert hit and {face[3][i]for i,j in hit}=={1}
    return dict(inside_pairs=len(hit),outside_pairs=0)
for side in 'LR':
    panels[side]['pad_contact']=junction(side)
# A rearward angle should still show a dark surface, never a hole into sky.
body=obj('Body').data
b=bmesh.new();b.from_mesh(body)
def edgekey(e):return sorted([tuple(round(c,6)for c in v.co)for v in e.verts])
old_edges=sorted(edgekey(e)for e in b.edges if not e.is_manifold)
patch_edges=set(e for f in b.faces if f.material_index>0 for e in f.edges)
assert all(e.is_manifold and e.is_contiguous for e in patch_edges)
patch_check=dict(edges=len(patch_edges),open_or_reversed=0,
   inherited_boundary=len(old_edges),boundary_signature=hashlib.sha256(json.dumps(old_edges).encode()).hexdigest())
b.free()
top=doc['changes']['art']['pose_degrees']
count=int(sys.argv[-1]);assert count>=2
checks=Counter()
fixed=['Body','Spine','FinBase','Fin','Rim','Collar']+[u+'_'+v for v in 'LR' for u in ('AftStrip','AftStripEdge','Wing','AirBrakeLining')]
trees={n:geom(n)for n in fixed}
report={};closest={};contacts={};mismatches=[]
def collect(section,n,q,angle,pairs,left,right):
    if not pairs:return
    k=section+' / '+n+' / '+q
    z=contacts.setdefault(k,dict(first=angle,poses=0,most=0))
    z['poses']+=1;z['last']=angle
    if len(pairs)>z['most']:
        z['most']=len(pairs);z['at']=angle
        z['material_pairs']=sorted({(left[3][a],right[3][b])for a,b in pairs})
        z['near']=[[round(x,5)for x in left[0][left[1][a][0]]]for a,b in pairs[:2]]
for j in range(count):
    deg=round(j*top/(count-1),5)
    for side in 'LR':obj(axis(side)).rotation_euler.x=math.radians(deg)
    bpy.context.view_layer.update()
    current={}
    for side in 'LR':
        for prefix in ['AirBrake','AirBrakeReturn','AirBrakeDiagonal']:
            k=prefix+'_'+side
            if s.objects.get('SM_TJ_'+k):current[k]=geom(k)
    for name,a in current.items():
        side=name[-1]
        for b,t in trees.items():
            if b[-2:]in ['_L','_R']and b[-1]!=side:continue
            checks[name]+=1
            hits=a[2].overlap(t[2])
            soft=b.startswith('AirBrakeLining')and not name.startswith('AirBrake_')
            collect('art contacts' if soft else 'shell tests',name,b,deg,hits,a,t)
            if name.startswith('AirBrake_')and b in ['Body','Spine','FinBase','AirBrakeLining_'+side]:
                key=name+' / '+b
                dx=min(t[2].find_nearest(p)[3] for p in a[0])
                if dx<closest.get(key,[99])[0]:closest[key]=[round(dx,7),deg]
        if name.startswith('AirBrakeDiagonal'):
            b='AirBrake_'+side;t=current[b];checks[name]+=1
            collect('shell tests',name,b,deg,a[2].overlap(t[2]),a,t)
            x=obj(name);c=x.constraints[0]
            delta=(c.target.matrix_world.translation-x.matrix_world@V((0,1,0))).length
            if delta>.00001:mismatches.append([deg,side,delta])
    if j in (0,int((count-1)/2),count-1):
        report[deg]={}
        for side in 'LR':
            k=axis(side);a=current[k]
            v=obj(k)
            report[deg][side]=dict(bounds=[[round(min(xs),5),round(max(xs),5)]for xs in zip(*a[0])],
                closest_slot_to_body=min((round(trees['Body'][2].find_nearest(p)[3],6),i)for i,p in enumerate(a[0])))
        left,right=[current[axis(u)][0]for u in 'LR']
        report[deg]['mirror_max']=max((V((a.x,-a.y,a.z))-b).length for a,b in zip(left,right))
for side in 'LR':obj(axis(side)).rotation_euler.x=0
bpy.context.view_layer.update()
assert sha(src)==doc['sha256'] and s.frame_current==1
out=dict(sha256=sha(src),parent=doc['direct_parent_sha256'],script=sha(__file__),panels=panels,skin=patch_check,
    poses=count,first=0,last=top,tests=sum(checks.values()),checked=list(trees),snapshots=report,
    nearest_vertex=closest,intersections=contacts,stretched_detail_misses=mismatches,
    note='Static poses in a disposable Blender process. The diagonal is a graphic accent. Contacts within the accent assembly are reported separately from the moving face, skin, wing and fixed livery checks. Distances are sampled model coordinates. No animation, hidden mechanism, physical clearance or continuous sweep is established.')
print('COVER',count,sum(checks.values()),'checks',len(mismatches),'highlight misses',report[top]['mirror_max'])
for k,c in contacts.items():
    if k.endswith('_L') or 'Body'in k:print(k,c['first'],c['last'],c['poses'],c['material_pairs'],c['near'][:1])
print('GAPS',{k:v for k,v in closest.items() if '_L /' in k})
assert not mismatches and not [k for k in contacts if k.startswith('shell tests')]
assert set(contacts)=={'art contacts / AirBrakeDiagonal_'+v+' / AirBrakeLining_'+v for v in 'LR'}
assert all(z['mirror_max']<1.e-5 for z in report.values())
with (folder/'plate-check.json').open('x') as f:json.dump(out,f,indent=1);f.write('\n')
