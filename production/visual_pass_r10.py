"""Run with background Blender on the preserved r09, once per new revision."""
from pathlib import Path
from math import sin,cos,pi,exp
from mathutils import Quaternion
import bpy,sys,hashlib
src=Path(bpy.data.filepath)
assert bpy.app.background and src.name=="Tejas-P3-r09.blend"
digest=hashlib.sha256(src.read_bytes()).hexdigest()
assert digest=="b5645591d666357115d03009e98b928b11732ad7053398ebdf0196dcecca47d3"
rev="P3-r%02d"%int(sys.argv[-1])
out=src.parent/"evidence"/rev
dest=src.with_name("Tejas-"+rev+".blend")
assert not dest.exists()
out.mkdir(exist_ok=False)
air=bpy.data.scenes["01 Airborne"]
import json
from mathutils import Vector
park=bpy.data.scenes["02 Parked"]
def part(n):return bpy.data.objects["SM_TJ_"+n]
def measurements():
    park.view_layers[0].update()
    deps=park.view_layers[0].depsgraph
    groups={}
    for obj in park.objects:
        if obj.type not in ("MESH","CURVE") or obj.hide_render: continue
        ev=obj.evaluated_get(deps)
        d=ev.to_mesh()
        groups[obj.name]=[ev.matrix_world@v.co for v in d.vertices]
        ev.to_mesh_clear()
    def bounds(points):
        runs=[(min(v[i] for v in points),max(v[i] for v in points)) for i in range(3)]
        return [round(b-a,6) for a,b in runs]
    ans=dict(envelope=bounds([p for vs in groups.values() for p in vs]),mesh=bounds([p for o in park.objects if o.type=="MESH" and o.name in groups for p in groups[o.name]]))
    ans["tyres"]={k:round(min(p.z for p in vs),5) for k,vs in groups.items() if "Tyre" in k}
    for side in ["_L","_R"]:
        w=part("Wing"+side)
        vent=part("Oval"+side)
        pts=[]
        for v in vent.data.vertices:
            p=v.co
            ok,q,_,_=w.ray_cast(Vector((p.x,p.y,4)),Vector((0,0,-1)))
            assert ok
            body=part("Body")
            sign=1 if p.y>0 else -1
            ok,r,_,_=body.ray_cast(Vector((p.x,2*sign,p.z)),Vector((0,-sign,0)))
            assert ok
            pts.append((p.z-q.z,sign*(p.y-r.y)))
        ans[side]=dict(vent_clearance=round(min(a for a,b in pts),5),body_offset=[round(min(b for a,b in pts),5),round(max(b for a,b in pts),5)],root_le=[round(v,4) for v in w.data.vertices[3*17].co],vent_centre=[round(v,4) for v in vent.data.vertices[0 if len(vent.data.vertices)>33 else -1].co])
    return ans

report=dict(base=src.name,sha256=digest,before=measurements())
def study(scene,n,target,axis,w,roll=0):
    cam=scene.camera.copy()
    cam.data=cam.data.copy()
    cam.name=n
    scene.camera.users_collection[0].objects.link(cam)
    cam.hide_set(True,view_layer=scene.view_layers[0])
    cam.data.type="PERSP"
    cam.data.lens=380
    cam.data.sensor_width=36
    cam.location=Vector(target)+Vector(axis).normalized()*w*380/36
    cam.rotation_euler=((-Vector(axis)).to_track_quat("-Z","Y")@Quaternion((0,0,1),roll)).to_euler()
    return n
views=[(air,"V08","root"),(air,"high","raised"),(air,"Study profile","side"),
 (air,"opposite","port"),(air,"top","top"),(air,"front","front"),
 (park,study(park,"V05 study",(1.4,0,1.58),(1,-.091,-.018),6.16,.012),"taxi"),
 (park,study(park,"V06 study",(1.12,0,1.52),(1,-.318,-.019),5.95,.006),"taxi_quarter"),
 (air,study(air,"V03 study",(-.45,0,3.46),(.04,1,1.65),16.05,-.046),"bank"),
 (air,"quarter","quarter"),(park,"parked_quarter","parked"),
 (air,study(air,"port shoulder",(1.62,0,2.1),(.25,1,.29),5.68),"left"),
 (air,study(air,"starboard shoulder",(1.62,0,2.1),(.25,-1,.29),5.68),"right"),
 (air,study(air,"Raking study",(.42,0,2.15),(-.56,-1,.46),8.3),"grazing")]
def shoot(prefix):
    fingerprint={}
    for scene,n,label in views:
        cam=scene.objects[n]
        old=scene.camera
        scene.camera=cam
        former=scene.render.filepath
        h=scene.render.resolution_y
        scene.render.resolution_y=608 if label in ["root","taxi","taxi_quarter","bank","raised","side"] else 720
        scene.view_layers[0].update()
        key=bpy.data.objects["Key"]
        edge=bpy.data.objects["Edge"]
        lighting=(key.data.energy,edge.data.energy,edge.data.size,edge.location.copy(),edge.rotation_euler.copy())
        if label=="grazing":
            key.data.energy=270
            edge.location=Vector((6,2.9,3.65))
            edge.rotation_euler=(Vector((0,0,2))-edge.location).to_track_quat("-Z","Y").to_euler()
            edge.data.energy=1140
            edge.data.size=2.1
        fingerprint[label]=[n,[list(row) for row in cam.matrix_world],cam.data.type,cam.data.lens,cam.data.ortho_scale,scene.render.resolution_y,key.data.energy,edge.data.energy,list(edge.location)]
        scene.render.filepath=str(out/(prefix+label+".png"))
        bpy.ops.render.render(scene=scene.name,write_still=True)
        key.data.energy,edge.data.energy,edge.data.size,edge.location,edge.rotation_euler=lighting
        scene.camera=old
        scene.render.filepath=former
        scene.render.resolution_y=h
    return fingerprint
