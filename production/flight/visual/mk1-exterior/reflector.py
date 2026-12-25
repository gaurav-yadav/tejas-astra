"""V51 · A tall reflector under each existing window.

Appearance only. The relief and reflection pattern are artwork based on
AW04_015 and f06408. f01502 and f03747 guide the illuminated impression.
No real lamp construction, output, or dimensions are inferred.
"""
from math import exp, sin, cos, pi
from mathutils import Vector
import bpy
from cutline import get


def optics(y, z):
    """Stylised facets, local silver tone and power mask. No light keys here."""
    u=y/41
    v=z/88
    a=abs(u)
    b=abs(v)
    if b>=1:
        return 8.10,(.58,.61,.61),0.
    # Curve the upper ridges toward the edges. A softer lower field
    # catches long oblique reflections on the way back to the corners.
    d=2.22+2.76*u*u+1.87*v*v
    fold=(v+.019*u)*pi*5.02
    if v>0:
        d+=1.04*sin(fold)+.39*sin(1.75*fold+1.3)
        d+=.92*exp(-((v-.101+.046*u*u)/.041)**2)
        e=.576+.162*cos(fold)+.103*sin(1.81*fold+1.31)
        e+=.15*sin(u*8.82+fold*.97)*sin(v*pi)
        tone=(e,e*.993,e*1.01)
    else:
        inner=exp(-((u+.063*v-.015)/(.082+.692*max(0.,-v-.076)**.679))**6)
        inner*=min(1.,max(0.,(-v-.051)*9.))
        d+=1.19*inner+.42*sin(8.8*v+2.5*u*u)+.29*cos(12.4*u+1.34*v)
        e=.832-.694*inner
        tone=(e*(.49+.56*inner),e*(.762+.21*inner),e*(1.11-.12*inner))
    edge=min(1.,max(0.,(a-.76)*3.92,(b-.82)*5.19))
    d+=(7.6-d)*edge*edge
    # A narrow waist and the two wider returns take the old keyed
    # strength together. The mask is attached to the moving mesh.
    waist=4.215*exp(-((v+.011-.067*u)/.101)**4-((u+.145)/.577)**4)
    flare=exp(-((u+(.636*v+.04))/.276)**2)
    side=exp(-((u-.835+.595*v*v)/.159)**2)
    ends=exp(-((b-.801)/.165)**2)
    value=.004+waist+.478*side+.011*flare+ends*(.029+2.16*flare)
    return d,tone,value


