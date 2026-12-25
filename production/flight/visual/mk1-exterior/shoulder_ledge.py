"""V43 · refit the long, dark-sided relief immediately below each grille.

Exterior art only. Stations interpolate silhouettes in 0290, 0053, 0108
and V08. The amount of visible wall versus shadow is uncertain. Coordinates
are for this game scene only.
"""
import bpy
from math import ceil
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from cutline import get


# x, crown y, top and lower breaks of the facet in the saved game pose.
STATIONS=[
    (.409,.972,2.204,2.189),
    (.443,.961,2.233,2.222),
    (.476,.95,2.25,2.24),
    (.517,.929,2.264,2.256),
    (.548,.925,2.268,2.264),
    (.60,.915,2.275,2.253),
    (.715,.894,2.285,2.233),
    (.816,.88,2.286,2.225),
    (.910,.861,2.288,2.218),
    (1.06,.842,2.287,2.21),
    (1.21,.818,2.276,2.207),
    (1.35,.802,2.262,2.203),
    (1.50,.786,2.248,2.199),
    (1.532,.783,2.243,2.198),
    (1.55,.781,2.24,2.197),
    (1.572,.777,2.218,2.198),
    (1.591,.775,2.204,2.195),
    (1.643,.768,2.183,2.174)
]
WIDTH=15


def stations():
    def slope(j,k):
        if j==0 or j==len(STATIONS)-1:return 0.
        a,b,c=STATIONS[j-1:j+2]
        u=(b[k]-a[k])/(b[0]-a[0])
        v=(c[k]-b[k])/(c[0]-b[0])
        return 2*u*v/(u+v) if u*v>0 else 0.
    for i,(a,b) in enumerate(zip(STATIONS,STATIONS[1:])):
        dx=b[0]-a[0]
        n=max(2,ceil(dx/.021))
        for j in range(n):
            t=j/n
            f=t*t*(3-2*t)
            def sample(k):
                m=dx*t*(1-t)*((1-t)*slope(i,k)-t*slope(i+1,k))
                return a[k]*(1-f)+b[k]*f+m
            yield (a[0]+t*dx,*(sample(k) for k in range(1,4)))
    yield STATIONS[-1]


def fit_shading(mesh,deps,side):
    """Approach the existing wing and cheek shading at the buried toe."""
    hosts=[]
    for key in ('Wing_'+side,'Cheek_'+side):
        ob=get(key).evaluated_get(deps)
        data=ob.data
        data.calc_loop_triangles()
        points=[v.co.copy() for v in data.vertices]
        tris=[tuple(t.vertices)for t in data.loop_triangles]
        cn=[n.vector.copy()for n in data.corner_normals]
        cns=[[cn[i]for i in t.loops]for t in data.loop_triangles]
        hosts.append((points,tris,cns,BVHTree.FromPolygons(points,tris,all_triangles=True)))
    def source(pos):
        best=None
        for vertices,faces,cn,tree in hosts:
            q,_,j,d=tree.ray_cast((pos.x,pos.y,3.1),(0,0,-1),1.35)
            if q is None or (best is not None and best[0]<=d):continue
            a,b,c=(vertices[k]for k in faces[j])
            n=(b-a).cross(c-a)
            normal=Vector()
            for u,v,g in zip((b,c,a),(c,a,b),cn[j]):
                normal+=g*n.dot((u-q).cross(v-q))/n.length_squared
            if normal.z>0.:best=d,normal.normalized()
        assert best
        return best[1]
    normals=[n.vector.copy()for n in mesh.corner_normals]
    targets={}
    for f in mesh.polygons:
        k=f.index%(WIDTH-1)
        if k<9:continue
        for i in f.loop_indices:
            q=mesh.loops[i].vertex_index
            if q not in targets:
                p=mesh.vertices[q].co
                # Soften the host transition rather than alternating
                # abruptly between two normal fields at the overlap.
                avg=Vector()
                for j in (-2,-1,0,1,2):
                    for l in (-1,0,1):
                        avg+=source(p+Vector((.019*j,.015*l,0.)))*(3-abs(j))*(2-abs(l))
                targets[q]=avg.normalized()
            weight=(.282,.511,.692,.863,.96,1.)[q%WIDTH-9]
            normals[i]=normals[i].lerp(targets[q],weight).normalized()
    mesh.normals_split_custom_set(normals)
    return len(targets)


