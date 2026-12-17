"""Background-only P3 visual art pass on P2-r05. All offsets are artistic."""
import bpy, bmesh, sys
from mathutils import Vector
from math import pi, sin, cos, exp
from pathlib import Path
src=Path(bpy.data.filepath)
assert bpy.app.background and src.name=="Tejas-P2-r05.blend"
rev="P3-r%02d"%int(sys.argv[-1])
dest=src.with_name("Tejas-"+rev+".blend")
out=src.parent/"evidence"/rev
assert not dest.exists()
out.mkdir(exist_ok=False)
air,park=bpy.data.scenes["01 Airborne"],bpy.data.scenes["02 Parked"]
root=bpy.data.objects["TJ • Root"]
root["revision"]=rev+" | provisional exterior"
def part(n): return bpy.data.objects["SM_TJ_"+n]
common=root.users_collection[0]
down=part("FrontLeg").users_collection[0]
up=part("ClosedFront").users_collection[0]
def mat(n):return bpy.data.materials["M_TJ_"+n]
def tint(n,rgb):
    m=mat("Clay").copy()
    m.name="M_TJ_"+n
    m.diffuse_color=(*rgb,1)
    m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=m.diffuse_color
    return m
skin,metal,dark,pale=map(mat,["Clay","Metal","Recess","Nose"])
line=tint("Joint",(.132,.166,.198))
trim=tint("Trim",(.332,.397,.459))
panel=tint("Panel",(.413,.482,.553))
strip=tint("Strip",(.82,.846,.71))
pad=tint("Padding",(.127,.153,.136))
def link(n,data,g=common):
    o=bpy.data.objects.new("SM_TJ_"+n,data)
    g.objects.link(o)
    o.parent=root
    return o
def mesh(n,v,f,m,g=common):
    d=bpy.data.meshes.new(n)
    d.from_pydata(v,[],f)
    d.materials.append(m)
    d.update()
    return link(n,d,g)
def edge(o,w):
    mod=o.modifiers.new("Rounded arris","BEVEL")
    mod.width=w
    mod.segments=3
    mod.harden_normals=True
    o.modifiers.new("Surface normals","WEIGHTED_NORMAL")
    return o
def pt(s,y,z): return Vector((6.6-s,y,z))
def box(n,s,y,z,l,w,h,m,g=common,r=.01):
    v=[(x*l/2,b*w/2,c*h/2) for c in (-1,1) for x,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    o=mesh(n,v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,i+4) for i in range(4)],m,g)
    o.location=pt(s,y,z)
    return edge(o,min(l*.45,w*.45,h*.45,r))
def cord(n,points,r,m,g=common,loop=False):
    data=bpy.data.curves.new(n,"CURVE")
    data.dimensions="3D"
    data.bevel_depth=r
    data.bevel_resolution=2
    data.use_fill_caps=True
    path=data.splines.new("POLY")
    path.points.add(len(points)-1)
    for a,p in zip(path.points,points):a.co=(*p,1)
    path.use_cyclic_u=loop
    data.materials.append(m)
    return link(n,data,g)
def hoop(n,s,y,z,rad,r,m,g=down):
    return cord(n,[pt(s+rad*cos(i*pi/24),y,z+rad*sin(i*pi/24)) for i in range(48)],r,m,g,True)
def ring(n,o,index,r,m):
    cord(n,[v.co.copy() for v in part(o).data.vertices[index*40:index*40+40]],r,m,loop=True)
def patch(n,s,y,z,length,height,m,surf="Body",lift=.004):
    sign=1 if y>0 else -1
    v=[]
    for level in (-1,1):
        for i in range(13):
            loc=pt(s+length*(i/12-.5),sign*2,z+level*height/2)
            ok,p,normal,_=part(surf).ray_cast(loc,Vector((0,-sign,0)))
            if not ok: raise ValueError(n)
            v.append(p+Vector((0,sign*lift,0)))
    obj=mesh(n,v,[(i,i+1,i+14,i+13)[::sign] for i in range(12)],m)
    for f in obj.data.polygons:f.use_smooth=True
    return obj
# Reference V01, V07–09. Keep thin joins legible at close range.
ring("NoseJoin","Body",0,.0065,trim)
ring("SpineBreak","Spine",10,.005,trim)
ring("AftJoin","Body",32,.005,trim)
ring("CollarLine","Rim",1,.009,line)
ring("RearBead","Rim",3,.009,trim)
for i in range(0,40,2):
    p=[part("Rim").data.vertices[40*j+i].co.copy() for j in (1,2,3)]
    cord("RearDivision_%02d"%i,p,.0055,line)
