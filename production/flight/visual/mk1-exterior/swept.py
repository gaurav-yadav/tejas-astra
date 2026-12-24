"""V16 fixed visual strips • front outline and six rolled skins on the V15 mesh.

In plan the short inboard break points aft. The others obliquely cross
the lip. Follow the quiet 0771 / Aero India pose, allowing for the
deeper shadow in the two Ministry banks. The lengths here are coordinates
in an art model. There is no actuation, aero section or physical fit.
"""
import bpy,bmesh
from math import sqrt,atan2,cos,sin
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
from cutline import get,clamp,lerp
from upper_field import ATLAS

ID='UV_V16_Band'
# Corners estimated in the existing game mesh from top views.
# First member at the rolled edge. The return below is narrower.
FRONT=((.785,1.640),(-1.059,2.573),(-2.374,3.304),(-3.318,3.881))
BACK=((.210,1.614),(-1.174,2.363),(-2.460,3.073),(-3.458,3.707))
RINGS=range(213,394,15)
END=1.355
TRACK=(0.,.009,.038,.102,.216,.411,.63,.84,.962,.990,1.,1.010,1.041,END)
STOP=(.0,.0021,.0064,.032,.174,.337,.50,.667,.84,.968,.9936,.9979)
SPAN=(-.029,-.012,-.004)+tuple(i+v for i in range(3)for v in STOP)+(3.,3.003,3.009,3.015)

def smooth(x):
    u=clamp(x)
    return u*u*(3.-2.*u)

def pair(pts,s):
    k=max(0,min(2,int(s)))
    return V(pts[k]).lerp(V(pts[k+1]),s-k)

def span_row(s):
    """The front ends of the three panels are very slightly staggered."""
    p=pair(FRONT,s)
    u=s-int(s)
    scallop=smooth((s-.93)/.05)*(1.-smooth((s-2.94)/.06))
    p.x+=.009*(.5-u)*scallop*smooth(min(u,1.-u)/.021)
    return p

def patch(s,t,up):
    a=span_row(s)
    b=pair(BACK,s)
    if not up:b=a.lerp(b,.495)
    f=t-.79*max(0.,t-1.047)*smooth((s-2.38)/.58)
    return a.lerp(b,f)

def assess(p,y):
    i=next((k for k in range(len(p)-1) if p[k+1]>=y),len(p)-2)
    return i,clamp((y-p[i])/(p[i+1]-p[i]))

def cubic(k,v,d):
    # Monotone scalar interpolation. In particular avoid overshooting
    # the sampled bright corner of the existing tip.
    i,x=assess(k,d)
    def slope(i):
        return (v[i+1]-v[i])/(k[i+1]-k[i])
    def tangent(i):
        if i==0:return slope(0)
        if i==len(k)-1:return slope(i-1)
        l,r=slope(i-1),slope(i)
        return 0. if l*r<=0 else 2.*l*r/(l+r)
    a=v[i];b=v[i+1]
    h=k[i+1]-k[i]
    return lerp(a,b,smooth(x))+x*(1.-x)*h*((1.-x)*tangent(i)-x*tangent(i+1))

