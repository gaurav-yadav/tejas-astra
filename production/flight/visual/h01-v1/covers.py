"""Reallocate the outer skin between leg covers, rear leaves and a fixed web.
Fit on the existing H01 closed grids. Keep animated controllers, packed lettering
and closed outer aperture. Artistic partition only. See front 04:27, held out
04:30, and underside 14:16 for silhouette and relative spacing.
"""
import bpy
from mathutils import Vector as V
from bisect import bisect_right
from math import radians,cos,sin
INNER=.258
LIP=.848
OUTER=.9175
FILL=.251
# Art seam only. The aft cover opens along a shallow splay. The short step
# at the leading end is visible in the low taxi angle. The top part of that
# step also carries the fixed web past the inner rim when the pose settles.
WEB=((-2.402,.325),(-2.322,.306),(-2.23,.285),(-2.13,.270),
     (-1.875,.253),(-1.547,.249),(-1.064,.243),(-.738,.242),
     (-.68,.246),(-.628,.301),(-.573,.302),(-.349,.302))
def seam(x):
    return interp(WEB,x)
R=.0395
# (across, fore/aft meet), H01 aircraft space, no physical dimensions inferred.
PROFILE=((.22,-1.575),(.28,-1.555),(.34,-1.527),(.41,-1.444),(.56,-1.418),
         (.69,-1.418),(.764,-1.451),(.816,-1.476),(.854,-1.459),(.918,-1.448))
def interp(table,a):
    p=max(0,min(len(table)-2,bisect_right([i[0] for i in table],a)-1))
    (x0,y0),(x1,y1)=table[p:p+2]
    return y0+(a-x0)/(x1-x0)*(y1-y0)
def orig(a,b):
    rows=[]
    for i in range(15):
        r=[]
        for p in (b,a):
            vs=p.data.vertices
            assert len(vs)==690 and p.data.users==1
            r.extend((vs[i*23+j].co.x,vs[i*23+j].co.z) for j in range(23))
        rows.append(r)
    def h(x,y):
        t=(abs(y)-R)*14/(OUTER-R)
        j=max(0,min(13,int(t)))
        return interp(rows[j],x)*(j+1-t)+interp(rows[j+1],x)*(t-j)
    return h
def model(name):
    return bpy.context.scene.objects['SM_TJ_'+name]
def paint(plate,sg):
    # Reproject the existing 97 artwork onto each new plate. Use one
    # continuous mapping. Stretching the old row indices bends the digits.
    uv=plate.data.uv_layers['UV_Covers'].data
    a=radians(27)
    for f in plate.data.polygons:
        if f.material_index:continue
        for i in f.loop_indices:
            x,y,z=plate.data.vertices[plate.data.loops[i].vertex_index].co
            u,v=abs(y)-.621,x+1.162
            u,v=1.060*u+.094*v,1.075*v-.095*u
            x=sg*(.728+u*cos(a)-v*sin(a))
            y=.947+u*sin(a)+v*cos(a)
            uv[i].uv=((x+1.6)/3.2,(y-.333)/1.6)
def border(root,base,h,sg,side):
    # A short body margin per side, matching the original closed outer arc.
    X=[-2.402+i*2.051/36 for i in range(37)]
    Y=[LIP+.011,(LIP+.011+OUTER)*.5,OUTER+.003]
    pts=[];faces=[]
    for z in (-.0007,.006):
        for x in X:
            for y in Y:pts.append((x,sg*y,h(x,y)+z))
    n=len(pts)//2
    for i in range(len(X)-1):
        for j in range(2):
            k=i*3+j
            faces.extend([(k,k+1,k+4,k+3),(k+n+3,k+n+4,k+n+1,k+n)])
    edge=[0,1,2]+[i*3+2 for i in range(1,len(X))]+[n-2,n-3]+[i*3 for i in reversed(range(1,len(X)-1))]
    for a,b in zip(edge,edge[1:]+edge[:1]):faces.append((b,a,a+n,b+n))
    name='SM_TJ_V1_Margin_'+side
    m=bpy.data.meshes.new(name)
    m.from_pydata(pts,[],[f if sg>0 else f[::-1] for f in faces])
    m.materials.append(bpy.data.materials['M_TJ_DoorPaint'])
    for i,p in enumerate(m.polygons):p.use_smooth=i<(len(X)-1)*4
    u=m.uv_layers.new(name='UV_Base')
    for i,loop in enumerate(m.loops):
        x,y,_=pts[loop.vertex_index]
        u.data[i].uv=((x+6.60)/13.20,(y+4.1)/8.2)
    m.update()
    ob=bpy.data.objects.new(name,m)
    base.users_collection[0].objects.link(ob)
    ob.parent=root
    return ob