baseline=shoot("before_")
# 1. Shape the short curved rise of each inner leading edge below the rear sill.
# Keep the forward apex close to its existing longitudinal position. Fade before panel seams.
for suffix in ["_L","_R"]:
    wing=part("Wing"+suffix).data
    for row in range(11):
        span=abs(wing.vertices[row*17].co.y)
        weight=exp(-((span-.575)/.396)**2)
        for index,blend in [(0,1),(1,.97),(2,.71),(3,.19),(15,.71),(16,.97)]:
            p=wing.vertices[row*17+index].co
            p.z+=.037*weight*blend
            # A slightly rounder underside return reduces the pinched shadow at the apex.
            if index in (15,16):
                p.z-=(.018 if index==15 else .009)*weight
            elif index==1:
                p.z+=.003*weight
            p.x-=.023*weight*blend
    wing.update()
# 2. Relax the shoulder turning into the wing. Broad aft taper replaces the hump in plan.
# Work only along existing upper body rings, retaining the well, spine and lower silhouette.
body=part("Body").data
source_positions=[v.co.copy() for v in body.vertices]
for row in range(15,33):
    for idx in range(2,9):
        for k in [idx,20-idx]:
            p=body.vertices[row*40+k].co
            s=6.6-p.x
            sign=1 if p.y>0 else -1
            relief=exp(-((s-6.64)/1.02)**2)
            p.y-=sign*(.114*relief*exp(-((idx-3.5)/1.92)**2))
            p.z-=.038*relief*exp(-((idx-4.05)/1.64)**2)
# Laplacian on upper shoulder ring spacing to soften pinched highlights.
for run in range(3):
    prev=[v.co.copy() for v in body.vertices]
    for row in range(15,33):
        for k in [2,3,4,5,6,7,8,12,13,14,15,16,17,18]:
            i=40*row+k
            p=prev[i]
            body.vertices[i].co=p.lerp((prev[i-1]+prev[i+1])*.5,.24)
# Fade correction into the unchanged perimeter to preserve adjoining surface breaks.
for row in range(15,33):
    weight=min(1,(32-row)/4,(row-15)/3)
    weight=weight*weight*(3-2*weight)
    for k in range(40):
        i=40*row+k
        p=body.vertices[i]
        p.co=source_positions[i].lerp(p.co,weight)
body.update()
# 3. Reproject the existing vent onto the corrected skin. Rounded ends with a flatter lower edge.
for side,sign in [("_L",1),("_R",-1)]:
    def seat(u,v,h):
        x=1.03-.12*u
        z=2.347+.05*v+.007*u
        hit,p,_,_=part("Body").ray_cast(Vector((x,sign*2,z)),Vector((0,-sign,0)))
        assert hit
        return p+Vector((0,sign*h,0))
    rim=part("OvalRim"+side).data
    rim.bevel_depth=.005
    d=part("Oval"+side).data
    # Preserve object identity. Tessellate the patch into strips so it follows the actual side.
    def power(a):return (1 if a>=0 else -1)*abs(a)**.76
    def outline(a):return power(cos(a)),power(sin(a))
    for i,point in enumerate(rim.splines[0].points):
        point.co=(*seat(*outline(2*pi*i/32),.005),1)
    coords=[seat(0,0,.0025)]
    faces=[]
    for layer in range(1,5):
        for i in range(32):
            u,v=outline(2*pi*i/32)
            coords.append(seat(u*layer/4,v*layer/4,.0025))
            a=(layer-1)*32+i+1
            b=(layer-1)*32+(i+1)%32+1
            face=(0,a,b) if layer==1 else (a-32,a,b,b-32)
            faces.append(face[::sign])
    d.clear_geometry()
    d.from_pydata(coords,[],faces)
    for face in d.polygons:face.use_smooth=True
    d.update()
    for j in range(-2,3):
        bars=part("OvalBar%d"%j+side).data
        bars.bevel_depth=.0047
        for i,p in enumerate(bars.splines[0].points):
            v=(i-5)/5*(1-abs(j*.317)**(2/.76))**(.76/2)
            p.co=(*seat(.317*j+.049*v,v,.006),1)
bpy.data.objects["TJ • Root"]["revision"]=rev+" | visual correction from P3-r09"
for scene in [air,park]:scene.view_layers[0].update()
report["after"]=measurements()
report["cameras"]=baseline
assert report["after"]["envelope"]==report["before"]["envelope"]
assert report["after"]["tyres"]==report["before"]["tyres"]
for side in ["_L","_R"]:
    assert report["after"][side]["vent_clearance"]>0
    assert report["after"][side]["body_offset"][0]>0
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
after=shoot("after_")
assert after==baseline
report["matched_pairs"]=len(after)
(out/"checks.json").write_text(json.dumps(report,indent=2))
