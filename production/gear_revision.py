"""P4 landing gear visual revision. Use only with the preserved P4-r08 Blender file.

All pose keys and recess interiors are visual estimates for this game artwork.
The source review explains which contours can actually be seen.
"""
from pathlib import Path
import bpy, bmesh, sys, json, hashlib, math
from mathutils import Vector as V, Matrix as M, Quaternion
from mathutils.bvhtree import BVHTree
from math import radians as rad, sin, cos, pi

src=Path(bpy.data.filepath)
assert bpy.app.background and src.name=='Tejas-P4-r08.blend'
digest=lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
source_hash='6540db3d8681ceb6fc54b9b3b015b8cfac696a528db23df5fa3507a23ed99a01'
assert digest(src)==source_hash
args=sys.argv[sys.argv.index('--')+1:]
rev='P4-r09'
mode=args[0]
base=src.parent
if mode!='candidate':
    assert mode.isalnum()
    base=base.parent/'.research'/'gear-17'/'trials'/mode
dest=base/('Tejas-'+rev+'.blend')
out=base/'evidence'/rev
assert not dest.exists() and not out.exists()
sc=bpy.context.scene
sc.frame_set(1)
def update():bpy.context.view_layer.update()
def obj(n):return bpy.data.objects['SM_TJ_'+n]
def ctrl(n):return bpy.data.objects['CTRL_TJ_'+n]
def mat(n):return bpy.data.materials['M_TJ_'+n]
root=sc.objects['TJ • Root']
down=obj('FrontLeg').users_collection[0]
sides=[(1,'_L'),(-1,'_R')]
def span(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def smooth(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)
def rot(d,axis):return M.Rotation(rad(d),3,axis)
def normals(o):
    m=bmesh.new()
    m.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(m,faces=list(m.faces))
    m.to_mesh(o.data)
    m.free()
def finish(o,w):
    b=o.modifiers.new('Rolled highlight','BEVEL')
    b.segments=2;b.width=w;b.harden_normals=True;b.angle_limit=.58
    o.modifiers.new('Face normals','WEIGHTED_NORMAL').keep_sharp=True
def mesh(n,pts,faces,material,parent=root):
    m=bpy.data.meshes.new('TJ • '+n)
    m.from_pydata(pts,[],faces)
    m.update()
    assert not m.validate(),n
    m.materials.append(mat(material))
    o=bpy.data.objects.new('SM_TJ_'+n,m)
    down.objects.link(o)
    o.parent=parent
    return o
def line(n,pts,r,material,parent=root,loop=False):
    c=bpy.data.curves.new('TJ • '+n,'CURVE')
    c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;c.use_fill_caps=True
    s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,v in zip(s.points,pts):p.co=(*v,1)
    s.use_cyclic_u=loop
    c.materials.append(mat(material))
    o=bpy.data.objects.new('SM_TJ_'+n,c)
    down.objects.link(o);o.parent=parent
    return o
def reset(o):
    if o.animation_data:
        a=o.animation_data.action
        o.animation_data_clear()
        if a and a.users==0:bpy.data.actions.remove(a)
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=Quaternion()
    o.location=(0,0,0)
    o.matrix_parent_inverse=M.Identity(4)
def motion(o,f,loc,q):
    o.location=loc
    o.rotation_quaternion=q
    for key in ['location','rotation_quaternion']:o.keyframe_insert(data_path=key,frame=f)
def label(o,name):
    a=o.animation_data.action
    a.name='AN_TJ_'+name
    bag=a.layers[0].strips[0].channelbag(o.animation_data.action_slot)
    for fc in bag.fcurves:
        for k in fc.keyframe_points:
            k.interpolation='BEZIER'
            k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
        fc.update()
    o['study']='Proposed exterior poses. See the gear reference sheet.'
# Delete only the previous well and door artwork. Keep the existing leg and wheel meshes,
# tyre actions, nose turn, lamps, canopy, wing and tail animation and root.
for o in list(down.objects):
    if not o.name.startswith('SM_TJ_'):continue
    n=o.name[6:]
    if ('Well' in n or n.startswith(('MainLining','FrontLining','FrontDoor','FrontLeaf','MainDoor','MainLeaf','MainReveal','FrontReveal','OverheadReturn','NoseShade','MainLowerReturn','MainUpperReturn','FrontLowerReturn','FrontUpperReturn'))):
        bpy.data.objects.remove(o,do_unlink=True)
for n in ('FrontSupport','MainSupport_L','MainSupport_R'):
    c=ctrl(n)
    a=c.animation_data.action;c.animation_data_clear()
    if a and a.users==0:bpy.data.actions.remove(a)
    c.rotation_mode='QUATERNION';c.rotation_quaternion=Quaternion()
for sign,s in sides:
    for k in ('FrontDoor','FrontLeaf','MainDoor','MainLeaf'):reset(ctrl(k+s))
update()
# Restore only the skin topology affected by the previous cuts. Make sure every original
# vertex outside those cuts belongs to the current model. No object, action or older scene
# is appended. The current body keeps its live cockpit modifier and object-level data.
donor=src.with_name('Tejas-P4-prep-r02.blend')
assert digest(donor)=='288343a1f1e6015f99caefe13664ed08ac2cf88a75a2e74f6760579d349a41d2'
names=['Body','Cheek_L','Cheek_R']
with bpy.data.libraries.load(str(donor),link=False) as (a,b):
    b.meshes=names[:]
def vertices(m):return {tuple(round(c,5) for c in v.co) for v in m.vertices}
def old_cut(name,p):
    x,y,z=p
    return (-1.42<=x<=1.51 and abs(y)<.99 and z<=(1.96 if name=='Body' else 2.465)) or (name=='Body' and 1.38<=x<=3.91 and abs(y)<.335 and z<1.98)
skin_check={}
for name,m in zip(names,b.meshes):
    o=obj(name)
    delta=vertices(o.data)^vertices(m)
    beyond=[p for p in delta if not old_cut(name,p)]
    assert not beyond,(name,beyond[:8])
    skin_check[name]=dict(restored_vertex_diff=len(delta),outside_previous_cut_region=len(beyond))
    original_materials=list(o.data.materials)
    m.materials.clear()
    for material in original_materials:m.materials.append(material)
    o.data=m;m.name='TJ • '+name+' corrected skin'
update()
skins=[obj(n) for n in names]
surfs=[BVHTree.FromPolygons([v.co for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons]) for ob in skins]
def height(x,y):
    hits=[b.ray_cast(V((x,y,0)),V((0,0,1)))[0] for b in surfs]
    return min(p.z for p in hits if p is not None)
def aperture(o,box,sgn,upper):
    x0,x1,y0,y1=box
    if sgn<0:y0,y1=-y1,-y0
    if not sgn:y0=-y1
    bm=bmesh.new();bm.from_mesh(o.data)
    for axis,value in [(0,x0),(0,x1),(1,y0),(1,y1),(2,upper)]:
        p=V();p[axis]=value;d=V();d[axis]=1
        fs=[f for f in bm.faces if min(v.co.z for v in f.verts)<upper+.004 and
            max(v.co.x for v in f.verts)>=x0-.001 and min(v.co.x for v in f.verts)<=x1+.001 and
            max(v.co.y for v in f.verts)>=y0-.001 and min(v.co.y for v in f.verts)<=y1+.001]
        es=set(e for f in fs for e in f.edges);vs=set(v for e in es for v in e.verts)
        bmesh.ops.bisect_plane(bm,geom=fs+list(es)+list(vs),dist=1e-6,plane_co=p,plane_no=d)
    erase=[]
    for f in bm.faces:
        x,y,z=f.calc_center_median()
        if x0<x<x1 and y0<y<y1 and z<upper:erase.append(f)
    bmesh.ops.delete(bm,geom=erase,context='FACES')
    bm.normal_update();bm.to_mesh(o.data);bm.free();o.data.update()
# Small rear field around the nose leg, broader forward wheel field.
# The neck remains open between the two fields during travel.
nx0,nx1,nx2=1.986,2.876,4.156
ny0,ny1=.209,.276
# Two cuts retain a short band of original belly skin to either side.
# A narrow centre relief beneath the divider allows the artwork to pass.
ns,nt=nx1-.051,nx1+.051
neck=.113
frontS=(nx0,ns,0,ny0)
frontW=(nt,nx2,0,ny1)
frontGap=(ns,nt,0,neck)
mx0,mx1,mx2=-2.408,-1.547,-.345
my0,my1=.032,.925
main=(mx0,mx2,my0,my1)
for b in (frontS,frontW,frontGap):aperture(obj('Body'),b,0,1.807)
for sg,s in sides:
    aperture(obj('Body'),main,sg,1.891)
    aperture(obj('Cheek'+s),main,sg,1.917)
    # Remove only buried overlap in the main pocket, below the untouched wing skin.
    aperture(obj('Cheek'+s),(mx0,mx2,my0,.852),sg,2.245)
# Relieve the hidden underside of the wing within the lined recess. Leave
# the top and exposed edge of the r08 wing intact.
for sg,s in sides:
    xa,xb,ya,yb=-2.385,-1.194,.015,.784
    za,zb=1.89,2.227
    t=mesh('Relief',[(x,sg*y,z) for z in [za,zb] for x,y in [(xa,ya),(xb,ya),(xb,yb),(xa,yb)]],
           [(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4)for j in range(4)],'Recess')
    normals(t)
    w=obj('Wing'+s)
    op=w.modifiers.new('Buried overlap only','BOOLEAN')
    op.operation='DIFFERENCE';op.solver='EXACT';op.object=t
    update()
    dg=bpy.context.evaluated_depsgraph_get()
    w.data=bpy.data.meshes.new_from_object(w.evaluated_get(dg),depsgraph=dg)
    w.modifiers.remove(op)
    bpy.data.objects.remove(t,do_unlink=True)
# The old inner end extended far beyond the visible support.
# Tuck its last few vertices in, leaving the photographed part of the leg untouched.
for sg,s in sides:
    for v in obj('MainCowl'+s).data.vertices:v.co.z-=.096
    for key in ('Strut','MainReturn','MainPad','Frame'):
        a=obj(key+s)
        pp=a.data.vertices if a.type=='MESH' else [p for c in a.data.splines for p in c.points]
        for p in pp:
            t=max(0.,min(1.,(p.co.x+.85)/.53))
            p.co.x-=.29*t
            p.co.z-=.132*t
# Shorten the original circumferential line only where the new pockets interrupt it.
o=obj('AftJoin')
old=list(o.data.splines)[0]
pts=[p.co.copy() for p in old.points]
def inside(p):return mx0<p.x<mx2 and my0<abs(p.y)<my1 and p.z<1.87
if any(inside(p) for p in pts):
    i=next(i for i,v in enumerate(pts) if inside(v))
    pts=pts[i:]+pts[:i]
    o.data.splines.remove(old)
    group=[]
    for p in pts+[pts[0]]:
        if not inside(p):group.append(p)
        else:
            if len(group)>1:
                st=o.data.splines.new('POLY');st.points.add(len(group)-1)
                for q,r in zip(st.points,group):q.co=r
            group=[]

# The liner is a matte, shallow recess with a thin return and a closed back.
# Keep the more subtle r08 recess swatches. No equipment is suggested inside it.
def loop_points(corners,step=.04):
    pts=[]
    for a,b in zip(corners,corners[1:]+corners[:1]):
        n=max(1,round(math.dist(a,b)/step))
        pts.extend([(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)])
    return pts
def box_ring(xa,xb,ya,yb):return [(xa,ya),(xb,ya),(xb,yb),(xa,yb)]
def liner(n,foot,ceiling,sg=1):
    edge=loop_points(foot)
    edge=[(x,sg*y) for x,y in edge]
    lip=[(x,y,height(x,y)+.001) for x,y in edge]
    pts=lip+[(x,y,z+.028) for x,y,z in lip]+[(x,y,ceiling) for x,y in edge]
    k=len(edge)
    fs=[]
    for j in [0,k]:
        for i in range(k):
            a=j+i;b=j+(i+1)%k;fs.append((a,a+k,b+k,b))
    fs.append(tuple(range(2*k,3*k)))
    q=mesh(n+'Well',pts,fs,'WellBacking')
    for m in ('WellRim','WellReturn','WellInset'):q.data.materials.append(mat(m))
    for p in q.data.polygons:
        p.material_index=1 if p.index<k else (3 if p.index==2*k else (2 if abs(p.normal.y)>.6 else 0))
    line(n+'WellLip',[(x,y,z+.007) for x,y,z in lip],.0036,'WellInset',loop=True)
    line(n+'WellBorder',[(x,y,z+.041) for x,y,z in lip],.0045,'WellRim',loop=True)
    line(n+'WellBack',[(x,y,ceiling-.012)for x,y in edge],.007,'WellReturn',loop=True)
low_edge=[(nx0,-ny0),(ns,-ny0),(ns,-neck),(nt,-neck),(nt,-ny1),(nx2,-ny1)]
nose_outline=low_edge+[(x,-y)for x,y in reversed(low_edge)]
liner('Front',nose_outline,1.969)
for sg,s in sides:
    liner('Main'+s,box_ring(mx0,mx2,my0,my1),2.255,sg)
    # Thin rims at the changes in width. No strip runs through the wheel path.
    for x,y in [(nx0+.048,ny0),(ns-.038,ny0),(nt+.038,ny1),(nx2-.05,ny1)]:
        line('FrontField'+str(x)+s,[(x,sg*y,z) for z in (height(x,y)+.04,1.954)],.006,'WellRim')
    for j,x in enumerate([mx0+.06,mx1,mx2-.065]):
        line('PocketBreak'+str(j)+s,[(x,sg*y,z)for y,z in [(my0+.003,height(x,my0)+.044),(my0+.003,2.241),(my1-.003,2.241),(my1-.003,height(x,my1)+.045)]],.006,'WellReturn')
# Panel exteriors sample the continuous skin, including its varying slope.
def form(n,box,sign,u,v,margin):
    x0,x1,y0,y1=box
    y=y0+margin+(y1-y0-2*margin)*v
    if n.startswith('Main'):
        # Oblique meeting line of the leg cover and the body slot.
        bend=.108*(y-.45)+.019+.063*(1-smooth((y-.157)/.048))+.022*smooth((y-.802)/.065)
        if n.startswith('MainDoor'):x0+=bend
        else:x1+=bend
    x=x0+margin+(x1-x0-2*margin)*u
    return x,sign*y
def face(n,box,sign,control,offsets,margin,material,extra):
    w,h=23,15;k=w*h
    uv=[form(n,box,sign,i/(w-1),j/(h-1),margin)for j in range(h) for i in range(w)]
    pts=[(x,y,height(x,y)+a) for a in offsets for x,y in uv]
    fs=[]
    for z in [0,k]:
        for j in range(h-1):
            for i in range(w-1):
                a=z+j*w+i
                fs.append((a,a+w,a+w+1,a+1) if not z else (a,a+1,a+1+w,a+w))
    count=len(fs)//2
    order=list(range(w))+[j*w+w-1 for j in range(1,h)]+list(range(k-2,k-w-1,-1))+[j*w for j in range(h-2,0,-1)]
    for a,b in zip(order,order[1:]+order[:1]):fs.append((a,b,b+k,a+k))
    o=mesh(n,pts,fs,material,control);normals(o)
    o.data.materials.append(mat(extra));o.data.materials.append(mat('Metal'))
    for i,f in enumerate(o.data.polygons):
        f.use_smooth=i<2*count
        f.material_index=0 if i<count else (1 if i<2*count else 2)
    finish(o,.0027 if margin<.01 else .0015)
    return [pts[i+k]for i in order]
def sheet(n,box,sg,s):
    c=ctrl(n+s)
    face(n+s,box,sg,c,(-.001, .014),.0075 if n.startswith('Main') else .005,'Clay','WellRim')
    edge=face(n+'Inset'+s,box,sg,c,(.013,.022),.038,'WellBacking','WellBacking')
    line(n+'Edge'+s,[(x,y,z+.001) for x,y,z in edge],.0048,'WellReturn',c,True)
    return c
def hinge(c,point,axis,poses):
    # Positions of this loose art panel are relative to the stored closed skin.
    # Preserve the underlying object dimensions through every pose.
    for part in c.children:part.matrix_parent_inverse=M.Translation(-point)
    for f,angle in poses+[(806-f,a)for f,a in poses[::-1]]:
        q=Quaternion(axis,rad(angle))
        motion(c,f,point,q)
    label(c,'Doors_'+c.name[8:])
# The two wells have a visible recessed crosspiece.
def block(n,xa,xb,ya,yb,za,zb,material):
    o=mesh(n,[(x,y,z) for z in [za,zb]for x,y in box_ring(xa,xb,ya,yb)],
           [(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4)for j in range(4)],material)
    normals(o);finish(o,.006)
block('FrontSill',ns,nt,-neck,neck,1.78,1.969,'WellRim')
for sg,s in sides:
    for name,box,keys in [
        ('FrontDoor',frontS,[(241,84),(259,88),(315,88),(334,0)]),
        ('FrontLeaf',frontW,[(241,0),(248,0),(272,91),(315,91),(337,0)])]:
        c=sheet(name,box,sg,s)
        if name=="FrontDoor":
            face("FrontStep"+s,(ns-.006,nt,0,neck),sg,c,(-.001,.014),.007,"Clay","WellRim")
        x0,x1,_,y=box
        mid=(x0+x1)*.5
        slope=(height(x1,y)-height(x0,y))/(x1-x0)
        origin=V((mid,sg*y,min(height(x,y)-slope*(x-mid)for x in span(x0,x1,25))-.006))
        hinge(c,origin,V((1,0,slope)).normalized(),[(f,a*sg)for f,a in keys])
    c=sheet('MainLeaf',(mx0,mx1,my0,my1),sg,s)
    mid=(mx0+mx1)*.5
    # Keep this separate from the plate on the leg. The silhouette of the
    # closure between the visible endpoints is an art estimate.
    slope=(height(mx1,my0)-height(mx0,my0))/(mx1-mx0)
    origin=V((mid,sg*my0,min(height(x,my0)-slope*(x-mid)for x in span(mx0,mx1+.105,26))-.007))
    keys=[(241,0),(258,0),(273,66),(282,68),(288,63),(293,52),(298,31),(304,13),(312,0),(337,0)]
    hinge(c,origin,V((1,0,slope)).normalized(),[(f,-a*sg)for f,a in keys])
    sheet('MainDoor',(mx1,mx2,my0,my1),sg,s)
# Body relative wheel positions are drawn from the two profile crops.
# They are art coordinates. The small aft bias of the mains is deliberately conservative.
rest={'FrontSupport':V((3.16,0,1.477))}
# Two independent side profiles put the wheel centres a little closer to the skin.
# Translate the parked aircraft with its tyres still on the same presentation floor.
stance=.086
a=root.animation_data.action
bag=a.layers[0].strips[0].channelbag(root.animation_data.action_slot)
for ch in bag.fcurves:
    if ch.data_path=='location' and ch.array_index==2:
        for key in ch.keyframe_points:
            key.co.y-=stance
            key.handle_left.y-=stance
            key.handle_right.y-=stance
        ch.update()
def load_amount(frame):return smooth((frame-193)/24) if frame<400 else smooth((601-frame)/24)
def front_pose(f):
    # Front pair stays visible while the main circles begin to disappear.
    t=smooth((f-265)/50)
    R=rot(-85*t,'Y')
    pos=V((2.475,0,1.477-.056*load_amount(f)+.154*t+.021*sin(pi*t)+stance*(1-smooth(t/.665))))
    return R,pos
def main_pose(f,sg):
    t=smooth((f-250)/64)
    o=V((-.73,sg*.62,1.51))
    w=V((-1.18,sg*1.353,.377))
    full=rot(sg*11,'X')@rot(58,'Y')@rot(sg*48,'Z')
    k=t+(1-t)*smooth((t-.81)/.14)
    R=rot(sg*(17.5*sin(pi*k)+4.2*sin(2*pi*k)*(1-smooth((k-.13)/.15))),'Z')@Quaternion().slerp(full.to_quaternion(),k).to_matrix()
    low=V((-1.54,sg*1.353,.377-.056*load_amount(f)))
    high=V((-1.953,sg*.505,1.898))
    goal=low.lerp(high,t)
    goal.x=low.x-.413*(1-(1-k)**3.92)
    goal.y=high.y+(goal.y+sg*.087*sin(2*pi*t)-high.y)*(1-smooth((t-.81)/.14))
    goal.z+=stance*(1-smooth(t/.129))-.115*sin(pi*t)
    return R,goal-R@(w-o)
frames=[1,193,217,241]+list(range(242,338,2))+[337]
for name,sg in [('FrontSupport',0),('MainSupport_L',1),('MainSupport_R',-1)]:
    o=ctrl(name)
    fn=(lambda f:main_pose(f,sg)) if sg else front_pose
    for f in frames:
        R,p=fn(f)
        motion(o,f,p,R.to_quaternion())
        if f>=193:motion(o,(806 if f>=241 else 794)-f,p,R.to_quaternion())
    label(o,'GearRetract_'+name)
    if sg:
        # Position the plate once on its own leg. It has no independent body animation.
        s='_L' if sg>0 else '_R'
        c=ctrl('MainDoor'+s)
        c.parent=o
        R,p=fn(337)
        c.matrix_parent_inverse=M.Identity(4)
        c.location=R.transposed()@(-p)
        c.rotation_quaternion=R.transposed().to_quaternion()
        c['study']='Leg-following cover. The extent and shape are estimated from exterior views.'
# The inner face should not float away from the visible leg in a rear view.
# Small tapered returns meet the backs of the two faces. No internal equipment.
sc.frame_set(241);update()
for sg,s in sides:
    c=ctrl('MainDoor'+s)
    inset=obj('MainDoorInset'+s)
    surface=BVHTree.FromPolygons([v.co for v in inset.data.vertices],[p.vertices[:] for p in inset.data.polygons])
    for i in (0,2):
        band=obj(('MainPad' if i else 'MainBand0')+s)
        P=c.matrix_world.inverted()@band.matrix_world
        samples=[]
        be=band.evaluated_get(bpy.context.evaluated_depsgraph_get())
        bm=be.to_mesh()
        for v in bm.vertices:
            a=P@v.co
            b,_,_,d=surface.find_nearest(a)
            samples.append((d,a,b))
        be.to_mesh_clear()
        d,a,b=min(samples,key=lambda v:v[0])
        h=(b-a).normalized()
        wide=h.cross(V((0,sg,0))).normalized()
        thin=h.cross(wide).normalized()
        pts=[]
        for pos,w,t in [(a+h*(.006 if i else .002),.012 if i else .022,.011 if i else .019),(b+h*.007,.026 if i else .044,.019 if i else .032)]:
            pts.extend([pos+wide*w*j+thin*t*k for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        o=mesh('MainCoverReturn'+str(i)+s,pts,[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4)for j in range(4)],'Metal',c)
        normals(o);finish(o,.006)
# The slim rear diagonal silhouette folds into the short field. Preserve its length.
leg=ctrl('FrontSupport')
brace=obj('FrontBrace')
def centre(n):
    return sum((v.co for v in brace.data.vertices[n:n+16]),V())/16
lo,hi=centre(0),centre(16)
if lo.z>hi.z:lo,hi=hi,lo
brace.parent=leg
brace.matrix_parent_inverse=M.Identity(4)
brace.rotation_mode='QUATERNION'
for f in frames:
    t=smooth((f-265)/50)
    # Keep the support face under the cockpit while the twin circles lift.
    q=rot(29*t,'Y').to_quaternion()
    for a in [f]+([806-f] if f>=241 else []):motion(brace,a,lo-rest['FrontSupport']-q@lo,q)
label(brace,'BraceSilhouette')
sc.frame_set(1);update()

# Put the two cover handles on their visible faces, preserving every world transform.
for sg,s in sides:
    c=ctrl('MainDoor'+s)
    mid=V((.5*(mx1+mx2),sg*.48,height(.5*(mx1+mx2),.48)))
    c.location+=c.rotation_quaternion@mid
    for o in c.children:o.matrix_parent_inverse=M.Translation(-mid)
    if 'review_axis' in c:del c['review_axis']
# Centre the existing inspection camera on the revised wheel positions during its gear shots.
cut=sc.camera
assert cut.name=='Review • cut camera'
a=cut.animation_data.action
bag=a.layers[0].strips[0].channelbag(cut.animation_data.action_slot)
for fc in bag.fcurves:
    if fc.data_path!='location' or fc.array_index!=0:continue
    for k in fc.keyframe_points:
        f=k.co.x
        if 138<=f<=192:k.co.y-=.535
        if 241<=f<=337 or 469<=f<=565:k.co.y-=.155
    fc.update()
# Save a new isolated candidate. Keep all non-gear actions and material looks.
sc.frame_set(1);update()
info=json.loads((src.parent/'evidence/P4-r08/study.json').read_text())
info.update(source=src.name,source_sha256=source_hash,revision=rev,objects=len(sc.objects),restored_skins=skin_check,
    note='Visual reference candidate. Rigid panel and wheel studies. Unseen surfaces, transition arcs, shutter timing and reverse are provisional.')
info['actions']={a.name[6:]:a.name for a in bpy.data.actions if a.name.startswith('AN_TJ_') and a.users}
for text in bpy.data.texts:
    if 'START HERE' in text.name:
        text.clear()
        text.write("""P4-r09   /   Tejas exterior   /   Gear evidence study

The saved parent is P4-r08. Other review actions and parked / clean looks are retained.
Look at frames 241, 265, 289, 313, 337. Frames 469–565 show the reverse for inspection only.
The front pair now travels toward the nose, and each main rises inward with a small aft bias.
MainDoor is a leg child. MainLeaf is separate. A short and a long opening meet at a narrow centre passage.
The outlines, source projection, panel fit, hidden pose and timing are artistic estimates.
No operational sequence is represented. See evidence/P4-r09/review.html.
""")
sc.render.filepath='//evidence/'+rev+'/view_'
out.mkdir(parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
info['sha256']=digest(dest)
(out/'study.json').write_text(json.dumps(info,indent=2)+'\n')
assert digest(src)==source_hash
print('Saved',dest,info['sha256'])

