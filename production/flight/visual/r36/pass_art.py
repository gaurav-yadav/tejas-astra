"""Static visual motif from the vacant DDR seat. Authored in the local
artwork frame of the cushion. No function, limits or verified physical fit.
The whole addition is one separate removable object.
"""
import bpy,bmesh,math
from mathutils import Vector as V
PARENT='5583a22d0c5b8b19364547f6b9da68180602fe55d5da17f3bdb3ca483fedb423'
SCOPE='Add one removable striped loop on the empty seat, using the DDR photograph as a provisional visual reference.'
NEW='SM_TJ_In_PanLoop'
YELLOW='M_TJ_V36_WovenGold'
BLACK='M_TJ_V36_WovenInk'
S=16
N=S*6
def weave(name,colour):
    m=bpy.data.materials['M_TJ_Study_Web'].copy()
    m.name=name
    m.diffuse_color=(*colour,1)
    nodes=m.node_tree.nodes
    shader=next(p for p in nodes if p.type=='BSDF_PRINCIPLED')
    shader.inputs['Roughness'].default_value=.70
    shader.inputs['Base Color'].default_value=m.diffuse_color
    ramp=next(p for p in nodes if p.type=='VALTORGB').color_ramp
    for p in ramp.elements:
        p.color=(*(min(1.,x*(.64+.78*p.position))for x in colour),1.)
    noise=next(p for p in nodes if p.type=='TEX_NOISE')
    noise.inputs['Scale'].default_value=68.
    bump=next(p for p in nodes if p.type=='BUMP')
    bump.inputs['Distance'].default_value=.000085
    bump.inputs['Strength'].default_value=.19
    return m
def apply():
    scene=bpy.context.scene
    assert bpy.app.background and scene['Mac study']=='mac-visual-r35' and scene.frame_current==1
    ref=scene.objects['SM_TJ_In_CushionSeam']
    parent=ref.parent
    assert parent.name=='TJ • Root'and NEW not in scene.objects
    origin=V((3.138,0,2.256))
    points=[]; faces=[]; slots=[]; smooth=[]
    def polygon(v,material,polish=True):
        faces.append(v)
        slots.append(material)
        smooth.append(polish)
    def point(p):
        points.append(V(p)*.001)
        return len(points)-1
    def span(old,new,material,twist=False):
        count=len(old)
        assert len(new)==count
        for j in range(count):
            k=(j+1)%count
            a=(j+int(twist))%count
            b=(k+int(twist))%count
            ix=material if not twist else int((j-material+3)%S<S//2)
            polygon([old[j],old[k],new[b],new[a]],ix)
    # A softly squared horseshoe. Resample on arc length to avoid
    # pinching the diagonal stripes where the sides turn up.
    seed=[(13.28,4.8),(13.28,6.9),(13.28,9.25),(13.28,11.4),(13.28,22.7),(31.75,22.8),(31.75,41.5),(31.75,59),(20.5,71),(0,71)]
    curve=[]
    for side in [1,-1]:
        line=[V((x*side,y))for x,y in seed]
        if side<0:line.reverse()
        for j in range(0,len(line)-1,3):
            a,b,c,d=line[j:j+4]
            for l in range(0 if not curve else 1,101):
                t=l/100.
                curve.append(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3)
    along=[0.]
    for a,b in zip(curve,curve[1:]):along.append(along[-1]+(a-b).length)
    ids=1
    side=V((0,1,0)); top=V((.526,0,.85048)).normalized()
    normal=side.cross(top)
    line=[]
    for i in range(N+1):
        u=along[-1]*i/N
        while along[ids]<u-1.e-6:ids+=1
        y,h=curve[ids-1].lerp(curve[ids],(u-along[ids-1])/(along[ids]-along[ids-1]))
        line.append(y*side+h*top)
    tube=[]
    for i,p in enumerate(line):
        tangent=(line[min(N,i+1)]-line[max(0,i-1)]).normalized()
        edge=normal.cross(tangent).normalized()
        def cord(j):
            phi=math.tau*j/S
            return point(p+5.31*(edge*math.cos(phi)+normal*math.sin(phi)))
        ring=[cord(j) for j in range(S)]
        if tube:span(tube[-1],ring,i+3,True)
        tube.append(ring)
    polygon(tube[0][::-1],0,False)
    polygon(tube[-1],0,False)
    # A low folded surround. No text or inferred controls.
    plinth=[]
    for h,scale in [(-2.,.91),(-1.,1.),(5.6,1.),(7.1,.91),(7.35,.81)]:
        row=[]
        for j in range(28):
            theta=math.tau*j/28
            def roundoff(x):return math.copysign(abs(x)**.5,x)
            row.append(point((4.4+11.7*scale*roundoff(math.cos(theta)),20.75*scale*roundoff(math.sin(theta)),h)))
        if plinth:span(plinth[-1],row,2 if h!=7.1 else 4)
        plinth.append(row)
    polygon(plinth[0][::-1],2,False)
    polygon(plinth[-1],2,False)
    # Faint edging where the striped surface disappears into shadow.
    for sy in (-1,1):
        rims=[]
        for h,rad in ((3.95,6.45),(9.60,6.42),(10.21,6.70),(11.55,6.70),(11.83,6.35)):
            row=[point(side*(sy*13.28)+top*h+
                       rad*(normal*math.cos(math.tau*j/S)+side*math.sin(math.tau*j/S)))
                 for j in range(S)]
            if rims:span(rims[-1],row,3 if h>=11.55 else 2)
            rims.append(row)
        polygon(rims[0][::-1],2,False)
        polygon(rims[-1],2,False)
    me=bpy.data.meshes.new(NEW+' • art')
    me.from_pydata(points,[],faces)
    for m in (weave(BLACK,(.016,.016,.014)),weave(YELLOW,(.845,.524,.022)),
              bpy.data.materials['M_TJ_V03_RubberStops'],bpy.data.materials['M_TJ_V03_Ash'],bpy.data.materials['M_TJ_V03_Key']):
        me.materials.append(m)
    for f,j,polish in zip(me.polygons,slots,smooth):
        f.material_index=j
        f.use_smooth=polish
    me.update()
    assert not me.validate()
    bm=bmesh.new()
    bm.from_mesh(me)
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
    assert min(f.calc_area()for f in bm.faces)>1.e-10
    assert bm.calc_volume(signed=True)>0.
    bm.free()
    ob=bpy.data.objects.new(NEW,me)
    ref.users_collection[0].objects.link(ob)
    ob.parent=parent
    ob.location=origin
    ob['Visual study']='Static motif only. Vacant DDR photo, installation and exact size uncertain.'
    bpy.context.view_layer.update()
    assert not ob.animation_data and (parent.matrix_world.inverted()@ob.matrix_world.translation-origin).length<1.e-6
    return dict(added=ob.name,tube_vertices=len(tube)*S,vertices=len(me.vertices),
        faces=len(me.polygons),limit='Static visual approximation. Shape, angle, stripe count and seating unresolved. Webbing and grip untouched.')
def validate(a,b):
    delta={}
    for k,v in a.items():
        if not isinstance(v,dict):
            assert v==b[k]
            continue
        new=sorted(b[k].keys()-v.keys())
        assert not v.keys()-b[k].keys()
        assert all(b[k][name]==value for name,value in v.items()),k
        assert new==([NEW]if k in ('objects','shapes','slots')else []),(k,new)
        delta[k]=dict(changed=[],new=new,removed=[])
    return delta
