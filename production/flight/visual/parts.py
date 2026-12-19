"""Small additive, closed parts for the Mac visual copies.
The section primitives are adapted from cockpit/refine.py. No source file
is executed or regenerated. Every new object needs its own unused name.
"""
from math import atan2, cos, sin, pi, hypot
from mathutils import Vector as V
import bpy, bmesh
assert bpy.app.background
s=bpy.context.scene
root=s.objects['TJ • Root']

def srgb(h):
    def val(p):
        f=int(p,16)/255
        return f/12.92 if f<=.04045 else ((f+.055)/1.055)**2.4
    return (*(val(h[i:i+2]) for i in (0,2,4)),1)
mats={m.name[11:]:m for m in bpy.data.materials if m.name.startswith('M_TJ_Study_')}
def finish(name,h,rough=.48,metal=.0):
    assert name not in mats
    m=bpy.data.materials.new('M_TJ_Study_'+name);mats[name]=m
    m.diffuse_color=srgb(h)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    return m
class Part:
    def __init__(self,name,group,bevel=.001,space=None):
        self.name=name;self.group=group;self.b=bevel;self.space=space;self.v=[];self.f=[];self.mat=[]
    def place(self,p):return self.space(*p) if self.space else V(p)
    def rows(self,rows,material):
        n=len(rows[0]);start=len(self.v)
        assert all(len(r)==n for r in rows)
        for row in rows:self.v.extend(self.place(p) for p in row)
        faces=[tuple(range(start,start+n))[::-1],tuple(range(len(self.v)-n,len(self.v)))]
        for j in range(len(rows)-1):
            for i in range(n):
                a=start+j*n+i;b=start+j*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
        self.f.extend(faces);self.mat.extend([material]*len(faces))
    def prism(self,outline,w1,w2,material):
        self.rows([[(x,y,z) for x,y in outline] for z in (w1,w2)],material)
    def box(self,x,y,z,w,h,d,material,ch=0,rot=0):
        a=w/2;b=h/2
        outline=[(-a,-b),(a,-b),(a,b),(-a,b)]
        if ch:
            t=min(ch,a*.92,b*.92)
            outline=[(-a+t,-b),(a-t,-b),(a,-b+t),(a,b-t),(a-t,b),(-a+t,b),(-a,b-t),(-a,-b+t)]
        self.prism([(x+u*cos(rot)-v*sin(rot),y+v*cos(rot)+u*sin(rot)) for u,v in outline],z-d/2,z+d/2,material)
    def cyl(self,x,y,z,r,d,material,n=12,top=None):
        self.rows([[(x+rr*cos(i*2*pi/n),y+rr*sin(i*2*pi/n),zz)for i in range(n)]for rr,zz in ((r,z-d/2),(top or r,z+d/2))],material)
    def loft(self,sections,material,n=12):
        self.rows([[(x+rx*cos(i*2*pi/n),y+ry*sin(i*2*pi/n),z)for i in range(n)]for x,y,z,rx,ry in sections],material)

    def rod(self,a,b,r,material,sides=12,tip=None):
        a,b=V(a),V(b)
        tangent=(b-a).normalized()
        u=tangent.orthogonal().normalized()
        v=tangent.cross(u).normalized()
        self.rows([[c+rad*(u*cos(i*2*pi/sides)+v*sin(i*2*pi/sides)) for i in range(sides)]
                   for c,rad in [(a,r),(b,tip or r)]],material)
    def bar(self,a,b,w,z,d,material):
        # Rectangular rail within the outline plane.
        dx,dy=b[0]-a[0],b[1]-a[1]
        self.box((a[0]+b[0])/2,(a[1]+b[1])/2,z,hypot(dx,dy),w,d,
                 material,min(w*.22,.002),atan2(dy,dx))
    def ring(self,x,y,z,r,inside,depth,material,n=16):
        start=len(self.v)
        for rr,zz in [(r,z-depth*.5),(r,z+depth*.5),(inside,z+depth*.5),(inside,z-depth*.5)]:
            for i in range(n):
                self.v.append(self.place((x+rr*cos(i*2*pi/n),y+rr*sin(i*2*pi/n),zz)))
        for j in range(4):
            for i in range(n):
                ix=(i+1)%n
                self.f.append(tuple(start+a*n+b for a,b in [(j,i),(j,ix),((j+1)%4,ix),((j+1)%4,i)]))
                self.mat.append(material)
    def finish(self, parent=None):
        name='SM_TJ_In_'+self.name
        assert name not in s.objects, name
        me=bpy.data.meshes.new('Interior · '+self.name)
        pivot=V(tuple((min(v[i] for v in self.v)+max(v[i] for v in self.v))/2 for i in range(3)))
        me.from_pydata([v-pivot for v in self.v],[],self.f)
        keys=list(dict.fromkeys(self.mat))
        for k in keys:me.materials.append(mats[k])
        for f,m in zip(me.polygons,self.mat):f.material_index=keys.index(m)
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(edge.is_manifold for edge in bm.edges) and all(f.calc_area()>1.e-10 for f in bm.faces),name
        bm.to_mesh(me);bm.free();me.update()
        o=bpy.data.objects.new(name,me);self.group.objects.link(o);o.parent=root;o.location=pivot
        if parent is not None:
            o.parent=parent
            o.matrix_parent_inverse=parent.matrix_world.inverted()@root.matrix_world
        if self.b:
            b=o.modifiers.new('Soft edge','BEVEL');b.width=self.b;b.segments=2;b.harden_normals=True
            b.limit_method='ANGLE';b.angle_limit=.49
            n=o.modifiers.new('Broad faces','WEIGHTED_NORMAL');n.keep_sharp=True;n.weight=45
        return o
