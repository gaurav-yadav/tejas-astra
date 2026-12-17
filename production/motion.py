"""P4 visual motion study. Open P4-prep-r02 in an isolated Blender worker.
Example: blender -b --factory-startup --disable-autoexec production/Tejas-P4-prep-r02.blend --python-exit-code 1 --python production/motion.py -- 1
All placement, timing, openings and trajectories are provisional game art.
"""
from pathlib import Path
import bpy, bmesh, sys, hashlib, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from math import radians, sin, cos, pi
src=Path(bpy.data.filepath)
assert bpy.app.background and src.name=='Tejas-P4-prep-r02.blend'
sha=hashlib.sha256(src.read_bytes()).hexdigest()
assert sha=='288343a1f1e6015f99caefe13664ed08ac2cf88a75a2e74f6760579d349a41d2'
rev='P4-r%02d'%int(sys.argv[-1])
dest=src.with_name('Tejas-'+rev+'.blend')
out=src.parent/'evidence'/rev
assert not dest.exists() and not out.exists()
sc=bpy.context.scene
def obj(n):return bpy.data.objects['SM_TJ_'+n]
def ctrl(n):return bpy.data.objects['CTRL_TJ_'+n]
def mat(n):return bpy.data.materials['M_TJ_'+n]
def update():bpy.context.view_layer.update()
sides=[(1,'_L'),(-1,'_R')]
root=bpy.data.objects['TJ • Root']
base=root.users_collection[0]
up=obj('ClosedFront').users_collection[0]
down=obj('FrontLeg').users_collection[0]
# Replace the two mutually exclusive prep looks with one continuous mesh set.
park=bpy.data.scenes['02 Parked']
for n in ['wheels','V05 study','V06 study']:
    bpy.data.collections['Review'].objects.link(park.objects[n])
sc.collection.children.link(down)
bpy.data.scenes.remove(park)
for a in list(up.objects)+[a for a in down.objects if a.name.startswith(('SM_TJ_Closed','SM_TJ_MainDoor','SM_TJ_FrontDoor'))]:
    bpy.data.objects.remove(a,do_unlink=True)
bpy.data.collections.remove(up)
sc.name='01  •  Exterior motion study'
down.name='TJ • Wheels, wells and doors'
update()
# Named controls keep panel pieces editable as rigid groups.
def attach(a,parent):
    a.parent=parent
    a.matrix_parent_inverse=parent.matrix_world.inverted()
def handle(n,p):
    a=bpy.data.objects.new('CTRL_TJ_'+n,None)
    down.objects.link(a)
    a.empty_display_type='CIRCLE'
    a.empty_display_size=.105
    a.location=p
    a.parent=root
    a['review_axis']='X'
    update()
    return a
def mesh(n,pts,faces,material,parent=root,collection=None,smooth=False):
    m=bpy.data.meshes.new('TJ • '+n)
    m.from_pydata(pts,[],faces)
    m.update()
    assert not m.validate(),n
    m.materials.append(mat(material))
    a=bpy.data.objects.new('SM_TJ_'+n,m)
    (collection or down).objects.link(a)
    attach(a,parent)
    if smooth:
        for f in m.polygons:f.use_smooth=True
    return a