def reflector(ob,side,sg,root):
    inv=(root.matrix_world.inverted()@ob.matrix_world).inverted()
    mesh=ob.data
    assert mesh.users==1 and len(mesh.vertices)==674
    assert [m.name for m in mesh.materials]==['M_TJ_Lens','M_TJ_V1_LampSilver']
    mats=list(mesh.materials)+[bpy.data.materials['M_TJ_V3_NoseLeg_YokeCast']]
    p=[];faces=[];style=[];uv=[];mask=[];tone=[]

    def point(x,y,z,t=(.52,.53,.52),power=0.):
        p.append(inv@Vector((2.794+.001*x,sg*.143+.001*y,.915+.001*z)))
        uv.append((.5+y/86,.5+z/203))
        mask.append((1.55*power,.604*power,.244*power,1.))
        tone.append((*t,1.))
        return len(p)-1

    def face(q,slot=1,soft=False):
        faces.append(list(q))
        style.append((slot,soft))

    def bridge(outside,inside,slot=1):
        assert len(outside)==len(inside)
        for i,g in enumerate(outside):
            face((outside[i-1],g,inside[i],inside[i-1]),slot)

    widths=[6,12,18,24,29,34,39,41,42.48]
    yy=[-a for a in widths[::-1]]+[0]+widths
    levels=[6,11,14,17,20,23,27,32,37,43,48,54,61,69,76,82,86,88,94.3,99.43,100.65]
    zz=[-a for a in levels[::-1]]+[0]+levels
    l,h=len(yy)-1,len(zz)-1
    # Four small dimples formed into the silver ends. Make an
    # octagonal return around each shallow centre.
    centres=[(i,j) for i in (3,l-3) for j in (2,h-2)]
    holes={(i+a,j+b) for i,j in centres for a in (-1,0) for b in (-1,0)}
    ix={}
    for j,z in enumerate(zz):
        for i,y in enumerate(yy):
            if (i,j) in centres:continue
            if abs(y)>41 or abs(z)>88:
                x=7.52 if abs(y)>41 or abs(z)>100 else 8.10
                ix[i,j]=point(x,y,z)
            else:
                d,t,glow=optics(y,z)
                # Bow the stamped field beneath the flat end straps.
                wave=sin(z*pi/88)
                lift=wave*(6.8-10.6*(y/41)**2+3.75*(y/41))
                ix[i,j]=point(d,y,z+lift,t,glow)
    for i in range(l):
        for j in range(h):
            if (i,j) in holes:continue
            window=(0<i<l-1 and 3<=j<h-3)
            face([ix[i,j],ix[i+1,j],ix[i+1,j+1],ix[i,j+1]],0 if window else 1,window)
    for i,j in centres:
        xz=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
        border=[ix[i+a,j+b] for a,b in xz]
        for r,d,slot in [(3.54,8.10,1),(2.93,7.14,1),(2.32,6.98,2)]:
            rim=[point(d,yy[i]+r*cos(k*pi/4),zz[j]+r*sin(k*pi/4))for k in range(8)]
            bridge(border,rim,slot)
            border=rim
        face(border,2)

    edge=([(i,0) for i in range(l)]+[(l,j) for j in range(h)]+
          [(i,h) for i in range(l,0,-1)]+[(0,j) for j in range(h,0,-1)])
    back=[point(0.,yy[i],zz[j])for i,j in edge]
    centre=point(0.,0.,0.)
    bridge(back,[ix[t]for t in edge])
    for k,v in enumerate(back):face((centre,v,back[k-1]))

    new=bpy.data.meshes.new('Reflector '+side)
    new.from_pydata(p,[],faces)
    for mat in mats:new.materials.append(mat)
    for f,(slot,soft) in zip(new.polygons,style,strict=True):
        f.material_index=slot
        f.use_smooth=soft
    layer=new.uv_layers.new(name='UV_Base')
    for l in new.loops:layer.data[l.index].uv=uv[l.vertex_index]
    for attr,values in [('V1_LampFalloff',mask),('V51_Silver',tone)]:
        c=new.color_attributes.new(name=attr,type='FLOAT_COLOR',domain='POINT')
        for v,color in zip(c.data,values,strict=True):v.color=color
    new.update()
    assert not new.validate()
    # Crisp changes at the shallow rolls, continuous normals
    # across each return. The casing and thin outer glass stay put.
    seams=set()
    for j in range(4,h-3):
        if zz[j] in (-76,-11,-6,0,6,17,20,32,43,61,69,82):
            for i in range(1,len(yy)-2):
                seams.add(tuple(sorted((ix[i,j],ix[i+1,j]))))
    for edge in new.edges:
        if edge.key in seams:edge.use_edge_sharp=True
    new.update()
    name=mesh.name
    ob.data=new
    bpy.data.meshes.remove(mesh)
    new.name=name
    return dict(name=ob.name,vertices=len(p),triangles=sum(len(f)-2 for f in faces))


def apply():
    lens=bpy.data.materials['M_TJ_Lens']
    assert lens.users==2
    tree=lens.node_tree
    assert tree.animation_data.action.name=='AN_TJ_Lens'
    shader=tree.nodes['Principled BSDF']
    assert not shader.inputs['Base Color'].is_linked
    paint=tree.nodes.new('ShaderNodeVertexColor')
    paint.layer_name='V51_Silver'
    paint.location=(shader.location.x-573,shader.location.y+71)
    paint.label='Cool lower return'
    # Leave the coloured pattern strongest when looking straight in.
    # At steeper angles, reflected surroundings read across the facets.
    facing=tree.nodes.new('ShaderNodeLayerWeight')
    facing.location=(shader.location.x-802,shader.location.y+378)
    fade=tree.nodes.new('ShaderNodeMapRange')
    fade.location=(shader.location.x-573,shader.location.y+401)
    fade.inputs['From Min'].default_value=.027
    fade.inputs['From Max'].default_value=.394
    fade.inputs['To Min'].default_value=.026
    fade.inputs['To Max'].default_value=.802
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.location=(shader.location.x-272,shader.location.y+205)
    mix.inputs[2].default_value=(.536,.556,.599,1.)
    tree.links.new(facing.outputs['Facing'],fade.inputs['Value'])
    tree.links.new(fade.outputs[0],mix.inputs[0])
    tree.links.new(paint.outputs['Color'],mix.inputs[1])
    tree.links.new(mix.outputs[0],shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value=.118
    root=bpy.context.scene.objects['TJ • Root']
    return {side:reflector(get('LightGlass_'+side),side,sg,root)
            for side,sg in [('L',1),('R',-1)]}