def full_panel(root,base,h):
    # The thin strip follows the original belly. A fitted return gives a
    # convincing dark edge down each side of the parked opening.
    X=sorted(set([x for x,y in WEB]+[-2.36,-2.04,-1.72,-1.48,-1.40,-1.14,-.88,-.36]))
    Y=[-FILL,-FILL+.004,-.185,-.112,-.043,-.032,0,.032,.043,.112,.185,FILL-.004,FILL]
    vertices=[];faces=[];slots=[]
    def idx(i,j):return i*len(Y)+j
    for back in [False,True]:
        for i,x in enumerate(X):
            for j,orig_y in enumerate(Y):
                y=orig_y*seam(x)/FILL
                z=h(x,y)-.0026
                if abs(y)<.042:z-=.0008
                if abs(orig_y)>FILL-.002:z+=.0007
                if back:z+=.013 if abs(y)>.042 else .0014
                vertices.append((x,y,z))
    def face(f,slot=0):
        faces.append(f);slots.append(slot)
    n=len(X)*len(Y)
    for i in range(len(X)-1):
        for j in range(len(Y)-1):
            f=(idx(i,j),idx(i,j+1),idx(i+1,j+1),idx(i+1,j))
            face(f);face(tuple(q+n for q in f[::-1]),1)
    edge=[idx(0,j)for j in range(len(Y))]
    edge+=[idx(i,len(Y)-1)for i in range(1,len(X))]
    edge+=[idx(len(X)-1,j)for j in reversed(range(len(Y)-1))]
    edge+=[idx(i,0)for i in reversed(range(1,len(X)-1))]
    for a,b in zip(edge,edge[1:]+edge[:1]):face((b,a,a+n,b+n),1)
    name='SM_TJ_V1_CentreSkin'
    m=bpy.data.meshes.new(name)
    m.from_pydata(vertices,[],faces)
    m.materials.append(bpy.data.materials['M_TJ_DoorPaint'])
    m.materials.append(bpy.data.materials['M_TJ_LiningLip'])
    u=m.uv_layers.new(name='UV_Base')
    for p,t in zip(m.polygons,slots):
        p.material_index=t
        p.use_smooth=t==0
        for i in p.loop_indices:
            x,y,z=vertices[m.loops[i].vertex_index]
            u.data[i].uv=((x+6.60)/13.20,(y+4.1)/8.2)
    m.update()
    ob=bpy.data.objects.new(name,m)
    base.users_collection[0].objects.link(ob)
    ob.parent=root
    return ob
def apply():
    s=bpy.context.scene
    root=model('Body').parent
    s.frame_set(337)
    bpy.context.view_layer.update()
    assert not bpy.data.objects.get('SM_TJ_V1_CentreSkin')
    inv=root.matrix_world.inverted()
    changes=[]
    for side,sg in [('L',1),('R',-1)]:
        def part(k):return model(k+'_'+side)
        plate=part('MainDoor')
        flap=part('MainLeaf')
        h=orig(plate,flap)
        if side=='L':full_panel(root,model('Body'),h)
        if LIP<.9:border(root,model('Body'),h,sg,side)
        # Keep 15 rows on the old 23-column skin, conform both sides of
        # the seam to one contour; taper insets with their host panel.
        for prefix in ['MainDoor','MainLeaf']:
            for end in ('','Inset','Edge'):
                ob=part(prefix+end)
                T=inv@ob.matrix_world
                assert (T.translation.length<1e-4 and abs(T.to_quaternion().w)>.99999)
                mesh=ob.data
                margin=.038 if end else .0075
                points=mesh.vertices if ob.type=='MESH' else [v for a in mesh.splines for v in a.points]
                for v in points:
                    x,y,z=v.co.xyz
                    t=(abs(y)-.032-margin)/(.925-.032-2*margin)
                    ct=INNER-.0075
                    ny=ct+margin+(LIP+.0075-ct-2*margin)*t
                    # Preserve the spacing of the original marks around the
                    # numerals. Allow narrower unpainted side margins.
                    ny+=.014*(2*t-1)*4*t*(1-t)
                    v.co.y=sg*ny
                    v.co.z=z-h(x,y)
                if ob.type=='MESH':
                    for i,v in enumerate(points):
                        x,y,z=v.co.xyz;t=(i%23)/22
                        meet=interp(PROFILE,abs(y))
                        if prefix=='MainDoor':xx=(meet+margin)*(1-t)+(-.345-margin)*t
                        else:xx=(-2.408+margin)*(1-t)+(meet-margin)*t
                        weight=max(0,1-(abs(y)-INNER)/(.545-INNER))
                        y+=sg*(seam(xx)+.007-INNER)*weight**2
                        v.co=(xx,y,z+h(xx,y))
                    mesh.update()
                else:
                    # The inherited 72-point inner outline follows the inset perimeter.
                    panel=part(prefix+'Inset').data
                    ring=[i for i in range(23)]+[i*23+22 for i in range(1,15)]+[14*23+i for i in reversed(range(22))]+[i*23 for i in reversed(range(1,14))]
                    assert len(ring)==len(points)
                    for p,i in zip(points,ring):
                        q=panel.vertices[i].co
                        p.co.xyz=(q.x,q.y,q.z+.010)
                changes.append(ob.name)
        # Re-seat both raised fairings on the angled surface while preserving
        # their continuous rolled profiles. Retain a small skirt into paint.
        ob=part('V05_DoorFairing')
        T=inv@ob.matrix_world;Ti=T.inverted()
        assert ob.data.users==1
        for v in ob.data.vertices:
            x,y,z=T@v.co
            dy=(abs(y)-R)/(OUTER-R)
            ny=INNER+(LIP-INNER)*dy
            xx=x
            v.co=Ti@V((xx,sg*ny,h(xx,ny)+z-h(x,y)-.00055))
        ob.data.update()
        changes.append(ob.name)
        paint(plate,sg)
    s.frame_set(1)
    bpy.context.view_layer.update()
    return dict(objects=changes,fixed='SM_TJ_V1_CentreSkin',meet=PROFILE,inner=INNER,edge=WEB,
        note='Fit of the body strip and plate return is estimated from projections. Unchanged wheel, plate and leaf transforms.')
