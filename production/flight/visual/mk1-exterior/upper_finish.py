"""Apply the upper-wing paint in place on a saved exterior model.

Only the shared material used by the two fixed wings is affected.
The V7 roundel UVs, separate moving panels and lower faces stay in use.
"""
import bpy
from mathutils import Vector
from cutline import get
from coating import texture,attribute
from upper_field import ATLAS,FIELD
from upper_graphics import INK,PANEL,PALE,RED

COAT='UV_V15_Field'
SEAMS='UV_V15_Detail'

def seat(wing,dots):
    """Refit the two existing large points to the new printed centres."""
    assert dots.data.users==1 and wing==dots.parent
    inv=dots.matrix_world.inverted()@wing.matrix_world
    evaluated=wing.evaluated_get(bpy.context.evaluated_depsgraph_get())
    sign=1 if wing.name.endswith('_L') else -1
    result=[]
    for p in dots.data.polygons:
        if p.material_index not in (1,2):continue
        main=p.material_index==1
        verts=[dots.data.vertices[i] for i in p.vertices]
        base=sum((v.co for v in verts),Vector())/len(verts)
        cx,cy=PALE if main else (RED[0]+.051,RED[1]-.134)
        for v in verts:
            delta=(v.co-base)*(.835 if main else .693)
            ok,hit,normal,idx=evaluated.ray_cast((cx+delta.x,sign*cy+delta.y,3.),(0,0,-1))
            assert ok and normal.z>.75 and evaluated.data.polygons[idx].material_index==0
            # The larger polygon spans a triangle boundary on the right.
            # Keep its centre above the evaluated skin on both sides.
            v.co=inv@(hit+Vector((0,0,.00056 if main else .00033)))
        result.append([p.material_index,cx,sign*cy])
    dots.data.update()
    assert len(result)==2
    return result

def register(wing):
    sign=1 if wing.name.endswith('_L') else -1
    half=0 if sign==1 else 1
    x0,y0,w,h=ATLAS
    mesh=wing.data
    assert len(mesh.uv_layers)==5 and mesh.users==1
    def project(stack):
        def mapping(p,points):
            old=mesh.uv_layers['UV_Wings'].uv
            if p.material_index or min(old[i].vector.y for i in p.loop_indices)<=.5:
                # Sample the neutral gutter at the top left, including
                # the edge pixels used by texture filtering.
                return [(.003,.997)]*len(points)
            return [((x-x0)/w,1.-((sign*y-y0)/h+half)/2 if stack
                     else 1.-(sign*y-y0)/h) for x,y,z in points]
        return mapping
    for key,stack in ((COAT,True),(SEAMS,False)):
        attribute(wing,key,project(stack))
    # Verify the lower island is parked entirely in the neutral border.
    n=0
    for f in mesh.polygons:
        if f.material_index:continue
        for i in f.loop_indices:
            if mesh.uv_layers['UV_Wings'].uv[i].vector.y<.5:
                assert all((mesh.uv_layers[layer].uv[i].vector-Vector((.003,.997))).length<1e-6
                           for layer in (COAT,SEAMS))
                n+=1
    assert n>600
    return n

