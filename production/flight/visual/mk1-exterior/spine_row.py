"""V28. Silhouette study over the upper fuselage, in model coordinates.

The large white slope and low reflective dome recur in the views of 19,
21 and 22. The small second pale break is carried over for the fictional
aircraft. The stepped hump and dark blade move closer together. These
local fits are approximate art decisions, with no functional claims.
"""
from math import sin,cos,tau
import bpy
from cutline import get
from scoops import Surface,Loft


def finish(tag,rgb,rough,metal,coat=0.):
    label='M_TJ_V28_'+tag
    assert label not in bpy.data.materials
    m=bpy.data.materials.new(label)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'].inputs
    m.diffuse_color=p['Base Color'].default_value=(*rgb,1.)
    m.roughness=p['Roughness'].default_value=rough
    m.metallic=p['Metallic'].default_value=metal
    p['Coat Weight'].default_value=coat
    p['Coat Roughness'].default_value=.121
    return m


def fade(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)


def lift(x):
    return .073*fade((x+3.279)/.498)*fade((.7-x)/1.618)


def lower(x,z):
    w=fade((x+3.365)/1.174)*fade((1.112-x)/1.627)
    return w*.105*max(0.,(z-2.410)/.213)**1.31


def shoulders():
    # Keep the surrounding wing, cheek, vent and brake interfaces in place.
    # Work from the earlier upper rows only and carry the transverse line.
    body=get('Body')
    m=body.data
    assert m.users==1 and m.has_custom_normals
    before=Surface([body])
    changed=[]
    for v in m.vertices:
        delta=lower(v.co.x,v.co.z)
        if delta>1.e-7:
            changed.append(delta)
            v.co.z-=delta
    m.update()
    assert not m.validate()
    # The inherited custom normals affect the older repairs elsewhere.
    # This upper patch uses the automatically weighted vertex directions.
    region=[l for l in m.loops if -3.365<m.vertices[l.vertex_index].co.x<1.12 and
            m.vertices[l.vertex_index].co.z>2.410]
    assert min(m.corner_normals[l.index].vector.dot(m.vertices[l.vertex_index].normal)
               for l in region)>.9999
    after=Surface([body])
    def settle(p):
        u,v=p.x,p.y
        if p.z<2.353:return 0.
        return after.crown(u,v)-before.crown(u,v)
    for side in 'LR':
        for k in ('BackInlet_','AftGlint_','AftGlintLens_'):
            o=get(k+side)
            assert o.data.users==1 and o.matrix_local.is_identity
            for p in o.data.vertices:p.co.z+=settle(p.co)
            o.data.update()
            assert not o.data.validate()
    seam=get('AftJoin')
    assert seam.matrix_local.is_identity and seam.data.users==1
    for spline in seam.data.splines:
        assert spline.points
        for p in spline.points:p.co.z+=settle(p.co)
    return dict(vertices=len(changed),drop=max(changed))


def hide_ink():
    # Reuse the material's overlap weight to hide duplicate fuselage numbers
    # on the exposed dorsal skin. No change to the shared stencils or UVs.
    m=get('Spine').data
    key=m.materials[0].node_tree.nodes['V10 · Air brake return'].attribute_name
    assert key=='TJ_BrakeOverlap' and key not in m.attributes
    a=m.attributes.new(key,'FLOAT','POINT')
    for p in m.vertices:a.data[p.index].value=fade((1.577-p.co.x)/.481)


def ease_shoulder(m,body):
    # Blend the lower wall into the broader body. A rounded tube laid
    # over a second convex surface left an undercut especially aft of
    # the dome. The upper curve, blade footprint and fin seam stay fixed.
    from math import copysign, sqrt
    sections={}
    for v in m.vertices:
        x=v.co.x
        if -3.240<x<.53:
            sections.setdefault(x,[]).append(v)
    for x,pts in sections.items():
        assert len(pts)==40
        amount=fade((x+3.248)/.384)*fade((.545-x)/.98)
        r=max(p.co.y for p in pts)
        zc=max(pts,key=lambda p:p.co.y).co.z
        height=max(p.co.z for p in pts)-zc
        edge=r+.014
        z=body.crown(x,edge)
        span=(zc+height-z)*.531
        sine=(z+span-zc)/height
        root=sqrt(1.-sine*sine)
        high=r*root
        d0=-.526
        d1=-(r/height)*(sine/root)
        for p in pts:
            h=p.co.z-z
            if h>=span or h<-.095:continue
            if h<0:
                f=edge-min(.045,-h*.925)*d0
                weight=fade((h+.095)/.068)
            else:
                t=h/span
                f=edge+(high-edge)*fade(t)+span*t*(1.-t)*((1.-t)*d0-t*d1)
                weight=1.
            p.co.y+=(copysign(f,p.co.y)-p.co.y)*weight*amount
    m.update()