class Skin:
    def __init__(self,bm,sign):
        self.bm=bm
        self.sign=sign
        self.uv={k:bm.loops.layers.uv[k] for k in bm.loops.layers.uv.keys()}
        assert len(self.uv)==7
        self.layer=bm.loops.layers.uv.new(ID)
        for f in bm.faces:
            for loop in f.loops:loop[self.layer].uv=(.006,.5)
        bm.verts.ensure_lookup_table()
        self.edge={}
        self.rings={}
        self.maps={}
        # Save the old profiles and base maps before removing the strip.
        for up,indices in ((True,[0,1,2,3,4]),(False,[0,14,13,12,11])):
            self.rings[up]=[[bm.verts[j+i] for i in indices] for j in RINGS]
            self.maps[up]={}
            for ring in self.rings[up]:
                for a in ring:
                    good=next(q for q in a.link_loops if q.face.material_index==0 and
                              (q[self.uv['UV_Wings']].uv.y>.5)==up)
                    self.maps[up][a.index]=[good[self.uv[k]].uv.copy()for k in ('UV_Base','UV_Wings')]
        self.old={up:[[a.co.copy()for a in row] for row in rows] for up,rows in self.rings.items()}
        self.y=[abs(q[0].y)for q in self.old[True]]
        self.old_uv={up:[[self.maps[up][v.index]for v in row]for row in rows] for up,rows in self.rings.items()}
        remove=[bm.verts[j+i]for j in RINGS[1:-1]for i in (0,1,2,3,12,13,14)]
        bmesh.ops.delete(bm,geom=remove,context='VERTS')
        self.xyz={}
        self.new=0
        self.gutter=0
        self.cover=[0,0,0]
        self.widths=(.217,.211,.196)
        self.names=[]
        for s in (.556,1.486,2.473):
            p=patch(s,.515,True)
            v=patch(s-.070,.515,True)-patch(s+.070,.515,True)
            self.names.append((p,atan2(v.y,v.x)))

    def shape(self,s,t,up):
        x,y=patch(s,t,up)
        pts=self.old[up]
        i,f=assess(self.y,y)
        cross=[a.lerp(b,f)for a,b in zip(pts[i],pts[i+1])]
        xo=span_row(s)
        i0,f0=assess(self.y,xo.y)
        delta=xo.x-lerp(pts[i0][0].x,pts[i0+1][0].x,f0)
        d=cross[0].x-x+delta*(1.-smooth(t))
        assert d>=-.00001,(s,t,up,d)
        z=cubic([sqrt(max(0.,cross[0].x-p.x))for p in cross],[p.z for p in cross],sqrt(max(0,d)))
        # The transverse cuts roll around the front. Keep the deep
        # inboard break short, then blend into a shallow rear groove.
        gap=abs(s-round(s))
        bevel=(1.-smooth(gap/(.013 if s<.1 else .0064)))*(1.-smooth((t-1.01)/.04))
        depth=.0043 if s>.1 else .0080
        x-=bevel*depth*(.53 if s>.1 else .88)*(1.-smooth(t/.37))
        z-=.0084*(1.-smooth(t/.95))*smooth(s/.018)*(1.-smooth((s-2.87)/.111))
        fall=.0043*(1.-smooth(abs(t-1.)/.023))
        z-=(1. if up else -1.)*(depth*bevel*smooth(t/.093)*(1.-smooth((t-.915)/.119))+fall)
        return V((x,self.sign*y,z))

    def old_coords(self,p,up):
        # Transfer the two pre-existing broad paint maps through the
        # same local interval on each side of the old cross section.
        i,f=assess(self.y,abs(p.y))
        v=self.old[up]
        xs=[-lerp(a.x,b.x,f) for a,b in zip(v[i],v[i+1])]
        j,t=assess(xs,-p.x)
        buf=self.old_uv[up]
        def item(q):
            a,b=buf[i],buf[i+1]
            return a[j][q].lerp(b[j][q],f).lerp(a[j+1][q].lerp(b[j+1][q],f),t)
        base,wide=(item(q) for q in (0,1))
        # Extend the horizontal map across any small change of outline.
        wide.x+=(p.x+lerp(xs[j],xs[j+1],t))/8.46
        return base,wide

    def face(self,vs,up,inside):
        q=self.bm.faces.new(vs)
        q.smooth=True
        q.material_index=0
        self.new+=1
        q.normal_update()
        if (q.normal.z>0)!=up:q.normal_flip()
        x0,y0,w,h=ATLAS
        if inside and up:
            k=min(2,int(sum(self.xyz[v][0]for v in vs)/len(vs)))
            origin,angle=self.names[k]
            tx=V((cos(angle),sin(angle)))
            ty=V((-sin(angle),cos(angle)))
            test=[]
        for loop in q.loops:
            v=loop.vert
            p=v.co
            y=abs(p.y)
            base,wide=self.old_coords(p,up)
            def uv(key,value):loop[self.uv[key]].uv=value
            uv('UV_Base',base)
            uv('UV_Wings',wide)
            uv('UV_V7_Registration',((p.x-.308+5.56)/8.46,wide.y))
            a,b=(p.x-x0)/w,(y-y0)/h
            uv('UV_V15_Detail',(a,1.-b) if up else (.003,.997))
            uv('UV_V15_Field',(a,1.-(b+(self.sign<0))/2.) if up else (.003,.997))
            uv('UV_V1_WingPrintB',(-1.,-1.))
            if inside and up:
                d=V((p.x,y))-origin
                label=(.5+self.sign*d.dot(tx)/self.widths[k],.5+d.dot(ty)/.067)
                test.append(label)
            else:label=(-1.,-1.)
            uv('UV_V1_WingPrintA',label)
            if inside:
                s,t=self.xyz[v]
                loop[self.layer].uv=(.05+.30*s,.5+.334*t*(1. if up else -1.))
            else:
                loop[self.layer].uv=(.006,.5)
                self.gutter+=1
        if inside and up and all(min(a)<1 and max(a)>0 for a in zip(*test)):
            self.cover[k]+=1

    def tip(self,rows,panel,up):
        """Carry the highlights toward the old light bed in short rows.

        Triangulating the entire corner in plan cuts straight across
        the roll and leaves a dark facet below each lamp.
        """
        ring=rows[-1]
        start=panel[-1][:7]
        path=[start]
        if up:self.tip_points=[]
        for j,t in enumerate((.213,.575,.835)):
            row=[]
            for i,v in enumerate(start):
                end=ring[i//2].co
                if i%2:end=end.lerp(ring[1+i//2].co,(.326,.421,.480)[i//2])
                pos=v.co.lerp(end,t)
                if not up and i==0:
                    point=self.tip_points[j]
                else:
                    point=self.bm.verts.new(pos)
                    if not i:self.tip_points.append(point)
                row.append(point)
            path.append(row)
        for a,b in zip(path,path[1:]):
            for j in range(6):
                self.face([a[j],b[j],b[j+1],a[j+1]],up,False)
        tail=path[-1]
        for k in range(3):
            i=2*k
            a,b,c=tail[i:i+3]
            self.face([a,ring[k],b],up,False)
            self.face([b,ring[k],ring[k+1]],up,False)
            self.face([b,ring[k+1],c],up,False)
        return [r[-1]for r in path[::-1]]

    def bridge(self,perimeter,up):
        # Triangulate only the narrow fixed surround. The four paths
        # include every vertex shared with the untouched portion.
        coords=[V((a.co.x,a.co.y))for a in perimeter]
        args=delaunay_2d_cdt(coords,[],[list(range(len(coords)))],1,.0000005)
        verts,edges,tris,origin,_,_=args
        assert len(coords)==len(verts) and len(tris)==len(coords)-2,(len(coords),len(verts),len(tris))
        for tri in tris:
            self.face([perimeter[origin[i][0]] for i in tri],up,False)

    def make(self):
        grid={}
        for up in (True,False):
            grid[up]=[]
            for j,s in enumerate(SPAN):
                row=[]
                for t in TRACK:
                    if not up and t==0:
                        q=grid[True][j][0]
                    else:
                        p=self.shape(s,t,up)
                        q=self.bm.verts.new(p)
                        self.xyz[q]=(s,t)
                    row.append(q)
                grid[up].append(row)
            for left,right in zip(grid[up],grid[up][1:]):
                for a,b,c,d in zip(left,right,right[1:],left[1:]):
                    self.face([a,b,c,d],up,True)
            rows=self.rings[up];panel=grid[up]
            perimeter=rows[0]+[v[-1]for v in rows[1:-1]]+rows[-1][4:2:-1]
            perimeter+=self.tip(rows,panel,up)+panel[-1][7:]+[a[-1]for a in panel[-2:0:-1]]+panel[0][::-1]
            self.bridge(perimeter,up)
            self.edge['LeadingJoint1' if up else 'LeadingJoint15']=[
                a[TRACK.index(1.)].co.copy()for s,a in zip(SPAN,panel)if 0.<=s<=3.]
        for k,i in [('LeadingBreak16',1.),('LeadingBreak24',2.)]:
            a=SPAN.index(i);idx=TRACK.index(1.)
            self.edge[k]=[v.co.copy() for v in grid[False][a][idx:0:-1]+grid[True][a][:idx+1]]
        bm=self.bm
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.normal_update()
        assert all(e.is_manifold for e in bm.edges)
        assert all(n>=2 for n in self.cover),self.cover

def side(s):
    wing=get('Wing_'+s)
    mesh=wing.data
    assert mesh.users==1 and len(mesh.vertices)==(691 if s=='L' else 692)
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        skin=Skin(bm,1 if s=='L' else -1)
        skin.make()
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    assert not mesh.validate() and len(mesh.uv_layers)==8
    assert mesh.uv_layers.active.name=='UV_Base'
    for label,centres in skin.edge.items():
        obj=get(label+'_'+s)
        assert obj.matrix_basis.is_identity and obj.matrix_parent_inverse.is_identity
        cv=obj.data
        assert cv.users==1 and len(cv.splines)==1
        joint=label.startswith('LeadingJoint')
        cv.bevel_depth=.00165 if joint else .0021
        cv.bevel_resolution=1
        cv.use_fill_caps=True
        cv.splines.clear()
        strip=cv.splines.new('POLY')
        strip.points.add(len(centres)-1)
        for i,(point,p) in enumerate(zip(strip.points,centres)):
            point.co=(*p,1.)
            point.radius=.33 if i in (0,len(centres)-1)else 1.
    return dict(added_faces=skin.new,guard=skin.gutter,label_faces=skin.cover,
                centres=[tuple(a)for a,_ in skin.names])

def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    return {s:side(s) for s in 'LR'}
