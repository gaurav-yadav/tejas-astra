"""V17 • Reflectance, surface accents and lower roundel registration.

Reuse the existing eighth-layer wing setup. UV_V7_Registration is an
unstretched xy map, with upper surfaces in a separate interval. Every
new plate has its own neutral gutter on both long edges. The original
identity image still supplies both roundels on each wing.
"""
import bpy
from cutline import get
from coating import texture
from under_detail import AREA,DISC,INK,OLD,PANEL,RING
from under_wash import FILE

UV='UV_V7_Registration'


def xy(x,y):
    return ((x+5.252)/8.46,y/8.46,0.)


def atlas_check(obj):
    m=obj.data
    assert len(m.uv_layers)==8 and m.uv_layers[-1].name=='UV_V16_Band'
    assert obj.matrix_basis.is_identity
    a=m.uv_layers[UV].uv
    lower=0
    for i,loop in enumerate(m.loops):
        p=m.vertices[loop.vertex_index].co
        u,v=a[i].vector
        assert abs(u*8.46-5.252-p.x)<.00002
        if 0<=v<.5:
            assert abs(v*8.46-abs(p.y))<.00002
            lower+=1
        else:
            assert v<0 or v*8.46>AREA[1]+AREA[3]
    assert lower>1500
    return lower


