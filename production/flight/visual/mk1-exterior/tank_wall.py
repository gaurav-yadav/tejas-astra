"""V9 optional tanks. Original side shapes derived visually from the
LA-5025 Jodhpur image, LA-5022 left crop at 01:40, LA-5021 at 14:01 and LA-5017 at Singapore.
The depth, transition to the wing and small folds are provisional. The
same mesh appears on both tanks, in the original optional collection.
"""
import bpy
from math import pi,cos,sin
from mathutils import Vector
from weather import grain

PANEL,RETURN,SHADOW,BRIGHT,PATCH,TRIM=range(6)


def material(k,c,r,metal=.09,weathering=.085):
    name='M_TJ_V9_'+k
    assert name not in bpy.data.materials
    ma=bpy.data.materials.new(name)
    ma.use_nodes=True
    ma.diffuse_color=(*c,1.)
    ma.roughness=r
    ma.metallic=metal
    sh=ma.node_tree.nodes['Principled BSDF']
    for key,v in [('Base Color',ma.diffuse_color),('Roughness',r),('Metallic',metal)]:
        sh.inputs[key].default_value=v
    if weathering:grain(ma,weathering,.068,85.,.000103)
    return ma


def pair(key):
    col=bpy.data.collections['10  |  Tank pair']
    a,b=(col.objects['SM_TJ_'+key+'_'+s] for s in 'LR')
    mesh=a.data
    assert mesh==b.data and mesh.users==2
    for x,sign in [(a,1),(b,-1)]:
        assert x.parent.name=='TJ • Root' and x.matrix_parent_inverse.is_identity
        # Excluded collections keep a stale evaluated matrix until made visible.
        assert x.matrix_basis.to_3x3().is_identity
        assert (x.matrix_basis.translation-Vector((0,sign*1.877,1.17))).length<1e-5
    return mesh


def top(x):
    # Samples of the existing painted surface. Retain the very shallow
    # curve so the slim dark return follows the tank in a low-angle view.
    # Continue that datum behind the last contact as the rear edge lifts.
    stations=[(-3.21,1.494),(-2.18,1.494),(-1.94,1.504),(-1.75,1.510),(-1.40,1.518),
              (-1.20,1.520),(-.8,1.5214),(-.3,1.5221),(0.,1.5222)]
    for (x0,z0),(x1,z1) in zip(stations,stations[1:]):
        if x0<=x<=x1:return z0+(z1-z0)*(x-x0)/(x1-x0)
    raise ValueError(x)


def contour(rear,front,w,rx,fx):
    # Wide faces, an almost flat aft cut and a fuller, rounded leading lip.
    a=[(rear,0.),(rear+.029*rx,-.57*w),(rear+.15*rx,-.873*w),
       (rear+.46*rx,-.978*w),(rear+rx,-w)]
    e=rear+rx;f=front-fx
    a.extend((e+(f-e)*t,-w) for t in (.095,.246,.434,.623,.818))
    a.extend([(f,-w),(front-fx*.584,-.957*w),(front-fx*.289,-.846*w),
              (front-fx*.092,-.641*w),(front-fx*.022,-.353*w),(front,0.)])
    return a+[(x,-y)for x,y in reversed(a[1:-1])]


class Forms:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.uv=[]
    def loft(self,levels,band,flip=False):
        first=len(self.v)
        n=len(levels[0][0])
        h=len(levels)-1
        def face(indices,s,uv):
            self.f.append(tuple(reversed(indices))if flip else tuple(indices))
            self.m.append(s)
            self.uv.append([( .015+.97*u,band+v*.071)for u,v in (reversed(uv)if flip else uv)])
        for j,(ring,slot) in enumerate(levels):
            self.v.extend((x,y,z-1.17)for x,y,z in ring)
            assert len(ring)==n
            if not j:continue
            k=first+(j-1)*n
            for a in range(n):
                i=(a+1)%n
                face([k+a,k+i,k+i+n,k+a+n],slot,
                     [(b/n,.036+.93*c/h)for b,c in ((a,j-1),(a+1,j-1),(a+1,j),(a,j))])
        for z,step in [(0,-1),(h,1)]:
            pts=levels[z][0]
            centre=len(self.v)
            c=sum((Vector(p) for p in pts),Vector())/n
            self.v.append((c.x,c.y,c.z-1.17))
            k=first+z*n
            def end(i):
                return (.228+.498*z/h+.215*cos(2*pi*i/n),1.703+.46*sin(2*pi*i/n))
            for a in range(n):
                b=(a+step)%n
                face([centre,k+a,k+b],levels[z][1],
                     [(.228+.498*z/h,1.703),end(a),end(b)])
    def write(self,mesh,paints):
        for old in mesh.materials:
            if old.users<=1:old.use_fake_user=True
        mesh.clear_geometry()
        mesh.materials.clear()
        mesh.from_pydata(self.v,[],self.f)
        for k in paints:mesh.materials.append(k)
        uv=mesh.uv_layers.new(name='UV_Base',do_init=False)
        for face,i,coords in zip(mesh.polygons,self.m,self.uv,strict=True):
            face.material_index=i
            face.use_smooth=len(coords)==4
            for j,pt in zip(face.loop_indices,coords,strict=True):uv.uv[j].vector=pt
        mesh.update()
        assert not mesh.validate()


