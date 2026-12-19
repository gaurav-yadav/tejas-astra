"""Move the horizontal key rows and refine the two outboard windows.
The source of the proportions is a set of approximate image picks. All
numbers in the panel space below are in thousandths of an art unit.
Preserve the active main rectangles, old image bytes and all actions.
"""
import bpy,bmesh,math
from mathutils import Vector as V
PARENT='62044b5eb23e187aaa3c4757b8d4eec5c43ade5ae8f48dc827f3f25a9f13cda2'
SCOPE='Group the ten square keys more closely on each lateral main bezel, realign their printed traces and lift the paired small windows within their housings. Restore the three pale tabs on each divider.'
a=math.radians(11)
o=V((3.422,0,2.38))
U,T,Z=V((0,-1,0)),V((math.sin(a),0,math.cos(a))),V((-math.cos(a),0,math.sin(a)))
def panel(u,t,d):
    return o+.001*(u*U+t*T+d*Z)
def local(p):
    return tuple(q.dot(p-o)*1000. for q in (U,T,Z))
def inspect(me):
    me.update()
    assert not me.validate()
    bm=bmesh.new()
    bm.from_mesh(me)
    try:
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert min(f.calc_area()for f in bm.faces)>1.e-11
    finally:bm.free()
BEZEL='UV_V04_Surround'
MATERIAL='M_TJ_V35_SquareBorders'
STEP=16.8
SPAN=132.4
SLOTS=[0,116,232,264,380]
LATERAL=[(-1,'left','L'),(1,'right','R')]
def objs(sign,long,short):
    return tuple('SM_TJ_In_'+s for s in ('Keys_'+long,'Frame_'+long,'WindowStrip_'+short))
def paint():
    material=bpy.data.materials['M_TJ_V01_KeyBorders'].copy()
    material.name=MATERIAL
    tree=material.node_tree
    tx=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
    assert tx.image.name=='TJ • Bezel borders'
    # The older pixel mask used a generated bounding box. Reuse the same
    # swatch locally on each moved cap, without changing the centre screen.
    for n in list(tree.nodes):
        if n.type in ('TEX_COORD','SEPXYZ','COMBXYZ'):tree.nodes.remove(n)
    uv=tree.nodes.new('ShaderNodeUVMap')
    uv.uv_map=BEZEL
    uv.location=(tx.location.x-243,tx.location.y)
    tree.links.new(uv.outputs[0],tx.inputs[0])
    return material
