"""V47 · Bring the painted nose wheel rim ahead of the darker dish.

f01134, f01502, the IAF Singapore LA-5017 profile and AFP Yelahanka
show the broad values. Relief, detailing and paint are art estimates.
Retain the tyres, supporting centres and all animation channels.
"""
from math import cos,sin,tau,atan2,exp
import bpy
from mathutils import Vector
from coating import texture
from cutline import get
from nose_leg import Relief, turned

UV='UVMap'


def finish(label,colour,metal,rough,image):
    mat=bpy.data.materials.new('M_TJ_V47_'+label)
    mat.use_nodes=True
    mat.diffuse_color=(*colour,1.)
    mat.roughness,mat.metallic=rough,metal
    nt=mat.node_tree
    link=nt.links.new
    surface=nt.nodes['Principled BSDF']
    surface.inputs['Metallic'].default_value=metal
    def add(t,name,x,y):
        n=nt.nodes.new('ShaderNode'+t)
        n.location=(x,y)
        n.label=name
        return n
    def op(kind,name,signal,value,x,y):
        key=add('Math',name,x,y)
        key.operation=kind
        link(signal,key.inputs[0])
        key.inputs[1].default_value=value
        return key.outputs[0]
    uv=add('UVMap','Face',-1590,100)
    uv.uv_map=UV
    im=add('TexImage','Local rubs',-1390,100)
    im.image=image
    im.extension='EXTEND'
    link(uv.outputs[0],im.inputs[0])
    rgb=add('SeparateColor','Wear / roughness / height',-1030,100)
    link(im.outputs[0],rgb.inputs[0])
    r,g,b=rgb.outputs[:3]
    wash=add('MixRGB','Printed finish',-408,280)
    wash.blend_type='MULTIPLY'
    wash.inputs[0].default_value=1.
    attr=add('VertexColor','Lip to dish',-778,353)
    attr.layer_name='V47 Form'
    local=add('MixRGB','Base finish',-581,379)
    local.blend_type='MULTIPLY'
    local.inputs[0].default_value=1.
    local.inputs[1].default_value=mat.diffuse_color
    link(attr.outputs[0],local.inputs[2])
    link(local.outputs[0],wash.inputs[1])
    link(op('MULTIPLY','Paint level',r,255./128.,-822,118),wash.inputs[2])
    link(wash.outputs[0],surface.inputs['Base Color'])
    link(op('ADD','Satin',g,rough-128./255.,-573,-26),surface.inputs['Roughness'])
    bump=add('Bump','Faint scuffs',-408,-272)
    bump.inputs['Distance'].default_value=.0031
    bump.inputs['Strength'].default_value=.55
    link(b,bump.inputs['Height'])
    link(bump.outputs[0],surface.inputs['Normal'])
    return mat


def part47(x,z,sign):
    # One continuous rolled rim, recessed dish and turned centre.
    # Profile rows are (position, radius, finish, linear paint multiplier).
    P,M=0,1
    art=Relief()
    profile=[
        (.197,.1035,P,.48),(.202,.1041,P,.60),(.2161,.1042,P,.66),
        (.2195,.1038,P,.90),(.2205,.1024,P,1.),(.2207,.0997,P,.98),
        (.2201,.0986,P,.83),(.2165,.0974,P,.49),(.2162,.0952,P,.45),
        (.2188,.0946,P,.66),(.2218,.0935,P,.93),(.2217,.0918,P,1.),
        (.2221,.0801,P,1.),(.2219,.0769,P,.97),(.2211,.0754,P,.87),
        (.2195,.0741,P,.79),(.2141,.0729,P,.54),(.2113,.0699,P,.40),
        (.2104,.0663,P,.41),(.2115,.0601,P,.53),(.212,.0551,P,.45),
        (.2136,.0504,P,.61),(.2141,.0469,P,.68),(.2143,.0449,M,.38),
        (.2181,.0444,M,.44),(.2201,.0431,M,1.),(.2203,.0407,M,.94),
        (.2194,.0392,M,.69),(.2196,.0331,M,.56),(.2203,.0311,M,.70),
        (.2237,.0283,M,.89),(.2257,.0264,M,.94),(.2262,.0231,M,.59),
        (.2249,.0214,M,.41),(.2227,.0205,M,.37),(.2211,.0189,M,.59),
        (.2208,.0152,M,.43),(.208,.0134,M,.36),(.205,.0465,P,.31),
        (.193,.0710,P,.44)]
    n=64
    turned(art,x,z,sign,[row[:3] for row in profile],n)
    gain=[row[3]for row in profile for j in range(n)]
    def cap(dx,dz,curve,levels,n):
        art.boss(x+dx,z+dz,sign,curve,M,n)
        gain.extend(g for g in levels for j in range(n))
    cap(0.,0.,[(.213,.0163),(.2218,.0167),(.2233,.0163),(.2238,.0153),
                 (.224,.0122),(.2236,.0118)],[.54,.78,1.05,1.43,2.05,1.89],24)
    # Six subdued points carry over the earlier visual convention. The
    # references do not determine the number or exact distribution.
    for i in range(6):
        a=tau*i/6+.29
        cap(.0366*cos(a),.0366*sin(a),
            [(.2165,.0031),(.2196,.0033),(.2207,.0027),(.2208,.0017)],
            [.42,.67,1.,.92],6)
    # One small warm catch in the dish. It occurs in quite different
    # places on the parked starboard and moving port photographs. Here
    # the wheel carries it around, so the orientation is arbitrary.
    angle=-1.033 if sign>0 else 2.225
    u,v=.059*cos(angle),.059*sin(angle)
    cap(u,v,[(.2095,.0077),(.2118,.0079),(.213,.0077),(.214,.0069),(.2142,.0049)],
        [.29,.35,.43,.42,.39],14)
    start=len(gain)
    cap(u,v,[(.212,.004),(.2156,.0041),(.217,.0037),(.2173,.0034),(.2171,.0024)],
        [1.,.92,1.58,1.26,1.03],6)
    for i,p in enumerate(art.points):
        r=((p.x-x)**2+(p.z-z)**2)**.5
        a=atan2(p.z-z,p.x-x)
        delta=(.5+.5*cos(a-angle))
        # Local rub in the recess with an irregular fade. Keep the
        # plate readable in shadow without baking a directional light.
        damper=(1.-.51*delta**18*exp(-((r-.057)/.014)**2)
                  -.24*(.5+.5*cos(4*a+.22*sign))**8*exp(-((r-.053)/.0068)**2))
        sheen=.033*sin(3*a+sign*.8)+.021*sin(11*a-sign*.7)
        if i>=start:
            c=gain[i]
            gain[i]=(c*1.41,c*1.07,c*.48)
        else:
            c=gain[i]*damper*(1.+sheen)
            gain[i]=(c,c,c)
    assert len(gain)==len(art.points)
    return art,gain


