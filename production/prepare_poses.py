"""Static animation preparation in a new file. No animation data or simulator mapping."""
import bpy,bmesh,sys,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
src=Path(bpy.data.filepath)
assert bpy.app.background and src.name=='Tejas-P3-r12.blend'
digest=hashlib.sha256(src.read_bytes()).hexdigest()
assert digest=='b26426a797d163bb362529c6f104e9091894fdcdf4b91c259527a5281f27bf7f'
rev="P4-prep-r%02d"%int(sys.argv[-1])
dest=src.with_name("Tejas-"+rev+".blend")
out=src.parent/"evidence"/rev
assert not dest.exists()
out.mkdir(exist_ok=False)
air,park=bpy.data.scenes["01 Airborne"],bpy.data.scenes["02 Parked"]
def obj(n):return bpy.data.objects["SM_TJ_"+n]
root=bpy.data.objects["TJ • Root"]
base=root.users_collection[0]
up=obj("ClosedFront").users_collection[0]
down=obj("FrontLeg").users_collection[0]
for scene in [air,park]:scene.view_layers[0].update()
def save_positions():
    return {o.name:o.matrix_world.copy() for g in [base,up,down] for o in g.objects if o.type in ("MESH","CURVE")}
positions=save_positions()
def render(scene,cam,label):
    old,prev=scene.camera,scene.render.filepath
    scene.camera=scene.objects[cam]
    scene.render.filepath=str(out/(label+".png"))
    bpy.ops.render.render(scene=scene.name,write_still=True)
    scene.camera,scene.render.filepath=old,prev
shots=[(air,"quarter"),(park,"parked_quarter"),(air,"upper"),(air,"back"),(air,"cockpit"),(park,"wheels")]
for scene,cam in shots:render(scene,cam,"before_"+cam)
def check_shell(mesh):
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges),mesh.name
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert abs(bm.calc_volume())>1e-6
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
# Remove the duplicate rear volume. Cap the now-visible side and end faces.
for side in ["_L","_R"]:
    m=obj("Wing"+side).data
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table()
    v=list(bm.verts)
    cut=set(v[17*r+i] for r in range(7,30) for i in (7,8,9,10))
    faces=[f for f in bm.faces if all(p in cut for p in f.verts)]
    assert len(faces)==66,len(faces)
    bmesh.ops.delete(bm,geom=faces,context="FACES_ONLY")
    for r in range(7,29):
        f=bm.faces.new([v[17*r+i] for i in (7,10,27,24)])
        f.material_index=1
    for r in [7,29]:
        f=bm.faces.new([v[17*r+i] for i in (7,8,9,10)])
        f.material_index=1
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
    bmesh.ops.delete(bm,geom=[p for p in bm.verts if not p.link_edges],context='VERTS')
    bm.to_mesh(m)
    bm.free()
    check_shell(m)
    for n in ["InnerEdge","OuterEdge"]:check_shell(obj(n+side).data)
