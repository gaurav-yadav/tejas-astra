"""Cameras and a removable, synthetic horizon for the Mac eye test. Coordinates in parent-art units."""
from math import radians, sin, cos, tan, pi
from mathutils import Vector as V
import bpy, math, random

EYE = (2.913, 0, 2.681)
FOV = 92
W,H = 1920,1080
# Aircraft axes are X forward, Y left, Z up. Positive yaw looks left.
LOOKS = {'forward': (0,-17,FOV), 'level-eye': (0,0,FOV), 'panel': (0,-30,63),
         'left': (99,-8,FOV), 'right': (-99,-8,FOV),
         'console-L': (44,-54,FOV), 'console-R': (-44,-54,FOV),
         'lap': (0,-55,FOV), 'turn-L': (144,-11,FOV), 'turn-R': (-144,-11,FOV)}
ORTHO = {
    'quarter': ((.646,-1,.286),(-.066,0,1.867),14.887,2000,1046),
    'ext-L': ((.243,1,.28),(3.067,-.13,2.527),3.78,1536,884),
    'ext-R': ((.243,-1,.28),(3.067,-.13,2.527),3.78,1536,884),
    'high': ((-.027,.474,1),(2.97,.048,2.414),2.71,1256,934),
    'deck': ((-.95,.5,.925),(3.22,.005,2.457),1.84,1480,1032),
}
def place_camera(scene,collection,name,view='forward'):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);collection.objects.link(o)
    o.parent=scene.objects['TJ • Root']
    d.display_size=.055
    d.clip_start=.012
    d.clip_end=3000
    d.sensor_fit='HORIZONTAL'
    d.sensor_width=36
    scene.camera=o
    aim(o,view)
    return o

def aim(o,key):
    d=o.data
    if key in ORTHO:
        vec,target,span,w,h=ORTHO[key]
        d.type='ORTHO'
        d.ortho_scale=span
        forward=-V(vec).normalized()
        o.location=V(target)-forward*35
    else:
        yaw,tilt,angle=map(radians,LOOKS[key])
        d.type='PERSP'
        d.lens=18/tan(angle/2)
        forward=V((cos(yaw)*cos(tilt),sin(yaw)*cos(tilt),sin(tilt)))
        o.location=EYE
        w,h=W,H
    o.rotation_euler=forward.to_track_quat('-Z','Y').to_euler()
    return w,h

