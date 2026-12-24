"""Local Mk1 markings in root space. Supersede six small areas of the H01
common side printing. The original packed graphics and identity stay intact.
Positions, colours and faint strokes are visual estimates, not a stencil sheet.
"""
import bpy
import math
from mathutils import Vector


def clear_patches(host):
    # Keep the R04 plate, existing colour and weathering. Gate the original
    # ink at the old symbol locations, upstream of the wear composite.
    mat=host.material_slots[0].material
    assert mat.name=='H01 • Airframe  /  panel under sill'
    tree=mat.node_tree
    plate=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name=='TJ • V04 • Fuselage')
    alpha=plate.outputs['Alpha']
    assert len(alpha.links)==1
    dest=alpha.links[0].to_socket
    x0=plate.location.x
    y0=min(n.location.y for n in tree.nodes)-540
    link=tree.links.new
    def add(kind,x,y):
        n=tree.nodes.new(kind)
        n.location=(x0+x,y0+y)
        return n
    uv=add('ShaderNodeTexCoord',-2040,0)
    planar=add('ShaderNodeVectorMath',-1800,0)
    planar.operation='MULTIPLY'
    planar.inputs[1].default_value=(1,0,1)
    link(uv.outputs['Object'],planar.inputs[0])
    # Frame 0046 shows the short lower arch. The old three hooked marks
    # further forward and their mirrored counterparts have weak support.
    windows=[('Sill symbol',2.035,2.314,.108),('Rear diamond',-5.514,2.221,.144),
             ('Grille diamond',1.294,2.383,.127),
             ('Forward',4.2585,1.987,.038),('Middle',4.2525,1.671,.038),('Lower',4.0795,1.581,.038)]
    for i,(label,x,z,r) in enumerate(windows):
        distance=add('ShaderNodeVectorMath',-1550,-235*i)
        distance.operation='DISTANCE'
        distance.label=label
        link(planar.outputs[0],distance.inputs[0])
        distance.inputs[1].default_value=(x,0,z)
        outside=add('ShaderNodeMath',-1330,-235*i)
        outside.operation='GREATER_THAN'
        link(distance.outputs[1],outside.inputs[0])
        outside.inputs[1].default_value=r
        mul=add('ShaderNodeMath',-1060+215*i,-235*i)
        mul.operation='MULTIPLY'
        link(alpha,mul.inputs[0])
        link(outside.outputs[0],mul.inputs[1])
        alpha=mul.outputs[0]
    link(alpha,dest)
    return mat.name


class Print:
    def __init__(self,host,side):
        self.host=host
        self.o=host.evaluated_get(bpy.context.evaluated_depsgraph_get())
        self.side=side
        self.shift=0.
        self.xyz=[]
        self.faces=[]
        self.ink=[]
    def point(self,p):
        x,z=p
        x+=self.shift
        hit,v,n,_=self.o.ray_cast(Vector((x,self.side*2.,z)),Vector((0.,-self.side,0.)))
        if not hit or n.y*self.side<.12:raise ValueError((self.host.name,x,z,n[:]))
        self.xyz.append((x,v.y+self.side*.00048,z))
        return len(self.xyz)-1
    def face(self,poly,paint):
        self.faces.append(poly[::-1] if self.side>0 else poly)
        self.ink.append(paint)
    def stroke(self,pts,width,paint=0):
        samples=[]
        for a,b in zip(pts,pts[1:]):
            a,b=Vector(a),Vector(b)
            steps=math.ceil((b-a).length/.006)
            samples.extend(a.lerp(b,j/steps) for j in range(steps))
        samples.append(Vector(pts[-1]))
        for i,p in enumerate(samples):
            u=(p-samples[max(i-1,0)]).normalized()
            v=(samples[min(i+1,len(samples)-1)]-p).normalized()
            d=(u+v).normalized()
            t=Vector((-d.y,d.x))*(.5*width/max(.42,d.dot(v if i==0 else u)))
            l=self.point(p+t)
            r=self.point(p-t)
            if i:self.face([prev_l,prev_r,r,l],paint)
            prev_l,prev_r=l,r
    def dot(self,x,z,r,paint=0):
        centre=self.point((x,z))
        border=[self.point((x+r*math.cos(t*math.tau/10),z+r*math.sin(t*math.tau/10))) for t in range(10)]
        for i in range(10):self.face([centre,border[i-1],border[i]],paint)
    def make(self,name,inks):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.xyz,[],self.faces)
        for i in sorted(set(self.ink)):mesh.materials.append(inks[i])
        for poly,key in zip(mesh.polygons,self.ink,strict=True):
            poly.material_index=mesh.materials.find(inks[key].name)
            poly.use_smooth=True
        mesh.update()
        assert not mesh.validate()
        o=bpy.data.objects.new(name,mesh)
        self.host.users_collection[0].objects.link(o)
        o.parent=self.host.parent
        return name