# Split the fin along its existing visible rear boundary. Evaluate both halves from the same original.
fin=obj("Fin")
coords=[(-5.30,2.832),(-6.048,4.116),(-6.8,4.116),(-6.8,2.832)]
cutter=bpy.data.meshes.new("Transient split")
cutter.from_pydata([(x,y,z) for y in (-.34,.34) for x,z in coords],[],[(0,1,2,3),(7,6,5,4)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
check_shell(cutter)
tool=bpy.data.objects.new("Transient split",cutter)
base.objects.link(tool)
pieces=[]
for op in ("DIFFERENCE","INTERSECT"):
    mod=fin.modifiers.new("Visible division","BOOLEAN")
    mod.solver="EXACT"
    mod.operation=op
    mod.object=tool
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    d=bpy.data.meshes.new_from_object(fin.evaluated_get(dg),depsgraph=dg)
    fin.modifiers.remove(mod)
    check_shell(d)
    pieces.append(d)
bpy.data.objects.remove(tool,do_unlink=True)
bpy.data.meshes.remove(cutter)
fin.data=pieces[0]
panel=bpy.data.objects.new("SM_TJ_FinRear",pieces[1])
base.objects.link(panel)
panel.parent=root
# An inner border belongs to the movable glazing. The existing bow and sill stay fixed.
canopy=obj("Canopy")
def rim(name,pts):
    d=bpy.data.curves.new(name,"CURVE")
    d.dimensions="3D"
    d.bevel_depth=.011
    d.bevel_resolution=3
    d.use_fill_caps=True
    s=d.splines.new("POLY")
    s.points.add(len(pts)-1)
    for p,x in zip(s.points,pts):p.co=(*x,1)
    d.materials.append(bpy.data.materials["M_TJ_Joint"])
    o=bpy.data.objects.new("SM_TJ_"+name,d)
    base.objects.link(o)
    o.parent=root
for i,side in [(0,"_L"),(40,"_R")]:
    rim("CanopyRail"+side,[v.co.copy() for v in list(canopy.data.vertices)[i::41]])
rim("CanopyArch",[v.co.copy() for v in canopy.data.vertices[:41]])
# Local control origins are art handles. They imply no measurements or operating limits.
handles={}
def attach(o,parent):
    o.parent=parent
    o.matrix_parent_inverse=parent.matrix_world.inverted()
def handle(n,g,location,parent=root,axis='X'):
    o=bpy.data.objects.new("CTRL_TJ_"+n,None)
    g.objects.link(o)
    o.empty_display_type="CIRCLE"
    o.empty_display_size=.14
    o.location=Vector(location)
    attach(o,parent)
    o["study"]="Static art handle. No approved travel or timing."
    o["review_axis"]=axis
    handles[n]=o
    (park if g==down else air).view_layers[0].update()
    return o
def oblique(n,a,b):
    # A fixed coordinate frame gives each panel a zeroed, local X rotation channel.
    holder=bpy.data.objects.new("FRAME_TJ_"+n,None)
    base.objects.link(holder)
    holder.empty_display_type="PLAIN_AXES"
    holder.empty_display_size=.075
    holder.parent=root
    holder.location=(a+b)*.5
    holder.rotation_euler=(b-a).to_track_quat("X","Z").to_euler()
    air.view_layers[0].update()
    c=handle(n,base,(0,0,0))
    c.parent=holder
    air.view_layers[0].update()
    return c
def assign(n,names):
    for k in names:attach(obj(k),handles[n])
handle("Canopy",base,(2.87,-.421,2.373))
assign("Canopy",["Canopy","CanopyArch","CanopyRail_L","CanopyRail_R","AftFrame","AftFrameSeal"])
oblique("FinRear",Vector((-5.30,0,2.832)),Vector((-6.048,0,4.116)))
assign("FinRear",["FinRear"]+[n+side for side in ["_L","_R"] for n in ["FinBoundary","FinTopBreak","FinFootBreak"]])
for side in ["_L","_R"]:
    for label in ("InnerEdge","OuterEdge"):
        n=label+side
        pts=obj(n).data.vertices
        a,b=[(pts[i].co+pts[i+3].co)*.5 for i in [0,len(pts)-4]]
        oblique(n,*([a,b] if side=="_L" else [b,a]))
        assign(n,[n])
nose=handle("FrontSupport",down,(3.16,0,1.477),axis="Y")
turn=handle("FrontCarrier",down,(3.34,0,.584),nose,"Z")
assign("FrontSupport",["FrontLeg","FrontBrace","FrontPost"]+["NoseBand%d"%i for i in range(5)])
assign("FrontCarrier",["FrontAxle"])
for sign,side in [(1,"_L"),(-1,"_R")]:
    leg=handle("MainSupport"+side,down,(-.73,sign*.62,1.51))
    assign("MainSupport"+side,[s+side for s in ["Axle","Leg","Cuff","Strut","MainLink","MainLinkUpper","Frame","BrightCore","MainBand0","MainBand1","MainBand2"]]+["MainBoss"+side+".001"])
    assign("FrontCarrier",[s+side for s in ["Fork","ForkEdge","ForkStay","UpperFork"]])
    lamp=handle("Light"+side,down,(3.37,sign*.094,.728),nose)
    assign("Light"+side,[s+side for s in ["LightFrame","LightFace","LightGlass","LightMask"]])
    for i,(key,parent) in enumerate([("Main",leg),("Front",turn)]):
        roll=key+"Wheel"+side
        tyre=key+side+"Tyre"
        vs=obj(tyre).data.vertices
        centre=sum((v.co for v in vs),Vector())/len(vs)
        handle(roll,down,centre,parent,"Y")
        assign(roll,[key+side+k for k in ["Tyre","Hub","Centre"]]+[key+k+side for k in ["Rim","Inset","Boss","CentreCap"]]+["HubInset%d_%d"%(i,j)+side for j in range(8)])
        door=key+"Door"+side
        pts=obj(door).data.vertices
        handle(door,down,(pts[0].co+pts[1].co)*.5)
        assign(door,[key+"Door"+k+side for k in ["","Edge","Inset","Rib0","Rib1"]])
# Fixed recess shading and airborne closure skins stay separate until intermediate shapes exist.
fixed=[o.name for o in down.objects if o.type in ("MESH","CURVE") and o.parent==root]
assert len(fixed)==12 and all(n.startswith("SM_TJ_Closed") for n in fixed),fixed
for scene in [air,park]:scene.view_layers[0].update()
def delta(a,b):return max(abs(a[i][j]-b[i][j]) for i in range(4) for j in range(4))
rest=save_positions()
drift=max(delta(rest[n],m) for n,m in positions.items())
assert drift<1e-5,drift
assert not bpy.data.actions
root["revision"]=rev+" | neutral controls only"
report=dict(source=src.name,hash=digest,rest_error=drift,controls={},fixed_recess=fixed,closed=[o.name for o in up.objects])
for n,h in handles.items():
    report["controls"][n]={"parent":h.parent.name,"members":sorted(o.name for o in h.children)}
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
for scene,cam in shots:render(scene,cam,"after_"+cam)
# Work only in memory past this point. Rigid isolation test, no animation.
for n,h in handles.items():
    scene=park if h.name in park.objects else air
    initial=h.matrix_world.copy()
    descendants=set(o.name for o in h.children_recursive)
    h.rotation_euler["XYZ".index(h["review_axis"])]=radians(7)
    scene.view_layers[0].update()
    change=h.matrix_world@initial.inverted()
    current=save_positions()
    err=max(delta(current[k],change@m if k in descendants else m) for k,m in rest.items())
    assert err<1e-5,(n,err)
    report["controls"][n]["isolation_error"]=err
    h.rotation_euler=(0,0,0)
    scene.view_layers[0].update()
    assert max(delta(m,rest[k]) for k,m in save_positions().items())<1e-5
# Static visibility tests only. No real travel is asserted.
handles["Canopy"].rotation_euler.x=radians(54)
render(park,"parked_cockpit","study_glass")
render(park,"parked_quarter","study_parked")
cam=park.camera.copy()
cam.data=cam.data.copy()
cam.name="Canopy review"
park.collection.objects.link(cam)
cam.data.ortho_scale=3.85
view=Vector((.55,1,.29))
cam.location=Vector((3.36,0,2.59))+view.normalized()*28
cam.rotation_euler=(-view).to_track_quat("-Z","Y").to_euler()
render(park,cam.name,"study_port")
handles["Canopy"].rotation_euler.x=0
for side in ["_L","_R"]:
    handles["InnerEdge"+side].rotation_euler.x=radians(-14)
    handles["OuterEdge"+side].rotation_euler.x=radians(-8)
handles["FinRear"].rotation_euler.x=radians(13)
render(air,"upper","study_edges")
render(air,"back","study_fin")
(out/"controls.json").write_text(json.dumps(report,indent=2))