def move_rise():
    import math
    from mathutils import Vector
    # Model-space loft controls. Shape the stepped rise toward the front
    # of the fin. The overlapping parts meet along one ring and recede
    # inside each other beyond it. Keep the aft bright insert unchanged.
    # New x, half width, floor, top. The first spine ring is buried.
    fair={
        -3.516:(-3.516,.244,2.416,2.725),
        -3.200:(-3.242,.296,2.376,2.816),
        -3.110:(-3.084,.297,2.365,2.842),
        -3.020:(-2.943,.299,2.351,2.856),
        -2.930:(-2.812,.301,2.342,2.853),
        -2.840:(-2.674,.302,2.333,2.832),
        -2.750:(-2.534,.304,2.324,2.792),
        -2.640:(-2.414,.306,2.319,2.752),
        -2.530:(-2.305,.307,2.317,2.725),
        -2.420:(-2.199,.308,2.316,2.710),
        -2.310:(-2.092,.309,2.316,2.704),
        -2.200:(-1.991,.310,2.316,2.701)}
    base={
        -3.280:fair[-3.2], -3.152:(-3.053,.252,2.407,2.795),
        -3.024:(-2.899,.224,2.407,2.773),-2.896:(-2.773,.212,2.405,2.749),
        -2.768:(-2.650,.20,2.403,2.727),-2.640:(-2.504,.19,2.401,2.710)}
    sections={}
    matched={}
    for name,table in [('Spine',fair),('FinBase',base)]:
        obj=get(name)
        m=obj.data
        assert obj.matrix_local.is_identity and m.users==1 and not obj.modifiers
        assert not m.has_custom_normals and not m.shape_keys and not obj.animation_data
        rings={x:[]for x in table}
        for p in m.vertices:
            key=round(p.co.x,3)
            if key in rings:rings[key].append(p)
            elif name=='Spine' and p.co.x>-2:p.co.z+=lift(p.co.x)
        shared={}
        for key,ring in rings.items():
            assert len(ring)==40
            xx,r,low,top=table[key]
            mid=(min(p.co.z for p in ring)+max(p.co.z for p in ring))*.5
            rr=max(p.co.y for p in ring)
            rz=max(p.co.z for p in ring)-mid
            for p in ring:
                angle=math.atan2((p.co.z-mid)/rz,p.co.y/rr)
                i=round(40*angle/tau)%40
                assert abs(cos(tau*i/40)-p.co.y/rr)<.015
                p.co=(xx,r*cos(tau*i/40),.5*(top+low+(top-low)*sin(tau*i/40)))
                if xx==-3.242:shared[i]=p.index
        assert len(shared)==40
        if name=='Spine':ease_shoulder(m,Surface([get('Body')]))
        m.update()
        assert not m.validate()
        sections[name]=[(key,*v) for key,v in table.items()]
        matched[name]=shared
    # Preserve split normals at the rear cut. Supply a common normal on
    # the new seam only, interpolating the neighbouring exposed bands.
    joint={}
    spine,fin=get('Spine').data,get('FinBase').data
    def at(m,key):
        rows=[p.co.copy()for p in m.vertices if abs(p.co.x-key)<.0001]
        assert len(rows)==40
        mid=(min(p.z for p in rows)+max(p.z for p in rows))*.5
        return {round(math.atan2((p.z-mid)/(max(q.z for q in rows)-mid),p.y/max(q.y for q in rows))*40/tau)%40:p for p in rows}
    fore,aft=at(spine,-3.084),at(fin,-3.618)
    for i in range(40):
        idx=matched['Spine']
        p=spine.vertices[idx[i]].co
        assert (fin.vertices[matched['FinBase'][i]].co-p).length<.000001
        along=(fore[i]-p).normalized()+(p-aft[i]).normalized()
        around=spine.vertices[idx[(i+1)%40]].co-spine.vertices[idx[(i-1)%40]].co
        joint[i]=around.cross(along).normalized()
        assert joint[i].dot(Vector((0.,cos(i*tau/40),sin(i*tau/40))))>.88
    for name,m in [('Spine',spine),('FinBase',fin)]:
        v=[(0.,0.,0.)]*len(m.vertices)
        for i,index in matched[name].items():v[index]=joint[i]
        m.normals_split_custom_set_from_vertices(v)
        m.update()
    return sections