def line(n,pts,r,material,parent=root,collection=None,loop=False):
    c=bpy.data.curves.new('TJ • '+n,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=r
    c.bevel_resolution=2
    c.use_fill_caps=True
    s=c.splines.new('POLY')
    s.points.add(len(pts)-1)
    for p,xyz in zip(s.points,pts):p.co=(*xyz,1)
    s.use_cyclic_u=loop
    c.materials.append(mat(material))
    a=bpy.data.objects.new('SM_TJ_'+n,c)
    (collection or down).objects.link(a)
    attach(a,parent)
    return a
def finish(a,w):
    m=a.modifiers.new('Edge catch','BEVEL')
    m.width=w
    m.segments=2
    m.harden_normals=True
    m.angle_limit=.51
    m=a.modifiers.new('Face normals','WEIGHTED_NORMAL')
    m.keep_sharp=True
def normals(a):
    bm=bmesh.new()
    bm.from_mesh(a.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(a.data)
    bm.free()
# Build the lower skin from the original *visible* surface. Cast upwards across
# all intersecting shells before cutting either opening. Neither prep overlay is reused.
skins=[obj(n) for n in ('Body','Cheek_L','Cheek_R')]
surfs=[BVHTree.FromPolygons([v.co for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons]) for ob in skins]
def height(x,y):
    hits=[b.ray_cast(Vector((x,y,0)),Vector((0,0,1)))[0] for b in surfs]
    return min(p.z for p in hits if p is not None)
front=(1.565,3.606,0,.285)
main=(-1.185,1.344,.100,.907)
def aperture(a,box,sgn,upper=1.885):
    x0,x1,y0,y1=box
    if sgn<0:y0,y1=-y1,-y0
    if not sgn:y0=-y1
    bm=bmesh.new()
    bm.from_mesh(a.data)
    # Restrict splitting to the lower region to protect existing upper highlights.
    cuts=[(0,x0),(0,x1),(1,y0),(1,y1),(2,upper)]
    for axis,value in cuts:
        p=Vector((0,0,0));p[axis]=value
        axisvec=Vector((0,0,0));axisvec[axis]=1
        fs=[f for f in bm.faces if min(v.co.z for v in f.verts)<upper+.005 and
            max(v.co.x for v in f.verts)>=x0-.001 and min(v.co.x for v in f.verts)<=x1+.001 and
            max(v.co.y for v in f.verts)>=y0-.001 and min(v.co.y for v in f.verts)<=y1+.001]
        es=set(e for f in fs for e in f.edges)
        vs=set(v for e in es for v in e.verts)
        bmesh.ops.bisect_plane(bm,geom=fs+list(es)+list(vs),dist=1e-6,plane_co=p,plane_no=axisvec)
    erase=[]
    for f in bm.faces:
        x,y,z=f.calc_center_median()
        if x0<x<x1 and y0<y<y1 and z<upper:erase.append(f)
    bmesh.ops.delete(bm,geom=erase,context='FACES')
    bm.normal_update()
    bm.to_mesh(a.data)
    bm.free()
    a.data.update()
aperture(obj('Body'),front,0)
for sign,side in sides:
    for skin in [obj('Body'),obj('Cheek'+side)]:aperture(skin,main,sign)
# Remove the overlapping, completely internal cheek and wing surfaces in
# the deep part of each recess. The visible cheek contour is left intact.
def internal_wing_relief(sign,side):
    xa,xb=-1.21,1.135
    ya,yb=.01,.770
    za,zb=1.83,2.464
    t=mesh('InternalTrim',[(x,sign*y,z) for z in [za,zb] for x,y in [(xa,ya),(xb,ya),(xb,yb),(xa,yb)]],
           [(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)],'Recess')
    normals(t)
    w=obj('Wing'+side)
    op=w.modifiers.new('Trim buried skin','BOOLEAN')
    op.operation='DIFFERENCE';op.solver='EXACT';op.object=t
    update()
    dg=bpy.context.evaluated_depsgraph_get()
    w.data=bpy.data.meshes.new_from_object(w.evaluated_get(dg),depsgraph=dg)
    bpy.data.objects.remove(t,do_unlink=True)
    w.modifiers.remove(op)
    aperture(obj('Cheek'+side),(xa,xb,ya,yb),sign,zb)
for sign,side in sides:internal_wing_relief(sign,side)
def span(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def boundary(x0,x1,y0,y1,n=24,k=15):
    return ([(x,y0) for x in span(x0,x1,n)[:-1]]+
            [(x1,y) for y in span(y0,y1,k)[:-1]]+
            [(x,y1) for x in span(x1,x0,n)[:-1]]+
            [(x0,y) for y in span(y1,y0,k)[:-1]])
def liner(n,box,sign):
    x0,x1,y0,y1=box
    if sign==0:y0=-y1
    if sign<0:y0,y1=-y1,-y0
    edge=boundary(x0,x1,y0,y1,40,20)
    pts=[(x,y,height(x,y)-.0006) for x,y in edge]
    ring=len(pts)
    # A thin shadow return in front of the deep, plain dark wall.
    pts+=[(x,y,z+.027) for x,y,z in pts]
    pts+=[(x,y,2.038 if sign==0 else 2.436-.405*max(0,(abs(y)-.602)/.305)) for x,y in edge]
    faces=[]
    for j in range(2):
        for i in range(ring):
            a=j*ring+i;b=j*ring+(i+1)%ring
            faces.append((a,a+ring,b+ring,b))
    # A continuous roof shares every wall vertex including the long edges.
    roof=[]
    for j,y in enumerate(span(y0,y1,20)):
        row=[]
        for i,x in enumerate(span(x0,x1,40)):
            if j==0:idx=2*ring+i
            elif j==20:idx=2*ring+100-i
            elif i==0:idx=3*ring-j
            elif i==40:idx=2*ring+40+j
            else:
                idx=len(pts)
                pts.append((x,y,2.038 if sign==0 else 2.436-.405*max(0,(abs(y)-.602)/.305)))
            row.append(idx)
        roof.append(row)
    for r,t in zip(roof,roof[1:]):
        for a,b,c,d in zip(r,r[1:],t,t[1:]):faces.append((a,c,d,b))
    well=mesh(n+'Well',pts,faces,'Recess')
    well.data.materials.append(mat('Joint'))
    for f in list(well.data.polygons)[:ring]:f.material_index=1
    line(n+'WellLip',[(x,y,z+.007) for x,y,z in pts[:ring]],.0035,'Joint',loop=True)
liner('Front',front,0)
for sign,side in sides:liner('Main'+side,main,sign)
# The outer door skin is sampled from the original lower contour. A separate
# inset and rim face the camera when open. Each piece travels with one handle.
def contour(n,x,y):
    # A diagonal shared break narrows the hanging face at its lower edge.
    u=max(0,min(1,(y-main[2])/(main[3]-main[2])))
    if n.startswith('MainDoor'):x-=.237*u*(x-main[0])/(-.070-main[0])
    if n.startswith('MainLeaf'):x-=.237*u*(main[1]-x)/(main[1]+.070)
    if n.startswith('FrontDoor'):x+=.105*y/front[3]*(front[1]-x)/(front[1]-2.47)
    if n.startswith('FrontLeaf'):x+=.105*y/front[3]*(x-front[0])/(2.47-front[0])
    return x,y
def patch(n,parent,box,sign,d0,d1,outer,inner):
    x0,x1,y0,y1=box
    xs=span(x0,x1,15)
    ys=span(y0,y1,14 if y1-y0>.4 else 8)
    w=len(xs);h=len(ys);k=w*h
    pts=[(x,sign*y,height(x,sign*y)+dz) for dz in (d0,d1) for yp in ys for xp in xs for x,y in [contour(n,xp,yp)]]
    faces=[]
    for z in (0,k):
        for j in range(h-1):
            for i in range(w-1):
                a=z+j*w+i
                faces.append((a,a+w,a+w+1,a+1) if not z else (a,a+1,a+w+1,a+w))
    nfaces=len(faces)//2
    ids=list(range(w))+[i*w+w-1 for i in range(1,h)]+list(range(k-2,k-w-1,-1))+[i*w for i in range(h-2,0,-1)]
    for a,b in zip(ids,ids[1:]+ids[:1]):faces.append((a,b,b+k,a+k))
    ob=mesh(n,pts,faces,outer,parent)
    normals(ob)
    ob.data.materials.append(mat(inner))
    ob.data.materials.append(mat('Metal'))
    for i,p in enumerate(ob.data.polygons):
        p.use_smooth=i<2*nfaces
        p.material_index=0 if i<nfaces else (1 if i<2*nfaces else 2)
    finish(ob,.003)
    return ob
def door(n,box,sign,side,kind):
    x0,x1,y0,y1=box
    y=y1 if kind=='front' else y0
    # The hinge edge follows the shallow pitch of the source belly instead
    # of floating below the high end of a rectangular cut.
    xa=contour(n,x0,y)[0];xb=contour(n,x1,y)[0]
    slope=(height(xb,y*sign)-height(xa,y*sign))/(xb-xa)
    xc=(xa+xb)*.5
    pivot=(xc,y*sign,min(height(x,y*sign)-slope*(x-xc) for x in span(xa,xb,18))-.008)
    if 'Leaf' in n:c=handle(n+side,pivot)
    else:
        c=ctrl(n+side);c.location=pivot;update()
    c.rotation_mode='AXIS_ANGLE'
    c.rotation_axis_angle=(0,*Vector((1,0,slope)).normalized())
    b=(x0+.006,x1-.006,y0+.006,y1-.006)
    patch(n+side,c,b,sign,-.001,.019,'Clay','Nose')
    b=(x0+.052,x1-.052,y0+.045,y1-.045)
    patch(n+'Inset'+side,c,b,sign,.018,.026,'Joint','Joint')
    line(n+'Edge'+side,[(x,sign*y,height(x,sign*y)+.028) for xp,yp in boundary(*b,14,10) for x,y in [contour(n,xp,yp)]],.007,'Metal',c,loop=True)
    if kind=='main':
        for i,xx in enumerate((x0+.31*(x1-x0),x0+.73*(x1-x0))):
            line(n+'Rib'+str(i)+side,[(x,sign*y,height(x,sign*y)+.029) for yp in span(y0+.052,y1-.052,14) for x,y in [contour(n,xx,yp)]],.011,'Metal',c)
for sign,side in sides:
    door('MainDoor',(main[0],-.070,*main[2:]),sign,side,'main')
    door('MainLeaf',(-.070,main[1],*main[2:]),sign,side,'main')
    door('FrontDoor',(2.47,front[1],*front[2:]),sign,side,'front')
    door('FrontLeaf',(front[0],2.47,*front[2:]),sign,side,'front')
# Keep the covered end below the cockpit floor even at the high mid-pose.
for v in obj('FrontBrace').data.vertices:
    if v.co.x<2.80:v.co.x+=.130
for sign,side in sides:
    for v in obj('Strut'+side).data.vertices:
        if v.co.x>-.37:v.co.x-=.096
update()

# Open canopy reveal. Keep the windscreen and forward bow fixed. Set the
# movable glass inside both borders and build a deeper two-tone return.
c=ctrl('Canopy')
c.location=(2.87,-.458,2.407)
update()
for ch in c.children:attach(ch,c)
shell=obj('Canopy')
for v in obj('Spine').data.vertices:
    if v.co.x>2.20:v.co.x=2.191
def rim_adjust(v):
    q=max(0,1-(v.z-2.322-.073*(3.559-v.x))/.33)
    v.z+=.039*q*q
for v in shell.data.vertices:
    if v.co.x>3.53:v.co.x=3.502
    if v.co.x<2.20:v.co.x=2.208
    rim_adjust(v.co)
for v in obj('AftFrame').data.vertices:rim_adjust(v.co)
for p in obj('AftFrameSeal').data.splines[0].points:rim_adjust(p.co)
def reset_curve(n,coords,r):
    a=obj(n)
    a.data.bevel_depth=r
    for p,v in zip(a.data.splines[0].points,coords):p.co=(*v,1)
glass=[v.co.copy() for v in shell.data.vertices]
reset_curve('CanopyArch',glass[:41],.017)
for sign,side in sides:
    edge=glass[0 if sign==1 else 40::41]
    reset_curve('CanopyRail'+side,edge,.014)
    inner=[(p.x,p.y-.023*sign,p.z+.011) for p in edge]
    line('CanopyLiner'+side,inner,.013,'Recess',c,base)
    rail=[(p.x,p.y-.015*sign,p.z) for p in edge]
    line('CanopyFlange'+side,rail,.015,'Metal',c,base)
    # Fixed inner seals lie on the sill and stop at the arch.
    for p in obj('Seal'+side).data.splines[0].points:
        if p.co.x<3.56:p.co.z-=.041
# Taper the inner arch toward the sill, retaining a continuous dark return.
arch=glass[:41]
outer=[(p.x-.008,p.y*.99,p.z-.006) for p in arch]
inside=[(p.x-.015,p.y*.920,p.z-.042+.038*(abs(p.y)/.42)**2) for p in arch]
a=mesh('CanopyArchLiner',outer+inside,[(i,i+1,i+42,i+41) for i in range(40)],'Recess',c,base,True)
a.modifiers.new('Arch depth','SOLIDIFY').thickness=.014
finish(a,.003)
line('CanopyInnerBead',inside,.006,'Joint',c,base)
# Bring the fixed windscreen seals back to the perimeter of the transparent
# pane. The previous floating forward ends were conspicuous in the front view.
screen=[v.co.copy() for v in obj('Screen').data.vertices]
for sign,side in sides:
    edge=screen[0 if sign==1 else 40::41]
    seal=obj('Seal'+side)
    for p,q in zip(seal.data.splines[0].points,edge):
        p.co=(q.x,q.y*.985,q.z+.012,1)
    seal.data.bevel_depth=.009
line('ScreenToe',[(p.x,p.y,p.z) for p in screen[:41]],.009,'Joint',root,base)
# Pull only the concealed bottom of the dorsal loft into its own upper
# volume. Its ridgeline and the visible exterior seam are unchanged.
for p in list(obj('Spine').data.vertices)+list(obj('SpineBreak').data.splines[0].points):
    if -.44<p.co.x<1.6 and p.co.z<2.43:p.co.z=2.43+(p.co.z-2.43)*.105
# Recess the exposed border at the rear of the open cockpit.
aft=[p.co.copy() for p in list(obj('Spine').data.vertices)[:21]]
line('AftCoaming',[(2.189,p.y*.991,p.z) for p in aft],.009,'Joint',root,base)
# Restore the original thickness at the cut where the prep file removed
# backing. Give the separate panels a fine edge break on all 4 boundaries.
for sign,side in sides:
    w=obj('Wing'+side)
    for label in ('InnerEdge','OuterEdge'):
        ob=obj(label+side);vs=list(ob.data.vertices)
        for j in range(0,len(vs),4):
            for k in (0,3):
                pt=vs[j+k].co
                target=min(w.data.vertices,key=lambda v:(v.co-pt).length)
                if (target.co-pt).length<.030:target.co.z=pt.z
                pt.x-=.009
        if label=='InnerEdge':
            for v in vs[:4]:v.co.y+=.010*sign
            for v in vs[-4:]:v.co.y+=.012*sign
        else:
            for v in vs[:4]:v.co.y-=.012*sign
            for v in vs[-4:]:
                v.co.y-=.009*sign
                v.co.x+=.004
        ob.data.update()
    w.data.update()
# Relief along the oblique fin edge. Retain the existing dark border artwork
# on the moving part. No extra solid backing extends under the panel.
for v in obj('FinBase').data.vertices:
    if v.co.z>2.787 and v.co.x<-5.1:v.co.z=2.787+.54*(v.co.z-2.787)
for ch in ctrl('FinRear').children:
    for v in ch.data.vertices:
        p=v.co
        a=(p.z-2.832)/1.284
        distance=(-5.30-.748*a)-p.x
        p.z+=.023*(1-a)-.016*a
        p.x-=.035*max(0,1-distance/.165)
    ch.data.update()
update()
# The open cockpit is seen only from outside. Replace the coarse blocks by
# sculpted shrouds, two inner sidewalls and a simple sloping seat silhouette.
def volume(n,rows,material,r=.009,parent=root,g=base):
    pts=[p for row in rows for p in row]
    k=len(rows[0]);last=len(pts)-k
    faces=[tuple(range(k-1,-1,-1)),tuple(range(last,len(pts)))]
    for t in range(0,last,k):
        for i in range(k):
            a=t+i;b=t+(i+1)%k
            faces.append((a,b,b+k,a+k))
    a=mesh(n,pts,faces,material,parent,g)
    normals(a)
    if r:finish(a,r)
    return a
def soft(n,center,extent,material,r=.01,parent=root,g=base):
    x,y,z=center;dx,dy,dz=[v/2 for v in extent]
    return volume(n,[[(x+i*dx,y+j*dy,Z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for Z in (z-dz,z+dz)],material,r,parent,g)
def shroud(n,sections,material,r=.014):
    rows=[]
    for x,w,b,t in sections:
        h=t-b
        rows.append([(x,y*w,b+a*h) for y,a in [(-1,0),(1,0),(1,.41),(.88,.79),(.63,.94),(.26,1),(-.26,1),(-.63,.94),(-.88,.79),(-1,.41)]])
    return volume(n,rows,material,r)
for n in ('AftDeck','Coaming','Brow','GlareShield'):
    bpy.data.objects.remove(obj(n),do_unlink=True)
shroud('AftDeck',[(2.181,.324,2.17,2.624),(2.288,.332,2.17,2.565),(2.457,.305,2.17,2.518),(2.551,.281,2.17,2.441)],'Joint')
shroud('Coaming',[(3.496,.269,2.177,2.527),(3.584,.284,2.177,2.582),(3.76,.265,2.175,2.55),(3.956,.206,2.177,2.465),(4.137,.152,2.19,2.371)],'Recess')
shroud('Brow',[(3.457,.276,2.424,2.541),(3.523,.286,2.445,2.572),(3.606,.281,2.453,2.59)],'Joint',.009)
shroud('GlareShield',[(3.542,.19,2.54,2.587),(3.705,.188,2.521,2.579),(3.826,.128,2.49,2.528)],'Recess',.009)
for i,x in enumerate((2.265,2.328,2.396)):
    line('ShelfBreak'+str(i),[(x,y,2.576-(x-2.265)*.32-.080*(abs(y)/.285)**2) for y in span(-.285,.285,16)],.006,'Metal',root,base)
for sign,side in sides:
    rows=[]
    for x,y,z in [(2.34,.343,2.383),(2.63,.344,2.366),(2.925,.345,2.328),(3.28,.344,2.311),(3.61,.345,2.292),(3.92,.345,2.26)]:
        rows.append([(x,sign*p,q) for p,q in [(y+.014,2.079),(y-.071,2.079),(y-.069,z-.063),(y-.042,z-.005),(y+.012,z)]])
    volume('TubSide'+side,rows,'Joint',.011)
    line('TubEdge'+side,[r[3] for r in rows],.011,'Recess',root,base)
    for i,x in enumerate((2.674,2.831,3.218,3.365)):
        z=2.33-.093*(x-2.92)
        line('Lining'+str(i)+side,[(x,sign*.270,2.121),(x+.025,sign*.270,z-.074),(x+.025,sign*.3,z-.019)],.008,'Metal',root,base)
    # Wide, relaxed harness strips break up the otherwise plain seat silhouette.
    parts=[]
    for x,y,z,d in [(2.761,.114,2.595,.040),(2.829,.128,2.603,.047),(2.865,.135,2.542,.046),
                     (2.899,.126,2.421,.047),(2.935,.106,2.325,.047),(2.966,.091,2.285,.044),
                     (3.030,.117,2.266,.043),(3.107,.163,2.264,.038)]:
        parts.append([(x+i*.0035,sign*(y+j*d*.5),z+i*.003) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    volume('SeatWeb'+side,parts,'Joint',.0016)
    soft('SeatTrim'+side,(2.896,.132*sign,2.453),(.018,.058,.032),'Metal',.004)
    soft('DeckTrim'+side,(2.384,.206*sign,2.489),(.112,.054,.041),'Recess',.013)
# Narrow the shoulder of the headrest and change the solid tone of the
# cushion. No pilot, controls, screen graphics or internal systems are inferred.
for n in ('Headrest','HeadPad'):
    a=obj(n)
    for v in a.data.vertices:
        if v.co.z>(2.65 if n=='Headrest' else 0):v.co.y*=.84
obj('Headrest').modifiers[0].segments=5
obj('Backrest').data.materials[0]=mat('Joint')
# Two dark returns on the starboard sill give the raised rim a visual seat.
for i,x in enumerate([2.665,3.151]):
    z=2.348-(x-3.15)*.083
    soft('SillPad'+str(i),(x,-.439,z),(.113,.075,.041),'Joint',.009)

# Restrict new detail to the surfaces exposed by movement. The dark strips
# are visual liner returns. No internal equipment is modelled or inferred.
for sign,side in sides:
    a=obj('Main'+side+'Well')
    for p in list(a.data.polygons)[120:240]:p.material_index=1
    for i,x in enumerate([-.992,-.52,.027,.702]):
        y=sign*.892
        z=height(x,y)
        line('MainReveal'+str(i)+side,[(x,y,z+.052),(x,y,1.877),(x,sign*.855,1.958)],.012,'Metal',root,down)
    for i,x in enumerate((1.775,2.312,2.827,3.362)):
        line('FrontReveal'+str(i)+side,[(x,sign*.275,height(x,sign*.275)+.050),(x,sign*.275,1.908),(x,sign*.248,2.014)],.008,'Joint',root,down)
    # A wider end silhouette makes each support read as a single assembly.
    soft('MainCowl'+side,(-.743,sign*.620,1.620),(.191,.197,.135),'Joint',.031,ctrl('MainSupport'+side),down)
    # Inset a pair of shallow tread breaks in the existing tyre profile.
    for kind in ('Main','Front'):
        a=obj(kind+side+'Tyre')
        centre=ctrl(kind+'Wheel'+side).location.copy()
        vs=[v.co.copy() for v in a.data.vertices]
        assert len(vs)==576
        ys=[vs[i].y for i in (192,256,320)]
        layers=[vs[i:i+64] for i in range(0,576,64)]
        rows=layers[:4]
        for u,depth in [(-.56,.003),(-.486,.004),(-.414,.019),(-.31,.019),(-.24,.003),(0,0),(.24,.003),(.31,.019),(.414,.019),(.486,.004),(.56,.003)]:
            row=[]
            for p in layers[4]:
                v=p-centre
                v.y=0
                q=centre+v*(1-depth)
                q.y=ys[1]+u*(ys[2]-ys[1])
                row.append(q)
            rows.append(row)
        rows+=layers[5:]
        m=bpy.data.meshes.new('TJ • '+kind+' tread'+side)
        count=64*len(rows)
        faces=[]
        for k in range(0,count,64):
            for j in range(64):
                i=k+j;q=k+(j+1)%64
                faces.append((i,(i+64)%count,(q+64)%count,q))
        m.from_pydata([v for row in rows for v in row],[],faces)
        m.materials.append(mat('Recess'))
        m.update()
        a.data=m
        normals(a)
        for p in m.polygons:p.use_smooth=True
for p in list(obj('FrontWell').data.polygons)[120:240]:p.material_index=1
soft('FrontCowl',(3.160,0,1.546),(.163,.174,.139),'Joint',.023,ctrl('FrontSupport'),down)

# Recessed seal catches on the fixed side of each narrow moving seam.
for sign,side in sides:
    for label in ('InnerEdge','OuterEdge'):
        m=obj(label+side).data
        mid=[(m.vertices[i].co+m.vertices[i+3].co)*.5 for i in range(0,len(m.vertices),4)]
        line(label+'Return'+side,[(p.x+.010,p.y,p.z) for p in mid],.006,'Joint',root,base)
line('FinSillReturn',[(-5.33,0,2.831),(-5.76,0,2.831),(-6.091,0,2.831)],.010,'Joint',root,base)
line('FinFrontReturn',[(-5.306,0,2.847),(-6.034,0,4.085)],.007,'Joint',root,base)
# Keep the exposed ends together under one dark upper cap. The pocket, light
# strips and broad shadow surfaces are artwork only.
for sign,side in sides:
    c=ctrl('MainSupport'+side)
    line('MainReturn'+side,[(-.755,sign*.619,1.636),(-.535,sign*.562,1.605),(-.287,sign*.518,1.543)],.064,'Joint',c,down)
    soft('MainPad'+side,(-.303,sign*.517,1.549),(.119,.147,.113),'Metal',.027,c,down)
    a=obj('Main'+side+'Well')
    a.data.materials.append(mat('Metal'))
    for p in list(a.data.polygons)[:120]:p.material_index=2
    for p in list(a.data.polygons)[120:240]:p.material_index=2 if p.index%120 in range(100,120) else 1
    for k in range(3):
        x=-1.045+.366*k
        line('OverheadReturn'+str(k)+side,[(x,sign*y,2.431-.405*max(0,(y-.602)/.305)) for y in span(.135,.863,14)],.013,'Joint',root,down)
    soft('NoseShade'+side,(3.384,sign*.217,1.94),(.313,.125,.112),'Joint',.026,root,down)
# Restrict the illumination study to the two moving lens faces.
lens=mat('Strip').copy()
lens.name='M_TJ_LensStudy'
for sign,side in sides:obj('LightGlass'+side).data.materials[0]=lens
bs=lens.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(1,.865,.645,1)
bs.inputs['Roughness'].default_value=.20

# The timeline is an editorial test strip. Frame labels describe poses only.
sc.frame_start=1;sc.frame_end=601
sc.render.fps=24
beats={1:'01   Parked',25:'02   Canopy  /  rise',73:'Open  ·  guide 17',97:'Closing study',145:'03   Roll + turn',193:'04   Unload',217:'Extended',241:'05   Wheel study',265:'One quarter',289:'Middle',313:'Three quarters',337:'Concealed',349:'06   Edge review',373:'Displaced A',397:'Neutral',421:'Displaced B',445:'Clean',469:'07   Reverse check',517:'Reverse middle',565:'Extended again',577:'08   Settle',601:'Parked'}
for frame,label in beats.items():sc.timeline_markers.new(label,frame=frame)
actions={}
def key(ob,channel,frame,value,index=-1):
    if index==-1:setattr(ob,channel,value)
    else:getattr(ob,channel)[index]=value
    ob.keyframe_insert(data_path=channel,index=index,frame=frame)
def name_action(ob,n,linear=False):
    a=ob.animation_data.action
    a.name='AN_TJ_'+n
    actions[n]=a.name
    bag=a.layers[0].strips[0].channelbag(ob.animation_data.action_slot)
    for fc in bag.fcurves:
        for k in fc.keyframe_points:
            k.interpolation='LINEAR' if linear else 'BEZIER'
            if not linear:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
        fc.update()
def turns(ob,label,keys,axis=0,linear=False):
    for f,ang in keys:key(ob,'rotation_euler',f,radians(ang),axis)
    name_action(ob,label,linear)
lid=ctrl('Canopy')
lid.rotation_mode='AXIS_ANGLE'
axis=Vector((1,0,-.026)).normalized()
lid.rotation_axis_angle=(0,*axis)
for f,d in [(25,0),(73,81),(97,81),(145,0)]:
    key(lid,'rotation_axis_angle',f,radians(d),0)
name_action(lid,'Canopy')
for sign,side in sides:
    for n in ('Main','Front'):
        turns(ctrl(n+'Wheel'+side),'Roll_'+n+side,[(145,0),(193,360)],1,True)
    for n,first,last in [('InnerEdge',-10,6),('OuterEdge',-6,8)]:
        turns(ctrl(n+side),'SurfaceReview_'+n+side,[(349,0),(373,first),(397,0),(421,last),(445,0)])
turns(ctrl('FinRear'),'SurfaceReview_Fin',[(349,0),(373,10),(397,0),(421,-10),(445,0)])
turns(ctrl('FrontCarrier'),'NoseTurn',[(145,0),(157,12),(169,0),(181,-12),(193,0)],2)
for f,power in [(1,0),(105,0),(115,6.0),(161,6.0),(169,0)]:
    plug=bs.inputs['Emission Strength']
    plug.default_value=power
    plug.keyframe_insert('default_value',frame=f)
name_action(lens.node_tree,'Lens')
# A small vertical presentation offset separates parked and unloaded poses.
# Wheels remain planted for this isolated test. No mesh or scale animation.
drop=.056
for f,z in [(193,0),(217,drop),(577,drop),(601,0)]:key(root,'location',f,z,2)
name_action(root,'Settle')
def smooth(x):
    t=min(1,max(0,x));return t*t*(3-2*t)
# Artist-authored sweeps, with their reverse on the same controls. All
# proportions are fixed. The lower silhouettes disappear by occlusion.
for sign,side in sides:
    for label,parked,open_angle in [
            ('MainDoor',-54,-90),('MainLeaf',0,-90),('FrontDoor',89,91),('FrontLeaf',0,91)]:
        ob=ctrl(label+side)
        ks=[(241,parked),(257,open_angle),(321,open_angle),(337,0)]
        for f,ang in ks+[(806-f,ang) for f,ang in ks[::-1]]:
            key(ob,'rotation_axis_angle',f,radians(ang*sign),0)
        name_action(ob,'Doors_'+label+side)
for label,sign in [('MainSupport_L',1),('MainSupport_R',-1),('FrontSupport',0)]:
    ob=ctrl(label);base_pose=ob.location.copy()
    for f in (193,217,577,601):
        key(ob,'location',f,base_pose+Vector((0,0,-drop if f in (217,577) else 0)))
    for frame in range(249,322,4):
        t=smooth((frame-249)/72)
        if sign:
            r=(-sign*radians(31.3)*smooth(t/.76),-radians(114.5)*t,0)
            offset=Vector((-.091*t,-sign*.191*t,.355*t+.175*sin(pi*t)))
        else:
            r=(0,radians(108.5)*t,0)
            offset=Vector((0,0,.177*t+.040*sin(pi*t)))
        for f in (frame,806-frame):
            key(ob,'rotation_euler',f,r)
            key(ob,'location',f,base_pose+offset-Vector((0,0,drop)))
    name_action(ob,'GearRetract_'+label)
for a in sc.objects:
    if a.name.startswith('CTRL_TJ_'):
        a['study']='Editable visual study only. Unmeasured, no runtime mapping.'
root['review']='Art poses only. See timeline markers and the accompanying review.'
root['source']=src.name
sc.frame_set(1)
update()

# Leave the authored file self-contained. Film lighting and QA cameras live in
# separate render sessions so the airframe can be freely orbited and inspected.
exec((src.parent/'motion_studio.py').read_text(),globals())
filmcam()
sc.render.resolution_x=1280
sc.render.resolution_y=720
sc.render.resolution_percentage=100
readme=bpy.data.texts.new('START HERE • P4 visual study')
readme.write('''TEJAS  /  SINGLE-SEAT MK1     •     EXTERIOR STUDY

Frame 1 is the parked look. Play the timeline or scrub between markers.
The Review collection contains the editorial camera and stationary comparison views.
Use camera view to watch the cuts. Orbit the model freely outside camera view.
In solid mode, the glass and lens brightness can look different from the renders.

  25 – 73    Canopy lift to open pose. Closes again by 145.
 105 – 169   Local light study. Lens material only.
 145 – 193   Wheel roll with a left and right nose-wheel study.
 193 – 217   Ground contact to unloaded pose.
 241 – 337   Door and wheel study. Concealed and closed by 337.
 349 – 445   Two illustrative trailing-edge and fin poses.
 469 – 565   Reverse check of the wheel and door study.
 577 – 601   Return to the first ground contact pose.

Search for CTRL_TJ_ in the Outliner. Edit individual actions in the Dope Sheet.
Body settle belongs to TJ • Root. The two lens faces share M_TJ_LensStudy.
Camera and lens actions named Review are presentation only.

All movements and times are artistic estimates. No real travel, timing, internal
mechanism, livery or simulator mapping is represented. Review material and
comparison images are in the matching evidence directory beside this file.
''')
sc.render.filepath='//evidence/'+rev+'/view_'
sc.frame_set(1)
update()
assert not any(a.animation_data and a.animation_data.drivers for a in sc.objects)
assert not any(a.name.startswith('SM_TJ_Closed') for a in sc.objects)
assert len([a for a in sc.objects if a.name.startswith('CTRL_TJ_')])==24
for a in sc.objects:
    if a.type in ['MESH','CURVE'] and a.name.startswith('SM_TJ_'):
        assert a.parent is not None,a.name
out.mkdir()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
(out/'study.json').write_text(json.dumps(dict(source=src.name,source_sha256=sha,
    revision=rev,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),blender=bpy.app.version_string,
    actions=actions,markers=beats,objects=len(sc.objects),note='Visual poses only. Timing, travel and sequencing are provisional.'),indent=2)+'\n')
print('Wrote',dest,len(actions),'native actions')






