"""H01. Units in these helpers are local model dimensions, not survey data."""
import bpy
import bmesh
import hashlib
from math import pi, sin, cos, atan2, radians
from mathutils import Vector as V
from pathlib import Path

project = Path.cwd()
master = project/'Tejas-Mk1.blend'
parent_sha = '4ecc6ab7d798943d5d62cf6757e0e5c3bbd5b6f4d576543ca705380c385a9d67'
ev = project/'production/evidence/hardware-h01'
art = project/'production/art/Tejas-Mk1/Hardware'
scratch = project/'.research/hardware-h01'
scene = bpy.context.scene
root = scene.objects['TJ • Root']
prefix = 'H01 • '
edition = prefix+'Surface condition'
uv_name = 'UV_H01'
two_pi = 2*pi

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def key(u,v,d):
    a = radians(6)
    return V((.255*3.413+.745*(3.340+.001*(v*sin(a)-d*cos(a))),
              -.920*.001*u,2.532+.918*(2.462+.001*(v*cos(a)+d*sin(a))-2.531)))

def panel(u,v,d):
    a = radians(11)
    return V((3.422+.001*(v*sin(a)-d*cos(a)),-.001*u,2.38+.001*(v*cos(a)+d*sin(a))))

def model(name):
    return scene.objects['SM_TJ_'+name]

def cut(name, count, batches):
    """Only remove whole, disconnected islands in the pinned source."""
    obj = model(name)
    mesh = obj.data
    assert len(mesh.vertices)==count and mesh.users==1 and not mesh.shape_keys, name
    remove = {i for start,end in batches for i in range(start,end)}
    assert min(remove)>=0 and max(remove)<count
    assert all((a in remove)==(b in remove) for a,b in (e.vertices for e in mesh.edges))
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in remove],context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert len(mesh.vertices)==count-len(remove)
    return obj

def round_outline(points, r, n=10, spans=3):
    """Offsets of a convex CCW polygon. Rounded corners are circular arcs."""
    ang = [atan2(y-b,x-a)-pi/2 for ((a,b),(x,y)) in zip(points,points[1:]+points[:1])]
    pts = []
    for i,(x,y) in enumerate(points):
        a,b = ang[i-1],ang[i]
        t = (b-a) % two_pi
        for j in range(n+1):
            z = a+t*j/n
            pts.append((x+r*cos(z),y+r*sin(z)))
        u,v = points[(i+1)%len(points)]
        for j in range(1,spans):
            pts.append((x+r*cos(b)+(u-x)*j/spans,y+r*sin(b)+(v-y)*j/spans))
    return pts

def rect(w,h,r,n=10,spans=3):
    x,y = w*.5-r,h*.5-r
    assert min(x,y,r)>0
    return round_outline([(-x,-y),(x,-y),(x,y),(-x,y)],r,n,spans)

def disc(radius, n=64, phase=0):
    return [(radius*cos(phase+two_pi*i/n),radius*sin(phase+two_pi*i/n)) for i in range(n)]

def subject(name):
    label=prefix+name
    coll = bpy.data.collections.get(label)
    if coll is None:
        coll = bpy.data.collections.new(label)
        bpy.data.collections['01  •  Tejas Mk1'].children.link(coll)
    return coll

class Part:
    def __init__(self,group,name):
        self.group,self.name=group,name
        self.coords=[]
        self.uv=[]
        self.f=[]
        self.mats=[]
        self.shading=[]
    def pt(self,p,uv=(0.,0.)):
        self.coords.append(p)
        self.uv.append(uv)
        return len(self.coords)-1
    def face(self,indices,mat,smooth=True):
        if mat not in self.mats:
            self.mats.append(mat)
        self.f.append(tuple(indices))
        self.shading.append((self.mats.index(mat),smooth))
    def join(self,bot,top,mat,smooth=True):
        assert len(bot)==len(top)
        for j in range(len(bot)):
            self.face((bot[j-1],bot[j],top[j],top[j-1]),mat,smooth)
    def loft(self,place,levels,uv=lambda x,y:(0.,0.),closed=False):
        """(plan, height, material for interval ending here). CCW as seen from the front."""
        first=last=None
        for path,z,mat in levels:
            loop=[self.pt(place(x,y,z),uv(x,y)) for x,y in path]
            if last is None:
                first=loop
                if not closed:
                    self.face(first[::-1],mat,False)
            else:
                self.join(last,loop,mat)
            last=loop
        if closed:
            self.join(last,first,levels[0][2])
        else:
            self.face(last,levels[-1][2],False)
        return first,last
    def turned(self,place,levels,n=64,closed=False):
        return self.loft(place,[(disc(r,n),z,m)for r,z,m in levels],closed=closed)
    def finish(self):
        # Local coordinates keep the vertex origin near the part, including tiny edges.
        ctr = sum((V(p) for p in self.coords),V((0.,0.,0.)))/len(self.coords)
        name = prefix+self.name
        m = bpy.data.meshes.new(name)
        m.from_pydata([V(p)-ctr for p in self.coords],[],self.f)
        assert not m.validate(verbose=True)
        for mat in self.mats:
            m.materials.append(mat)
        for f,(mat,smooth) in zip(m.polygons,self.shading):
            f.material_index=mat
            f.use_smooth=smooth
        if any(uv!=(0.,0.) for uv in self.uv):
            uvs = m.uv_layers.new(name=uv_name)
            for l in m.loops:
                uvs.data[l.index].uv=self.uv[l.vertex_index]
        m.update()
        o=bpy.data.objects.new(name,m)
        subject(self.group).objects.link(o)
        o.parent=root
        o.location=ctr
        return o

def local(mapping,u,v,rot=0):
    c,s=cos(rot),sin(rot)
    return lambda x,y,z:mapping(u+c*x-s*y,v+s*x+c*y,z)
