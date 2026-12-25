"""V38 · stepped paired panels underneath the fixed rear fuselage.

The basic silhouette and asymmetry are observed in f20530/33/35 and
f17478. The facets and interrupted lip approximate those changing tones
as shallow surface relief. None of these coordinates describe a mechanism.
"""
from math import cos,sin,pi,hypot,ceil
import bpy,bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt,barycentric_transform
from cutline import get
from coating import texture,layer


def loop(values):
    return zip(values,values[1:]+values[:1])


def within(x,y,points):
    count=0
    for (a,b),(c,d) in loop(points):
        if (b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b):count+=1
    return bool(count%2)


def rectangle(x,y,w,h):
    return [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]


def trim(corners,radius):
    result=[]
    for i,(x,y)in enumerate(corners):
        q=V((x,y))
        a=(V(corners[i-1])-q).normalized()*radius
        b=(V(corners[(i+1)%len(corners)])-q).normalized()*radius
        result.extend([tuple(q+a),tuple(q+.25*(a+b)),tuple(q+b)])
    return result


def shape(x0,x1,y0,y1,step,d):
    a,b,t,l=x0+d,x1-d,y0+d,y1-d
    points=[(a+(.080 if step else 0),t),(b,t),(b,l),(a,l)]
    if step:points.extend([(a,t+.092),(a+.080,t+.092)])
    return trim(points,max(.0028,.0092-d))


# Original material numbers on the inherited V2 object.
SKIN,EDGE,JOINT,SLATE,RETURN,THROAT,OCHRE=range(7)


