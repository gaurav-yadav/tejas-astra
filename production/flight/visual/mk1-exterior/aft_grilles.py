"""Twin aft grilles on the lower quarters of the LA-5097 exterior.

The 14:16 bank distinguishes the two visible mesh rhythms, the aft step and
the light, rounded lead-in. The precise profiles and counts are artistic fits.
All coordinates are local to this existing model.
"""
from math import cos, sin, pi, ceil, sqrt
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

LINER, PANEL, LIP, RIB, DARK, PAINT=range(6)
LENGTH=.270
WIDTH=.120
GLINT=6


def divisions(num,span,bar):
    ticks=[-span/2]
    for i in range(1,num):
        d=span*(i/num-.5)
        ticks.extend((d-bar/2,d+bar/2))
    return ticks+[span/2]


class Grille:
    def __init__(self,tree,sign,cols):
        self.tree,self.sign,self.cols=tree,sign,cols
        self.origin=V((-5.010,.620*sign,1.710))
        self.n=V((0,.823*sign,-.568)).normalized()
        self.b=V((0,-self.n.z*sign,.823)).normalized()
        self.u=divisions(cols,LENGTH,.0040 if cols==10 else .0054)
        self.v=divisions(3,WIDTH,.0039)
        self.vertices=[]
        self.faces=[]
        self.shade=[]
        self.floor=[]

    def base(self,x,y):
        return self.origin+V((x,0,0))+self.b*y

    def skin(self,x,y):
        p,n,idx,d=self.tree.ray_cast(self.base(x,y)+.3*self.n,-self.n,.45)
        assert p and n.dot(self.n)>.89,(p,n,x,y)
        return .3-d

    def push(self,x,y,h):
        self.vertices.append(self.base(x,y)+self.n*h)
        return len(self.vertices)-1

    def face(self,points,slot,smooth=False):
        if self.sign>0:points=points[::-1]
        self.faces.append(points)
        self.shade.append((slot,smooth))

    def ring(self,a,b,slot,smooth=False):
        # Surface from the inner to the outer loop.
        assert len(a)==len(b)
        for j in range(len(a)):
            i=j-1
            # The shorter end bars are markedly brighter at 14:16.
            polished=slot==LIP and abs(self.vertices[b[j]].x-self.vertices[b[i]].x)<.003
            self.face((a[i],b[i],b[j],a[j]),GLINT if polished else slot,smooth)

    @staticmethod
    def top(x,y):
        return .003+.014*x-.13*y*y

    def web(self):
        U,Vv=self.u,self.v
        last=len(U)-1
        pts=[[self.push(x,y,self.top(x,y))for y in Vv]for x in U]
        for i in range(last):
            for j in range(len(Vv)-1):
                quad=(pts[i][j],pts[i+1][j],pts[i+1][j+1],pts[i][j+1])
                if i%2 or j%2:
                    self.face(quad,RIB)
                    continue
                # Each dark cell has a lit edge, side wall and a recessed floor.
                floor=[]
                for a,b in ((0,0),(1,0),(1,1),(0,1)):
                    u=U[i+a]+(.5-a)*.0017
                    v=Vv[j+b]+(.5-b)*.0017
                    h=self.top(u,v)-.0125
                    self.floor.append(h-self.skin(u,v))
                    floor.append(self.push(u,v,h))
                self.ring(floor,quad,LINER)
                self.face(tuple(floor),DARK)
        assert min(self.floor)>.013
        edge=[(i,0)for i in range(last)]+[(last,j)for j in range(5)]
        edge+=[(i,5)for i in range(last,0,-1)]+[(0,j)for j in range(5,0,-1)]
        loop=[pts[i][j]for i,j in edge]
        xy=[(U[i]/(LENGTH/2),Vv[j]/(WIDTH/2))for i,j in edge]
        # Smoothly rolled end bars catch the long pale reflections in the bank.
        for u,v,h,r,slot in ((.138,.063,.002,.0009,RIB),(.140,.064,.004,.0012,LIP),
                             (.149,.068,.004,.0025,LIP),(.152,.070,.002,.003,LIP),
                             (.154,.072,-.003,.0034,PANEL),(.155,.073,-.006,.0036,LINER)):
            outline=[]
            for a,b in xy:
                x=a*(u-r*b**6)
                y=b*(v-r*a**8)
                outline.append((x,y,self.top(x,y)+h))
            band=[self.push(*p)for p in outline]
            self.ring(loop,band,slot,slot==LIP)
            loop=band
        return loop,outline,last

    def build(self):
        loop,outline,k=self.web()
        # Match the old skin on the buried edge. Split out the front bar
        # and run a smooth nose from its full width to the painted foot.
        front=loop[k:k+6]
        edge=loop[k+5:]+loop[:k+1]
        rear=outline[k+5:]+outline[:k+1]
        def shoulder(x,y,h,nx,ny):
            row=[]
            for scale,amt,depth in ((.13,.84,0),(.62,.30,0),(1.,.0,-.0036)):
                a=x+nx*scale
                b=y+ny*scale
                t=self.skin(a,b)
                row.append(self.push(a,b,t+(h-t)*amt+depth))
            return row
        def strip(a,b):
            for j,slot in enumerate((PANEL,PAINT,PAINT)):
                self.face((a[j],a[j+1],b[j+1],b[j]),slot,True)
        skirt=[]
        for i,(idx,(x,y,h)) in enumerate(zip(edge,rear,strict=True)):
            dx=-.011*(max(0.,-x/.155)**12)
            dy=.016*(y/.073)**5
            skirt.append([idx,*shoulder(x,y,h,dx,dy)])
            if i:strip(skirt[-2],skirt[-1])
        sides=[skirt[-1],skirt[0]]
        outer=[row[-1] for row in skirt]
        trail=[[],[]]
        # The front shoulder rolls over a half-ellipse. The outer band
        # follows that same outline into the skin to avoid a scalloped tip.
        angles=[pi*(i/12-.5)for i in range(13)]
        linear=[i/6-1 for i in range(13)]
        cap=[]
        for t,h0 in ((0.,.031),(.139,.031),(.32,.028),(.56,.021),
                     (.78,.013),(.91,.0075),(1.,.0036)):
            row=[]
            profile=[]
            for i,(a,f) in enumerate(zip(angles,linear,strict=True)):
                x=.169+(.069+.143*cos(a))*t
                y=(.069-.009*t)*(f+(sin(a)-f)*t)
                # Avoid a long straight highlight parallel to the grille.
                depth=h0*(1.-(.22+.35*t)*f*f)
                # Leave the straight frame parallel for one row, then
                # change curvature away from the 6-to-13 transition.
                blend=min(1.,t*2.25)
                blend=blend*blend*(3.-2.*blend)
                flat=self.top(x,y)-.006
                h=flat+(self.skin(x,y)+depth-flat)*blend
                row.append(self.push(x,y,h))
                profile.append((x,y,h))
            if t==0.:
                j=k2=0
                while j<5 or k2<12:
                    if j==5 or (k2<12 and linear[k2+1]<self.v[j+1]/(WIDTH/2)):
                        self.face((front[j],row[k2],row[k2+1]),PAINT,True)
                        k2+=1
                    else:
                        self.face((front[j],row[k2],front[j+1]),PAINT,True)
                        j+=1
            else:
                for j in range(12):
                    self.face((front[j],row[j],row[j+1],front[j+1]),PAINT,True)
            ends=[]
            for sgn,i in ((-1,0),(1,12)):
                part=[row[i],*shoulder(*profile[i],0,sgn*.015)]
                if i==0:strip(sides[0],part)
                else:strip(part,sides[1])
                ends.append(part)
            front,sides=row,ends
            for i in range(2):trail[i].append(sides[i][-1])
        along=sides[0]
        for i in range(1,12):
            more=[front[i],*shoulder(*profile[i],.015*cos(angles[i]),.015*sin(angles[i]))]
            strip(along,more)
            cap.append(more[-1])
            along=more
        strip(along,sides[1])
        # Close the underside well inside the old sloped skin.
        outer+=trail[0]+cap+trail[1][::-1]
        centre=self.push(.039,0,-.117)
        for j,idx in enumerate(outer):
            self.face((idx,outer[j-1],centre),DARK)

    def assign(self,mesh):
        # Preserve object identity, original paint slots, parent and active UV
        # name. Small individual UV tiles are for these solid colours only.
        assert mesh.users==1 and len(mesh.materials)==6
        assert mesh.materials[2].name=='M_TJ_V1_LowerLip'
        assert mesh.materials[5].name=='M_TJ_DoorPaint'
        mesh.materials.append(bpy.data.materials['M_TJ_V27_Nickel'])
        mesh.clear_geometry()
        mesh.from_pydata(self.vertices,[],self.faces)
        assert not mesh.validate()
        uv=mesh.uv_layers.get('UV_Base') or mesh.uv_layers.new(name='UV_Base')
        size=ceil(sqrt(len(mesh.polygons)))
        for f,(idx,smooth) in zip(mesh.polygons,self.shade,strict=True):
            f.material_index=idx
            f.use_smooth=smooth
            for i,j in enumerate(f.loop_indices):
                a=2*pi*i/len(f.vertices)-pi*.75
                uv.uv[j].vector=((f.index%size+.5+.416*cos(a))/size,
                                 (f.index//size+.5+.416*sin(a))/size)
        mesh.update()
        mesh.calc_loop_triangles()
        smallest=min(t.area for t in mesh.loop_triangles)
        assert smallest>1.e-8,smallest
        return dict(columns=self.cols,rows=3,face_clearance=min(self.floor),
                    smallest_area=smallest,triangles=len(mesh.loop_triangles))


def apply():
    assert bpy.app.background
    body=bpy.data.objects['SM_TJ_Body']
    tree=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
    result={}
    for side,sign,cols in (('L',1,5),('R',-1,10)):
        obj=bpy.data.objects['SM_TJ_V1_FloorGrille_'+side]
        grille=Grille(tree,sign,cols)
        grille.build()
        result[side]=grille.assign(obj.data)
    return result