def wall(b):
    rings=[]
    # Each level is a ring round the two flanks. At the lowest levels
    # the thin darker edge is tucked into the curved surface of the tank.
    for h,rear,front,w,slot in [
        (-.034,-2.079,-.148,.059,SHADOW),(-.010,-2.114,-.145,.062,SHADOW),
        (.003,-2.234,-.144,.064,SHADOW),(.008,-2.256,-.137,.079,RETURN),
        (.013,-2.280,-.134,.088,BRIGHT),(.019,-2.309,-.129,.091,PANEL),
        (.037,-2.418,-.121,.092,PANEL),(.067,-2.514,-.118,.092,PANEL),
        (.129,-2.658,-.118,.092,PANEL),(.174,-2.752,-.124,.092,PANEL),
        (.205,-2.805,-.138,.092,PANEL),(.229,-2.841,-.159,.092,PANEL),
        (.35,-3.004,-.272,.092,PANEL),(.416,-2.619,-.334,.092,PANEL),
        (.434,-2.525,-.35,.091,RETURN),(.441,-2.493,-.356,.090,RETURN),
        (.458,-2.396,-.369,.093,PANEL),(.492,-2.215,-.387,.097,PANEL),
        (.551,-2.133,-.397,.098,PANEL)]:
        # In the Jodhpur oblique the dark shape continues under the wing
        # aft of the visible contact line. Soften the taper at that end
        # and keep the highest level clear of the fixed V8 cover.
        def soften(x):
            return max(.41,1.-max(0.,-2.145-x)**1.59*.652)
        ring=[(x,y*soften(x),top(x)+h)for x,y in
              contour(rear,front,w,.091+.094*max(0.,-2.16-rear),.116)]
        rings.append((ring,slot))
    b.loft(rings,.009)


def scallop(b,sign):
    # In 0100 a single visibly brighter strip sits above the join. The
    # further shape in projection is outside the fuel tank artwork.
    start,end=-1.369,-.446
    levels=[]
    for dy,dz,slot in [(.087,.012,RETURN),(.098,.029,RETURN),
                       (.112,.033,TRIM),(.119,.031,TRIM),(.122,.026,BRIGHT),
                       (.124,.020,TRIM)]:
        side=[]
        for x,s in contour(start+(dy-.091)*.254,end-(dy-.091)*.81,dz,.127,.198):
            d=dy-.047*max(0.,abs(x+.916)-.243)
            soft=.97-.585*(abs(x+.916)/.474)**5
            z=top(x)+.041+.006*cos((x+.82)*4.13)+s*soft
            side.append((x,sign*d,z))
        levels.append((side,slot))
    b.loft(levels,.213 if sign==1 else .404,flip=sign==1)
    # A smaller raised patch interrupts the rear sloping return.
    rows=[]
    for dy,dz,slot in [(.085,.018,RETURN),(.096,.022,RETURN),(.100,.016,PATCH)]:
        rows.append(([(x,sign*dy,top(x)+.089+s)for x,s in
                      contour(-1.961,-1.819,dz,.027,.028)],slot))
    b.loft(rows,.616 if sign==1 else .809,flip=sign==1)


def apply():
    mesh=pair('TankBlend')
    assert mesh.name=='TankBlend' and len(mesh.vertices)==108
    b=Forms()
    wall(b)
    for sign in (1,-1):scallop(b,sign)
    paints=[material('TankWall',(.188,.235,.270),.447),
            material('TankReturn',(.111,.139,.161),.492),
            material('TankShadow',(.034,.045,.058),.50),
            material('TankEdge',(.292,.345,.368),.368,.23),
            material('BackPatch',(.145,.181,.215),.46),
            material('TankScallop',(.238,.285,.312),.426,.14)]
    b.write(mesh,paints)
    return dict(mesh=mesh.name,users=mesh.users,faces=len(mesh.polygons),
                notes='Retain paired placement. Long side face and short silver rebate estimated from LA-5022, LA-5021, LA-5017 and LA-5025.')