def rise_lip(skin):
    # A low flat roof merging into the upper fairing. Use the existing
    # rim stations, turn and dark backing. The rear cap is buried.
    from scoops import _brow
    class Floor:
        def crown(self,x,y):
            return min(skin.crown(relocate(x),y)-.048,2.750)
    def relocate(x):return -2.423+(x+2.718)*1.063
    obj=get('V6_Scoop_Brow')
    m=obj.data
    assert len(m.vertices)==314 and m.users==1 and obj.matrix_local.is_identity
    art=_brow(Floor())
    assert len(art.points)==314
    for p,(x,y,z) in zip(m.vertices,art.points,strict=True):
        assert abs(x-p.co.x)<.00001
        u=relocate(x)
        # Carry the curvature across the buried brow edge.
        depth=.0054*fade((-2.58-u)/.152)*(y/.069)**2
        p.co=(u,y,z+.048-depth)
    m.update()
    assert not m.validate()
    return [min(p.co.x for p in m.vertices),max(p.co.x for p in m.vertices)]


def blade(skin):
    # Vary the position on the spine, keeping the cast foot in contact.
    x0=-1.208
    m=get('BladeFoot').data
    assert m.users==1 and len(m.vertices)==25
    for p in m.vertices:
        x,y,z=p.co
        x=x0+(x+1.077)*.907
        y*=.922
        p.co=(x,y,skin.crown(x,y)+.00197)
    m.update()
    black=get('Blade')
    m=black.data
    assert m.users==1 and len(m.vertices)==8
    for p in m.vertices:
        x,y,z=p.co
        up=z>2.8
        x=x0+(.094 if x>-1.073 else -.096) if up else x0+(.114 if x>-1.073 else -.115)
        y*=.85
        p.co=(x,y,2.853+lift(x0) if up else skin.crown(x,y)-.016)
    m.update()
    m.materials[0]=finish('Blade',(.021,.029,.036),.552,.085)
    assert not m.validate()
    return [x0,2.853+lift(x0)]


def add(name,art,paints):
    label='SM_TJ_V28_'+name
    assert not bpy.data.objects.get(label)
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(art.points,[],[f for f,*_ in art.faces])
    slots=list(paints)
    for value in paints.values():mesh.materials.append(value)
    uv=mesh.uv_layers.new(name='UV_Base')
    for p,(_,key,chart,smooth) in zip(mesh.polygons,art.faces,strict=True):
        p.material_index=slots.index(key)
        p.use_smooth=smooth
        for i,co in zip(p.loop_indices,chart,strict=True):uv.data[i].uv=co
    mesh.update()
    assert not mesh.validate()
    ob=bpy.data.objects.new(label,mesh)
    host=get('WhiteBreak')
    host.users_collection[0].objects.link(ob)
    ob.parent=host.parent
    ob.matrix_world=host.matrix_world.copy()
    return label


def dome(skin):
    # A low, slightly asymmetric glint with a thin dark skirt. The faint
    # cool-to-warm colour shift is a viewing effect rather than a decal.
    m=finish('Sky',(.252,.353,.368),.109,.776,.682)
    g=m.node_tree;nodes=g.nodes
    p=nodes['Principled BSDF']
    layer=nodes.new('ShaderNodeLayerWeight');layer.location=(-690,170)
    roll=nodes.new('ShaderNodeValToRGB');roll.location=(-462,180)
    ramp=roll.color_ramp
    ramp.elements[0].color=(.599,.616,.586,1.)
    ramp.elements[1].color=(.346,.313,.309,1.)
    ramp.elements.new(.426).color=(.267,.372,.398,1.)
    ramp.elements.new(.694).color=(.461,.422,.453,1.)
    g.links.new(layer.outputs['Facing'],roll.inputs[0])
    g.links.new(roll.outputs[0],p.inputs['Base Color'])
    art=Loft();rings=[]
    for h,r,offset in [(-.003,1.,0),(.0021,1.,0),(.0042,.965,0),
                       (.0049,.895,0),(.010,.842,.002),(.019,.718,.003),
                       (.026,.563,.005),(.032,.353,.006),(.034,.213,.006),
                       (.0348,.072,.006)]:
        ring=[]
        for i in range(28):
            a=i*tau/28
            x=-1.722+.077*r*cos(a)+offset
            y=.062*r*sin(a)
            ring.append((x,y,skin.crown(x,y)+h))
        rings.append(ring)
    art.add(rings,['Seal','Seal','Edge']+['Lens']*6)
    return add('Dome',art,dict(Seal=bpy.data.materials['M_TJ_Break'],
               Edge=finish('Bead',(.218,.237,.24),.315,.4),Lens=m))