STAGE='Review • Horizon and fill'
def stage(scene):
    """Review-only environment, hidden for original-studio comparisons. No bearing on the aircraft."""
    col=bpy.data.collections.new(STAGE);scene.collection.children.link(col)
    col['purpose']='Sightline check only. Synthetic horizon, runway marks, daylight bounce. Omit from game art.'
    studio=scene.world
    studio.use_fake_user=True
    world=studio.copy();world.name='Review • Sea haze';scene.world=world
    nt=world.node_tree
    # Keep the studio's reflection ramp for indirect rays. Show the horizon through the clear panes.
    bg=nt.nodes['Background.001'];bg.inputs['Strength'].default_value=1.07
    direction=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Normal'],direction.inputs[0])
    mapper=nt.nodes.new('ShaderNodeMapRange')
    mapper.inputs['From Min'].default_value=.055;mapper.inputs['From Max'].default_value=-.36
    nt.links.new(direction.outputs[2],mapper.inputs[0])
    sky=nt.nodes.new('ShaderNodeValToRGB')
    a,b=sky.color_ramp.elements
    a.color=(.61,.68,.74,1);b.color=(.175,.39,.68,1)
    sky.color_ramp.elements.new(.148).color=(1.65,1.83,1.94,1)
    sky.color_ramp.elements.new(.41).color=(.61,1.014,1.5,1)
    nt.links.new(mapper.outputs[0],sky.inputs[0]);nt.links.new(sky.outputs[0],bg.inputs[0])
    scene.objects['Studio • matte sweep'].hide_render=True
    scene.objects['Studio • matte sweep'].hide_set(True)
    # Batches of flat, muted silhouettes. They appear in camera rays only.
    def batch(n,faces,colour):
        me=bpy.data.meshes.new('Backdrop · '+n)
        vs=[];polys=[]
        for face in faces:
            polys.append(tuple(range(len(vs),len(vs)+len(face))));vs.extend(face)
        me.from_pydata(vs,[],polys);me.update()
        o=bpy.data.objects.new(me.name,me);col.objects.link(o)
        o.visible_shadow=o.visible_glossy=o.visible_diffuse=o.visible_transmission=o.visible_volume_scatter=False
        mat=bpy.data.materials.new('Review · '+n);mat.use_nodes=True;me.materials.append(mat)
        mat.diffuse_color=(*colour,1)
        node=mat.node_tree.nodes.new('ShaderNodeEmission');node.inputs[0].default_value=(*colour,1)
        mat.node_tree.links.new(node.outputs[0],mat.node_tree.nodes['Material Output'].inputs[0])
    def tile(x,y,a,b,z=0):
        return ((x,y,z),(x+a,y,z),(x+a,y+b,z),(x,y+b,z))
    batch('Meadow',[tile(-920,-920,1840,1840,-.015)],(.233,.279,.186))
    batch('Tarmac',[tile(-250,-14,1010,28,-.008)],(.175,.204,.222))
    batch('Shoulders',[tile(-250,b,1000,.26,-.002) for b in (-13.4,13.14)]+
          [tile(x,-.18,9,.36,.001) for x in range(-90,700,18)]+
          [tile(x,y,9,1.25,.001) for x in (49,140) for y in (-7.25,6)],(.872,.913,.904))
    rng=random.Random(48)
    for j,(r,base,colr) in enumerate([(1080,.050,(.712,.934,1.137)),(872,.031,(.48,.656,.765)),(660,.012,(.284,.363,.382))]):
        edge=[];step=720
        for i in range(step):
            a=2*pi*i/step
            h=base*(.9+.32*sin(6*a+j)+.18*sin(16*a+2*j)+.09*sin(31*a+j)+.05*cos(101*a)) + (.0015 if j<2 else .004)*rng.random()
            edge.append((r*cos(a),r*sin(a),r*h))
        batch('Ridge '+str(j),[(a,b,(*b[:2],-30),(*a[:2],-30)) for a,b in zip(edge,edge[1:]+edge[:1])],colr)
    # A few distant shapes give the eye an unambiguous ground line at a glance.
    hangars=[];roofs=[]
    for angle,w,ht in [(-.38,27,9),(-.5,38,10),(-.65,18,8),(.33,18,5),(.43,29,7),(.61,22,5),(.74,37,9),(1.25,38,9),(1.49,21,7),(-1.5,25,6)]:
        def pt(u,z):return (334*cos(angle)-u*sin(angle),334*sin(angle)+u*cos(angle),z)
        hangars.append([pt(-w/2,0),pt(w/2,0),pt(w/2,ht),pt(0,ht+1.4),pt(-w/2,ht)])
        roofs.append([pt(-w*.5,ht),pt(0,ht+1.4),pt(w*.5,ht),pt(0,ht+2.65)])
    batch('Distant sheds',hangars,(.51,.58,.631));batch('Rooflines',roofs,(.786,.804,.82))
    def card(n,p,focus,power,size,color):
        d=bpy.data.lights.new(n,'AREA');d.shape='DISK';d.energy=power;d.size=size;d.color=color
        ob=bpy.data.objects.new(n,d);col.objects.link(ob);ob.location=p
        ob.rotation_euler=(V(focus)-V(p)).to_track_quat('-Z','Y').to_euler()
    card('Review · canopy bounce',(2.74,.07,2.895),(3.44,0,2.27),4.4,.78,(.819,.916,1))
    card('Review · side bounce',(2.94,-.53,3.14),(3.41,0,2.20),9.5,.82,(1,.889,.759))
    return col