def install(mat,images):
    nt=mat.node_tree
    output=nt.nodes['Principled BSDF']
    bs=output.inputs
    link=nt.links.new
    def prior(key):return next(n for n in nt.nodes if n.label==key)
    y0=min(n.location.y for n in nt.nodes)-385
    def node(kind,label,x,y,op=None):
        n=nt.nodes.new('ShaderNode'+kind)
        n.name=n.label='V17 · '+label
        n.location=(output.location.x+x*220,y0+y*248)
        n.width=180
        if op:n.operation=op
        return n
    def input_to(a,s):
        if hasattr(a,'node'):link(a,s)
        else:s.default_value=a
    def op(kind,label,x,y,*args,vm=False):
        n=node('VectorMath' if vm else 'Math',label,x,y,kind)
        for i,val in enumerate(args):input_to(val,n.inputs[i])
        return n.outputs['Value'] if kind=='DISTANCE' else n.outputs[0]
    def mix(mode,label,x,y,f,a,b):
        n=node('MixRGB',label,x,y)
        n.blend_type=mode
        for i,val in enumerate((f,a,b)):input_to(val,n.inputs[i])
        return n.outputs[0]
    def field(file,coords,y):
        name=images[file].name.split(' • ')[-1]
        tex=node('TexImage',name,-10,y)
        tex.image=images[file]
        tex.interpolation='Linear'
        tex.extension='EXTEND'
        link(coords,tex.inputs[0])
        split=node('SeparateColor',name+' channels',-9,y)
        link(tex.outputs[0],split.inputs[0])
        return split.outputs[:3]
    def upstream(s):return s.links[0].from_socket

    reg=prior('V7 · Unstretched ink')
    assert reg.uv_map==UV
    uv=reg.outputs[0]
    x,y,w,h=AREA
    uv1=op('MULTIPLY_ADD','Lower plates',-11,-2,uv,(8.46/w,-8.46/h,0.),
           ((-5.252-x)/w,1.+y/h,0.),vm=True)
    uv2=op('MULTIPLY_ADD','Wash coordinates',-11,-5,uv,(8.46/w,8.46/h,0.),
           ((-5.252-x)/w,-y/h,0.),vm=True)
    red,amber,erase=field(INK,uv1,-2)
    detail,satin,height=field(PANEL,uv1,-7.4)
    value,rough,warm=field(FILE,uv2,-4.77)
    # Replace just the lower circle inside a clear annulus. Keep the
    # V7 registration everywhere else. Do not change the upper artwork.
    center=xy(*DISC)
    offset=tuple(t-c for t,c in zip((*OLD,0.),center))
    radius=op('DISTANCE','Lower centre',-10,0,uv,center,vm=True)
    shift=op('ADD','Shift print',-10,1.42,uv,offset,vm=True)
    visible=op('LESS_THAN','Isolate disc',-9,0,radius,RING/8.46)
    plate=prior('Packed • Wings').inputs[0]
    assert upstream(plate).node.label=='V7 · Original plate and registration'
    cursor=mix('MIX','Lower circle',-8,1.,visible,upstream(plate),shift)
    link(cursor,plate)
    cut=op('SUBTRACT','Clear previous marks',-8,-1.3,1.,erase)
    gate=op('MAXIMUM','New disc and earlier print',-7,-.3,visible,cut)
    alpha=prior('Paint • Wings').inputs[0]
    # Fade just the new lower print slightly into the airframe colour.
    # Its colours and edges still come from the original livery.
    fade=op('MULTIPLY','Print wear',-7,1.,visible,.068)
    ink=op('MULTIPLY','Ink aperture',-6,-.1,upstream(alpha),gate)
    density=op('SUBTRACT','Sun fade',-6,1.,1.,fade)
    link(op('MULTIPLY','Disc colour weight',-5,1.,ink,density),alpha)
    relief=prior('Surface joins over existing grain').inputs['Height']
    assert upstream(relief).node.label=='V16 · Original relief'
    link(mix('MIX','Erase stale lines',-6,-1.7,erase,upstream(relief),
             (128./255.,)*3+(1.,)),relief)
    # Store the independent paint colours, broken tonal field, roughness
    # and small recesses without projecting shadow under the covers.
    previous=upstream(bs['Base Color'])
    ink=mix('MIX','Root line',-5,-.52,red,previous,(.449,.008,.022,1.))
    ink=mix('MIX','Amber patches',-4,-.52,amber,ink,(1.,.651,.061,1.))
    tone=op('MULTIPLY','Broad tones',-8,-3.54,value,255./168.)
    color=op('SUBTRACT','Temperature',-8,-4.69,warm,128./255.)
    tint=node('VectorMath','Warm shift',-7,-4.69,'SCALE')
    tint.inputs[0].default_value=(.241,.048,-.28)
    link(color,tint.inputs['Scale'])
    wear=op('ADD','Rubbed grey',-6,-3.52,tint.outputs[0],tone,vm=True)
    keep=prior('V16 · Keep outside panels').outputs[0]
    strength=op('MULTIPLY','Wash to roll',-5,-3.52,keep,.98)
    ink=mix('MULTIPLY','Streaked paint',-3,-2.51,strength,ink,wear)
    marks=op('MULTIPLY','Light and dark',-8,-7.4,detail,255./168.)
    link(mix('MULTIPLY','Relief colour',-2,-2.51,.906,ink,marks),bs['Base Color'])
    f=upstream(bs['Roughness'])
    for i,(k,channel,factor) in enumerate((('Wash',rough,.68),('Relief',satin,.46))):
        y=-5.5-1.3*i
        d=op('SUBTRACT',k+' balance',-5,y,channel,128./255.)
        d=op('MULTIPLY',k+' grains',-4,y,d,factor)
        if not i:d=op('MULTIPLY',k+' falloff',-3,y,d,keep)
        f=op('ADD',k+' roughness',-2,y,f,d)
        f.node.use_clamp=True
    link(f,bs['Roughness'])
    press=node('Bump','Relief',-1,-7.9)
    press.inputs['Strength'].default_value=.412
    press.inputs['Distance'].default_value=.0026
    link(height,press.inputs['Height'])
    link(upstream(bs['Normal']),press.inputs['Normal'])
    link(press.outputs[0],bs['Normal'])


def apply():
    wings=[get('Wing_'+side)for side in 'LR']
    mat=wings[0].material_slots[0].material
    assert mat.name=='M_TJ_V1_SkinWingPrint' and mat.users==2
    assert all(o.material_slots[0].material==mat for o in wings)
    count=[atlas_check(o)for o in wings]
    images={f:texture('TJ • V17 • '+name,f) for f,name in
            ((INK,'Lower markings'),(PANEL,'Lower details'),(FILE,'Lower wash'))}
    install(mat,images)
    return dict(images=[i.name for i in images.values()],material=mat.name,
                uv=UV,lower_loops=count,disc=DISC)
