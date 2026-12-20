"""Two low rounded forms beside each number. Fit to the current front faces.
AW04 and AW21 show the long paired shapes under very different illumination.
Their section, height and end positions here are freely drawn. They follow the
existing cover as decorative children, with no keys or new controls.
"""
from math import radians,sin,cos,pi,sqrt
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import bpy,bmesh
from drape import matrix

# u increases toward the outboard edge of the numbered face.
# Main run endpoints refer to the centres of the two rounded ends.
RUNS=[((-.207,-.060),(-.211,.411),.044,.0235),
      ((.204,.032),(.133,.361),.0325,.017)]
def apply():
    s=bpy.context.scene
    r={}
    for side,sg in [('L',1),('R',-1)]:
        panel=s.objects['SM_TJ_MainDoor_'+side]
        assert panel.parent.name=='CTRL_TJ_MainDoor_'+side
        mesh=panel.data
        mesh.calc_loop_triangles()
        T=matrix(panel);inv=T.inverted()
        tris=[t.vertices[:]for t in mesh.loop_triangles if t.material_index==0]
        tree=BVHTree.FromPolygons([T@v.co for v in mesh.vertices],tris,all_triangles=True)
        angle=radians(27)*sg
        verts=[];faces=[]
        def land(y,z):
            q,n,ix,_=tree.ray_cast(V((0,y,z)),V((-1,0,0)),2.2)
            assert q is not None and n.x>.15,(side,y,z,q,n)
            return q,n
        def sample(u,v,offset):
            y=sg*.728+sg*u*cos(angle)-v*sin(angle)
            z=.947+sg*u*sin(angle)+v*cos(angle)
            q,n=land(y,z)
            # A short central difference smooths the transitions between
            # the low-resolution base triangles on the underlying sheet.
            delta=.003
            a,b=(land(y+delta*i,z)[0] for i in (-1,1))
            c,d=(land(y,z+delta*i)[0]for i in (-1,1))
            normal=(b-a).cross(d-c).normalized()
            assert normal.dot(n)>.88
            return inv@(q+offset*normal)
        for (x0,y0),(x1,y1),radius,rise in RUNS:
            first=len(verts)
            L=sqrt((x1-x0)**2+(y1-y0)**2)
            du,dv=(x1-x0)/L,(y1-y0)/L
            # A broad crown, a short rolled shoulder and a skirt touching
            # the painted plate. Sink the last edge slightly for continuity.
            left=[-cos(t*pi/8) for t in range(9)]
            profile=left+list(reversed(left))
            ring=len(profile)
            ends=[.125,.477,.853,1.205]
            rows=[(-radius*cos(a),sin(a))for a in ends]
            rows += [(L*t/12,1.)for t in range(13)]
            rows += [(L+radius*cos(a),sin(a))for a in reversed(ends)]
            for j,(along,scale) in enumerate(rows):
                for i,w in enumerate(profile):
                    lateral=w*scale*radius
                    u=x0+du*along+dv*lateral
                    v=y0+dv*along-du*lateral
                    taper=.87+.13*min(1.,max(0.,along/L))
                    z=(rise*taper*(scale*scale*(max(0.,1-w*w)))**1.25-.00063) if i<len(left) else -.0036
                    verts.append(sample(u,v,z))
                if j:
                    for k in range(ring):
                        a=first+(j-1)*ring+k
                        b=first+(j-1)*ring+(k+1)%ring
                        faces.append((a,b,b+ring,a+ring))
            # Quads at the two tips avoid folding a non-convex cap.
            for at in [first,len(verts)-ring]:
                for j in range(len(left)-1):
                    faces.append((at+j,at+j+1,at+ring-j-2,at+ring-j-1))
        name='SM_TJ_V05_DoorFairing_'+side
        assert name not in s.objects and len(panel.users_collection)==1
        m=bpy.data.meshes.new('V05 · Raised door forms '+side)
        centre=sum(verts,V())/len(verts)
        m.from_pydata([v-centre for v in verts],[],faces)
        m.materials.append(bpy.data.materials['M_TJ_DoorPaint'])
        bm=bmesh.new();bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges) and all(f.calc_area()>1.e-11 for f in bm.faces)
        for f in bm.faces:f.smooth=True
        bm.to_mesh(m);bm.free();m.update()
        obj=bpy.data.objects.new(name,m)
        panel.users_collection[0].objects.link(obj)
        obj.parent=panel
        obj.location=centre
        obj['Visual scope']='Provisional rounded cover forms from AW04 and AW21. No motion of their own.'
        r[name]=dict(parent=panel.name,profiles=RUNS,faces=len(m.polygons),vertices=len(m.vertices))
    return r