def keys(sign,ob,xf,material):
    inv=xf.inverted()
    mesh=ob.data
    assert mesh.users==1 and len(mesh.vertices)==1264
    slot=ob.material_slots[1]
    assert slot.link=='OBJECT' and slot.material.name=='M_TJ_V01_KeyBorders'
    slot.material=material
    atlas=mesh.uv_layers[BEZEL]
    centres={}
    count=0
    for offset,t,sy in ((0,-91.2,.0383),(632,41.2,.9737)):
        for j,b in enumerate(SLOTS,-2):
            ids=list(range(offset+b,offset+b+32))
            at=151.*sign
            for pos,i in enumerate(ids):
                v=mesh.vertices[i]
                x,y,d=local(xf@v.co)
                dx=x-at-j*.177*114.5
                assert abs(dx)<5.51 and abs(y-t)<4.16
                x=at+j*STEP+dx*.948
                v.co=inv@panel(x,y,d)
                if pos>=16:centres[i]=(.5-j*.1427-dx/142.,sy+(y-t)/140.)
            count+=1
    for p in mesh.polygons:
        if p.material_index!=1:continue
        assert all(i in centres for i in p.vertices)
        for i,j in zip(p.vertices,p.loop_indices):atlas.data[j].uv=centres[i]
    assert count==10 and len(centres)==160
    inspect(mesh)
    return dict(step=STEP,key_span_over_columns=4.*STEP/SPAN,rows=count//5)
def traces(ob):
    me=ob.data
    layer=me.uv_layers[BEZEL]
    assert len(me.vertices)==96
    for idx in (31,51):
        face=me.polygons[idx]
        assert face.material_index==2 and len(face.vertices)==8
        for i in face.loop_indices:
            uv=layer.data[i].uv
            uv.x=.5+(uv.x-.5)*.14*145./STEP
            assert 0.<=uv.x<=1.
    me.update()
    return (31,51)
def strip(sign,ob,xf):
    me=ob.data
    inv=xf.inverted()
    assert me.users==1 and len(me.vertices)==360 and len(me.polygons)==226
    assert ob.material_slots[4].material.name=='M_TJ_Study_Tag'
    at=sign*240.7
    for i,v in enumerate(me.vertices):
        x,t,d=local(xf@v.co)
        if i<32 or 288<=i<352:
            # Retain a generous dark margin below the second opening.
            t=-4.02+(t+9.)*110.98/117.
        elif i<288:
            side=1 if i<160 else -1
            n=(i-32)%128
            dt=t+9.-side*26.6
            if n<32:
                x=at+(x-at)*(19.5/18. if n<16 else 17.2/15.5)
                t=side*24.8+dt*(41./46. if n<16 else 38.3/43.)
            else:
                t=side*24.8+dt*.955
        else:
            x=at+(x-at)*7.85/11.
            t=(t+9.)*4.2/3.
            d+=.77
        v.co=inv@panel(x,t,d)
    for f in me.polygons:
        if min(f.vertices)>=352:
            assert f.material_index==6
            f.material_index=4
    # Each installed group also shows a pale vertical shape at either
    # end of the central band. No assignment of function or legend.
    bm=bmesh.new()
    bm.from_mesh(me)
    def build(x):
        def section(d):
            return [bm.verts.new(inv@panel(x+u,t,d)) for u,t in
                [(-1.45,-3.9),(1.45,-3.9),(1.82,-3.53),(1.82,3.53),
                 (1.45,3.9),(-1.45,3.9),(-1.82,3.53),(-1.82,-3.53)]]
        lo=section(18.1);hi=section(22.53)
        fs=[lo[::-1],hi]+[[lo[i-1],lo[i],hi[i],hi[i-1]] for i in range(8)]
        for face in fs:bm.faces.new(face).material_index=4
    for x in (at-12.1,at+12.1):build(x)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    inspect(me)
    # Confirm that the two mapped faces retain their original identities.
    assert len(me.vertices)==392 and all(me.polygons[k].material_index==3 for k in (31,111))
    return dict(window_centres=[24.8,-24.8],faces=[31,111],divider_caps=3,added_vertices=32)
def apply():
    s=bpy.context.scene
    assert bpy.app.background and s['Mac study']=='mac-visual-r34' and s.frame_current==1
    assert MATERIAL not in bpy.data.materials
    mat=paint()
    ref=s.objects['TJ • Root']
    results={}
    for sign,long,short in LATERAL:
        k,f,b=[s.objects[n]for n in objs(sign,long,short)]
        assert all(o.parent==ref and not o.animation_data for o in (k,f,b))
        iv=ref.matrix_world.inverted()
        results[long]=dict(keys=keys(sign,k,iv@k.matrix_world,mat),
            leader_faces=traces(f),windows=strip(sign,b,iv@b.matrix_world))
    bpy.context.view_layer.update()
    return dict(edits=results,limit='Outer displays only. Provisional spacing, window sizes and finish. Existing test artwork, centre display, all instruments and travel retained.')
def validate(a,b):
    triples=[objs(*group) for group in LATERAL]
    K,F,W=zip(*triples)
    uvs=[n+' / '+BEZEL for n in K+F]+[n+' / Test face' for n in W]
    expected=dict(shapes=sorted(K+W),uvs=sorted(uvs),slots=sorted(K))
    delta={}
    for name,v in a.items():
        if not isinstance(v,dict):
            assert v==b[name]
            continue
        assert v.keys()==b[name].keys()
        changed=sorted(k for k,value in v.items()if value!=b[name][k])
        assert changed==expected.get(name,[]),(name,changed)
        delta[name]=dict(changed=changed,new=[],removed=[])
    return delta
