"""Read-only Blender evaluation of a saved P4 candidate. Writes JSON to its own evidence folder.
This is an art sanity check. It does not identify real mechanisms or certify a motion path.
"""
import bpy,bmesh,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from itertools import combinations
from collections import defaultdict
src=Path(bpy.data.filepath)
out=src.parent/'evidence'/src.stem[6:]
rev=json.loads((out/'study.json').read_text())
assert bpy.app.background and hashlib.sha256(src.read_bytes()).hexdigest()==rev['sha256']
sc=bpy.context.scene
def obj(n):return bpy.data.objects['SM_TJ_'+n]
def ctrl(n):return bpy.data.objects['CTRL_TJ_'+n]
sc.frame_set(1)
root=sc.objects['TJ • Root']
dg=bpy.context.evaluated_depsgraph_get()
groups=defaultdict(list)
shape={}
for a in sc.objects:
    if not (a.type in ('MESH','CURVE') and a.name.startswith('SM_TJ_') and not a.hide_render):continue
    n=a.name[6:]
    c=a.parent
    while c!=root and not c.name.startswith('CTRL_TJ_'):c=c.parent
    name=c.name[8:] if c!=root else 'airframe'
    groups[name].append(n)
    e=a.evaluated_get(dg)
    m=e.to_mesh()
    m.calc_loop_triangles()
    shape[n]=([v.co.copy() for v in m.vertices],[tuple(p.vertices) for p in m.loop_triangles],[Vector(x) for x in e.bound_box])
    e.to_mesh_clear()
def bounds(mat,b):
    pts=[mat@v for v in b]
    return tuple((min(v[i] for v in pts),max(v[i] for v in pts)) for i in range(3))
def related(a,b):
    # Deliberate shared axle, hub and frame contacts are checked visually.
    a=a.replace('_L','').replace('_R','');b=b.replace('_L','').replace('_R','')
    sets=[{'FrontWheel','FrontCarrier','FrontSupport','Light'},{'MainSupport','MainWheel'}]
    return any(a in s and b in s for s in sets)
trees={};boxes={}
def bvh(n):
    if n not in trees:
        M=transform[n]
        trees[n]=BVHTree.FromPolygons([M@v for v in shape[n][0]],shape[n][1],all_triangles=True)
    return trees[n]
def overlaps(a,b):
    if any(u[0]>v[1] or u[1]<v[0] for u,v in zip(boxes[a],boxes[b])):return 0
    return len(bvh(a).overlap(bvh(b)))
def matdelta(m,n):return max(abs(x-y) for a,b in zip(m,n) for x,y in zip(a,b))
fixed=groups['airframe']
transform={n:obj(n).matrix_world.copy() for n in fixed}
for n in fixed:boxes[n]=bounds(transform[n],shape[n][2])
def inspect(caption,frames,prefix):
    names=[n for n in groups if n!='airframe' and n.startswith(prefix)]
    pairs=[(i,j) for i,j in combinations(names+['airframe'],2) if not related(i,j)]
    results=defaultdict(list)
    for frame in frames:
        sc.frame_set(frame)
        inv=root.matrix_world.inverted()
        for g in names:
            for n in groups[g]:
                transform[n]=inv@obj(n).matrix_world
                boxes[n]=bounds(transform[n],shape[n][2])
                trees.pop(n,None)
        for ga,gb in pairs:
            for a in groups[ga]:
                for b in groups[gb]:
                    t=overlaps(a,b)
                    if t:results[a+' / '+b].append([frame,t])
    print(caption,len(results),'surface pairs')
    for names,entries in results.items():
        if '_R' not in names:print(names,entries[0][0],entries[-1][0],len(entries),max(x[1] for x in entries))
    return {'frames':list(frames),'intersections':results}
coarse='fast' in sys.argv
inc=4 if coarse else 1
captures={}
captures['canopy']=inspect('Canopy',range(25,74,inc),('Canopy',))
captures['edges']=inspect('Edges',range(349,446,inc),('OuterEdge','InnerEdge','FinRear'))
captures['lower']=inspect('Lower',list(range(145,218,inc))+list(range(241,338,inc)),('Main','Front','Light'))
# Check recorded transforms and their reverse in the actual saved file, not in a generation buffer.
controls=[o for o in sc.objects if o.name.startswith('CTRL_TJ_')]
def pose(f):
    sc.frame_set(f)
    return {o.name:o.matrix_world.copy() for o in controls}
def compare(a,b):
    A=pose(a);B=pose(b)
    return max(matdelta(A[n],B[n]) for n in A)
def mirror_error():
    y=Matrix.Diagonal(Vector((1,-1,1,1)))
    return max(matdelta(y@o.matrix_world@y,sc.objects[o.name[:-2]+'_R'].matrix_world) for o in controls if o.name.endswith('_L') and not 'Edge' in o.name)
checks={}
for name,frames,mirror in [('canopy',range(25,74,inc),170),('lower',range(241,338,inc),806),('settle',range(193,218,inc),794)]:
    checks[name+'_reverse_matrix_delta']=max(compare(f,mirror-f) for f in frames)
checks['loop_matrix_delta']=compare(1,601)
checks['wheel_contact']={}
wheels=[n for n in shape if n.endswith('Tyre')]
for frame in [1,145,157,169,181,193,205,217,565,589,601]:
    sc.frame_set(frame)
    checks['wheel_contact'][frame]={n:min((obj(n).matrix_world@v).z for v in shape[n][0]) for n in wheels}
checks['hidden_geometry_keys']=[]
checks['scale_keys']=[]
for a in sc.objects:
    if not a.animation_data or not a.animation_data.action:continue
    bag=a.animation_data.action.layers[0].strips[0].channelbag(a.animation_data.action_slot)
    for channel in bag.fcurves:
        if 'hide' in channel.data_path:checks['hidden_geometry_keys'].append(a.name)
        if 'scale' in channel.data_path:checks['scale_keys'].append(a.name)
checks['nonmanifold_edges']={}
for n in ['Wing_L','Wing_R','Fin','FinRear']+[n for n in shape if n.startswith(('OuterEdge','InnerEdge')) or (n.startswith(('FrontDoor','FrontLeaf','MainDoor','MainLeaf')) and not ('Rib' in n or 'Edge' in n))]:
    if obj(n).type!='MESH':continue
    m=bmesh.new()
    m.from_mesh(obj(n).data)
    checks['nonmanifold_edges'][n]=sum(1 for e in m.edges if not e.is_manifold)
    m.free()
print('Reverse',[(a,v) for a,v in checks.items() if 'delta' in a])
p=out/('rough-checks.json' if coarse else 'checks.json')
assert not p.exists()
p.write_text(json.dumps({'sha256':rev['sha256'],'scope':'Evaluated triangle overlaps at listed integer frames, relative to the root. Same rigid group and adjoining wheel/carrier/support pairs excluded. Open surfaces, contact trim, solid containment and subframes need separate visual judgment.','checks':checks,'sampled':captures},indent=1)+'\n')

