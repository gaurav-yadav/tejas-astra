"""Starboard service panel. Reuse the master paint coordinates but isolate the new masks."""
import bpy
from math import sin,cos,pi
from mathutils import Vector as V
from hardware import model,prefix,root,Part,disc
from surface import Finish,packed,plain
from plate_field import X0,Z0,SIZE,mark,edge_marks

group='03  /  Sill panel'

def project(f):
    uv=f.tree.nodes['UV Map']
    assert uv.uv_map=='UV_Fuselage'
    n=f.node('ShaderNodeVectorMath','Window on the right side')
    n.operation='MULTIPLY_ADD'
    f.set(n.inputs[0],uv.outputs[0])
    # Inverse of the r45 6144 x 2048 two-side mapping, using the upper half.
    span=11.5/3.
    n.inputs[1].default_value=(11.5/SIZE,span/SIZE,0.)
    n.inputs[2].default_value=((-6.35-X0)/SIZE,(1.08-.5*span-Z0)/SIZE,0.)
    def read(name):
        image=f.node('ShaderNodeTexImage',name)
        image.image=packed(name)
        image.extension='EXTEND'
        f.set(image.inputs[0],n.outputs[0])
        return f.split(image.outputs[0])
    return read('access.png'),read('access-wear.png')

def panel_finish():
    body=model('Body')
    slot=body.material_slots[0]
    assert slot.material.name=='M_TJ_Airframe'
    m=slot.material.copy()
    m.name=prefix+'Airframe  /  panel under sill'
    slot.material=m
    f=Finish(existing=m)
    (erase,ink,height),(chips,dust,ochre)=project(f)
    tree=f.tree
    p=f.bsdf.inputs
    base=tree.nodes['Mix (Legacy)'].outputs[0]
    original=p['Base Color'].links[0].from_socket
    normal=p['Normal'].links[0].from_socket
    satin=p['Roughness'].links[0].from_socket
    finish=f.wear
    chip=f.mul(finish,chips)
    primer=f.mul(finish,ochre)
    grime=f.mul(finish,dust)
    # The isolated erase window allows the old overlapping rectangle and its
    # normal to disappear together. The original livery remains packed.
    paint=f.lerp(erase,original,base,label='Replace the overlapping ink')
    centre=f.ramp(height,-7.911,7.81,clamp=True,label='Panel')
    dark=f.ramp(ink,.994,-1.006,clamp=True,label='Stencil')
    gold=f.ramp(ink,-1.012,1.001,clamp=True,label='Witness')
    groove=f.ramp(height,1.308,-1.325,clamp=True,label='Edge')
    mottling=f.noise(17.45,4.29,.633,label='Faded paint')
    tooth=f.noise(2084,3.21,.612,label='Paint tooth')
    paint=f.lerp(f.mul(centre,.146),paint,(.172,.203,.222))
    # Mottled touch-up is local, with a slightly different sheen from adjacent paint.
    colour=f.lerp(mottling,(.093,.114,.129),(.304,.341,.355))
    paint=f.lerp(f.mul(centre,finish,.259),paint,colour)
    paint=f.lerp(f.mul(groove,.489),paint,(.055,.073,.086))
    paint=f.lerp(f.mul(dark,.821),paint,(.018,.026,.032))
    paint=f.lerp(gold,paint,(.714,.439,.068))
    paint=f.lerp(f.mul(grime,.536),paint,(.058,.061,.059))
    paint=f.lerp(f.mul(primer,.826),paint,(.51,.375,.183))
    paint=f.lerp(f.mul(chip,.952),paint,(.451,.454,.438))
    rough=f.add(satin,f.mul(centre,.054),f.mul(grime,.091),f.mul(chip,-.171),
                f.mul(centre,finish,f.ramp(mottling,-.122,.192)))
    blend=f.node('ShaderNodeMix','Keep the original normal outside')
    blend.data_type='VECTOR'
    f.set(blend.inputs[0],erase)
    f.set(blend.inputs[4],normal)
    f.set(blend.inputs[5],tree.nodes['Bump'].outputs[0])
    n=f.relief(tooth,f.mul(centre,.263),.000257,blend.outputs[1])
    fine=f.noise(586,3.87,.563,label='Orange peel')
    n=f.relief(fine,f.mul(centre,.178),.000379,n)
    n=f.relief(f.add(height,f.mul(chip,-.088)),.672,.00157,n)
    f.finish(paint,rough,f.mul(chip,.657),n,.34)
    return body

def fitted(body,part,x,z,r,materials):
    """Sample the existing exterior under every ring. Only the tiny cap rises above it."""
    seam,paint,edge,pit=materials
    xf=root.matrix_world.inverted()@body.matrix_world
    inv=xf.inverted()
    shoot=inv.to_3x3()@V((0,1,0))
    def skin(u,v):
        ok,p,n,_=body.ray_cast(inv@V((u,-1.4,v)),shoot)
        assert ok and -.71 < (xf@p).y < -.291,(u,v)
        return xf@p
    t=skin(x,z)
    a=(skin(x+.00021,z)-skin(x-.00021,z)).normalized()
    b=(skin(x,z+.00021)-skin(x,z-.00021)).normalized()
    perpendicular=a.cross(b).normalized()
    b=perpendicular.cross(a)
    def place(u,v,h):
        p=t+a*u+b*v
        return skin(p.x,p.z)+perpendicular*h
    # A largely painted, nearly flush circular head. The centre is deliberately
    # restrained. The video cannot resolve the drive type.
    profile=[
        (1.067,-.000139,seam),(1.053,.000048,seam),(.946,.000076,seam),
        (.873,.0001,paint),(.778,.000165,edge),(.651,.000173,paint),
        (.348,.00017,paint),(.209,.000165,paint),(.171,.000098,pit),
        (.125,.00009,pit)]
    part.loft(place,[(disc(k*r,28),h,m)for k,h,m in profile])

def build(alt=False):
    body=panel_finish()
    # Preserve the old raised curve in this study for comparison, hidden only here.
    guide=model('SkinBreak1_R')
    assert guide.type=='CURVE' and len(guide.data.splines)==1
    guide.hide_render=guide.hide_viewport=True
    seam=plain('Edge joint',(.079,.097,.112),.62,spec=.306)
    paint=plain('Painted heads',(.137,.17,.201),.532,spec=.356)
    pit=plain('Dark indentation',(.069,.083,.095),.617,spec=.301)
    f=Finish('Fastener  /  worn rim')
    use=f.mul(f.wear,f.ramp(f.noise(528,3.97),-.284,1.017,clamp=True))
    edge=f.finish(f.lerp(use,(.142,.173,.2),(.384,.311,.224)),f.ramp(use,.537,.323),f.mul(use,.56))
    part=Part(group,'Painted flush heads')
    for i,(u,v) in enumerate(edge_marks):
        x,z=mark(u,v)
        fitted(body,part,x,z,.00491 if i in (0,5,7,15) else .00421,(seam,paint,edge,pit))
    part.finish()
