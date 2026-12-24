"""Record first visible mesh names at selected rays in the review cameras.
For diagnostics only. Includes enabled SM_TJ_ mesh and curve surfaces regardless
of their shader opacity. Distances and hit counts are not visual fidelity tests.
"""
import bpy,sys,json,hashlib
from pathlib import Path
from collections import Counter
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
C=Path(__file__).resolve().parent
E=C.parents[2]/'evidence/h01-v1'
s=bpy.context.scene
report=json.loads((E/'reopen-c.json').read_text())
source=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tag,=sys.argv[sys.argv.index('--')+1:]
assert tag in ('v1c','h01') and bpy.app.background
digest=sha(source)
assert digest==report['sha256' if tag=='v1c' else 'parent']
assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude

def tree(frame):
    s.frame_set(frame)
    layer=bpy.context.view_layer
    layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    inv=layer.objects['TJ • Root'].evaluated_get(dg).matrix_world.inverted()
    pts,faces,labels=[],[],[]
    for o in layer.objects:
        if o.hide_render or o.hide_viewport or not o.name.startswith('SM_TJ_') or o.type not in ('MESH','CURVE'):continue
        obj=o.evaluated_get(dg)
        trans=inv@obj.matrix_world
        extent=[trans@Vector(p)for p in obj.bound_box]
        if min(x.x for x in extent)>1.3 or max(x.x for x in extent)<-3.8:continue
        m=obj.to_mesh()
        try:
            m.calc_loop_triangles()
            off=len(pts)
            pts.extend(trans@v.co for v in m.vertices)
            faces.extend(tuple(off+i for i in tri.vertices) for tri in m.loop_triangles)
            labels.extend([o.name[6:]]*len(m.loop_triangles))
        finally:
            obj.to_mesh_clear()
    return BVHTree.FromPolygons(pts,faces,all_triangles=True),labels

def inspect(shot):
    info=json.loads((path/shot).with_suffix('.json').read_text())
    assert info['source']==digest and sha((path/shot).with_suffix('.png'))==info['image']
    f=info['frame']
    if f not in cache:cache[f]=tree(f)
    grid,names=cache[f]
    cam=Matrix(info['pose'])
    w,h=info['pixels']
    foc=w*info['lens']/36
    def fire(x,y):
        d=(cam.to_3x3()@Vector(((x/w-.5)*w/foc,(h*.5-y)/foc,-1))).normalized()
        pos,n,j,_=grid.ray_cast(cam.translation,d)
        return 'no surface' if j is None else names[j]
    def cast(x,y):
        q=cam.inverted()@Vector((x,y,1.36))
        u,v=w/2-q.x*foc/q.z,h/2+q.y*foc/q.z
        if not(0<=u<w and 0<=v<h):return 'outside frame'
        return fire(u,v)
    result=dict(frame=f,sha=info['image'],look={})
    for label,y0,y1 in [('L',.34,.805),('R',-.805,-.34)]:
        # Fixed window between the far and near returns as projected from the
        # nominal belly plane, with no assumption of a rectangular opening.
        counts=Counter(cast(-2.25+1.74*i/50,y0+(y1-y0)*j/23)
                       for i in range(51) for j in range(24))
        result['look'][label]=dict(counts.most_common())
    if shot=='sweep-277':
        pixels=[(277,231),(294,211),(321,200),(355,183),(357,166),(392,145),
                (231,147),(250,123),(317,69),(309,74),(346,197)]
        result['shadow_probe']=[(u,v,fire(u,v)) for u,v in ((round(x*w/496),round(y*h/370))for x,y in pixels)]
    return result

path=E/'proofs'/tag
cache={}
results={k:inspect(k) for k in ('sweep-277','cross','crossL','sweep-319','lowL-319','lowR-319','well')}
assert sha(source)==digest
data=dict(sha256=digest,script=sha(Path(__file__)),views=results,
    note='Fixed projected windows, 51 by 24 rays on each side. The eleven additional rays sample the dark bands in the 277 render. Finite sample, near gear only, no shader occlusion test.')
with (E/'tests'/(tag+'-sightlines.json')).open('x') as out:json.dump(data,out,indent=2)
for k,v in results.items():
    print(k, [s.get('no surface',0) for s in v['look'].values()])