rim=part("Rim").data
rim.materials.append(trim)
for f in rim.polygons:
    if f.index//40==1 and f.index%4<2:f.material_index=1
for name in ["FinBoundary","FinTopBreak","FinFootBreak"]:
    for side in ["_L","_R"]:
        o=part(name+side)
        o.data.materials[0]=line
        for row in [0,16]:
            vs=o.data.vertices[row:row+16]
            mid=sum((v.co for v in vs),Vector())/16
            for v in vs:v.co=mid+(v.co-mid)*.64
        o.data.update()
for name in ["Bow","AftFrame"]:
    o=part(name)
    o.modifiers.new("Inner frame","SOLIDIFY").thickness=.014
    cord(name+"Seal",[v.co.copy() for v in o.data.vertices[:41]],.009,dark)
part("Headrest").data.materials[0]=line
part("Backrest").data.materials[0]=pad
part("Cushion").data.materials[0]=pad
box("HeadPad",3.837,0,2.65,.053,.236,.148,pad,r=.023)
box("GlareShield",2.992,0,2.578,.217,.496,.027,dark,r=.011)
edge(part("Blade"),.012)
# The rear panels are independent closed shells. Retain a recessed backing inside each wing.
def rear_panel(side,start,end,name):
    obj=part("Wing"+side)
    d=obj.data
    v=[d.vertices[row*17+j].co.copy() for row in range(start,end+1) for j in (7,8,9,10)]
    faces=[]
    for j in range(end-start):
        for i in range(4):
            a=4*j+i
            b=4*j+(i+1)%4
            faces.append((a,b,b+4,a+4))
    faces.extend([(3,2,1,0),tuple(range(len(v)-4,len(v)))])
    new=mesh(name+side,v,faces,panel)
    bm=bmesh.new()
    bm.from_mesh(new.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(new.data)
    bm.free()
    edge(new,.002)
for sign,side in [(1,"_L"),(-1,"_R")]:
    rear_panel(side,7,19,"InnerEdge")
    rear_panel(side,20,29,"OuterEdge")
    wing=part("Wing"+side).data
    wing.materials[1]=line
    for row in range(7,30):
        for a,b in [(7,10),(8,9)]:
            top,bottom=[wing.vertices[row*17+i].co for i in [a,b]]
            centre=(top.z+bottom.z)*.5
            for p in [top,bottom]:
                p.z=centre+(p.z-centre)*.57
                if a==8:p.x+=.009
    wing.update()
    for ix in [1,15]:
        pts=[wing.vertices[row*17+ix].co.copy() for row in range(11,30)]
        cord("LeadingJoint%d"%ix+side,pts,.0048,trim)
    for row in (16,24):
        pts=[wing.vertices[row*17+j].co.copy() for j in [16,0,1]]
        cord("LeadingBreak%d"%row+side,pts,.005,line)
    cord("TipCap"+side,[v.co.copy() for v in wing.vertices[-17:]],.006,trim,loop=True)
    # Seat silhouette and seals seen through the closed shell.
    cord("Seal"+side,[v.co.copy()+Vector((0,-sign*.012,.018)) for v in list(part("Sill"+side).data.vertices)[10::40]],.012,dark)
    box("SeatRail"+side,3.875,.231*sign,2.46,.043,.035,.464,metal,r=.014).rotation_euler.y=-.24
    box("ShoulderPad"+side,3.678,.104*sign,2.47,.039,.068,.263,trim,r=.015).rotation_euler.y=-.24
    # Stencilled markings and insignia are outside this pass.
    patch("StripSeat"+side,2.925,sign,1.758,.384,.079,line)
    patch("ForwardStrip"+side,2.925,sign,1.758,.343,.05,strip,lift=.009)
    patch("AftStrip"+side,11.875,sign,2.311,.301,.038,strip)
    patch("FinStrip"+side,11.61,sign,3.579,.154,.044,strip,"Fin")
    patch("AftInset"+side,10.32,sign,2.622,.295,.098,metal,"FinBase",.007)
    patch("AftLip"+side,10.31,sign,2.659,.305,.039,pale,"FinBase",.013)
    for j in range(2):
        for k in range(3):
            patch("RearMark%d%d"%(j,k)+side,11.25+j*.139,sign,2.32+k*.061,.05,.023,line)
    # Small dorsal oval and grouped shallow breaks.
    def on_root(s,y,lift):
        ok,p,_,_=part("Wing"+side).ray_cast(pt(s,sign*y,4),Vector((0,0,-1)))
        if not ok: raise ValueError("Shoulder")
        return p+Vector((0,0,lift))
    pts=[on_root(5.48+.142*cos(i*pi/16),.924+.083*sin(i*pi/16),.006) for i in range(32)]
    mesh("Oval"+side,pts+[on_root(5.48,.924,.006)],[(32,(i+1)%32,i)[::sign] for i in range(32)],dark)
    cord("OvalRim"+side,pts,.009,metal,loop=True)
    for i in range(-2,3):
        cord("OvalBar%d"%i+side,[on_root(5.48+i*.045,.924+j*.012,.012) for j in range(-5,6)],.006,trim)
    # Raised wheel rims, inset centres and layered door faces in the parked look.
    for label,s,y,z,r in [("Main",7.78,1.353+.139,.377,.158),("Front",3.19,.119+.086,.225,.091)]:
        hoop(label+"Rim"+side,s,sign*y,z,r,.012,pale)
        hoop(label+"Inset"+side,s,sign*(y+.012),z,r*.63,.009,metal)
        hoop(label+"Boss"+side,s,sign*(y+.015),z,r*.29,.013,metal)
        part(label+side+"Centre").data.materials[0]=trim
    for key in ["MainDoor","FrontDoor"]:
        door=part(key+side)
        if key=="MainDoor":
            for v in door.data.vertices:
                v.co.y-=sign*.139*max(0,min(1,(1.56-v.co.z)/.72))
            door.data.update()
        edge(door,.012)
        half=len(door.data.vertices)//2
        loop=[v.co.copy() for v in door.data.vertices[:half]]
        mid=sum(loop,Vector())/half
        cord(key+"Inset"+side,[mid+(p-mid)*.81+Vector((0,-sign*.006,0)) for p in loop],.011,trim,down,True)
    box("LightFrame"+side,3.23,sign*.094,.728,.135,.168,.207,metal,down,r=.025)
    box("LightFace"+side,3.159,sign*.094,.728,.02,.136,.159,strip,down)
for name in ["ClosedFront","ClosedMain_L","ClosedMain_R"]:
    obj=part(name)
    obj.data.materials[0]=panel
    border=list(range(9))+list(range(17,81,9))+list(range(79,71,-1))+list(range(63,0,-9))
    pts=[obj.data.vertices[i].co.copy() for i in border]
    cord(name+"Joint",pts,.006,metal,up,True)
    recess=link(name+"Shade",obj.data.copy(),down)
    recess.data.materials[0]=line
    cord(name+"Rim",pts,.014,metal,down,True)

# Secondary correction after the first visual review.
def taper(name,factor):
    d=part(name).data
    half=len(d.vertices)//2
    for vs in (d.vertices[:half],d.vertices[half:]):
        c=sum((v.co for v in vs),Vector())/half
        for v in vs:v.co=c+(v.co-c)*factor
    d.update()
def sleeve(n,start,end,r,m,g=down):
    return cord(n,[pt(*start),pt(*end)],r,m,g)
for name in ("Bow","AftFrame"):
    d=part(name).data
    for i in range(41):
        a,b=d.vertices[i].co,d.vertices[i+41].co
        mid=(a+b)*.5
        a[:]=mid+(a-mid)*.68
        b[:]=mid+(b-mid)*.68
    d.update()
for side in ["_L","_R"]:
    sill=part("Sill"+side).data
    for row in range(len(sill.vertices)//40):
        vs=sill.vertices[row*40:(row+1)*40]
        mid=sum((v.co for v in vs),Vector())/40
        for v in vs:v.co=mid+(v.co-mid)*.76
    sill.update()
taper("Projection",.83)
for n in ["RearBead","CollarLine"]:
    part(n).data.bevel_depth=.005
for i in range(0,40,2):
    part("RearDivision_%02d"%i).data.bevel_depth=.0034
# Narrow painted rim and inner return, using the same shared border on the dark inset.
for sign,side in [(1,"_L"),(-1,"_R")]:
    lip=part("Lip"+side).data
    mouth=part("Mouth"+side).data
    for row,f in enumerate([0,.05,.24,.42,.46,.43]):
        for i in range(40):
            v=lip.vertices[row*40+i].co
            ref=lip.vertices[i].co
            v.y+=(ref.y-v.y)*f
            v.z+=(ref.z-v.z)*f
            if row==5:mouth.vertices[i].co=v
    lip.update()
    mouth.update()
    cord("CheekSeam"+side,[v.co.copy() for v in part("Cheek"+side).data.vertices[40:80]],.005,trim,loop=True)
    # Vertical inset and a thin skin return seen in the head-on and taxi frames.
    points=[pt(4.53-.24*(u-.5),sign*(.679-.034*cos(pi*u)),1.535+.715*u) for u in (0,.12,.25,.37,.5,.63,.75,.88,1)]
    cord("ShoulderShade"+side,points,.024,line)
    cord("ShoulderReturn"+side,[v+Vector((.016,-sign*.027,0)) for v in points],.021,skin)
    sleeve("ShoulderTop"+side,(4.41,.629*sign,2.233),(4.59,.819*sign,2.233),.018,trim,common)
    # Project fine surface breaks onto the existing unscaled shell.
    for j,(s,lo,hi) in enumerate([(2.29,1.56,2.245),(4.18,1.57,2.285),(10.84,2.223,2.483),(11.62,2.26,2.454)]):
        pts=[]
        for k in range(18):
            z=lo+(hi-lo)*k/17
            ok,p,_,_=part("Body").ray_cast(pt(s+.034*(z-2),2*sign,z),Vector((0,-sign,0)))
            if ok:pts.append(p)
        cord("SkinBreak%d"%j+side,pts,.0048,trim)
    for row in range(2):
        patch("AftSeam%d"%row+side,10.99,sign,2.292+.134*row,.287,.009,trim)
    patch("SillJoint"+side,3.334,sign,2.219,1.549,.009,trim)
    # Inset glazing surround, narrow highlights and a muted round accent.
    loc=part("Body").ray_cast(pt(3.057,2*sign,1.986),Vector((0,-sign,0)))[1]
    hoop("SmallInset"+side,3.057,loc.y,1.986,.048,.009,line,common)
    patch("SmallFace"+side,3.057,sign,1.986,.053,.049,trim)
    # Main and nose gear are static visual groups. All concealed structure is omitted.
    taper("Leg"+side,.79)
    taper("Cuff"+side,.74)
    taper("Fork"+side,.82)
    for k,(s,y,z) in enumerate([(7.616,.995,.724),(7.554,.899,.969),(7.472,.795,1.194)]):
        sleeve("MainBand%d"%k+side,(s+.012,sign*(y+.017),z-.03),(s-.012,sign*(y-.017),z+.03),.087,pale)
    sleeve("BrightCore"+side,(7.768,1.11*sign,.373),(7.603,.972*sign,.75),.061,trim)
    sleeve("MainLink"+side,(7.73,1.089*sign,.434),(7.909,1.076*sign,.652),.025,metal)
    sleeve("MainLinkUpper"+side,(7.909,1.076*sign,.652),(7.631,.985*sign,.743),.023,pale)
    sleeve("MainBoss"+side,(7.78,1.06*sign,.377),(7.78,1.181*sign,.377),.109,trim)
    sleeve("Frame"+side,(7.102,.546*sign,1.426),(7.57,.85*sign,.994),.026,trim)
    for j,(s,y,z,r) in enumerate([(7.78,1.506,.377,.091),(3.19,.211,.225,.051)]):
        for k in range(8):
            a=k*pi/4
            x=s+r*cos(a)
            h=z+r*sin(a)
            sleeve("HubInset%d_%d"%(j,k)+side,(x,sign*(y-.013),h),(x,sign*y,h),r*.189,line)
    for label,s,y,h,r in [("Main",7.78,1.175,.377,.055),("Front",3.19,.018,.225,.045)]:
        sleeve(label+"CentreCap"+side,(s,sign*y,h),(s,sign*(y+.029),h),r,metal)
    sleeve("ForkEdge"+side,(3.184,.115*sign,.234),(3.223,.082*sign,.409),.04,pale)
    sleeve("ForkStay"+side,(3.223,.082*sign,.409),(3.356,.051*sign,.518),.027,pale)
    sleeve("UpperFork"+side,(3.356,.051*sign,.518),(3.269,.041*sign,.586),.027,metal)
    box("LightMask"+side,3.144,.094*sign,.728,.019,.148,.183,line,down,r=.009)
    box("LightGlass"+side,3.129,.094*sign,.728,.021,.116,.145,strip,down,r=.01)
    for key in ["MainDoor","FrontDoor"]:
        door=part(key+side)
        count=len(door.data.vertices)//2
        ringpts=[v.co.copy() for v in door.data.vertices[:count]]
        mid=sum(ringpts,Vector())/count
        for j in range(2):
            a=ringpts[0].lerp(ringpts[1],.32+j*.36)
            b=ringpts[-1].lerp(ringpts[-2],.32+j*.36)
            cord(key+"Rib%d"%j+side,[mid+(v-mid)*.81-Vector((0,sign*.008,0)) for v in [a,b]],.011,trim,down)
        pts=[v.co.copy() for v in door.data.vertices[count:]]
        cord(key+"Edge"+side,[mid+(v-mid)*.93+Vector((0,sign*.004,0)) for v in pts],.0055,trim,down,True)
for i,z in enumerate([.524,.603,.894,1.026,1.298]):
    s=3.259+.166*(z-.492)
    sleeve("NoseBand%d"%i,(s-.004,0,z-.024),(s+.004,0,z+.024),.089,metal if i%2 else trim)
taper("FrontLeg",.74)
sleeve("FrontPost",(3.316,0,.85),(3.429,0,1.504),.071,trim)
for name in ["ClosedFront","ClosedMain_L","ClosedMain_R"]:
    shade=part(name+"Shade")
    shade.data.materials[0]=trim
    for k in (2,5):
        pts=[v.co.copy()-Vector((0,0,.002)) for v in shade.data.vertices[k*9:k*9+9]]
        cord(name+"Recess%d"%k,pts,.011,metal,down)

def study(scene,n,target,vector,width):
    cam=scene.camera.copy()
    cam.data=cam.data.copy()
    cam.name=n
    scene.camera.users_collection[0].objects.link(cam)
    cam.hide_set(True,view_layer=scene.view_layers[0])
    cam.data.type="ORTHO"
    cam.data.ortho_scale=width
    cam.location=Vector(target)+Vector(vector).normalized()*28
    cam.rotation_euler=(-Vector(vector)).to_track_quat("-Z","Y").to_euler()
    return cam
study(air,"close",(2.56,0,2.07),(.22,-1,.26),5.7)
study(park,"wheels",(.83,0,.79),(.71,-1,-.04),6.65)
study(air,"upper",(-3.72,0,2.1),(-.52,-.4,1),10.15)
study(air,"back",(-4.87,0,2.65),(-.49,-1,.28),5.78)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
def snap(scene,view,label=None,size=100):
    scene.camera=scene.objects[view]
    scene.render.resolution_percentage=size
    scene.render.filepath=str(out/((label or view)+".png"))
    bpy.ops.render.render(scene=scene.name,write_still=True)
for scene,views in [(air,["quarter","close","upper","back","Study profile","side","opposite","bank","underside","lips","front","rear","cockpit","top"]),(park,["parked_quarter","wheels","parked_front","parked_side","parked_opposite","parked_underside","parked_rear"])]:
    for view in views:snap(scene,view,"profile" if view=="Study profile" else view)
    snap(scene,views[0],"reduced" if scene==air else "parked_reduced",30)
for scene in [air,park]:
    scene.render.engine="BLENDER_WORKBENCH"
    sh=scene.display.shading
    sh.color_type="SINGLE"
    sh.single_color=(.56,.59,.63)
    sh.show_cavity=True
    sh.cavity_type="BOTH"
    sh.show_specular_highlight=True
    sh.show_object_outline=False
    prefix="" if scene==air else "parked_"
    snap(scene,prefix+"quarter",prefix+"clay")
    snap(scene,prefix+"bank",prefix+"clay_bank")
# Temporary line overlay on the actual source cages. Never saved to the model.
for scene in [air,park]:
    scene.view_layers[0].update()
    scene.display.shading.color_type="MATERIAL"
    prefix="" if scene==air else "parked_"
    lines=bpy.data.curves.new("Review cage","CURVE")
    lines.dimensions="3D"
    lines.bevel_depth=.005
    lines.bevel_resolution=0
    lines.materials.append(dark)
    for o in list(scene.objects):
        if o.type!="MESH" or o.hide_render:continue
        for e in o.data.edges:
            spline=lines.splines.new("POLY")
            spline.points.add(1)
            for p,i in zip(spline.points,e.vertices):
                p.co=(*(o.matrix_world@o.data.vertices[i].co),1)
    scene.collection.objects.link(bpy.data.objects.new("Review cage",lines))
    snap(scene,prefix+"quarter",prefix+"wire",150)
