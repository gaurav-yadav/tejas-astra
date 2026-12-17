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
revision = f"P2-r{version:02d}"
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
shared = bpy.data.collections.new("TJ • Primary")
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
    if cap or name=="Nose":
        faces.append(tuple(range(count)))
    if cap:
        faces.append(tuple(reversed(range(len(verts)-count,len(verts)))))
    return mesh(name,verts,faces,color,group,smooth)

def oval(name, sections, color=skin, cap=True):
    rings = []
    for station, lateral, height, width, radius in sections:
        rings.append([point(station,lateral+width*cos(angle),height+radius*sin(angle))
                      for angle in [index*pi/20 for index in range(40)]])
        if name.startswith(("Cheek","Lip","Mouth")):
            blend=max(0,min(1,(7.5-station)/2))
            
            for vert in rings[-1]:
                inner = (vert.y-lateral)/width * (1 if lateral>0 else -1)
                if inner < 0:
                    vert.y = lateral + (1 if lateral > 0 else -1)*width*(inner*(1+.56*blend*(1-inner**2)))
                vert.x += blend*(.46*(vert.z-height)-.19*max(inner,0)**2)
                vert.y=lateral+(vert.y-lateral)*(1-.14*blend)
                vert.y += blend*(.039 if lateral>0 else -.039)
                vert.z += blend*((vert.z-height)*.022+1.802-height)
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

# Visual section interpolation. The guide supplies projected shapes only.
def curve(rows, steps=5):
    result=[]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        before,after=rows[max(0,i-1)],rows[min(len(rows)-1,i+2)]
        for j in range(steps):
            t=j/steps
            result.append(tuple(x+(y-x)*t*t*(3-2*t)+t*(1-t)*( (1-t)*(y-u)*(b[0]-a[0])/(b[0]-before[0]) - t*(v-x)*(b[0]-a[0])/(after[0]-a[0]))
                         for u,x,y,v in zip(before,a,b,after)))
    return result+[rows[-1]]

shell=curve([(0,0,1.73,.008,.008),(.4,0,1.77,.13,.104),(1.05,0,1.82,.313,.265),
 (1.78,0,1.88,.465,.404),(2.5,0,1.915,.534,.463),(3.6,0,1.93,.58,.51),
 (4.6,0,1.935,.65,.545),(5.5,0,1.94,.79,.595),(6.7,0,1.96,1.01,.638),
 (8,0,1.985,1.04,.637),(9.6,0,2.0,.918,.614),(11.45,0,2.01,.696,.566),(12.36,0,2.02,.54,.511)])
oval("Nose",shell[:16],pale,False)
body=oval("Body",shell[15:])
oval("Spine",curve([(4.33,0,2.39,.407,.385),(4.85,0,2.392,.396,.318),
 (5.9,0,2.42,.36,.247),(8.8,0,2.44,.31,.19),(9.35,0,2.47,.30,.24),
 (9.8,0,2.49,.277,.263),(11.38,0,2.5,.18,.14)]))

