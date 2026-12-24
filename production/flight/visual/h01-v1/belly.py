"""Surface artwork over the revised H01 underside. No boolean openings.
Photo 20533, 17478 and the unladen views 08:41 and 10:40 constrain appearance.
New reliefs use the actual closed surfaces. The estimated central web owns the
row and divided patch. Neither touches the neighbouring moving panels.
"""
from math import sin,cos,pi
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import underside
from covers import interp

def swatch(label,base,tone=.5,shine=.1):
    m=bpy.data.materials.new('M_TJ_V1_Lower'+label.title())
    m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    m.diffuse_color=(*base,1)
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=tone
    bs.inputs['Metallic'].default_value=shine
    return m

class Skin:
    def __init__(self,host):
        self.host=host
        m=host.data
        m.calc_loop_triangles()
        # Both the original body mesh and the fixed web use aircraft-space vertices.
        W=bpy.context.scene.objects['TJ • Root'].matrix_world.inverted()@host.matrix_world
        self.tree=BVHTree.FromPolygons([W@v.co for v in m.vertices],[t.vertices[:] for t in m.loop_triangles],all_triangles=True)
    def z(self,x,y):
        q,n,i,r=self.tree.ray_cast((x,y,.9),(0.,0.,1.),1.22)
        if q is None or n.z>-.2:raise ValueError((self.host.name,x,y,q,n))
        return q.z

def outline(x,y,w,h,r=.003,N=3):
    r=min(r,w*.49,h*.49)
    return [(x+sx*(w*.5-r)+r*cos((j+i/N)*pi/2),y+sy*(h*.5-r)+r*sin((j+i/N)*pi/2))
            for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for i in range(N+1)]

def rect(bounds):
    x,y=zip(*bounds)
    return (max(x)+min(x))*.5,(max(y)+min(y))*.5,max(x)-min(x),max(y)-min(y)
def slice_line(poly,axis,value,keep_positive):
    # Clip a convex footprint to one of the skin's short faces.
    new=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        fa=(a[axis]-value)*(1 if keep_positive else -1)
        fb=(b[axis]-value)*(1 if keep_positive else -1)
        if fa>=0:new.append(a)
        if fa*fb<0:
            t=fa/(fa-fb)
            new.append(tuple(x+(y-x)*t for x,y in zip(a,b)))
    return new

class Detail:
    def __init__(self,surface,materials):
        self.s=surface;self.m=materials
        self.p=[];self.faces=[];self.index=[];self.table={}
    def polygon(self,xyz,key):
        if len(xyz)<3:return
        inds=[]
        for x,y,z in xyz:
            k=(round(x,7),round(y,7),round(z,7))
            if k not in self.table:
                self.table[k]=len(self.p)
                self.p.append((x,y,z))
            if self.table[k] not in inds:inds.append(self.table[k])
        if len(inds)<3:return
        self.faces.append(inds)
        self.index.append(key)
    def patch(self,points,paint,dz,step=.045):
        # Split broad marks into following strips. Keep the exposed side below.
        x,y,w,h=rect(points)
        nx=max(1,int(w/step)); ny=max(1,int(h/(step*.61)))
        for j in range(ny):
            lo=y-h/2+h*j/ny;hi=y-h/2+h*(j+1)/ny
            strip=points
            if j:strip=slice_line(strip,1,lo,True)
            if j+1<ny:strip=slice_line(strip,1,hi,False)
            for i in range(nx):
                left=x-w/2+w*i/nx;right=x-w/2+w*(i+1)/nx
                shape=strip
                if i:shape=slice_line(shape,0,left,True)
                if i+1<nx:shape=slice_line(shape,0,right,False)
                self.polygon([(a,b,self.s.z(a,b)-dz)for a,b in reversed(shape)],paint)
    def dot(self,x,y,r,key,dz=.0019):
        self.patch(outline(x,y,2*r,2*r,r,2),key,dz)
    def finish(self,name):
        name='SM_TJ_V1_'+name
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.p,[],self.faces)
        for k in dict.fromkeys(self.index):m.materials.append(self.m[k])
        for p,k in zip(m.polygons,self.index):p.material_index=m.materials.find(self.m[k].name)
        uv=m.uv_layers.new(name='UV_Base')
        for i,l in enumerate(m.loops):
            x,y,z=self.p[l.vertex_index]
            uv.data[i].uv=((x+6.6)/13.2,(y+4.1)/8.2)
        m.update()
        if m.validate():raise ValueError('Invalid surface '+name)
        o=bpy.data.objects.new(name,m);self.s.host.users_collection[0].objects.link(o)
        o.parent=bpy.context.scene.objects['TJ • Root']
        return name,len(self.faces)