def pale(skin):
    # The larger pale tip crosses the skyline in both ground sequences.
    # The smaller one ahead of it reads clearly on 21 in flight.
    cream=finish('Pale',(.713,.717,.676),.445,.073)
    m=get('WhiteBreak').data
    assert m.users==1 and len(m.vertices)==12
    for p in m.vertices:
        x,y,z=p.co
        x=.405+(x-.457)*.924
        p.co=(x,y,skin.crown(x,y)-.006+.784*(z-2.6991))
    m.materials[0]=cream
    m.update()
    m=get('AmberBreak').data
    assert m.users==1 and len(m.vertices)==12
    for p in m.vertices:
        x,y,z=p.co
        x-=.034
        p.co=(x,y,skin.crown(x,y)-.006+.954*(z-2.7332))
    m.update()
    rings=[]
    for h,left,right,width in [
            (-.005,-.286,-.150,.023),(.002,-.286,-.150,.023),
            (.0069,-.277,-.155,.019),(.0083,-.272,-.160,.016),
            (.0107,-.267,-.163,.012),(.016,-.265,-.168,.011),
            (.056,-.257,-.201,.009),(.073,-.254,-.214,.008),
            (.077,-.252,-.219,.0065),(.078,-.248,-.223,.004)]:
        ring=[]
        for i in range(16):
            a=i*tau/16
            x=(left+right)*.5+.5*(right-left)*cos(a)
            y=sin(a)*width
            ring.append((x,y,skin.crown(x,y)+h))
        rings.append(ring)
    art=Loft()
    art.add(rings,['Line','Flange','Flange']+['Tip']*6)
    return add('Pale',art,dict(Line=bpy.data.materials['M_TJ_Line'],
               Flange=finish('Plate',(.347,.368,.371),.419,.26),Tip=cream))


def pads(skin):
    # The dark margins around the pale and amber tongues and the glints
    # along the blade foot show through in the elevated LA-5018 photograph.
    # Counts and relief are estimated. Use one small set of UV islands.
    art=Loft()
    def plate(x0,l,w,rad,key):
        rings=[]
        for h,inset in [(-.004,0),(.0021,.0003),(.0039,.002),(.0044,.005),(.0052,.0065),(.0056,.009)]:
            row=[]
            for i,(a,b) in enumerate(((1.,1.),(-1.,1.),(-1.,-1.),(1.,-1.))):
                for j in range(5):
                    t=(i+.25*j)*tau/4
                    x=x0+(l-rad)*a+(rad-inset)*cos(t)
                    y=(w-rad)*b+(rad-inset)*sin(t)
                    row.append((x,y,skin.crown(x,y)+h))
            rings.append(row)
        art.add(rings,['Rubber','Rubber','Bead',key,key])
    def point(x,y,h,r):
        rings=[]
        for dh,scale in [(-.0022,1),(.00045,1),(.00076,.791),(.0014,.663),(.00165,.465)]:
            row=[]
            for i in range(9):
                a=tau*i/9
                u=x+scale*r*cos(a);v=y+scale*r*sin(a)
                row.append((u,v,skin.crown(u,v)+h+dh))
            rings.append(row)
        art.add(rings,['Rubber','Rubber','Head','Head'])
    for x,l,w,r,key in [(-.217,.080,.049,.020,'Pale'),(1.197,.064,.042,.018,'Grey'),
                         (.418,.052,.032,.015,'Grey')]:
        plate(x,l,w,r,key)
        for a in (-1.,1.):
            for b in (-1.,1.):
                point(x+a*(l-.0155),b*(w-.0155),.0055,.00475 if x<0 else .0043)
    for side in (-1.,1.):
        for x in (-.101,-.033,.034,.102):
            point(-1.208+x,side*(.032 if abs(x)<.091 else .024),.002,.00461)
    # Loft distributes islands in separate rows. Keep this entire set
    # within the base tile, including the two recessed end charts.
    for i,(face,key,uv,smooth) in enumerate(art.faces):
        art.faces[i]=(face,key,[(u,v/art.rows) for u,v in uv],smooth)
    ml=bpy.data.materials
    return add('Pads',art,dict(Rubber=ml['M_TJ_Break'],Grey=ml['M_TJ_V28_Plate'],
                 Bead=ml['M_TJ_V28_Bead'],Pale=ml['M_TJ_V28_Pale'],
                 Head=finish('Head',(.429,.453,.434),.265,.701)))


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    low=shoulders()
    shift=move_rise()
    hide_ink()
    skin=Surface([get('Spine'),get('FinBase')])
    return dict(shoulders=low,shift=shift,lip=rise_lip(skin),blade=blade(skin),dome=dome(skin),pale=pale(skin),pads=pads(skin),
                source=['0100','0296','f20180','f02530'],
                scope='Estimated visible contours for the fictional paint scheme.')
