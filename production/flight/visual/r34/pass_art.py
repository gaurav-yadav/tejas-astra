"""Lower cheeks and ledges on the retained outer displays.
Model units below are thousandths of a scene unit in the authored panel
basis. These are shapes and colours picked by eye. No controls are
assigned a function or a state. The inherited display faces stay intact.
"""
import bpy,bmesh,math
from mathutils import Vector as V
PARENT='70f01e46cbb0ba7c9113071f101cf74c5668a5a14576fd71d8cb3403b0dcad90'
SCOPE='Expose both pale ledges below the main keys. Replace the provisional pairs at the feet of the outboard windows with the two different circular faces visible in Frontlines.'
L,R,EDGE=['SM_TJ_In_'+k for k in ('ShoulderKeys_L','ShoulderKeys_R','LowerReturn')]
YELLOW='M_TJ_V34_YellowRim'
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
        assert bm.calc_volume(signed=True)>0
    finally:bm.free()
def ledges(ob,xf):
    me=ob.data
    assert len(me.vertices)==256 and me.users==1 and not me.uv_layers
    inv=xf.inverted()
    changed=[]
    for sg,start in ((-1,16),(1,128)):
        for j in range(start,start+16):
            v=me.vertices[j]
            u,t,d=local(xf@v.co)
            assert 75.99<sg*u<206.01 and -109.01<t<-98.99
            # Recess the bottom edge slightly. Leave the two projecting
            # ends, the side returns and the dark well below exposed.
            x=sg*(151.0+(sg*u-141.0)*116.0/130.)
            y=-103.70+(t+104.)*1.123
            z=(22.75+(t+104.)*.22) if d>7 else .64
            v.co=inv@panel(x,y,z)
            changed.append(j)
    inspect(me)
    return changed