class Raised:
    def __init__(self):
        body=get('Body')
        assert body.matrix_local.is_identity
        self.host=body.data
        self.host.calc_loop_triangles()
        self.surface=BVHTree.FromPolygons([v.co for v in self.host.vertices],
                                         [p.vertices[:]for p in self.host.loop_triangles],all_triangles=True)
        self.normal=[]
        self.points=[]
        self.faces=[]
        self.used=[]
        self.anchors=[]
    def vertex(self,x,y,h):
        v,n,idx,dist=self.surface.ray_cast((x,y,.85),(0.,0.,1.),1.)
        assert v is not None and n.z<-.40 and -3.1<x<-2.422,(x,y,h)
        t=self.host.loop_triangles[idx]
        self.normal.append(barycentric_transform(v,*[self.host.vertices[i].co for i in t.vertices],
                           *[self.host.corner_normals[j].vector for j in t.loops]).normalized())
        self.points.append((x,y,v.z-h))
        return len(self.points)-1
    def face(self,v,material,smooth=False):
        self.faces.append(tuple(v))
        self.used.append((material,smooth))
    def relief(self,contours,h,materials,foot=-.0014):
        # Interior layers over the panel, closed with a tiny overlap below.
        assert len(contours)==len(h)==len(materials)
        rings=[[self.vertex(*p,z)for p in r]for r,z in zip(contours+[contours[0]],h+[foot])]
        self.face(rings[-1],JOINT)
        for a,b,slot in zip([rings[-1]]+rings[:-2],rings[:-1],[JOINT]+materials[:-1]):
            assert len(a)==len(b)
            for j in range(len(a)):
                self.face([a[j-1],a[j],b[j],b[j-1]],slot)
        self.face(rings[-2],materials[-1])
    def fleck(self,x,y,r,tone,knob=False):
        def circle(f):
            return [(x+r*f*cos(i*pi/8),y+r*f*sin(i*pi/8))for i in range(16)]
        if knob:
            # A short dark stroke crosses the amber point in f20529–33.
            # Two low faces share their metal surround with the dark centre.
            def paired(scale,height):
                ring=[]
                for j in range(24):
                    a=.226+(pi-.452)*(j%12)/11+(pi if j>=12 else 0.)
                    ring.append(self.vertex(x+r*scale*cos(a),y+r*scale*sin(a),height))
                return ring
            a=paired(1.,.0032)
            self.face(a,JOINT)
            for factor,h,slot in [(1.,.00434,JOINT),(.89,.0061,EDGE),(.81,.0081,JOINT),
                                  (.74,.0136,OCHRE),(.58,.0144,OCHRE)]:
                b=paired(factor,h)
                for j in range(len(a)):
                    tone=THROAT if slot==OCHRE and j in (0,12) else slot
                    self.face([a[j-1],a[j],b[j],b[j-1]],tone)
                a=b
            self.face(a[:12],OCHRE)
            self.face(a[12:],OCHRE)
            self.face([a[0],a[11],a[12],a[23]],THROAT)
        else:
            self.relief([circle(k)for k in (1.,.77,.62)],
                        [.00425,.00495,.00489],[JOINT,EDGE,tone],.0031)
    def bracket(self,sign):
        # Two unequal narrow U marks beside the dark line. Viewed
        # obliquely, the outer edge is foreshortened on the curved skin.
        def path(d):
            u,v=-2.504+d,-2.431-d
            a,b=.579+d,.668-d
            w=.014-2*d
            outline=[(u,a),(u,b),(v,b),(v,a),(v-w,a),(v-w,b-w),(u+w,b-w),(u+w,a)]
            return [(x,sign*y)for x,y in outline]
        self.relief([path(0.),path(.002)], [.0011,.0025],[JOINT,OCHRE])
    def panel(self,top):
        # Map a few concentric strokes and a folded triangular field to
        # the actual lower contour. The backing disappears into the body.
        x0,x1,y0,y1=(-3.034,-2.534,-.493,-.142) if top else (-3.022,-2.546,-.048,.201)
        outer=shape(x0,x1,y0,y1,top,0.)
        folds=[(-2.951,-.287,.246,.054)] if top else [(-2.954,.076,.245,.054)]
        if top:folds.append((-2.804,-.373,.098,.024))
        v2=[];H=[];edges=[];features=[];outlines=[]
        def line(samples,close=True,gap=.034):
            indices=[]
            coords=[]
            seq=list(loop(samples)) if close else list(zip(samples,samples[1:]))
            for (a,b,h1),(c,d,h2)in seq:
                n=max(1,ceil(hypot(c-a,d-b)/gap))
                for k in range(n):
                    t=k/n
                    x=a+(c-a)*t
                    y=b+(d-b)*t
                    indices.append(len(v2));v2.append(V((x,y)))
                    coords.append((x,y));H.append(h1+(h2-h1)*t)
            if close:edges.extend(loop(indices))
            else:
                x,y,z=samples[-1];indices.append(len(v2));v2.append(V((x,y)));H.append(z)
                edges.extend(zip(indices,indices[1:]))
            return coords
        for d,h in [(0.,.00092),(.00158,.00144),(.00406,.00396),(.0073,.00417)]:
            outlines.append(line([(x,y,h)for x,y in shape(x0,x1,y0,y1,top,d)],gap=.019 if d<.002 else .029))
        for x,y,length,r in folds:
            # The taper is split into a dark upper facet and a quieter
            # lower face with a short break at its root.
            def edge(k):
                a=x+k
                b=x+length-k*2
                hh=r-k
                return [(a,y-hh),(a+(b-a)*.33,y-.665*hh),(b,y+.10*r-.0016),
                        (b,y+.10*r+.0016),(a+(b-a)*.33,y+.76*hh),(a,y+hh)]
            ridge=edge(0.)
            q=line([(a,b,.0044)for a,b in ridge],gap=.017)
            inner=edge(.004 if length>.12 else .0029)
            tip=line([(a,b,.00396)for a,b in inner],gap=.0165)
            line([(inner[0][0]+.002,y,.00132),(x+.27*length,y+.027*r,.00165),
                  (x+.60*length,y+.060*r,.00267),(inner[2][0]-.0035,y+.097*r,.00382)],
                 False,gap=.014)
            features.append((q,tip,x,y,length,r))
        for i in range(1,15):
            x=x0+(x1-x0)*i/15
            for j in range(1,12):
                y=y0+(y1-y0)*j/12
                if not within(x,y,outlines[-1])or any(within(x,y,q[0])for q in features):continue
                if min(hypot(x-t.x,y-t.y)for t in v2)<.0065:continue
                v2.append(V((x,y)));H.append(.00417)
        points,_,faces,orig,_,_=delaunay_2d_cdt(v2,edges,[],0,.000002)
        assert len(v2)==len(points) and all(len(group)==1 for group in orig)
        up=[]
        for (x,y),idx in zip(points,orig):
            up.append(self.vertex(x,y,H[idx[0]]))
        exposed=set()
        for f in faces:
            assert len(f)==3
            x,y=sum((points[i] for i in f),V((0.,0.)))/3
            if not within(x,y,outer):continue
            mat=next((key for idx,key in enumerate((JOINT,EDGE,SKIN),1)
                      if not within(x,y,outlines[idx])),SKIN)
            for q,p,a,b,l,r in features:
                if within(x,y,q):
                    mat=THROAT if x<a+.005 else JOINT
                    if within(x,y,p):
                        mat=SLATE if y<b+.105*r*(x-a)/l else RETURN
            self.face([up[t]for t in f],mat,mat in (SKIN,SLATE,RETURN))
            for a,b in loop(f):
                if (b,a)in exposed:exposed.remove((b,a))
                else:exposed.add((a,b))
        # A separate, coarse closed back. All detailed relief lies on the
        # outer face. Retain just the boundary and a few supports underneath.
        count=len(outlines[0])
        assert len(exposed)==count
        back=v2[:count].copy()
        for i in range(1,6):
            for j in range(1,4):
                x,y=x0+(x1-x0)*i/6,y0+(y1-y0)*j/4
                if within(x,y,outer):back.append(V((x,y)))
        rear,_,tris,ids,_,_=delaunay_2d_cdt(back,list(loop(list(range(count)))),[],0,.000002)
        assert len(rear)==len(back) and all(len(group)==1 for group in ids)
        down={el[0]:self.vertex(x,y,-.00145)for (x,y),el in zip(rear,ids)}
        for tri in tris:
            x,y=sum((rear[i]for i in tri),V((0.,0.)))/3
            if within(x,y,outer):self.face([down[ids[i][0]] for i in tri],SKIN)
        for a,b in sorted(exposed):
            self.face([up[b],up[a],down[orig[a][0]],down[orig[b][0]]],JOINT)
        self.anchors.append(len(exposed))

    def make(self):
        self.panel(True);self.panel(False)
        for sign in (-1,1):self.bracket(sign)
        for x in (-2.966,-2.776):
            self.fleck(x,-.1534,.00615,SLATE)
        for x in (-2.972,-2.776,-2.578):
            self.fleck(x,.189,.00475,RETURN)
        self.fleck(-2.684,-.315,.024,OCHRE,True)
        def small(k):return trim(rectangle(-2.598,-.401,.040-k,.039-k),.0032)
        self.relief([small(0.),small(.0038),small(.006)], [.00446,.0052,.00477],
                    [EDGE,JOINT,THROAT],.00324)
        assert len(self.anchors)==2
        return self

    def replace(self):
        obj=get('V2_Belly_Rear')
        m=obj.data
        assert obj.matrix_local.is_identity and len(m.vertices)==549 and len(m.materials)==7
        assert m.materials[SKIN].name=='M_TJ_V2_Belly_Skin' and m.users==1
        while m.uv_layers:m.uv_layers.remove(m.uv_layers[-1])
        m.clear_geometry()
        m.from_pydata(self.points,[],self.faces)
        idx=bmesh.new();idx.from_mesh(m)
        assert all(e.is_manifold for e in idx.edges)
        for f,(slot,smooth)in zip(idx.faces,self.used,strict=True):
            f.material_index=slot;f.smooth=smooth
        bmesh.ops.recalc_face_normals(idx,faces=list(idx.faces))
        idx.to_mesh(m);idx.free()
        m.update()
        assert not m.validate()
        # A small break either side of the fold keeps the two facets legible
        # without showing every interpolation triangle at the broad end.
        def surface_normal(face,i):
            if not face.use_smooth:return (0.,0.,0.)
            n=self.normal[i]
            tilt={SLATE:.051,RETURN:-.047}.get(face.material_index,0.)
            return (n+V((0.,tilt,0.))).normalized()
        m.normals_split_custom_set([surface_normal(p,i)for p in m.polygons for i in p.vertices])
        uv=m.uv_layers.new(name='UV_Base')
        for p in m.polygons:
            for i in p.loop_indices:
                x,y,z=m.vertices[m.loops[i].vertex_index].co
                uv.data[i].uv=((x+3.071)/.59,1-(y+.53)/.78)
        image=texture('TJ • V38 • Pressed panels','V38-panels.png')
        for i in (SKIN,SLATE,RETURN):
            m.materials[i]=layer(m.materials[i],'V38','UV_Base',image,contrast=.86,rough=.761,
                                 relief=.0023,strength=.40)
        return dict(boundaries=self.anchors,triangles=len(m.loops)-2*len(m.polygons),
                    materials=[m.materials[k].name for k in (SKIN,SLATE,RETURN)])


def apply():
    assert bpy.app.background
    return Raised().make().replace()
