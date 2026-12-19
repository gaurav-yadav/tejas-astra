"""Evaluate the visible moving assemblies against nearby artwork in a background copy.
Collect contacts with fixed surfaces and between independent groups, retaining seams
at pivots and recesses for visual triage. All coordinates are model-space estimates.
"""
from pathlib import Path
import sys,json,hashlib,math,itertools
from collections import defaultdict
import bpy,numpy as np
from mathutils.bvhtree import BVHTree

s=bpy.context.scene
p=Path(bpy.data.filepath)
sha=lambda q:hashlib.sha256(Path(q).read_bytes()).hexdigest()
doc=json.loads(p.with_name('study.json').read_text())
assert bpy.app.background and s.frame_current==1 and sha(p)==doc['sha256']
args=sys.argv[sys.argv.index('--')+1:]
label=args[0]
assert label.isalnum()
full=len(args)>1 and args[1]=='full'
base=Path.cwd()/'.research/mac-visual-r14'
dg=bpy.context.evaluated_depsgraph_get()
body=s.objects['TJ • Root']
def bounds(pts):
    return pts.min(axis=0),pts.max(axis=0)


def touch(a,b):
    return (a[0]<=b[1]).all() and (b[0]<=a[1]).all()


def build(points,tris):
    return BVHTree.FromPolygons(points.tolist(),tris,all_triangles=True)


def geo(o):
    e=o.evaluated_get(dg)
    m=e.to_mesh()
    m.calc_loop_triangles()
    faces=[tuple(t.vertices)for t in m.loop_triangles]
    coords=np.empty(len(m.vertices)*3,dtype='f')
    m.vertices.foreach_get('co',coords)
    e.to_mesh_clear()
    return coords.reshape((-1,3)).astype('d'),faces


def transform(pts,matrix):
    return pts @ matrix[:3,:3].T+matrix[:3,3]


def parent(o):
    family=[]
    while o and o!=body:
        if o.name.startswith('CTRL_TJ_'):family.append(o.name[8:])
        o=o.parent
    if family and family[-1].startswith(('Front','Main')):return family[-1]
    return None


def body_space(o,inv):
    return np.asarray(inv@o.matrix_world)


inv=body.matrix_world.inverted()
region=(np.array((-2.63,-1.88,-.10)),np.array((4.26,1.88,2.25)))
groups=defaultdict(list)
static={}
local={}
for o in s.objects:
    if o.type not in ('MESH','CURVE') or not o.name.startswith('SM_TJ_') or o.hide_render or o.name not in bpy.context.view_layer.objects:continue
    key=parent(o)
    mat=body_space(o,inv)
    if not key and not touch(region,bounds(transform(np.array(o.bound_box),mat))):continue
    pts,tri=geo(o)
    if not tri:continue
    name=o.name[6:]
    if key:
        groups[key].append(name)
        local[name]=(o,pts,tri)
    else:
        pts=transform(pts,mat)
        box=bounds(pts)
        if touch(region,box):static[name]=(box,build(pts,tri))
assert set(groups)=={'FrontSupport',*(name+side for name in ('MainSupport','FrontLeaf','FrontDoor','MainLeaf') for side in ('_L','_R'))},list(groups)
frames=sorted(set([1,145,157,169,181,193,205,217,241,249,251,265,315,316,337,469,490,491,492,493,541,542,555,556,565,577,589,601,657,673]+
    (list(range(241,338))+list(range(469,566)) if full else list(range(242,338,2)))))
if full:frames=sorted(set(frames+[i+.5 for i in range(241,337)]+[i+.5 for i in range(469,565)]))
hits=defaultdict(list)
samples={}
pairs=0
for f in frames:
    s.frame_set(int(f),subframe=f%1)
    inv=body.matrix_world.inverted()
    sets={}
    controls={}
    for key,names in groups.items():
        things={}
        oc=s.objects['CTRL_TJ_'+key]
        controls[key]=[round(float(v),7)for row in body_space(oc,inv)for v in row]
        for n in names:
            o,pts,tri=local[n]
            if not o.name in bpy.context.view_layer.objects:continue
            pos=transform(pts,body_space(o,inv))
            things[n]=[bounds(pos),None,pos,tri]
        all_boxes=np.asarray([v[0] for v in things.values()])
        sets[key]=((all_boxes[:,0].min(axis=0),all_boxes[:,1].max(axis=0)),things)
    tyre={}
    for name,(o,pts,tri) in local.items():
        if not name.endswith('Tyre'):continue
        p0=transform(pts,body_space(o,inv))
        v=body_space(o.parent,inv)[:3,3]
        tyre[name]=dict(centre=v.round(7).tolist(),bounds=np.asarray(bounds(p0)).round(7).tolist(),
                 floor=round(float(p0[:,2].min()+body.location.z),6))
    def compare(a,n,item,b,m,other):
        global pairs
        if not touch(item[0],other[0]):return
        pairs+=1
        for entry in (item,other):
            if entry[1] is None:entry[1]=build(entry[2],entry[3])
        overlap=item[1].overlap(other[1])
        if overlap:hits[a+' / '+n+' | '+b+' / '+m].append([f,len(overlap)])
    for k,(box,group) in sets.items():
        neighbours=[(m,elem) for m,elem in static.items() if touch(box,elem[0])]
        for n,item in group.items():
            for m,other in neighbours:compare(k,n,item,'fixed',m,other)
    for (a,(box,items)),(b,(test,others)) in itertools.combinations(sets.items(),2):
        if not touch(box,test):continue
        for n,item in items.items():
            for m,other in others.items():
                compare(a,n,item,b,m,other)
    samples[f]=dict(controls=controls,wheels=tyre)
s.frame_set(1)
assert sha(p)==doc['sha256']
result=dict(source=sha(p),script=sha(__file__),frames=frames,assemblies=groups,static=sorted(static),
            checked=pairs,contacts=hits,measurements=samples)
(base/(label+'.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
print('SAMPLED',len(frames),'MOBILE',len(local),'FIXED',len(static),'OVERLAP TESTS',pairs,'CONTACT PAIRS',len(hits))
for k,v in list(hits.items())[:9]:print(k,v[0],v[-1],len(v))