def paint(mat,images):
    nt=mat.node_tree
    output=nt.nodes['Principled BSDF']
    bs=output.inputs
    link=nt.links.new
    old=next(n for n in nt.nodes if n.label=='Paint • Wings')
    assert old.inputs[0].is_linked and old.inputs[2].links[0].from_node.image.name=='TJ • V04 • Wings'
    start=min(n.location.y for n in nt.nodes)-270
    def node(kind,label,x,y,op=None):
        n=nt.nodes.new('ShaderNode'+kind)
        n.name=n.label='V15 · '+label
        n.location=(output.location.x+226*x,start+270*y)
        n.width=182
        if op:n.operation=op
        return n
    def route(k,input):
        if hasattr(k,'node'):link(k,input)
        else:input.default_value=k
    def math(op,label,x,y,*args):
        n=node('Math',label,x,y,op)
        for i,item in enumerate(args):route(item,n.inputs[i])
        return n.outputs[0]
    def mix(mode,label,x,y,f,a,b):
        n=node('MixRGB',label,x,y);n.blend_type=mode
        for i,item in enumerate((f,a,b)):route(item,n.inputs[i])
        return n.outputs[0]
    def table(key,row):
        n=node('UVMap',key,-10,row);n.uv_map=key
        return n.outputs[0]
    def field(image,uv,row):
        n=node('TexImage',image.name.split(' • ')[-1],-9,row)
        n.image=image;n.interpolation='Linear';n.extension='EXTEND'
        link(uv,n.inputs['Vector'])
        split=node('SeparateColor',n.label.split(' · ')[-1]+' channels',-7.95,row)
        link(n.outputs['Color'],split.inputs['Color'])
        return list(split.outputs[:3])
    coord=table(COAT,0)
    red,yellow,cover=field(images[INK],coord,0)
    value,rough,deposit=field(images[FIELD],coord,-2.3)
    mark,glint,emboss=field(images[PANEL],table(SEAMS,-5.4),-5.4)
    prior=old.inputs[0].links[0].from_socket
    retained=math('SUBTRACT','Retained paint',-7,0,1.,cover)
    link(math('MULTIPLY','Original ink',-6,0,prior,retained),old.inputs[0])
    # Each printed lid replaces the earlier engraved line underneath it.
    relief=next(n for n in nt.nodes if n.label=='Surface joins over existing grain')
    original=relief.inputs['Height'].links[0].from_socket
    assert original.node.image.name=='TJ • V05 • Wings relief'
    covered=mix('MIX','Cover seats',-5,0,cover,original,(128./255.,)*3+(1.,))
    link(covered,relief.inputs['Height'])
    # Keep lettering decoupled from reflected tone and from signed
    # height. Warm dirt darkens the cool channel a little more.
    prior=bs['Base Color'].links[0].from_socket
    factor=math('MULTIPLY','Broad value',-7,-2.1,value,255./168.)
    press=math('MULTIPLY','Mark value',-7,-5.4,mark,255./168.)
    tint=math('SUBTRACT','Dust',-7,-3.36,deposit,128./255.)
    scale=node('VectorMath','Warm drift',-6,-3.36,'SCALE')
    scale.inputs[0].default_value=(.416,.077,-.416)
    link(tint,scale.inputs['Scale'])
    wear=node('VectorMath','Tint over paint',-5,-3.36,'ADD')
    link(scale.outputs[0],wear.inputs[0]);link(factor,wear.inputs[1])
    ink=mix('MIX','Boundary red',-4,-.36,red,prior,(.496,.009,.030,1.))
    ink=mix('MIX','Small amber',-3,-.36,yellow,ink,(1.,.630,.044,1.))
    ink=mix('MULTIPLY','Surface colour',-2,-1.28,.94,ink,wear.outputs[0])
    ink=mix('MULTIPLY','Recess colour',-1,-1.28,.85,ink,press)
    link(ink,bs['Base Color'])
    sheen=bs['Roughness'].links[0].from_socket
    for i,(k,q,f) in enumerate([('Wash',rough,.62),('Covers',glint,.40)]):
        a=math('SUBTRACT',k+' neutral',-4.5,-4.6-i*1.24,q,128./255.)
        b=math('MULTIPLY',k+' variation',-3.5,-4.6-i*1.24,a,f)
        sheen=math('ADD',k+' sheen',-2.5+i,-4.6-i*1.24,sheen,b)
        sheen.node.use_clamp=True
    link(sheen,bs['Roughness'])
    bump=node('Bump','Cover edges',-1,-7.2)
    bump.inputs['Strength'].default_value=.45
    bump.inputs['Distance'].default_value=.0029
    link(bs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(emboss,bump.inputs['Height'])
    link(bump.outputs[0],bs['Normal'])

def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    wings=[get('Wing_'+s) for s in 'LR']
    mat=wings[0].material_slots[0].material
    assert mat.name=='M_TJ_V1_SkinWingPrint' and mat.users==2
    assert all(o.material_slots[0].material==mat and o.material_slots[0].link=='OBJECT' for o in wings)
    images={f:texture('TJ • V15 • '+title,f) for f,title in
            ((FIELD,'Wing wash'),(INK,'Wing markings'),(PANEL,'Wing covers'))}
    lower=[register(o) for o in wings]
    points=[seat(o,get('V1_SkinWing_'+side)) for side,o in zip('LR',wings)]
    paint(mat,images)
    return dict(material=mat.name,lower_loops=lower,pressed=points,
                images=[i.name for i in images.values()],uv=[COAT,SEAMS])