def face(ob,xf,left):
    # Only the two old lower pairs and their small low screw are replaced.
    # Retain all adjacent work including the four r27 mapped upper faces.
    me=ob.data
    assert me.users==1 and len(me.vertices)==(492 if left else 356)
    start=152 if left else 80
    inv=xf.inverted()
    prior=[v.co.copy()for v in me.vertices]
    preserve={tuple(v)for j,v in enumerate(prior)if j not in range(start,start+132)}
    def paint(k):
        name=YELLOW if k=='Lime' else 'M_TJ_Study_'+k
        if me.materials.find(name)<0:me.materials.append(bpy.data.materials[name])
        return me.materials.find(name)
    for k in (['Lime','Lacquer','BrickKey','Red'] if left else ['Lacquer','Bezel']):
        paint(k)
    b=bmesh.new()
    b.from_mesh(me)
    b.verts.ensure_lookup_table()
    discard=list(b.verts)[start:start+132]
    assert all(-100.<local(xf@v.co)[1]<-72.0 for v in discard)
    bmesh.ops.delete(b,geom=discard,context='VERTS')
    def polygon(v,k,smooth=False):
        f=b.faces.new(v)
        f.material_index=paint(k)
        f.smooth=smooth
    def section(pts,z):
        return [b.verts.new(inv@panel(x,y,z))for x,y in pts]
    def wall(bot,top,k,smooth=False):
        for i in range(len(bot)):
            j=(i+1)%len(bot)
            polygon([bot[i],bot[j],top[j],top[i]],k,smooth)
    def slab(pts,z1,z2,k):
        base=section(pts,z1)
        top=section(pts,z2)
        polygon(base[::-1],k)
        wall(base,top,k)
        polygon(top,k)
    def square(x,y,w,h,z1,z2,k,r):
        i=x-w*.5;j=y-h*.5
        slab([(i+r,j),(i+w-r,j),(i+w,j+r),(i+w,j+h-r),
              (i+w-r,j+h),(i+r,j+h),(i,j+h-r),(i,j+r)],z1,z2,k)
    def roundel(x,y,profile,top,count=28):
        # Each successive ring describes the colour of the wall below it.
        old=None
        for radius,z,k in profile:
            ring=section([(x+radius*math.cos(2*math.pi*i/count),
                           y+radius*math.sin(2*math.pi*i/count))for i in range(count)],z)
            if old is None:polygon(ring[::-1],k)
            else:wall(old,ring,k,True)
            old=ring
        polygon(old,top)
    def pin(x,y,z):
        roundel(x,y,[(1.47,z-.28,'Gunmetal'),(1.47,z+.18,'Spun'),
                     (1.17,z+.43,'Spun'),(.62,z+.49,'Gunmetal')],'Black',10)
    if left:
        slab([(-257.7,-99.1),(-256.2,-100.6),(-242.8,-100.6),(-241.3,-99.1),
              (-241.3,-94.6),(-231.8,-90.4),(-231.8,-71.4),(-233.3,-69.9),
              (-256.2,-69.9),(-257.7,-71.4)],7.2,12.1,'Bezel')
        pin(-254.3,-73.7,12.1)
        pin(-254.3,-96.9,12.1)
        square(-253.,-85.8,4.85,9.8,12.,12.92,'Gunmetal',1.1)
        roundel(-239.4,-86.3,[(10.9,7.6,'Black'),(10.9,14.4,'Black'),
            (10.4,15.8,'Gunmetal'),(10.,17.3,'Lime'),(9.82,19.2,'Lacquer'),
            (9.3,19.9,'Lime'),(8.2,19.94,'Lime'),(7.8,19.55,'Gunmetal'),
            (7.,19.43,'Black'),(6.15,19.74,'Lacquer'),(4.7,20.31,'Lacquer'),
            (3.3,20.58,'BrickKey'),(1.25,20.74,'BrickKey')],'Red',32)
    else:
        square(242.15,-85.1,31.8,30.9,7.4,12.38,'Bezel',1.6)
        square(242.15,-85.1,29.9,28.9,12.,12.94,'Black',1.35)
        for x in (230.3,254.):
            for y in (-73.9,-96.3):pin(x,y,12.94)
        roundel(242.35,-85.6,[(9.15,12.6,'Gunmetal'),(9.15,14.22,'Gunmetal'),
            (8.23,15.24,'Lacquer'),(7.66,15.66,'Black'),(7.14,15.54,'Gunmetal'),
            (6.9,16.35,'Black'),(6.31,17.65,'Lacquer'),(5.08,18.9,'Lacquer'),
            (3.57,19.54,'Gunmetal'),(2.13,19.94,'Spun'),(1.4,20.11,'Oxide')],'Spun',28)
    b.normal_update()
    assert all(e.is_contiguous for e in b.edges)
    b.to_mesh(me)
    b.free()
    inspect(me)
    assert preserve<={tuple(v.co)for v in me.vertices}
    return dict(removed=132,added=len(me.vertices)-len(prior)+132,retained=len(prior)-132)
def apply():
    s=bpy.context.scene
    assert bpy.app.background and s['Mac study']=='mac-visual-r33' and s.frame_current==1
    assert YELLOW not in bpy.data.materials
    ring=bpy.data.materials['M_TJ_Study_Honey'].copy()
    ring.name=YELLOW
    p=next(n for n in ring.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    colour=(.519,.548,.097,1.)
    p.inputs['Base Color'].default_value=colour
    p.inputs['Roughness'].default_value=.415
    ring.diffuse_color=colour
    assert not p.inputs['Base Color'].is_linked and p.inputs['Emission Strength'].default_value==0
    def edit(name,fn,*args):
        ob=s.objects[name]
        assert not ob.animation_data and ob.parent==s.objects['TJ • Root']
        return fn(ob,ob.parent.matrix_world.inverted()@ob.matrix_world,*args)
    changed=edit(EDGE,ledges)
    f={k:edit(k,face,k==L)for k in (L,R)}
    bpy.context.view_layer.update()
    return dict(ledge_vertices=changed,faces=f,accent_colour=list(colour),
        uncertainty='Estimated colours and relief. The outboard forms are static and unnamed. No switch or indicator function inferred.')
def validate(a,b):
    delta={}
    for key,v in a.items():
        if not isinstance(v,dict):
            assert v==b[key]
            continue
        assert v.keys()==b[key].keys()
        changed=sorted(k for k,d in v.items()if d!=b[key][k])
        assert changed=={'shapes':sorted([EDGE,L,R]),'slots':[L,R],'uvs':[R+' / Right detail']}.get(key,[]),(key,changed)
        delta[key]=dict(changed=changed,new=[],removed=[])
    return delta