def grille(d,side,mark):
    # Build an actual rolled lip, splayed skirt, dark slightly recessed field
    # and fine cell dividers. The exact spacing inside the photo is unresolved.
    u,v,w,h=rect(mark[1][1])
    x=-5.71+u*5.89
    y=side*(.556 if side>0 else .562)
    length=w*5.44; width=h*1.423
    # Local frame tangent to the side of the belly. Looking from below,
    # x goes to the nose, b runs outboard on one side and inboard on the other.
    n=V((.136,.757*side,-.643)).normalized()
    b=V((0,-n.z,n.y)).normalized()
    a=n.cross(b).normalized()
    o=V((x,y,d.s.z(x,y)))
    def p(u,v,t):
        q=o+a*u+b*v
        # Drape the foot, and flatten the lip while retaining the body slope.
        skin=d.s.z(q.x,q.y)
        q.z=skin
        return tuple(q+n*t)
    def band(A,B,key):
        for j in range(len(A)):
            k=(j+1)%len(A)
            d.polygon([A[j],B[j],B[k],A[k]],key)
    def loop(l,w,h,r):
        # Samples along straight lengths prevent long edge chords on the curved skin.
        pts=outline(0,0,l,w,r,3)
        q=[]
        for i,(A,B) in enumerate(zip(pts,pts[1:]+pts[:1])):
            for j in range(7 if abs(A[0]-B[0])>.08 else 4 if abs(A[1]-B[1])>.05 else 1):
                t=j/(7 if abs(A[0]-B[0])>.08 else 4)
                q.append(p(A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,h))
        return q
    # Follow the local tangent even at the wing-side lip.
    A=loop(length+.013,width+.014,-.002,.011)
    for dx,dy,z,key in ((.009,.010,.006,'liner'),(.003,.004,.028,'panel'),(0,0,.032,'lip'),
                          (-.008,-.009,.034,'lip'),(-.018,-.021,.033,'rib'),(-.023,-.026,.021,'liner')):
        B=loop(length+dx,width+dy,z,.009)
        assert len(A)==len(B)
        band(A,B,key);A=B
    # Interior is shadowed even against a bright sky.
    w=width-.025;l=length-.022
    def sheet(u0,u1,v0,v1,h,key,nu=1,nv=1):
        for i in range(nu):
            for j in range(nv):
                corners=[p(u0+(u1-u0)*(i+r)/nu,v0+(v1-v0)*(j+t)/nv,h)
                         for r,t in ((0,1),(1,1),(1,0),(0,0))]
                d.polygon(corners,key)
    sheet(-l/2,l/2,-w/2,w/2,.0208,'well',9,5)
    for i in range(1,9):
        u=-l/2+l*i/9
        sheet(u-.0028,u+.0028,-w/2,w/2,.0252,'rib',1,5)
    for v0 in (-w/6,w/6):
        sheet(-l/2,l/2,v0-.0022,v0+.0022,.0260,'rib',9,1)
    # Slope down to the skin in front of the grille.
    for i in range(6):
        for j in range(4):
            def q(k,m):
                t=k/6
                return p(length/2+.249*t,(m/4-.5)*(width+.008)*(1-.78*t),.019*(1-t)**1.6+.0014)
            d.polygon([q(i,j+1),q(i+1,j+1),q(i+1,j),q(i,j)],'paint')
    return d.finish('FloorGrille_'+('L' if side>0 else 'R'))
def apply():
    s=bpy.context.scene
    m={'paint':bpy.data.materials['M_TJ_DoorPaint'],
       'liner':swatch('liner',(.048,.063,.077),.52,.12),
       'seam':swatch('seam',(.115,.146,.164),.61),
       'panel':swatch('panel',(.143,.179,.214),.527),
       'facet':swatch('facet',(.044,.057,.075),.54),
       'well':swatch('well',(.0057,.009,.014),.67),
       'rib':swatch('rib',(.079,.097,.11),.392,.42),
       'lip':swatch('lip',(.296,.302,.293),.38,.57),
       'amber':swatch('amber',(.496,.288,.058),.5)}
    centre=Skin(s.objects['SM_TJ_V1_CentreSkin'])
    body=Skin(s.objects['SM_TJ_Body'])
    A=Detail(centre,m);B=Detail(body,m)
    art=underside.motifs()
    # Register individual regions against known landmarks, not an absolute scale.
    anchors=[(0,-5.71),(.50,-3.329),(.58,-2.89),(.65,-2.338),(.692,-2.06),
             (.765,-1.475),(.837,-1.028),(.91,-.3525),(1,.174)]
    def convert(name,pts):
        return [(interp(anchors,x),(y-.5)*(1.105 if name=='divided' else 1.56)) for x,y in pts]
    for name,layers in art.items():
        if name.startswith(('grille','optional_forward')):continue
        d=A if name.startswith('slot') or name=='divided' else B
        for layer,(key,pts) in enumerate(layers):
            poly=convert(name,pts)
            if d==A:assert all(-2.375<x<-.38 and abs(y)<.23 for x,y in poly)
            else:assert all(x< -2.429 for x,y in poly)
            if name.startswith('inset'):
                if key=='well':key='liner'
                if key in ('seam','panel'):
                    tx,ty,tw,th=rect(poly)
                    poly=outline(tx,ty,tw*.937,th*.944,.014,4)
            d.patch(poly,key,(.0013 if d==A else .00235)+layer*.00074)
    # A few quiet fastener groups from the two large triangular fields.
    for name in ('inset_upper','inset_lower'):
        x,y,w,h=rect(convert(name,art[name][0][1]))
        for side in (1,-1):
            for i in range(4):
                B.dot(x+w*(i/3-.427)*.9,y+side*(h/2-.013),.0048,'liner',.0032)
    for x in (-1.899,-1.617,-.814):
        for y in (-.156,.161):A.dot(x,y,.007,'seam',.0017)
    for y in (-.155,.152):
        A.dot(-1.713,y,.026,'panel',.0023)
        A.dot(-1.713,y,.013,'rib',.0034)
    # The small irregular group lies ahead of the port door in the source.
    for key,pts in art['optional_forward']:
        shape=convert('optional_forward',pts)
        if all(x>-.30 for x,y in shape):B.patch(shape,key,.00145)
    info=dict([A.finish('LowerSlots'),B.finish('LowerInsets')])
    for side,name in [(-1,'grille_upper'),(1,'grille_lower')]:
        k,n=grille(Detail(body,m),side,art[name]);info[k]=n
    return dict(objects=info,refs=['f20533','f17478','0521','0640'],
                notes='Surface cues and shallow lipped grilles only. Opening depths, decorative dividers, panel ownership and small accents provisional.')
