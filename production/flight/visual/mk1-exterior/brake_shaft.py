"""V5. Reprofile the existing animated exterior glint.
Use f05347 and f05350 for relative contrast and the length of the bright bands.
No changes to timing, constraints, anchor locations or called actions. This is
surface art on the earlier variable-length object, not an engineering model.
"""
from math import tau,cos,sin
import bpy
from mathutils import Vector as V
from weather import grain


def metal(key,colour,rough,metallic,variation=.09):
    name='M_TJ_V5_'+key
    assert name not in bpy.data.materials
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=(*colour,1.)
    mat.metallic=metallic
    mat.roughness=rough
    shader=mat.node_tree.nodes['Principled BSDF']
    for key,attr in [('Base Color','diffuse_color'),('Roughness','roughness'),('Metallic','metallic')]:
        shader.inputs[key].default_value=getattr(mat,attr)
    if variation:grain(mat,variation,.055,161,.000053)
    return mat


def finishes():
    return [
        metal('Satin',(.558,.537,.473),.314,.689),
        metal('Bright',(.69,.697,.662),.22,.738,.045),
        metal('Shaft',(.645,.689,.715),.269,.758,.022),
        metal('Dull',(.222,.234,.218),.413,.51,.168),
        metal('Ring',(.058,.070,.066),.467,.456,.148),
        metal('Foot',(.31,.342,.316),.36,.582,.131),
    ]


def redraw(obj,paints):
    # Existing motion changes the local Y extent. The steel read should
    # continue along the whole silhouette, even in a close rear view.
    geo=obj.data
    assert len(geo.vertices)==120 and geo.users==1 and not geo.shape_keys
    assert obj.parent.name.startswith("REF_TJ_AirBrakeAxis_")
    keep=len(geo.materials)
    assert keep==4 and geo.uv_layers.active.name=='UV_Base'
    for m in paints:geo.materials.append(m)
    SAT,EDGE,SHAFT,NICKEL,RUBBER,FOOT=range(keep,keep+6)
    # Times are deliberately unchanged. First coordinate below is the
    # fraction of the modelled dark stroke measured from its old base.
    profile=[
        (.0,.015,FOOT),(.042,.015,FOOT),(.058,.017,FOOT),
        (.065,.017,NICKEL),(.067,.0195,EDGE),(.075,.0202,NICKEL),
        (.083,.0202,EDGE),(.088,.017,SAT),(.111,.017,FOOT),(.116,.022,EDGE),
        (.120,.023,EDGE),(.126,.023,SAT),(.143,.023,NICKEL),
        (.147,.021,SAT),(.156,.020,SAT),(.480,.020,SAT),(.489,.021,EDGE),
        (.495,.023,EDGE),(.508,.023,RUBBER),(.511,.022,EDGE),
        (.516,.022,NICKEL),(.528,.022,EDGE),(.532,.020,NICKEL),
        (.535,.017,RUBBER),(.537,.014,RUBBER),(.542,.012,SHAFT),
        (.563,.012,SHAFT),(.741,.012,SHAFT),(.909,.012,SHAFT),
        (.920,.012,SHAFT),(.922,.014,NICKEL),(.928,.015,RUBBER),
        (.936,.015,FOOT),(.942,.0185,NICKEL),(.966,.0185,FOOT),
        (.976,.016,NICKEL),(1.,.016,NICKEL)]
    n=24
    pts=[V((r*cos(tau*j/n),u,-r*sin(tau*j/n))) for u,r,k in profile for j in range(n)]
    faces=[]
    for i,(_,r,slot) in enumerate(profile[:-1]):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            faces.append(((a,b,b+n,a+n),slot,[(j/n,profile[i][0]),((j+1)/n,profile[i][0]),
                  ((j+1)/n,profile[i+1][0]),(j/n,profile[i+1][0])],True))
    for ids in (tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))):
        faces.append((ids,FOOT,[(.5+pts[j].x*17,.5+pts[j].z*17)for j in ids],False))
    geo.clear_geometry()
    geo.from_pydata(pts,[],[q[0]for q in faces])
    if not geo.uv_layers:geo.uv_layers.new(name='UV_Base')
    uv=geo.uv_layers['UV_Base']
    for poly,(_,slot,coords,smooth)in zip(geo.polygons,faces,strict=True):
        poly.material_index=slot
        poly.use_smooth=smooth
        for loop,p in zip(poly.loop_indices,coords,strict=True):uv.data[loop].uv=p
    geo.update()
    assert not geo.validate()
    return len(geo.loops)-2*len(geo.polygons)


def apply():
    s=bpy.context.scene
    assert s.frame_current==1
    paints=finishes()
    return dict(shot='03:43.14',changed={side:redraw(s.objects['SM_TJ_AirBrakeDiagonal_'+side],paints)for side in 'LR'},
                note='One continuous stepped profile, visual proportions and reflected finish estimated.')
