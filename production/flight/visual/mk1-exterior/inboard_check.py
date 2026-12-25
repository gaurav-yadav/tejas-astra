"""Check both projected paint charts on the evaluated V45 exterior."""
import bpy
import json,hashlib,math
from pathlib import Path
from collections import Counter
from mathutils.bvhtree import BVHTree


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def grid(name,dg):
    o=bpy.data.objects['SM_TJ_'+name].evaluated_get(dg)
    assert o.matrix_basis.is_identity
    mesh=o.data
    mesh.calc_loop_triangles()
    coords=[v.co.copy() for v in mesh.vertices]
    triangles=[tuple(t.vertices) for t in mesh.loop_triangles]
    lookup=BVHTree.FromPolygons(coords,triangles,all_triangles=True)
    def read(q,i):
        t=mesh.loop_triangles[i]
        mat=o.material_slots[t.material_index].material
        assert t.material_index==0
        key=mat.node_tree.nodes['V45 · Left shoulder'].uv_map
        uv=mesh.uv_layers[key]
        p=[coords[j]for j in t.vertices]
        n=(p[1]-p[0]).cross(p[2]-p[0])
        s=v=0.
        for j,loop in enumerate(t.loops):
            w=(p[j-2]-q).cross(p[j-1]-q).dot(n)/n.length_squared
            st=uv.data[loop].uv
            s+=w*st.x
            v+=w*st.y
        if key=='UV_V6_Shoulder':return -4.12+2.048*s,2.18+(v-.5)*1.024
        if key=='UV_V15_Field':return -4.18+s*6.976,7.67-7.04*v
        assert key=='UV_V44_Root'
        return .112+s*1.6,.62+(1.-v)*1.6
    return lookup,read


def check():
    dg=bpy.context.evaluated_depsgraph_get()
    charts={n:grid(n,dg)for n in ('Body','Wing_L','Cheek_L','ShoulderRamp_L')}
    report={}
    for label,x,y,dx,dy in [('pale',.318,.9885,.0445,.0374),('red',.094,2.405,.0432,.0315),
                            ('step',.483,1.07,.092,.095)]:
        xy=[]
        for k in range(64):
            theta=k*math.tau/64
            for r in (.34,.836,1.,1.04):
                xy.append((x+r*dx*math.cos(theta),y+r*dy*math.sin(theta)))
        if label=='step':
            xy=[(x,.973+.201*j/20) for j in range(21)
                for x in (.388,.401,.436,.478,.525,.563,.59)]
        owners=Counter()
        errors=[]
        for x,y in xy:
            ray=((x,1.73,y),(0.,-1.,0.)) if label=='red' else ((x,y,3.05),(0.,0.,-1.))
            hits=[]
            for name,(tree,mapper)in charts.items():
                q,_,j,d=tree.ray_cast(*ray,1.5)
                if q is not None:hits.append((d,name,j,q))
            d,name,j,q=min(hits)
            s,v=charts[name][1](q,j)
            owners[name]+=1
            errors.append(max(abs(s-x),abs(v-y)))
        print(label,dict(owners),max(errors))
        report[label]=dict(owners=dict(owners),worst=max(errors),count=len(xy))
        assert max(errors)<.0001
    return report


p=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert p.parent==w/'models' and bpy.app.background
log=dict(source=sha(p),check=sha(Path(__file__)),areas=check())
(w/'tests'/(p.stem+'-inboard.json')).write_text(json.dumps(log,indent=2)+'\n')
