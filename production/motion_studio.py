"""Independent shot direction for viewing the visual study. No aircraft data changes."""
import math,bpy
from math import pi,sin,cos,atan2
from mathutils import Matrix,Vector
sc=bpy.context.scene
# Start frame, last frame, studio floor, lens, focal point, start camera direction
# and picture width, final focal point, direction and width. Width is for framing only.
shots=[
 (1,24,1,67,(0,0,1.89),(.92,-1,.286),14.35,(0,0,1.91),(.79,-1,.255),14.28),
 (25,88,1,82,(3.06,-.12,2.57),(.48,1,.35),4.48,(2.99,-.275,2.645),(.17,1,.525),4.0),
 (89,137,1,87,(3.03,-.17,2.65),(.91,-1,.33),4.0,(3.06,-.13,2.58),(.54,-1,.262),4.12),
 (138,192,1,80,(3.23,0,.746),(1,-.77,.041),3.51,(3.21,0,.766),(1,-.31,.083),3.61),
 (193,240,1,106,(.12,0,1.98),(1,-.181,.087),10.82,(.22,0,1.96),(1,-.33,.113),11.12),
 (241,337,0,91,(1.01,0,1.043),(.57,-1,-.335),7.49,(1.03,0,1.35),(.34,-1,-.84),7.94),
 (338,397,0,79,(-3.89,0,2.36),(-1.07,.31,.73),11.04,(-3.88,0,2.36),(-1.28,-.15,.48),11.31),
 (398,445,0,95,(-5.01,0,3.285),(-.67,-1,.195),4.90,(-5.02,0,3.246),(-1,-.85,.231),5.03),
 (446,468,0,84,(0,0,2.24),(-.89,-1,.63),13.97,(0,0,2.24),(-.82,-1,.585),13.95),
 (469,565,0,94,(.88,0,1.355),(.313,1,-.855),8.73,(.68,0,1.15),(.65,1,-.315),9.51),
 (566,601,1,67,(0,0,1.86),(1.155,-1,.331),14.54,(0,0,1.89),(.92,-1,.286),14.35)]
def shot(f):
    for first,last,floor,lens,q,v,width,qq,vv,ww in shots:
        if first<=f<=last:
            t=(f-first)/(last-first)
            aim=Vector(q).lerp(Vector(qq),t)
            vec=Vector(v).lerp(Vector(vv),t).normalized()
            pos=aim+vec*(width+(ww-width)*t)*lens/36
            return pos,(-vec).to_track_quat('-Z','Y'),lens,floor,atan2(vec.x,-vec.y)
    raise ValueError(f)
def filmcam():
    d=bpy.data.cameras.new('Review • feature')
    cam=bpy.data.objects.new('Review • cut camera',d)
    bpy.data.collections['Review'].objects.link(cam)
    cam.rotation_mode='QUATERNION'
    cam.data.sensor_width=36
    cam.data.clip_end=500
    sc.camera=cam
    for a,b,*_ in shots:
        for f in (a,(a+b)//2,b):
            pos,rot,lens,_,_=shot(f)
            cam.location=pos
            cam.rotation_quaternion=rot
            d.lens=lens
            for key in ('location','rotation_quaternion'):cam.keyframe_insert(key,frame=f)
            d.keyframe_insert('lens',frame=f)
    for o,label in ((cam,'Shot direction'),(d,'Framing')):
        action=o.animation_data.action
        action.name='Review • '+label
        bag=action.layers[0].strips[0].channelbag(o.animation_data.action_slot)
        for fc in bag.fcurves:
            for p in fc.keyframe_points:p.interpolation='CONSTANT' if p.co.x in [s[1] for s in shots] else 'LINEAR'
    cam['purpose']='Review camera only. No asset or simulator binding.'
    return cam
def light(name,position,target,energy,size,colour,length=0):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=energy
    data.shape='RECTANGLE' if length else 'DISK'
    data.size=size
    if length:data.size_y=length
    data.color=colour
    ob=bpy.data.objects.new(name,data)
    sc.collection.objects.link(ob)
    ob.location=position
    ob.rotation_euler=(Vector(target)-Vector(position)).to_track_quat('-Z','Y').to_euler()
    return ob
def studio():
    # Reusable matte sweep. It is never part of the authored airframe.
    rows=[(-60,-.001),(0,-.001),(6,-.001)]
    rows+=[(6+5*sin(i*pi/48),5*(1-cos(i*pi/48))-.001) for i in range(1,25)]
    rows+=[(11,25),(11,80)]
    m=bpy.data.meshes.new('Studio sweep')
    m.from_pydata([(x,y,z) for y,z in rows for x in (-80,80)],[],[(i,i+1,i+3,i+2) for i in range(0,2*(len(rows)-1),2)])
    for p in m.polygons:p.use_smooth=True
    ground=bpy.data.objects.new('Studio sweep',m)
    sc.collection.objects.link(ground)
    cake=bpy.data.materials.new('Review • graphite')
    cake.use_nodes=True
    bs=cake.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.064,.098,.139,1)
    bs.inputs['Roughness'].default_value=.77
    m.materials.append(cake)
    # Keep the grey shape study neutral under a slightly warm key and cool fill.
    key=sc.objects['Key'].data
    key.energy=1065; key.size=6.8; key.color=(1,.93,.84)
    edge=sc.objects['Edge'].data
    edge.color=(.68,.823,1);edge.energy=1490
    sc.objects['Fill'].data.energy=550
    p=light('Review • long white card',(2.1,4.65,7.42),(1,.2,1.87),548,9.3,(.87,.945,1),1.04)
    p=light('Review • low fill',(6,-3.6,1.8),(1,0,1.64),158,3.75,(.75,.85,1),2.55)
    p=light('Review • rim',(-4.875,-2.7,4.5),(-2,0,2.3),227,3.5,(1,.814,.618),1.5)
    light('Review • well bounce',(1.7,-.69,-2.29),(.14,.02,1.64),131,3.05,(.85,.93,1),1.1)
    # A separate camera background gives a clean silhouette under the aircraft.
    nt=sc.world.node_tree
    bg=nt.nodes.get('Background')
    bg.inputs[0].default_value=(.24,.302,.372,1)
    bg.inputs[1].default_value=.335
    env=nt.nodes.new('ShaderNodeTexCoord')
    dist=nt.nodes.new('ShaderNodeVectorMath')
    dist.operation='DISTANCE'
    nt.links.new(env.outputs['Window'],dist.inputs[0])
    dist.inputs[1].default_value=(.42,.65,0)
    grad=nt.nodes.new('ShaderNodeValToRGB')
    grad.color_ramp.elements[0].color=(.111,.170,.233,1)
    grad.color_ramp.elements[1].position=.94
    grad.color_ramp.elements[1].color=(.009,.016,.034,1)
    nt.links.new(dist.outputs['Value'],grad.inputs[0])
    backdrop=nt.nodes.new('ShaderNodeBackground')
    nt.links.new(grad.outputs[0],backdrop.inputs['Color'])
    blend=nt.nodes.new('ShaderNodeMixShader')
    path=nt.nodes.new('ShaderNodeLightPath')
    nt.links.new(path.outputs['Is Camera Ray'],blend.inputs[0])
    nt.links.new(bg.outputs[0],blend.inputs[1])
    nt.links.new(backdrop.outputs[0],blend.inputs[2])
    nt.links.new(blend.outputs[0],nt.nodes.get('World Output').inputs[0])
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.19
    sc.cycles.max_bounces=4
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=2
    sc.cycles.use_denoising=True
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.057
    return ground


