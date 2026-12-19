"""Inspect the exact posed scene used in the combination grid.
Check mixed families against one another. Intra-family checks are separate
in the original study. Evaluate both the saved pose and the override.
"""
from pathlib import Path
import itertools,json,hashlib,sys,bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cases
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=Path(bpy.data.filepath)
study=json.loads(source.with_name('study.json').read_text())
assert bpy.app.background and study['revision']=='mac-visual-r21'and sha(source)==study['sha256']
s=bpy.context.scene
root=s.objects['TJ • Root']
layer=bpy.context.view_layer
extra=layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert extra.exclude
extra.exclude=False
layer.update()
deps=bpy.context.evaluated_depsgraph_get()
def members(keys):
    out=set()
    for key in keys:
        parent=s.objects[key]
        for ob in [parent]+list(parent.children_recursive):
            if ob.type in ('MESH','CURVE')and not ob.hide_render:out.add(ob.name)
    return sorted(out)
families={
    'brakes':members(cases.PANEL)+['SM_TJ_AirBrakeDiagonal_'+v for v in 'LR'],
    'edges':members(cases.EDGE),
    'moving glass':members(['CTRL_TJ_Canopy']),
    'gear':members(['CTRL_TJ_FrontSupport','SM_TJ_FrontBrace']+['CTRL_TJ_'+k+'_'+v for k in ['MainSupport','MainLeaf','FrontLeaf','FrontDoor']for v in 'LR']),
    'tanks':sorted(o.name for o in extra.collection.all_objects if o.type in ('MESH','CURVE')and not o.hide_render)}
for k,names in families.items():families[k]=sorted(set(names))
assert all('SM_TJ_AirBrakeReturn_'+d in families['brakes']for d in 'LR')
assert len(families['tanks'])==6 and len(families['gear'])>=165
names=sum(families.values(),[])
assert len(set(names))==len(names)
print({k:len(v)for k,v in families.items()},flush=True)
def transforms():
    return np.array([(root.matrix_world.inverted()@s.objects[n].matrix_world)[:] for n in names])
def shape(n):
    ob=s.objects[n].evaluated_get(deps)
    obj=ob.to_mesh()
    obj.calc_loop_triangles()
    p=np.empty((len(obj.vertices),3),dtype='f')
    faces=np.empty((len(obj.loop_triangles),3),dtype='i')
    obj.vertices.foreach_get('co',p.ravel())
    obj.loop_triangles.foreach_get('vertices',faces.ravel())
    ob.to_mesh_clear()
    assert len(p) and len(faces),n
    m=np.asarray(ob.matrix_world)
    p=p@m[:3,:3].T+m[:3,3]
    return dict(low=p.min(0),high=p.max(0),vertices=p,faces=faces)
def tree(g):
    if 'tree' not in g:
        g['tree']=BVHTree.FromPolygons(g['vertices'].tolist(),g['faces'].tolist(),all_triangles=True)
    return g['tree']
native={}
for f in sorted({f for v in cases.CASES.values()for f in v[:3]}):
    s.frame_set(f)
    native[f]=transforms()
s.frame_set(1)
state=cases.Settings()
samples={}
hits={}
maxdiff=0.
for case,(f,e,b,*_) in cases.CASES.items():
    for mixed in (False,True):
        state.apply(case,mixed)
        label=case+('Mix'if mixed else 'Saved')
        which=dict.fromkeys(families,f)
        if mixed:which.update(edges=e,brakes=b)
        target=np.stack([native[which[k]][names.index(n)]for k,group in families.items()for n in group])
        delta=float(np.abs(transforms()-target).max())
        assert delta<1.e-5,(label,delta)
        maxdiff=max(maxdiff,delta)
        geo={n:shape(n)for n in names}
        candidates=tests=0
        for x,y in itertools.combinations(families,2):
            a,v=families[x],families[y]
            candidates+=len(a)*len(v)
            lo=lambda z:np.array([geo[i]['low']for i in z])
            hi=lambda z:np.array([geo[i]['high']for i in z])
            pairs=((lo(a)[:,None,:]<=hi(v)) & (hi(a)[:,None,:]>=lo(v))).all(axis=2)
            for i,j in np.argwhere(pairs):
                o,r=geo[a[i]],geo[v[j]]
                tests+=1
                overlap=tree(o).overlap(tree(r))
                if overlap:hits.setdefault(label,[]).append([a[i],v[j],len(overlap)])
        samples[label]=dict(base=f,angles=state.check(),broad=candidates,overlap_tests=tests,difference=delta)
        if label in hits:print('Review',label,hits[label][:4],flush=True)
print('Combinations',len(samples),'maximum delta',maxdiff,'crossings',len(hits),flush=True)
assert not hits and sha(source)==study['sha256']
record=dict(source=study['sha256'],script=sha(__file__),poses=sha(cases.__file__),samples=samples,
    groups=families,intersections=hits,max_difference=maxdiff,
    scope='Sampled world mesh intersections between moving gear, aft edges, canopy, brakes and the optional pair. Each combined group is matched to the corresponding keyed body-relative transform. The paired test contains the entire clean set. No test within each family here, no claim of continuous clearance or valid real control combinations.')
with Path('production/evidence/mac-combined-21/mixed-check.json').open('x')as f:json.dump(record,f,indent=1);f.write('\n')
