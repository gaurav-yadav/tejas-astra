"""Run only in a separate background Blender process with a fresh revision."""

from pathlib import Path
from math import cos, sin, pi
import sys
import bmesh
import bpy
from mathutils import Vector

if not bpy.app.background or "--" not in sys.argv:
    raise RuntimeError("Use background Blender with -- <new revision number>")
version = int(sys.argv[sys.argv.index("--")+1])
revision = f"P1-r{version:02d}"
root = Path(__file__).resolve().parent
output = root / "evidence" / revision
destination = root / f"Tejas-{revision}.blend"
if destination.exists():
    raise FileExistsError(destination)
output.mkdir(parents=True, exist_ok=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
flight = bpy.context.scene
flight.name = "01 Airborne"
park = bpy.data.scenes.new("02 Parked")
shared = bpy.data.collections.new("TJ • Common blockout")
ground = bpy.data.collections.new("TJ • Gear down")
closed = bpy.data.collections.new("TJ • Gear closed")
for scene, state in [(flight, closed), (park, ground)]:
    scene.collection.children.link(shared)
    scene.collection.children.link(state)
    scene.unit_settings.system = "METRIC"

parent = bpy.data.objects.new("TJ • Root", None)
shared.objects.link(parent)
parent["revision"] = revision + " | visual estimates"
skin = (.46,.53,.61)
pale = (.68,.71,.74)
glass = (.09,.19,.26)
black = (.028,.038,.05)
metal = (.23,.26,.29)
materials = {}
for name, color in zip(["Clay","Nose","Glass","Recess","Metal"],[skin,pale,glass,black,metal]):
    mat = bpy.data.materials.new("M_TJ_"+name)
    mat.diffuse_color = (*color,1)
    materials[color] = mat

def point(station, lateral, height):
    return Vector((6.6-station, lateral, height))

def mesh(name, vertices, faces, color=skin, group=shared, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new("SM_TJ_"+name, data)
    group.objects.link(obj)
    obj.parent = parent
    data.materials.append(materials[color])
    for poly in data.polygons:
        poly.use_smooth = smooth and len(poly.vertices)==4
    return obj

def loft(name, rings, color=skin, group=shared, smooth=True, cap=True):
    count = len(rings[0])
    verts = [vert for ring in rings for vert in ring]
    faces = []
    for row in range(len(rings)-1):
        for index in range(count):
            start = row*count+index
            end = row*count+(index+1)%count
            faces.append((start,start+count,end+count,end))
    if cap:
        faces.extend([tuple(range(count)),tuple(reversed(range(len(verts)-count,len(verts))))])
    return mesh(name,verts,faces,color,group,smooth)

def oval(name, sections, color=skin, cap=True):
    rings = []
    for station, lateral, height, width, radius in sections:
        rings.append([point(station,lateral+width*cos(angle),height+radius*sin(angle))
                      for angle in [index*pi/20 for index in range(40)]])
        if lateral and station < 6:
            for vert in rings[-1]:
                inner = (vert.y-lateral)/width * (1 if lateral>0 else -1)
                if inner < 0:
                    vert.y = lateral + (1 if lateral > 0 else -1)*width*max(-1,inner*2.9)
                vert.x += .32*(vert.z-height)
                vert.y += .074 if lateral>0 else -.074
                vert.z = 1.855 + (vert.z-height)*1.14
    return loft(name,rings,color,cap=cap)

def tube(name, start, end, radius, color, group=shared, segments=16):
    axis = (start-end).normalized()
    across = axis.orthogonal().normalized()
    up = axis.cross(across)
    offsets = [radius*(across*cos(index*2*pi/segments)+up*sin(index*2*pi/segments))
               for index in range(segments)]
    return loft(name,[[centre+offset for offset in offsets] for centre in (start,end)],color,group)

def plate(name, outline, offset, color=skin, group=shared):
    return loft(name,[outline,[vert+offset for vert in outline]],color,group,False)

oval("Nose",[(0,0,1.75,.014,.014),(.36,0,1.77,.12,.105),(.95,0,1.81,.29,.25),
             (1.48,0,1.86,.404,.352),(1.85,0,1.89,.46,.417)],pale)
oval("Body",[(1.85,0,1.89,.46,.417),(2.4,0,1.92,.51,.46),(3.5,0,1.94,.565,.505),
             (4.4,0,1.94,.60,.535),(5.35,0,1.94,.71,.595),(6.45,0,1.96,.92,.645),
             (7.45,0,1.98,1.02,.675),(8.6,0,2,.99,.67),(9.8,0,2.02,.88,.63),
             (11.3,0,2.03,.714,.59),(12.32,0,2.04,.55,.515)])
oval("Spine",[(4.23,0,2.42,.36,.312),(4.6,0,2.43,.39,.288),(5.5,0,2.43,.39,.26),
              (7.7,0,2.46,.355,.205),(9,0,2.48,.32,.181),(10,0,2.5,.29,.265),(11.4,0,2.52,.215,.155)])
oval("Screen",[(1.97,0,2.29,.085,.035),(2.55,0,2.345,.301,.197),(3.08,0,2.36,.395,.374)],glass)
oval("Canopy",[(3.08,0,2.36,.395,.374),(3.34,0,2.375,.425,.45),(3.63,0,2.38,.436,.476),
               (3.96,0,2.39,.425,.442),(4.32,0,2.4,.392,.354)],glass)
oval("Bow",[(3.05,0,2.36,.402,.379),(3.12,0,2.365,.411,.404)],metal)
oval("Sill",[(2.05,0,2.294,.16,.042),(3.08,0,2.364,.46,.088),(4.4,0,2.4,.43,.091)])
oval("FinBase",[(9.5,0,2.54,.24,.195),(10.2,0,2.6,.29,.214),(12.2,0,2.674,.19,.164),
                (13.045,0,2.693,.163,.15),(13.12,0,2.69,.118,.113)])
plate("Fin",[point(station,-.055,height) for station,height in
      [(9.58,2.69),(12.04,4.31),(12.12,4.4),(12.52,4.4),(12.94,4.3),(12.63,2.62)]],Vector((0,.11,0)))
oval("Rim",[(12.26,0,2.04,.552,.514),(12.41,0,2.04,.53,.474),(13.18,0,2.04,.388,.37),
            (13.18,0,2.04,.352,.334)],metal,False)
oval("RearRecess",[(13.18,0,2.04,.352,.334),(12.47,0,2.04,.31,.30)],black,False)
tube("Back",point(12.46,0,2.04),point(12.48,0,2.04),.33,black,segments=40)
tube("Projection",point(2.08,-.29,2.19),point(1.50,-.38,2.81),.049,metal)
tube("End",point(1.53,-.38,2.80),point(.99,-.38,2.84),.05,metal)
plate("Blade",[point(station,-.025,height) for station,height in
      [(7.55,2.65),(7.58,2.91),(7.76,2.91),(7.8,2.65)]],Vector((0,.05,0)),metal)

def belly_panel(name, front, back, inner, outer):
    body = bpy.data.objects["SM_TJ_Body"]
    vertices = []
    faces = []
    for row in range(9):
        for column in range(9):
            origin = point(front+(back-front)*row/8,inner+(outer-inner)*column/8,0)
            hit, location, normal, index = body.ray_cast(origin,Vector((0,0,1)))
            if not hit:
                raise ValueError(name)
            vertices.append(location+Vector((0,0,-.006)))
            if column and row:
                last = len(vertices)-1
                face = (last-10,last-1,last,last-9)
                faces.append(face if outer>inner else face[::-1])
    mesh(name,vertices,faces,metal,closed,True)

def wheel(name, station, lateral, radius, width):
    centre = point(station,lateral,radius)
    for label, size, depth, color in [("Tyre",radius,width,black),("Hub",radius*.51,width+.018,pale)]:
        delta = Vector((0,depth/2,0))
        tube(name+label,centre-delta,centre+delta,size,color,ground,32)
    return centre

for sign, suffix in [(1,"_L"),(-1,"_R")]:
    rings = []
    for span, front, back, height, depth in [
            (.44,3.77,11.84,2.24,.27),(.89,4.05,11.79,2.255,.24),
            (1.38,4.96,11.75,2.23,.18),(1.77,5.94,11.72,2.20,.126),
            (3.92,10.25,11.48,2.08,.058),(4.1,10.66,11.45,2.065,.04)]:
        ring = [point(front+(back-front)*fraction,span*sign,height+depth*level)
                for fraction,level in [(0,0),(.028,.42),(.16,.84),(.36,1),(.67,.62),(1,.08),
                                       (1,-.08),(.67,-.45),(.36,-.7),(.16,-.66),(.028,-.32)]]
        rings.append(ring[::sign])
    loft("Wing"+suffix,rings)
    plate("Gap"+suffix,[point(4.80,span*sign,height) for span,height in
          [(.54,1.58),(.71,1.53),(.71,2.21),(.54,2.25)]],Vector((-.25,0,0)),black)
    oval("Cheek"+suffix,[(4.62,.941*sign,1.865,.321,.403),(5.27,.931*sign,1.87,.384,.447),
                         (6.44,.75*sign,1.92,.455,.484),(7.86,.55*sign,1.96,.49,.48),
                         (9.68,.32*sign,2.01,.345,.39)],skin,False)
    oval("Lip"+suffix,[(4.62,.941*sign,1.865,.321,.403),(4.575,.941*sign,1.865,.296,.379),
                        (4.60,.941*sign,1.865,.273,.35)],pale,False)
    oval("Mouth"+suffix,[(4.60,.941*sign,1.865,.273,.35),(5.24,.941*sign,1.865,.23,.315),
                          (5.25,.941*sign,1.865,.002,.002)],black,False)
    hub = wheel("Main"+suffix,7.76,1.315*sign,.365,.24)
    tube("Leg"+suffix,hub,point(7.41,.73*sign,1.72),.096,pale,ground)
    wheel("Front"+suffix,3.19,.104*sign,.234,.137)
    plate("MainDoor"+suffix,[point(station,sign*span,height) for station,span,height in
          [(6.91,.39,1.56),(7.55,.68,1.56),(7.76,1.08,.765),(7.17,.79,.82)]],
          Vector((0,sign*.042,0)),skin,ground)
    plate("FrontDoor"+suffix,[point(station,.202*sign,height) for station,height in
          [(2.82,1.54),(3.75,1.54),(3.62,1.189),(2.88,1.19)]],Vector((0,.035*sign,0)),skin,ground)
    belly_panel("ClosedMain"+suffix,6.92,7.94,.10*sign,.58*sign)
tube("FrontLeg",point(3.19,0,.234),point(3.4,0,1.57),.066,pale,ground)
belly_panel("ClosedFront",2.91,3.7,-.16,.16)

for obj in bpy.data.objects:
    if obj.type == "MESH":
        edit = bmesh.new()
        edit.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(edit,faces=list(edit.faces))
        edit.to_mesh(obj.data)
        edit.free()

directions = dict(side=(0,-1,0),opposite=(0,1,0),top=(0,0,1),front=(1,0,0),
                  rear=(-1,0,0),quarter=(1,-1,.41),bank=(.28,-.58,1),underside=(0,0,-1))
for scene, prefix in [(flight,""),(park,"parked_")]:
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    shade = scene.display.shading
    shade.light = "STUDIO"
    shade.color_type = "MATERIAL"
    shade.show_cavity = True
    shade.cavity_type = "WORLD"
    shade.show_specular_highlight = True
    scene.world = bpy.data.worlds.new(scene.name)
    scene.world.color = (.065,.089,.13)
    cameras = bpy.data.collections.new(prefix+"Review")
    scene.collection.children.link(cameras)
    for view, direction in directions.items():
        cam = bpy.data.cameras.new(prefix+view)
        cam.type = "ORTHO"
        cam.ortho_scale = dict(front=10,rear=10,quarter=13.8,bank=16.8).get(view,15)
        camera = bpy.data.objects.new(prefix+view,cam)
        cameras.objects.link(camera)
        camera.location = Vector((0,0,2.04))+Vector(direction).normalized()*28
        camera.rotation_euler = (-Vector(direction)).to_track_quat("-Z","Y").to_euler()
        camera.hide_set(True,view_layer=scene.view_layers[0])
    scene.camera = cameras.objects[prefix+"quarter"]

for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"
            space.region_3d.view_distance = 16
            space.region_3d.view_location = (0,0,2)
            space.region_3d.view_rotation = flight.camera.rotation_euler.to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=str(destination))
for scene, prefix in [(flight,""),(park,"parked_")]:
    for view in directions:
        scene.camera = bpy.data.objects[prefix+view]
        scene.render.filepath = str(output/(prefix+view+".png"))
        bpy.ops.render.render(scene=scene.name,write_still=True)