def apply():
    s=bpy.context.scene
    assert bpy.app.background and s.frame_current==1
    root=s.objects['TJ • Root']
    im=texture('TJ • V47 • Nose rim','V47-nose.png')
    assert tuple(im.size)==(1024,512) and im.channels==4
    paints=[finish('Shell',(.645,.64,.585),.106,.42,im),
            finish('Cap',(.284,.27,.24),.705,.315,im)]
    report=dict(map=im.name,materials=[m.name for m in paints],sides={})
    for side,sign in [('L',1),('R',-1)]:
        o=get('V3_NoseLeg_Lip_'+side)
        mesh=o.data
        roll=o.parent
        assert o.matrix_basis.is_identity and mesh.users==1
        assert len(mesh.vertices)==1500 and len(mesh.uv_layers)==1
        assert mesh.uv_layers.active.name==UV
        assert roll==get('Front_'+side+'Tyre').parent
        centre=(root.matrix_world.inverted()@roll.matrix_world).translation
        assert (centre-Vector((2.725,sign*.119,.4535))).length<.00001
        x,_,z=centre
        a,gains=part47(x,z,sign)
        T=o.matrix_world.inverted()@root.matrix_world
        mesh.clear_geometry()
        mesh.materials.clear()
        for mat in paints:mesh.materials.append(mat)
        mesh.from_pydata([T@p for p in a.points],[],[f[0]for f in a.faces])
        mesh.update()
        if not mesh.uv_layers:mesh.uv_layers.new(name=UV)
        attr=mesh.color_attributes.new(name='V47 Form',type='FLOAT_COLOR',domain='POINT')
        for item,g in zip(attr.data,gains,strict=True):
            item.color=(*g,1.)
        uv=mesh.uv_layers[UV].data
        for f,(_,index,smooth) in zip(mesh.polygons,a.faces,strict=True):
            f.material_index=index
            f.use_smooth=smooth
            for l in f.loop_indices:
                p=a.points[mesh.loops[l].vertex_index]
                uv[l].uv=((.25 if sign==1 else .75)+(p.x-x)/.464,.5+(p.z-z)/.232)
        mesh.update()
        assert not mesh.validate()
        # Ease the old black line back into the dish instead of leaving a
        # second broad ring standing proud. Retain a low rounded return.
        for key,move,rad in [('FrontInset',-.0050,.0017),('FrontBoss',.0025,.00387)]:
            q=get(key+'_'+side)
            assert q.parent==roll and q.data.users==1
            assert len(q.data.splines)==1 and len(q.data.splines[0].points)==48
            delta=(q.matrix_world.inverted()@root.matrix_world).to_3x3()@Vector((0.,sign*move,0.))
            for p in q.data.splines[0].points:p.co.xyz+=delta
            q.data.bevel_depth=rad
        report['sides'][side]=dict(changed=o.name,parts=10,verts=len(mesh.vertices),
                faces=len(mesh.polygons),swatch=attr.name)
    return report
