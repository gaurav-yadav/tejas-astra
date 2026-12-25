"""V44 · reproject points through the visible root on both sides of the saved model."""
import bpy
import json,hashlib
from collections import Counter
from pathlib import Path
from mathutils.bvhtree import BVHTree


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def chart(part,side,dg):
    ob=bpy.data.objects['SM_TJ_'+part+'_'+side].evaluated_get(dg)
    assert ob.matrix_basis.is_identity
    mesh=ob.data
    mesh.calc_loop_triangles()
    key='UV_V15_Field' if part=='Wing'else 'UV_V44_Root'
    points=[v.co.copy()for v in mesh.vertices]
    triangles=[tuple(t.vertices) for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons(points,triangles,all_triangles=True)
    uv=mesh.uv_layers[key]
    def at(q,i):
        t=mesh.loop_triangles[i]
        a,b,c=(points[j]for j in triangles[i])
        n=(b-a).cross(c-a)
        s,v=0.,0.
        for x,y,j in zip((b,c,a),(c,a,b),t.loops):
            w=(x-q).cross(y-q).dot(n)/n.length_squared
            s+=w*uv.data[j].uv[0]
            v+=w*uv.data[j].uv[1]
        if part=='Wing':
            right=int(v<.5)
            s=(6.976*s-4.18-.112)/1.6
            v=max(.502*(1-right),4.4*v-3.40625+right*1.7)
        m=ob.material_slots[t.material_index].material
        return s,v,m.name
    return tree,at


def measure(side,dg):
    sign=1. if side=='L'else -1.
    lookup={k:chart(k,side,dg)for k in ('Wing','Cheek','ShoulderRamp')}
    expected={'Wing':'M_TJ_V1_SkinWingPrint','Cheek':'M_TJ_Shoulders',
              'ShoulderRamp':'M_TJ_V44_RootSatin'}
    counts=Counter()
    missing=[]
    errors=[]
    for i in range(25):
        x=.748+.616*i/24
        for y in (.963,1.006,1.019,1.036,1.063,1.079,1.116,1.139,1.145,1.163,1.181):
            hits=[]
            for label,(tree,at) in lookup.items():
                q,_,index,d=tree.ray_cast((x,y*sign,3.),(0.,0.,-1.),1.22)
                if q:hits.append((d,label,q,index))
            _,k,q,j=min(hits)
            u,v,m=lookup[k][1](q,j)
            a=(x-.112)/1.6
            b=1.-(y-.62)/1.6-(.5 if side=='R'else 0.)
            err=max(abs(u-a),abs(v-b))
            if m!=expected[k] or err>.0001:
                missing.append((x,y,k,m,err))
            else:counts[k]+=1
            errors.append(err)
    return dict(counts=dict(counts),missing=missing,worst=max(errors))


source=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert source.parent==w/'models' and bpy.app.background
dg=bpy.context.evaluated_depsgraph_get()
r=dict(source=sha(source),check=sha(Path(__file__)),sides={})
for sd in 'LR':
    q=r['sides'][sd]=measure(sd,dg)
    print(sd,q['counts'],q['worst'],len(q['missing']),q['missing'][:5])
assert all(not q['missing']for q in r['sides'].values())
(w/'tests'/f'{source.stem}-root.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