def block(name,s,y,z,length,width,height,color,group=shared,bevel=.025,lean=0):
    corners=[point(s+u*length/2+lean*v,y-width/2,z+v*height/2)
             for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    obj=plate(name,corners,Vector((0,width,0)),color,group)
    mod=obj.modifiers.new("Soft corners","BEVEL")
    mod.width=bevel
    mod.segments=4
    return obj

# A removable recess cuts the shared body. Keep the cutter out of captured views.
cut=block("CockpitCut",3.44,0,2.595,1.91,.697,1.08,black,bevel=.14)
cut.display_type='WIRE'
cut.hide_render=True
cut.hide_viewport=True
mod=body.modifiers.new("Cockpit well","BOOLEAN")
mod.object=cut
mod.operation='DIFFERENCE'
block("Tub",3.44,0,2.09,1.87,.68,.095,black)
block("Seat",3.84,0,2.341,.175,.454,.537,black,lean=.075)
block("Headrest",3.94,0,2.652,.19,.288,.193,pale,bevel=.046)
block("Cushion",3.61,0,2.197,.462,.45,.121,metal)
block("Coaming",2.866,0,2.399,.437,.521,.324,black,bevel=.082)
block("Brow",2.946,0,2.542,.323,.481,.067,metal,bevel=.03)
block("Backrest",3.745,0,2.412,.092,.358,.386,metal,bevel=.043,lean=.055)
for sign,suffix in [(1,"_L"),(-1,"_R")]:
    block("Bolster"+suffix,3.65,.198*sign,2.297,.393,.064,.196,black)
    block("SeatSide"+suffix,3.798,.211*sign,2.458,.161,.063,.333,pale,lean=.058)
block("AftDeck",4.24,0,2.36,.379,.691,.404,metal,bevel=.076)
hood=curve([(1.91,.079,2.27,2.296),(2.55,.32,2.297,2.546),(3.07,.414,2.321,2.747),
 (3.46,.443,2.344,2.851),(3.78,.444,2.364,2.869),(4.15,.419,2.40,2.828),(4.43,.409,2.41,2.771)])
def arch(rows,extra=0):
    return [[point(s,(w+extra)*cos(i*pi/40),base+(top-base+extra)*sin(i*pi/40))
             for i in range(41)] for s,w,base,top in rows]
def hood_mesh(name,rows,color,extra=0):
    rings=arch(rows,extra)
    faces=[(k,k+41,k+42,k+1) for j in range(len(rows)-1) for k in range(j*41,j*41+40)]
    mesh(name,sum(rings,[]),faces,color,smooth=True)
hood_mesh("Screen",hood[:11],glass)
hood_mesh("Canopy",hood[10:],glass)
for idx,name in [(10,"Bow"),(29,"AftFrame")]:
    s,w,b,t=hood[idx]
    hood_mesh(name,[(s-.038,w,b,t+.004),(s+.038,w+.005,b,t+.017)],metal,.013)
for sign,suffix in [(1,"_L"),(-1,"_R")]:
    oval("Sill"+suffix,[(s,sign*(w-.022),b-.017,.066,.044) for s,w,b,t in hood],metal)

oval("FinBase",curve([(9.24,0,2.49,.209,.173),(9.88,0,2.546,.275,.216),
 (11.57,0,2.607,.219,.169),(12.51,0,2.645,.174,.163),(12.98,0,2.65,.167,.16),
 (13.07,0,2.65,.129,.124),(13.103,0,2.65,.025,.025)]))
fin=[]
for h,f,b,w in [(2.53,9.38,12.67,.146),(2.78,9.89,12.71,.115),(4.21,11.83,12.998,.064),
                (4.252,11.84,13.006,.061),(4.265,12.10,13.008,.058),(4.4,12.31,13.044,.047)]:
    fin.append([point(f+(b-f)*u,v*w,h) for u,v in [(0,0),(.033,.57),(.21,1),(.71,.51),(1,.16),(1,-.16),(.71,-.51),(.21,-1),(.033,-.57)]])
loft("Fin",fin,smooth=False)
for sign,suffix in [(1,"_L"),(-1,"_R")]:
    tube("FinBoundary"+suffix,point(11.90,.054*sign,2.832),point(12.648,.034*sign,4.116),.018,black)
    tube("FinTopBreak"+suffix,point(12.648,.034*sign,4.116),point(12.977,.012*sign,4.116),.014,black)
    tube("FinFootBreak"+suffix,point(11.90,.054*sign,2.832),point(12.722,.018*sign,2.832),.014,black)
oval("Collar",[(12.26,0,2.02,.563,.532),(12.399,0,2.02,.546,.516)],black)
oval("Rim",[(12.36,0,2.02,.552,.522),(12.457,0,2.02,.55,.516),(13.12,0,2.02,.438,.403),
            (13.18,0,2.02,.418,.391),(13.18,0,2.02,.389,.362)],metal,False)
oval("RearRecess",[(13.18,0,2.02,.389,.362),(12.47,0,2.02,.345,.324)],black,False)
tube("Back",point(12.46,0,2.02),point(12.48,0,2.02),.355,black,segments=48)
tube("Projection",point(2.06,-.29,2.15),point(1.412,-.38,2.834),.064,metal)
tube("End",point(1.465,-.38,2.804),point(.806,-.38,2.846),.047,black)
tube("Tip",point(.841,-.38,2.844),point(.739,-.38,2.85),.034,pale)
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

def wheel(name,station,lateral,radius,width):
    centre=point(station,lateral,radius)
    def round_part(label,profile,color):
        rings=[[centre+Vector((radius*r*cos(i*pi/32),width*d,radius*r*sin(i*pi/32))) for i in range(64)] for d,r in profile]
        loft(name+label,rings,color,ground)
    round_part("Tyre",[(-.47,.46),(-.50,.76),(-.43,.91),(-.30,.982),(0,1),(.30,.982),(.43,.91),(.50,.76),(.47,.46)],black)
    round_part("Hub",[(-.54,.45),(-.51,.519),(.51,.519),(.54,.45)],metal)
    round_part("Centre",[(-.594,.22),(-.55,.359),(.55,.359),(.594,.22)],pale)
    return centre

for sign,suffix in [(1,"_L"),(-1,"_R")]:
    rings=[]
    sections=curve([(.38,3.81,12.03,2.232,.284),(.79,4.10,11.95,2.246,.234),
        (1.18,4.67,11.88,2.212,.178),(1.64,5.82,11.805,2.162,.121),
        (2.7,8.05,11.66,2.076,.09),(3.98,10.34,11.49,1.983,.052),(4.10,10.534,11.446,1.977,.039)])
    sections.insert(20,tuple(a+.168*(b-a) for a,b in zip(sections[19],sections[20])))
    for span,front,back,height,depth in sections:
        cutline=1-min(.39,.641/(back-front))
        contour=[(0,0),(.009,.25),(.046,.55),(.165,.876),(.32,1),(.49,.909)]
        contour += [(t,1.8*(1-t)+.014) for t in (cutline-.018/(back-front),cutline+.018/(back-front),1)]
        contour += [(1,-.04),(cutline+.018/(back-front),-.04-.996*(1-cutline)),(cutline-.018/(back-front),-.04-1.004*(1-cutline)),
                    (.49,-.678),(.32,-.731),(.165,-.657),(.046,-.44),(.009,-.216)]
        rings.append([point(front+(back-front)*f,span*sign,height+depth*z) for f,z in contour])
    wing=loft("Wing"+suffix,rings)
    wing.data.materials.append(materials[black])
    for poly in wing.data.polygons:
        row,index=divmod(poly.index,len(contour))
        if 7<=row<29 and (index in [6,10] or (row==19 and 7<=index<10)):
            poly.material_index=1
    plate("Gap"+suffix,[point(4.86,span*sign,height) for span,height in
          [(.54,1.61),(.727,1.56),(.727,2.21),(.54,2.25)]],Vector((-.28,0,0)),black)
    oval("Cheek"+suffix,curve([(4.62,.941*sign,1.865,.321,.403),(5.29,.912*sign,1.868,.388,.438),
                         (6.48,.799*sign,1.907,.466,.469),(7.86,.555*sign,1.96,.492,.468),
                         (9.68,.32*sign,2.01,.345,.39)]),skin,False)
    oval("Lip"+suffix,[(4.62,.941*sign,1.865,.321,.403),(4.575,.941*sign,1.865,.314,.396),
                        (4.55,.941*sign,1.865,.302,.382),(4.573,.941*sign,1.865,.289,.368),
                        (4.619,.941*sign,1.865,.286,.363),(4.724,.941*sign,1.865,.274,.351)],skin,False)
    oval("Mouth"+suffix,[(4.724,.941*sign,1.865,.274,.351),(5.32,.941*sign,1.865,.23,.315),
                          (5.38,.941*sign,1.865,.002,.002)],black,False)
    hub=wheel("Main"+suffix,7.78,1.353*sign,.377,.252)
    knee=point(7.685,1.128*sign,.494)
    tube("Axle"+suffix,hub,point(7.78,1.082*sign,.377),.091,metal,ground)
    tube("Leg"+suffix,point(7.78,1.109*sign,.375),point(7.33,.619*sign,1.65),.08,pale,ground)
    tube("Cuff"+suffix,knee,point(7.496,.79*sign,1.209),.103,metal,ground)
    tube("Strut"+suffix,point(7.632,.969*sign,.755),point(6.79,.517*sign,1.543),.048,pale,ground)
    wheel("Front"+suffix,3.19,.119*sign,.225,.155)
    tube("Fork"+suffix,point(3.19,.119*sign,.225),point(3.29,.036*sign,.613),.044,metal,ground)
    plate("MainDoor"+suffix,[point(station,sign*span,height) for station,span,height in
          [(6.754,.385,1.56),(7.633,.522,1.56),(7.821,.847,.871),(7.574,.898,.763),(7.052,.828,.844)]],
          Vector((0,sign*.039,0)),skin,ground)
    plate("FrontDoor"+suffix,[point(station,sign*span,height) for station,span,height in
          [(2.78,.192,1.544),(3.86,.192,1.544),(3.65,.269,1.209),(2.868,.269,1.186)]],Vector((0,.031*sign,0)),skin,ground)
    belly_panel("ClosedMain"+suffix,6.92,7.94,.10*sign,.58*sign)
tube("FrontLeg",point(3.259,0,.492),point(3.438,0,1.571),.075,pale,ground)
tube("FrontBrace",point(3.339,0,.901),point(3.926,0,1.584),.045,metal,ground)
tube("FrontAxle",point(3.19,-.135,.225),point(3.19,.135,.225),.049,pale,ground)
belly_panel("ClosedFront",2.91,3.7,-.16,.16)

for obj in bpy.data.objects:
    if obj.type == "MESH":
        edit = bmesh.new()
        edit.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(edit,faces=list(edit.faces))
        edit.to_mesh(obj.data)
        edit.free()

for color,mat in materials.items():
    mat.use_nodes=True
    tree=mat.node_tree
    shader=tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=(*color,1)
    shader.inputs["Roughness"].default_value=.44
    if color==glass:
        shader.inputs["Roughness"].default_value=.15
        transparent=tree.nodes.new("ShaderNodeBsdfTransparent")
        mix=tree.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value=.82
        tree.links.new(shader.outputs[0],mix.inputs[1])
        tree.links.new(transparent.outputs[0],mix.inputs[2])
        tree.links.new(mix.outputs[0],tree.nodes.get("Material Output").inputs[0])
        mat.diffuse_color=(*glass,.36)
for name,pos,power,size in [("Key",(3,-6,10),1250,7),("Edge",(-5,5,6),1650,5),("Fill",(3,1,-5),390,6)]:
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    lamp=bpy.data.objects.new(name,data)
    shared.objects.link(lamp)
    lamp.location=pos
    lamp.rotation_euler=(Vector((0,0,2))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
directions = dict(side=(0,-1,0),opposite=(0,1,0),top=(0,0,1),front=(1,0,0),
                  rear=(-1,0,0),quarter=(1,-1,.41),bank=(.28,-.58,1),underside=(0,0,-1),grazing=(-.64,-1,.26),cockpit=(.35,-1,.68),
                  well=(.25,-.32,1),lips=(1,-.18,.017),edges=(-.23,.15,1),stance=(1,.16,.124))
targets=dict(well=(3.2,0,2.36),lips=(2,0,1.86),edges=(-4.93,0,2),stance=(.5,0,1.01))
for scene, prefix in [(flight,""),(park,"parked_")]:
    scene.render.engine="CYCLES"
    scene.cycles.samples=6
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3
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
    scene.world.color = (.19,.233,.286)
    cameras = bpy.data.collections.new(prefix+"Review")
    scene.collection.children.link(cameras)
    for view, direction in directions.items():
        cam = bpy.data.cameras.new(prefix+view)
        cam.type = "ORTHO"
        cam.ortho_scale = dict(front=10,rear=10,quarter=13.8,bank=16.8,cockpit=3.35,well=2.95,lips=3.97,edges=9.6,stance=4.62).get(view,15)
        camera = bpy.data.objects.new(prefix+view,cam)
        cameras.objects.link(camera)
        camera.location = Vector((3.34,0,2.32) if view=='cockpit' else targets.get(view,(0,0,2.04)))+Vector(direction).normalized()*28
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
    for view in ["quarter","cockpit","side","front","grazing","top","rear","bank","opposite","underside","well","lips","edges","stance"]:
        if view=="stance" and scene==flight: continue
        if view=="stance":
            block("ReviewFloor",6.6,0,-.04,50,50,.08,metal,ground)
        scene.camera = bpy.data.objects[prefix+view]
        bpy.data.lights["Key"].energy=760 if view=="grazing" else 1250
        bpy.data.objects["Key"].location.z=4.7 if view=="grazing" else 10
        bpy.data.objects["Edge"].location.z=3.35 if view=="grazing" else 6
        bpy.data.lights["Edge"].size=1.6 if view=="grazing" else 5
        scene.render.filepath = str(output/(prefix+view+".png"))
        bpy.ops.render.render(scene=scene.name,write_still=True)
