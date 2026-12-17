"""Local wing-root correction from the preserved P3-r04 file. Visual estimates only."""
import bpy,sys
from mathutils import Vector,Quaternion
from math import exp,sin,cos,pi
from pathlib import Path
src=Path(bpy.data.filepath)
assert bpy.app.background and src.name=="Tejas-P3-r04.blend"
rev="P3-r%02d"%int(sys.argv[-1])
out=src.parent/"evidence"/rev
dest=src.with_name("Tejas-"+rev+".blend")
assert not dest.exists()
out.mkdir(exist_ok=False)
air=bpy.data.scenes["01 Airborne"]
park=bpy.data.scenes["02 Parked"]
def part(name):return bpy.data.objects["SM_TJ_"+name]
def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)
def snap(scene,cam,label):
    prev=scene.camera
    scene.camera=cam
    scene.render.filepath=str(out/(label+".png"))
    bpy.ops.render.render(scene=scene.name,write_still=True)
    scene.camera=prev
def study(label,centre,axis,width,roll):
    cam=air.camera.copy()
    cam.data=cam.data.copy()
    cam.name=label
    air.camera.users_collection[0].objects.link(cam)
    cam.hide_set(True,view_layer=air.view_layers[0])
    cam.data.type="PERSP"
    cam.data.lens=340
    cam.data.sensor_width=36
    cam.location=Vector(centre)+Vector(axis).normalized()*width*340/36
    cam.rotation_euler=((-Vector(axis)).to_track_quat("-Z","Y")@Quaternion((0,0,1),roll)).to_euler()
    return cam
air.render.resolution_y=608
views=[study("V08",(1.73,0,1.985),(.021,-1,.161),5.63,.043),
       study("V06",(1.87,0,1.68),(1,-.26,.018),5.65,.01),
       study("high",(1.38,0,2.09),(.35,-1,.88),5.65,0)]
for cam in views:snap(air,cam,"before_"+cam.name)
# Grow the upper body shoulders out from the sides of the central shell.
body=part("Body").data
for v in body.vertices:
    p=v.co
    s=6.6-p.x
    f=ease((s-3.98)/1.37)*ease((8.42-s)/2.55)
    y=abs(p.y)
    z=p.z
    if f and z>2.01:
        p.y*=1+.325*f*ease((z-1.97)/.36)
        p.z+=.077*f*ease((z-2.07)/.32)*ease(y/.49)
body.update()
for side,sign in [("_R",-1),("_L",1)]:
    wing=part("Wing"+side).data
    # Remap the nose of each inner section. Retain the outer panel and trailing boundary.
    for row in range(21):
        first=wing.vertices[17*row].co.copy()
        y=abs(first.y)
        t=ease((2.67-y)/1.89)
        for j in [0,1,2,3,4,5,12,13,14,15,16]:
            p=wing.vertices[row*17+j].co
            s=6.6-p.x
            f=t*ease((9.37-s)/3.68)
            if j in [0,1,2,15,16]:
                p.x-=.049*f*ease((5.15-s)/1.0)
            depth=p.z-first.z
            target=2.142-.044*ease((y-.68)/1.6)+depth*(.222 if depth>=0 else .47)
            p.z+=(target-p.z)*f
            if j in [0,1,2,3,14,15,16]:
                p.z+=((2.142-.033*max(0,y-.68))-(first.z+(2.142-.044*ease((y-.68)/1.6)-first.z)*t*ease((9.37-(6.6-first.x))/3.68)))*ease((9.6-s)/1.3)
    wing.update()
    for k in [1,15]:
        for pt,row in zip(part("LeadingJoint%d"%k+side).data.splines[0].points,range(11,30)):
            pt.co=(*wing.vertices[row*17+k].co,1)
    for row in [16,24]:
        for pt,k in zip(part("LeadingBreak%d"%row+side).data.splines[0].points,[16,0,1]):
            pt.co=(*wing.vertices[row*17+k].co,1)
    # Tuck the upper cheek into the new wing underside, preserving the lower curve.
    for name in ["Lip","Mouth","Cheek"]:
        d=part(name+side).data
        for v in d.vertices:
            p=v.co
            p.z-=.068*ease((p.z-1.81)/.337)*ease((7.48-(6.6-p.x))/2.0)
        d.update()
    for i,p in enumerate(part("CheekSeam"+side).data.splines[0].points):
        p.co=(*part("Cheek"+side).data.vertices[40+i].co,1)
    for name in ["ShoulderShade","ShoulderReturn","ShoulderTop"]:
        for a in part(name+side).data.splines[0].points:
            a.co.z-=.116*ease((a.co.z-1.63)/.59)
    gap=part("Gap"+side).data
    for v in gap.vertices:v.co.z-=.155*ease((v.co.z-1.63)/.59)
    gap.update()
    # Broaden the side return into the cheek and tuck its lower end into the painted shell.
    edge=part("ShoulderReturn"+side).data.splines[0].points
    shadow=part("ShoulderShade"+side).data.splines[0].points
    verts=[]
    for a,b in zip(edge,shadow):
        u=ease((1.85-a.co.z)/.32)
        for q in (a,b):
            q.co.x-=.101*u
            q.co.y-=sign*.263*u
        p=a.co.xyz.copy()
        verts.extend([p,p+Vector((-.29,-sign*.187,0))])
    panel=bpy.data.meshes.new("ShoulderWeb"+side)
    panel.from_pydata(verts,[],[(i,i+1,i+3,i+2)[::sign] for i in range(0,len(verts)-2,2)])
    panel.materials.append(bpy.data.materials["M_TJ_Clay"])
    for f in panel.polygons:f.use_smooth=True
    panel.update()
    web=bpy.data.objects.new("SM_TJ_ShoulderWeb"+side,panel)
    part("Body").users_collection[0].objects.link(web)
    web.parent=part("Body").parent
    web.modifiers.new("Return thickness","SOLIDIFY").thickness=.009
    # Preserve the existing placeholder grille. All its points now sample the body, never the wing.
    def surface(ds,dz,lift):
        ok,p,_,_=part("Body").ray_cast(Vector((6.6-5.57-ds,sign*2,2.347+dz)),Vector((0,-sign,0)))
        assert ok
        return p+Vector((0,sign*lift,0))
    oval=part("Oval"+side).data
    rim=part("OvalRim"+side).data.splines[0].points
    for i in range(32):
        a=i*pi/16
        p=surface(.121*cos(a),.052*sin(a),.007)
        oval.vertices[i].co=p
        rim[i].co=(*p,1)
    oval.vertices[32].co=surface(0,0,.007)
    for face in oval.polygons:face.use_smooth=True
    oval.update()
    for i in range(-2,3):
        for j,a in enumerate(part("OvalBar%d"%i+side).data.splines[0].points):
            a.co=(*surface(i*.038,(j-5)*.009,.014),1)
bpy.data.objects["TJ • Root"]["revision"]=rev+" | shoulder study"
air.render.resolution_y=720
air.render.filepath="//"
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
air.render.resolution_y=608
for cam in views:snap(air,cam,cam.name)
air.render.resolution_y=720
for name in ["close","front","Study profile","opposite","bank","quarter","lips","top","underside"]:
    snap(air,air.objects[name],name.replace("Study ",""))
snap(park,park.objects["parked_quarter"],"parked_quarter")