def shoulder(d):
    # AW 0280. Three kinked rays above an interrupted arch.
    d.stroke([(1.934,2.254),(2.125,2.254),(2.125,2.273),(2.117,2.292),(2.102,2.302),
              (2.082,2.305),(2.046,2.299),(2.004,2.287),(1.962,2.269),(1.936,2.254)],.0077)
    d.stroke([(2.016,2.255),(2.012,2.290)],.006)
    d.stroke([(2.078,2.255),(2.088,2.303)],.0065)
    for ray in [[(1.985,2.302),(1.967,2.348),(1.955,2.333),(1.938,2.38)],
                [(2.055,2.316),(2.062,2.36),(2.044,2.352),(2.056,2.4)],
                [(2.103,2.317),(2.131,2.36),(2.136,2.344),(2.173,2.393)]]:
        ray=[(x-.015,z-.009) for x,z in ray]
        d.stroke(ray,.0063)
        d.dot(*ray[-1],.0068)


def diamond(d,x,z):
    # AW 0104, 0277 and f06769. Segmented perimeter and short strokes.
    ring=[(-.134,0),(0,.096),(.134,0),(0,-.096),(-.134,0)]
    for a,b in zip(ring,ring[1:]):
        a,b=Vector(a),Vector(b)
        for i in range(3):
            d.stroke([Vector((x,z))+a.lerp(b,k) for k in (i/3,(i+.76)/3)],.009)
    for a,b in [((-.011,.023),(-.092,.004)),((-.010,-.002),(-.077,-.025)),
                ((-.008,-.026),(-.044,-.051)),((.088,.022),(.033,.002))]:
        a=Vector(a)+Vector((x,z))
        b=Vector(b)+Vector((x,z))
        u=(a-b).normalized()
        n=Vector((-u.y,u.x))
        d.stroke([a,b],.0086)
        d.stroke([b+.014*u+.009*n,b,b+.014*u-.009*n],.006)
    d.stroke([(x-.054,z+.036),(x+.033,z+.036)],.005,2)


def apply():
    s=bpy.context.scene
    body=s.objects['SM_TJ_Body']
    cap=s.objects['SM_TJ_FinBase']
    assert s.frame_current==1 and body.parent==cap.parent==s.objects['TJ • Root']
    gate=clear_patches(body)
    red=bpy.data.materials.new('M_TJ_V1_WarningRed')
    red.use_nodes=True
    red.diffuse_color=(.49,.018,.061,1.)
    bs=red.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=red.diffuse_color
    bs.inputs['Roughness'].default_value=.58
    inks=[red,bpy.data.materials['M_TJ_V1_CheekTick'],bpy.data.materials['M_TJ_V1_ChinWitness']]
    bpy.context.view_layer.update()
    names=[]
    for side,sign in [('L',1),('R',-1)]:
        p=Print(body,sign)
        p.shift=-.052  # Leave clean skin between the tallest ray and the rear bow.
        shoulder(p)
        p.shift=0.
        diamond(p,-5.514,2.221)
        diamond(p,1.294,2.383)
        # Only the lower port mark is clear enough in 0046. No text.
        if sign>0:
            p.stroke([(4.154,1.625),(4.145,1.677),(4.196,1.677),(4.205,1.625)],.011,1)
            p.stroke([(4.52,1.916),(4.505,1.919),(4.486,1.912),(4.474,1.914)],.007,1)
        names.append(p.make('SM_TJ_V1_Service_'+side,inks))
        q=Print(cap,sign)
        # Open ochre arc at the rear housing. It appears on opposite sides
        # in f06769 and 0104. The exact register varies by aircraft.
        q.stroke([(-5.813,2.598),(-5.813,2.58),(-5.81,2.573),(-5.802,2.57),
                  (-5.795,2.573),(-5.791,2.58),(-5.791,2.598)],.0047,1)
        for x in (-5.84,-5.764):
            for z in (2.555,2.595,2.624):q.dot(x,z,.0038,2)
        names.append(q.make('SM_TJ_V1_HousingInk_'+side,inks))
    return dict(objects=names,mask=gate,refs=['0046','0104','0277','0280','f06769'],
                limits='Shared visual vocabulary across the fictional pair of sides. Projected paint, no text reconstruction.')
