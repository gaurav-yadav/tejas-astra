from pathlib import Path
import sys,json
from mathutils import Quaternion,Vector
import bpy
src=Path(bpy.data.filepath)
assert src.name in ["Tejas-P3-r09.blend","Tejas-P3-r10.blend"] and bpy.app.background
out=src.parent/"evidence"/"P3-r10"
air,park=bpy.data.scenes["01 Airborne"],bpy.data.scenes["02 Parked"]
prefix="before_" if "r09" in src.name else "after_"
assert not (out/(prefix+"v05.png")).exists()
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

views=[(park,study(park,"V05 cropped",(1.4,0,1.50),(1,-.087,-.018),5.58,.012),"v05"),
       (park,study(park,"V06 offset",(1.12,0,1.49),(1,-.318,-.019),5.58,.006),"v06"),
       (air,study(air,"V03 bank",(-.45,0,3.06),(.04,1,1.51),16.05,-.026),"v03")]
def shoot(prefix):
    fingerprint={}
    for scene,n,label in views:
        cam=scene.objects[n]
        old=scene.camera
        scene.camera=cam
        former=scene.render.filepath
        h=scene.render.resolution_y
        scene.render.resolution_y=608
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

(out/(prefix+"additional.json")).write_text(json.dumps(shoot(prefix),indent=2))
