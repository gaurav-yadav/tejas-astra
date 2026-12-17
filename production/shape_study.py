"""Focused visual study. Run in background on the unmodified P2-r03 file."""
from pathlib import Path
import sys
from math import exp, sin, pi
import bpy
from mathutils import Vector, Quaternion
src=Path(bpy.data.filepath)
assert bpy.app.background and src.name=="Tejas-P2-r03.blend"
rev="P2-r%02d"%int(sys.argv[-1])
dest=src.with_name("Tejas-"+rev+".blend")
out=src.parent/"evidence"/rev
assert not dest.exists()
out.mkdir(exist_ok=False)
air,park=bpy.data.scenes["01 Airborne"],bpy.data.scenes["02 Parked"]
def part(label):
    return bpy.data.objects["SM_TJ_"+label]
# Approximate photographic framing. These are visual camera choices only.
pairs=[(air,"profile",(0,0,2.58),(.019,-1,-.035),13.99,.018),
       (park,"shoulder",(1.98,0,1.68),(1,-.239,-.018),5.68,0),
       (air,"aft",(-5.17,0,2.19),(-.255,-1,-.036),4.7,-.06)]
def snap(scene,cam,label):
    old=scene.camera
    scene.camera=cam
    scene.render.filepath=str(out/(label+".png"))
    bpy.ops.render.render(scene=scene.name,write_still=True)
    scene.camera=old
views=[]
for scene,label,target,axis,width,roll in pairs:
    cam=scene.camera.copy()
    cam.data=cam.data.copy()
    cam.name="Study "+label
    scene.camera.users_collection[0].objects.link(cam)
    cam.hide_set(True,view_layer=scene.view_layers[0])
    cam.data.type="PERSP"
    cam.data.lens=330
    cam.data.sensor_width=36
    cam.location=Vector(target)+Vector(axis).normalized()*width*330/36
    cam.rotation_euler=((-Vector(axis)).to_track_quat("-Z","Y")@Quaternion((0,0,1),roll)).to_euler()
    views.append((scene,cam,label))
    snap(scene,cam,"before_"+label)
# Raise the glass crown and carry it into the spine. The bow and sills follow the glazing.
def bell(s,centre,width):
    return exp(-((s-centre)/width)**2)
for name in ["Canopy","Screen","Bow","AftFrame","Sill_L","Sill_R","Spine"]:
    data=part(name).data
    for v in data.vertices:
        p=v.co
        s=6.6-p.x
        weight=min(1,max(0,(p.z-2.31)/.44))
        p.z+=weight*(.094*bell(s,3.56,.88)+.025*bell(s,4.22,.95))
        if name!="Spine":
            p.x+=.062*bell(s,2.62,.52)
    data.update()
# Keep the shell join's smooth shading independent of the internal body cap.
for name in ["Body","Nose"]:
    data=part(name).data
    for edge in data.edges:
        if all(abs(data.vertices[i].co.x-4.82)<.0002 for i in edge.vertices):
            edge.use_edge_sharp=True
    data.update()
# Soften the transition into each wing root, hold the leading edge and tip positions.
for sign,side in [(1,"_L"),(-1,"_R")]:
    wing=part("Wing"+side).data
    for v in wing.vertices:
        p=v.co
        falloff=bell(abs(p.y),.83,.56)*bell(6.6-p.x,5.13,1.24)
        p.z+=falloff*(.023+.039*max(-1,min(1,(p.z-2.22)*6)))
    wing.update()
    # Recessed return replaces the flat triangular patch on the inner cheek.
    gap=part("Gap"+side)
    verts=[]
    for i in range(13):
        u=i/12
        for j in range(6):
            t=j/5
            span=.485+(.253+.038*sin(pi*u))*t
            verts.append((6.6-(4.97-.146*u+.11*sin(pi*t)),sign*span,1.735+.512*u+.065*t*(2*u-1)))
    faces=[]
    for i in range(12):
        for j in range(5):
            a=i*6+j
            faces.append((a,a+1,a+7,a+6)[::sign])
    gap.data.clear_geometry()
    gap.data.from_pydata(verts,[],faces)
    gap.data.materials[0]=bpy.data.materials["M_TJ_Metal"]
    for f in gap.data.polygons: f.use_smooth=True
    gap.data.update()
    for name in ["Cheek","Mouth","Lip"]:
        data=part(name+side).data
        for v in data.vertices:
            p=v.co
            s=6.6-p.x
            h=max(0,min(1,(p.z-1.8)/.4))
            p.x-=.082*bell(s,4.65,.52)*h
            p.z-=.059*bell(s,4.65,.56)*h
            p.y-=sign*.023*bell(s,4.65,.64)*h
        for first in range(0,len(data.vertices),40):
            row=[data.vertices[first+i].co for i in range(40)]
            if 6.6-row[0].x>6.6: continue
            from math import cos
            mid=(row[0].y+row[20].y)/2
            half=(row[0].y-row[20].y)/2
            for i,p in enumerate(row):
                c=cos(i*pi/20)
                if sign*c<0:
                    p.y=mid+half*c*(1+.32*(1-c*c))
        data.update()
# Modulate the shadow from the rim into the recess for the neutral study.
shade=bpy.data.materials["M_TJ_Recess"].copy()
shade.name="M_TJ_CheekShadow"
tree=shade.node_tree
shader=tree.nodes.get("Principled BSDF")
coord=tree.nodes.new("ShaderNodeTexCoord")
split=tree.nodes.new("ShaderNodeSeparateXYZ")
ramp=tree.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color=(.005,.009,.014,1)
ramp.color_ramp.elements[1].color=(.075,.115,.146,1)
tree.links.new(coord.outputs["Generated"],split.inputs[0])
tree.links.new(split.outputs["X"],ramp.inputs[0])
for key in ["Base Color","Emission Color"]:
    tree.links.new(ramp.outputs[0],shader.inputs[key])
shader.inputs["Emission Strength"].default_value=.35
for side in ["_L","_R"]: part("Mouth"+side).data.materials[0]=shade
# Preserve maximum height while sloping the aft crown and defining its forward step.
fin=part("Fin").data
for v in fin.vertices:
    p=v.co
    s=6.6-p.x
    if p.z>4.39:
        p.z-=.116*max(0,(s-12.46)/.584)
    elif p.z>4.24:
        p.x+=.06*max(0,(13.01-s)/1.17)
fin.update()
base=part("FinBase").data
for v in base.vertices:
    p=v.co
    s=6.6-p.x
    p.z+=.046*bell(s,9.84,.55)+.044*bell(s,12.99,.59)
    p.y*=1+.115*bell(s,10.55,1.06)-.09*bell(s,13,.52)
base.update()
bpy.data.objects["TJ • Root"]["revision"]=rev+" | visual study only"
bpy.context.view_layer.update()
air.render.filepath=park.render.filepath="//"
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
for scene,cam,label in views: snap(scene,cam,label)
for scene,labels in [(air,["side","opposite","quarter","cockpit","lips","rear","bank"]),(park,["parked_quarter","parked_front"])]:
    for label in labels: snap(scene,scene.objects[label],label)
