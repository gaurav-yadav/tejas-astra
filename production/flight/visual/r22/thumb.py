"""Only the existing central grip pad. Coordinates below are art estimates in
the construction plane of cockpit/refine.py. Six rings form a rounded surround.
Use all existing vertices, retaining material slots and per-vertex finish.
"""
import math,hashlib,struct
import bpy,bmesh
from mathutils import Matrix,Vector

NAME='SM_TJ_In_ThumbRest'
START,STOP=16,300
WIDTH=28
def plane():
    a=math.radians(16)
    return Matrix(((0,math.sin(a),-math.cos(a),3.208),
                   (-1,0,0,0),(0,math.cos(a),math.sin(a),2.325),(0,0,0,1)))
def to_plane(o):
    return plane().inverted()@bpy.context.scene.objects['TJ • Root'].matrix_world.inverted()@o.matrix_world
def wear(obj):
    vals=[v.value for v in obj.data.attributes['V06 Contact'].data]
    return hashlib.sha256(struct.pack('<%sf'%len(vals),*vals)).hexdigest()
def points(o):
    mat=to_plane(o)
    return [mat@v.co for v in o.data.vertices]
def powered(x,e):return math.copysign(abs(x)**e,x)
def revise():
    obj=bpy.context.scene.objects[NAME]
    me=obj.data
    assert me.users==1 and len(me.vertices)==644 and len(me.polygons)==370
    assert not me.uv_layers and not me.shape_keys
    before=points(obj)
    coords=[v.co.copy() for v in me.vertices]
    vertex_finish=wear(obj)
    back=to_plane(obj).inverted()
    # The original stepped circular parts overlap. Keep their first and
    # last caps and replace the four concealed end faces with joined rings.
    bm=bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    rings=[[bm.verts[START+WIDTH*j+i] for i in range(WIDTH)] for j in range(6)]
    profiles=[(15.0,15.1,1.46,.68),(15.26,15.35,2.55,.66),(14.88,15.12,3.42,.65),
              (14.51,14.89,4.84,.61),(13.33,13.94,6.65,.59),(11.66,12.19,7.39,.61)]
    phi=.149
    for j,(rx,ry,h,e) in enumerate(profiles):
        ring=rings[j]
        centre=sum((before[v.index] for v in ring),Vector())/WIDTH
        assert abs(centre.x-.004)<1e-6 and abs(centre.y-.005)<1e-6
        for i,v in enumerate(ring):
            angle=2*math.pi*i/WIDTH
            u=rx*powered(math.cos(angle),e)
            t=ry*powered(math.sin(angle),e)
            v.co=back@Vector(((4+u*math.cos(phi)-t*math.sin(phi))*.001,
                              (5+u*math.sin(phi)+t*math.cos(phi))*.001,h*.001))
    for loop in rings[1:-1]:
        caps=[f for f in loop[0].link_faces if set(f.verts)==set(loop)]
        assert len(caps)==1
        bm.faces.remove(caps[0])
    for j in (1,3):
        for i in range(WIDTH):
            k=(i+1)%WIDTH
            f=bm.faces.new((rings[j][i],rings[j][k],rings[j+1][k],rings[j+1][i]))
            f.material_index=2 if j==1 else 0
    for f in bm.faces:
        if all(16<=v.index<184 for v in f.verts)and len(f.verts)==4:f.smooth=True
    # Lower the central insert, keep all five ribs and the small centre.
    for i in range(184,STOP):
        p=before[i].copy()
        assert .00748<p.z<.01362
        p.z=.00704+(p.z-.0075)*.59
        if 200<=i<280:
            row=(i-200)//16
            centre=.004-.00029*(row-2)
            p.x=centre+(p.x-centre)*(1.12-.072*abs(row-2))
        bm.verts[i].co=back@p
    bm.normal_update()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert min(f.calc_area() for f in bm.faces)>1.e-11
    bm.to_mesh(me)
    bm.free()
    me.update()
    assert len(me.vertices)==len(coords) and len(me.polygons)==422 and wear(obj)==vertex_finish
    edited=[i for i,v in enumerate(me.vertices) if (v.co-coords[i]).length>1.e-7]
    assert edited==list(range(START,STOP))
    after=points(obj)
    def bounds(pts,a,b):
        return [[round(fn(p[d]for p in pts[a:b]),7)for d in range(3)]for fn in (min,max)]
    return dict(name=NAME,edited_vertices=len(edited),vertex_range=[START,STOP-1],vertex_finish=vertex_finish,
        vertex_count=len(coords),previous_faces=370,faces=len(me.polygons),before_pad=bounds(before,START,STOP),
        after_pad=bounds(after,START,STOP),old_envelope=bounds(before,0,len(before)),
        new_envelope=bounds(after,0,len(after)),limit='Dimensions in the existing local drawing plane. No hardware size is asserted.')
