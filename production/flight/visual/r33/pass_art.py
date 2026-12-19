"""Mac visual 33. Trim the raised port edge and add the little loop
below its first pair of bright details. The dimensions belong to the
artwork only. The clear skin, bow, hinge side and motion stay as saved."""
from math import pi,sin,cos
from mathutils import Vector
import bpy,bmesh
PARENT='66ee78309b5fe3eb134c3062705fcae05ad131bc91fe23ffea0428b8ba0efca5'
SCOPE='Shape the front of the lifting port return and add one dark loop in the moving trim. Preserve the glazing and the original travel.'
RIM='SM_TJ_CapRim_L'
TRIM='SM_TJ_CapEdgeDetails_L'
UV='Trim'
def check(me):
    me.update()
    assert not me.validate()
    bm=bmesh.new()
    bm.from_mesh(me)
    try:
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert min(p.calc_area()for p in bm.faces)>1.e-11 and bm.calc_volume(signed=True)>0.
    finally:bm.free()
def taper(me):
    assert len(me.vertices)==242 and len(me.polygons)==233
    changed=[]
    # Move a few cross sections and carry their planar mappings with them.
    # The broad view of the port edge should rise gently towards the first
    # pair of fittings, with a small dark inner return facing the open sky.
    for j,(outer,inside,top,h)in enumerate([
            (.432,.374,.016,.012),(.437,.369,.016,.015),
            (.441,.361,.016,.020),(.447,.355,.016,.024),
            (.459,.350,.017,.044),(.465,.349,.017,.057),
            (.465,.349,.017,.064),(.4672,.349,.021,.064),
            (.4684,.349,.028,.064)]):
        row=list(me.vertices)[11*j:11*(j+1)]
        x,y,z=row[9].co
        z-=.010
        y-=.004
        assert 3.0<x<3.49
        points=[(inside,top-.003),(inside+.006,top),(y-.015,top),
                (y+.002,.014),(outer,.010),(outer,-h+.004),
                (outer-.003,-h),(outer-.008,-h),(outer-.008,.004),
                (y-.006,.008),(inside,.007)]
        if j>=3:
            # Keep the side face, rolling its upper lip in towards the two
            # existing round strips instead of shading the clear skin.
            t=(.25,.82,1.,1.,.72,.26)[j-3]
            inset=[(inside,top-.003),(inside+.006,top),(y-.023,top),
                   (y+.002,.014),(y+.011,.009),(outer,-h+.004),
                   (outer-.003,-h),(outer-.008,-h),(y+.004,-.007),
                   (y-.020,.007),(inside,.007)]
            points=[(a*(1-t)+c*t,b*(1-t)+d*t)for(a,b),(c,d)in zip(points,inset)]
        for v,(a,b)in zip(row,points):
            assert abs(v.co.x-x)<1.e-6
            v.co.y=a
            v.co.z=z+b
        changed.append([round(x,6),inside,outer])
    me.update()
    uv=me.uv_layers[UV]
    for face in me.polygons:
        if min(face.vertices)>=11*len(changed):continue
        axis=max(range(3),key=lambda a:abs(face.normal[a]))
        for i in face.loop_indices:
            p=me.vertices[me.loops[i].vertex_index].co
            uv.data[i].uv=(p[(axis+1)%3],p[(axis+2)%3])
    check(me)
    return changed
def loop(me):
    # Each end tucks into the underside of the already moving return.
    # A slight lean keeps the curve visible from both photo directions.
    assert len(me.vertices)==558 and len(me.polygons)==414
    bm=bmesh.new();bm.from_mesh(me)
    uv=bm.loops.layers.uv[UV]
    def centre(t):
        x=3.251+.046*cos(t)
        z=2.383-.075*(x-3.25)+.009-.004*sin(t)
        return Vector((x,.366-.048*sin(t),z))
    rail=24
    segments=10
    rows=[]
    group=[]
    for j in range(rail+1):
        t=pi*j/rail
        a=centre(t)
        path=(centre(t+.001)-centre(t-.001)).normalized()
        v=path.cross(Vector((0,0,1))).normalized()
        n=path.cross(v)
        scale=.0055*(1+.09*max(0.,1.-min(j,rail-j)/2.))
        ring=[bm.verts.new(a+scale*(v*cos(2*pi*i/segments)+1.34*n*sin(2*pi*i/segments))) for i in range(segments)]
        if rows:
            previous=rows[-1]
            for i in range(segments):
                k=(i+1)%segments
                face=bm.faces.new([previous[i],previous[k],ring[k],ring[i]])
                face.smooth=True
                face.material_index=0 if j<=2 or j>rail-2 else 2
                for a,(u,w)in zip(face.loops,[(j-1,i),(j-1,i+1),(j,i+1),(j,i)]):
                    a[uv].uv=(u*.0072,w*.00283)
                group.append(face)
        rows.append(ring)
    for ring in [rows[0][::-1],rows[-1]]:
        f=bm.faces.new(ring)
        f.material_index=0
        for a in f.loops:
            a[uv].uv=(a.vert.co.x,a.vert.co.z)
        group.append(f)
    bmesh.ops.recalc_face_normals(bm,faces=group)
    bm.to_mesh(me);bm.free()
    check(me)
    return dict(ends=[list(centre(0)),list(centre(pi))],lowest_in_open=list(centre(.5*pi)),faces=len(group))
def apply():
    s=bpy.context.scene
    assert bpy.app.background and s['Mac study']=='mac-visual-r32' and s.frame_current==1
    rim,trim=[s.objects[name]for name in(RIM,TRIM)]
    for o in [rim,trim]:
        assert o.parent==s.objects['CTRL_TJ_Canopy'] and o.data.users==1
        assert o.data.uv_layers[UV] and not o.animation_data
    stations=taper(rim.data)
    arch=loop(trim.data)
    bpy.context.view_layer.update()
    return dict(edge=stations,loop=arch,
        uncertainty='Visual study. The opening seen over the port edge varies with the viewpoint. Its depth, the clear surface, loop section, colour and fixings are approximate.')
def validate(a,b):
    delta={}
    for name,previous in a.items():
        if not isinstance(previous,dict):
            assert previous==b[name],name
            continue
        assert previous.keys()==b[name].keys()
        changed=sorted(n for n,v in previous.items()if v!=b[name][n])
        names=sorted([RIM,TRIM])
        assert changed=={'shapes':names,'uvs':[t+' / '+UV for t in names]}.get(name,[]),(name,changed)
        delta[name]=dict(changed=changed,removed=[],new=[])
    return delta