def form(side,sg,wall,tip):
    ob=get('ShoulderRamp_'+side)
    assert ob.matrix_basis.is_identity and ob.parent==get('Body').parent
    assert len(ob.modifiers)==1 and ob.modifiers[0].type=='SOLIDIFY'
    mesh=ob.data
    assert mesh.users==1 and len(mesh.vertices)==161
    assert [m.name for m in mesh.materials]==[
        'M_TJ_Satin','M_TJ_ReturnGrey','M_TJ_HalfShade','M_TJ_Break']
    mesh.materials[2]=wall
    mesh.materials[3]=tip
    deps=bpy.context.evaluated_depsgraph_get()
    skins=[BVHTree.FromObject(get(key),deps)for key in
           ('Body','Wing_'+side,'Cheek_'+side)]
    def ground(x,y):
        hits=[b.ray_cast((x,sg*y,3.5),(0,0,-1),2.)[0]for b in skins]
        return max(p.z for p in hits if p)
    rows=[]
    for x,y,z,low in stations():
        # The inboard return enters the body. The darker outer facet
        # stands between a tight rolled crown and a wedge into the wing.
        inlet=sg*skins[0].ray_cast((x,sg*2,z+.004),(0,-sg,0),2.)[0].y
        lip=max(y,inlet+.022)
        # A pale land rolls into both host surfaces under the straight
        # lower outline. The aft end narrows rapidly in side projection.
        near=min(1.,abs(x-.548)/.065)
        edge=min(low,z-.0043-.003*near)
        w=max(0.,min(1.,(x-.541)/.188))
        ledge=max(lip+.009,lip*(1-w)+.009*(1-w)+w*(.963-.127*(x-.721)))
        w=max(0.,min(1.,(x-.71)/.34))
        width=.112-.057*w*w*(3-2*w)
        heel=ledge+width
        toe=min(ground(x,heel)-.006,edge-.011)
        band=[
            (inlet-.010,z+.011),(inlet+.003,z+.0075),
            (.52*inlet+.48*lip,z+.0036),(lip-.005,z+.0008),
            (lip-.0017,z+.00015),(lip,z-.00088),(lip+.002,z-.0027)]
        row=[(x,sg*by,bz)for by,bz in band]
        for t in (.29,.67,1.):
            row.append((x+.007*t*(1-near),sg*((1-t)*(lip+.002)+t*ledge),(1-t)*(z-.0027)+t*edge))
        for t in (.081,.27,.57,.83,1.):
            fade=t*(1.67-.67*t)
            row.append((x,sg*(ledge+t*width),(1.-fade)*edge+fade*toe))
        rows.append(row)
    verts=[p for row in rows for p in row]
    faces=[]
    slots=[]
    for j in range(len(rows)-1):
        x=sum(r[0][0]for r in rows[j:j+2])*.5
        for k,slot in enumerate([0,0,0,0,1,1]+[3 if x>1.549 else (2 if x>.545 else 0)]*3+[0]*5):
            a=j*WIDTH+k
            faces.append([a,a+WIDTH,a+WIDTH+1,a+1][::sg])
            slots.append(slot)
    mesh.clear_geometry()
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    assert not mesh.validate()
    for e in mesh.edges:
        p,q=e.vertices
        if p%WIDTH==q%WIDTH and p%WIDTH in (6,9) and rows[min(p,q)//WIDTH][0][0]>.545:
            e.use_edge_sharp=True
    chart=mesh.uv_layers.new(name='UV_Base')
    for f,k in zip(mesh.polygons,slots,strict=True):
        f.use_smooth=True
        f.material_index=k
        for j in f.loop_indices:
            i=mesh.loops[j].vertex_index
            u=(rows[i//WIDTH][0][0]-STATIONS[0][0])/(STATIONS[-1][0]-STATIONS[0][0])
            v=(i%WIDTH)/(WIDTH-1)
            chart.data[j].uv=(.014+.972*u,.984-.968*v if sg<0 else .016+.968*v)
    shaded=fit_shading(mesh,deps,side)
    return dict(name=ob.name,shaded=shaded,rows=len(rows),columns=WIDTH,triangles=2*len(faces))


def finish(label,colour,grain_amt):
    from weather import grain
    key='M_TJ_V43_'+label
    assert key not in bpy.data.materials
    mat=bpy.data.materials.new(key)
    mat.diffuse_color=(*colour,1.)
    mat.roughness=.673
    mat.use_nodes=True
    bs=mat.node_tree.nodes['Principled BSDF'].inputs
    bs['Base Color'].default_value=mat.diffuse_color
    bs['Roughness'].default_value=mat.roughness
    bs['Specular IOR Level'].default_value=.186
    grain(mat,grain_amt,.039,75,.000067)
    return mat


def apply():
    assert bpy.app.background
    side=finish('ShoulderSide',(.029,.05,.066),.047)
    tip=finish('ShoulderTip',(.003,.007,.011),.094)
    return {s:form(s,t,side,tip)for s,t in [('L',1),('R',-1)]}
