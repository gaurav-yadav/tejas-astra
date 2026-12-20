"""Reopen a saved H01 study or r45. This process writes only comparison files.
Pass -- <relative scratch dir> <width> <samples> <view>.<finish> ...
"""
from pathlib import Path
from mathutils import Matrix, Quaternion, Vector as V
from math import radians
import bpy, json, sys, re
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hardware import master, sha, parent_sha, scratch, scene as s, root, key, panel, prefix
from surface import switch

source=Path(bpy.data.filepath)
sig=sha(source)
original=sig==parent_sha
assert bpy.app.background and (s.frame_start,s.frame_current,s.frame_end)==(1,1,673)
assert original or s['Hardware study'].startswith('H01')
folder,width,samples,*jobs=sys.argv[sys.argv.index('--')+1:]
dest=(scratch/folder).resolve()
assert dest.is_relative_to(scratch)
dest.mkdir(parents=True,exist_ok=True)
r=s.render
cam=bpy.data.objects.new('Macro stand',bpy.data.cameras.new('Macro stand'))
s.collection.objects.link(cam)
cam.parent=root
d=cam.data
d.sensor_fit='HORIZONTAL'
d.sensor_width=36
d.clip_start=.0017
d.clip_end=240
s.camera=cam
r.resolution_percentage=100
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.film_transparent=r.use_stamp=r.use_motion_blur=False
r.use_persistent_data=True
s.cycles.use_denoising=True
s.cycles.use_animated_seed=False
s.cycles.samples=int(samples)
s.cycles.seed=45
s.cycles.adaptive_threshold=.014
s.cycles.max_bounces=7
s.cycles.diffuse_bounces=3
s.cycles.glossy_bounces=4
s.cycles.sample_clamp_indirect=5
for ob in s.objects:
    if ob.type=='LIGHT':
        ob.hide_render=True
clay=bpy.data.materials.new('Porcelain')
clay.use_nodes=True
bs=clay.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value=(.249,.254,.266,1.)
bs.inputs['Roughness'].default_value=.45
lamps=[]
def aim(p,t,roll=0):
    q=(V(t)-V(p)).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(roll))
    return Matrix.Translation(p)@q.to_matrix().to_4x4()

def box(t,p,w,h,power,c,roll=0):
    l=bpy.data.lights.new('Soft box','AREA')
    l.shape='RECTANGLE'
    l.size=w
    l.size_y=h
    l.energy=power
    l.color=c
    o=bpy.data.objects.new('Soft box',l)
    s.collection.objects.link(o)
    o.parent=root
    o.matrix_basis=aim(p,t,roll)
    lamps.append(o)

def cockpit_lights(t,u,v,n,scale,rake=False):
    def card(x,y,z,w,h,e,col,a=0):
        box(t,t+(u*x+v*y+n*z)*scale,w*scale,h*scale,e*scale**2,col,a)
    card(-.094,.071,.031 if rake else .109,.107,.059,.268 if rake else .235,(1.,.892,.743),-18)
    card(.117,-.008,.088,.093,.133,.075,(.618,.786,1.),10)
    card(.021,.099,.023,.122,.018,.107 if rake else .055,(.784,.885,1.),5)
    card(-.018,-.056,.11,.104,.046,.017,(.993,.868,.754),-5)
    card(-.049,.007,.151,.079,.018,.053,(.756,.891,1.),14)

# Target in the model's local face coordinates, direction toward camera, width,
# focal length, roll, light scale, rake and image aspect.
inside={
    'pilot':None,
    'sunSeat':None,
    'bank':(panel,(-150.,48.4,27),(.186,.449,1.),.132,69,0,1.34,True,2.643),
    'mount':(panel,(-211.46,41.877,30.8),(.334,.269,1),.040,78,-5,.94,True,1.13),
    'action':(key,(-37.59,-11.3,24.852),(-.804,-.126,.841),.094,63,4,1.187,True,1.563),
    'optic':(key,(.24,3.44,21.785),(.461,.32,1),.154,83,-5,1.542,True,1.669),
    'detail':None,
    'keys':(key,(-48,-13.6,23.5),(.296,.245,1),.061,71,-3,1.,False,1.225),
    'face':(key,(-48,-13.5,23.6),(.013,.005,1),.056,95,0,1.,False,1.06),
    'profile':(key,(-48,-13.,23.8),(-1.,.488,.58),.064,81,-5,1.,True,1.42),
    'panel':(key,(0,-10.7,22.94),(.028,.018,1.),.17,89,0,1.67,False,1.081),
    'edge':(key,(0,-8.74,22.6),(-.725,.411,1),.185,74,-5,1.364,True,1.294),
    'stem':(key,(-8.,-53.65,23.346),(.214,-.324,1.),.165,74,1,1.55,False,2.113),
    'dial':(key,(12.3,-69.2,23.81),(.508,-.307,1),.087,78,0,1.18,False,1.684),
    'legend':(key,(-46.35,25.16,23.67),(-.312,.44,1.),.069,71,3,1.055,False,1.317),
    'group':(key,(0,-.6,23.),(.19,.148,1),.179,64,-2,1.53,False,1.26),
    'bezel':(panel,(-192.3,27.3,29),(.31,.24,1),.094,82,-5,1.35,False,1.36),
    'rake':(panel,(-193,27,29),(.716,-.292,.734),.099,60,-4,1.35,True,1.41),
    'screw':(panel,(-212.65,39.61,33),(.391,.327,1),.035,71,-7,.88,True,1.18),
    'bRight':(panel,(207.6,35.9,29),(-.512,.279,.993),.052,82,4,.97,True,1.25),
    'bFace':(panel,(151.,-23.,29.),(-.098,.056,1),.195,81,0,1.823,False,1.081),
    # Inspection camera between the grip and the panel. No objects hidden.
    'chart':(panel,(0.,-157.,36.),(.009,.072,1.),.169,11.95,0,.82,False,2.67),
    'bLow':(panel,(0.,-86.,40.),(.254,.307,1),.181,58,2,1.93,False,1.318),
    'bBottom':(panel,(-143.,-82.,29.),(.157,-.238,1),.19,71,1,1.83,False,2.748),
    'fixing':(key,(65.74,17.83,22.82),(.636,.397,1),.046,77,2,.966,True,1.351),
    'grip':(key,(35.13,-71.,19.78),(-.53,-.308,1),.077,79,1,1.336,False,1.774),
    'glint':(panel,(-179,15,28),(.516,.071,1),.141,78,1,1.3,False,1.49),
    'glass':(panel,(-151,-25,29),(.35,.14,1),.208,72,-3,1.91,False,1.17),
}
def cabin(k):
    if k in ('pilot','detail','sunSeat'):
        # Reuse the recorded pilot point. Keep the model in its saved frame 1.
        ref=Path.cwd()/'production/evidence/mac-visual-r45/captures.json'
        known=json.loads(ref.read_text())['images']['views/45-panel.webp']['render']
        assert known['source']==parent_sha
        basis=Matrix(known['transform'])
        cam.matrix_basis=basis if k!='detail' else aim(basis.translation,(3.361,.099,2.43))
        d.lens=known['lens_mm'] if k!='detail' else 59.
        t=V((3.341,0.,2.433))
        box(t,V((3.112,.177,2.717)),.239,.179,1.54,(1.,.915,.836),-11)
        box(t,V((3.05,-.202,2.554)),.206,.254,.728,(.718,.823,1.),18)
        if k=='sunSeat':
            # Additional warm directional light and a large sky bounce.
            box(t,V((3.112,-.292,2.838)),.123,.124,7.85,(1.,.817,.605),-15)
            box(t,V((2.924,.148,2.595)),.369,.249,2.732,(.574,.796,1.),-4)
        return 16/9 if k!='detail' else 1.49
    func,q,eye,span,lens,roll,scale,rake,aspect=inside[k]
    t=func(*q)
    up=(func(0,1,0)-func(0,0,0)).normalized()
    u=(func(1,0,0)-func(0,0,0)).normalized()
    n=u.cross(up).normalized()
    v=n.cross(u)
    vec=(u*eye[0]+v*eye[1]+n*eye[2]).normalized()
    p=t+vec*(span*lens/36)
    cam.matrix_basis=aim(p,t,roll)
    d.lens=lens
    cockpit_lights(t,u,v,n,scale,rake)
    if k=='glint':
        box(t,t-u*.088-v*.037+n*.171,.031,.11,.064,(.765,.906,1.),-28)
    return aspect

outside_views={
    # Local targets derived from the visible service panel and rear rim.
    'body':((2.695,-.591,1.93),(.077,-1,.038),1.46,135,0,1.662),
    'sill':((2.571,-.598,1.912),(.075,-1,-.182),1.039,103,0,1.384),
    'plate':((2.531,-.587,1.888),(.252,-1,.146),.945,87,0,1.356),
    'line':((2.546,-.596,1.902),(.898,-.758,-.027),.998,83,0,1.41),
    'rivet':((2.745,-.592,1.93),(.361,-1,.033),.314,92,-5,1.345),
    'nose':((2.842,-.558,2.123),(.168,-1,.112),3.91,97,0,1.89),
    'metal':((-5.962,-.227,2.065),(-.416,-1,.146),1.942,86,0,1.389),
    'return':((-6.065,-.221,2.004),(-.569,-1,-.067),1.64,117,0,1.352),
    'lip':((-6.227,-.431,2.158),(-.653,-1,.445),.976,79,4,1.485),
    'aft':((-5.952,.236,2.06),(-.96,1,.255),2.059,79,0,1.455),
    'tail':((-4.978,-.275,2.384),(-.23,-1,.109),4.14,96,0,1.821),
}
def outside(k):
    studio=bpy.data.worlds['Studio • cool horizon']
    s.world=studio
    s.objects['Studio • matte sweep'].hide_render=True
    bpy.data.collections['Review • Horizon and fill'].hide_render=True
    grad=studio.node_tree.nodes['Studio falloff'].color_ramp.elements
    sky=studio.node_tree.nodes['Background'].inputs[1]
    grad[0].color,grad[1].color=(.632,.693,.759,1),(.168,.268,.416,1)
    sky.default_value=.682
    center,eye,span,lens,roll,ratio=outside_views[k]
    t=V(center)
    cam.matrix_basis=aim(t+V(eye).normalized()*(span*lens/36),t,roll)
    d.lens=lens
    lateral=1 if eye[1]>0 else -1
    metal=center[0]<0
    low=k in ('line','lip')
    sun=bpy.data.lights.new('Field sun','SUN')
    sun.color=(1,.90,.786)
    sun.angle=radians(3.38 if low else (7.25 if metal else 23))
    sun.energy=3.06 if low else (2.42 if metal else 1.81)
    if k=='return':
        sun.angle=radians(38.)
        sky.default_value=1.19
        sun.energy=1.65
    o=bpy.data.objects.new('Field sun',sun)
    s.collection.objects.link(o)
    o.parent=root
    o.matrix_basis=aim(t+V((.92,lateral*.139,.333) if low else ((.38,lateral*.72,1.264) if metal else (.251,lateral,.44))),t)
    lamps.append(o)
    a=1 if metal else -1
    box(t,t+V((a*1.44,lateral*2.13,1.86)),3.29,1.22,43.6 if metal else 23.6,(.883,.94,1.),-8)
    box(t,t+V((-2.98*a,lateral*.92,-.146)),1.12,2.35,19.7 if metal else 9.8,(1.,.941,.831),2)
    box(t,t+V((.03,lateral*.86,-1.982)),4.53,1.53,13.73,(.835,.802,.76),3)
    return ratio

def lamp_record(o):
    return dict(type=o.data.type,angle=o.data.angle if o.data.type=='SUN' else None,pose=[list(v)for v in o.matrix_basis],watts=o.data.energy,
                tint=list(o.data.color),size=[o.data.size,o.data.size_y] if o.data.type=='AREA' else None)
assert len({task.split('.')[0] in inside for task in jobs})==1
day_world=s.world
day_env=bpy.data.collections['Review • Horizon and fill'].hide_render,s.objects['Studio • matte sweep'].hide_render
dark_world=None
nominal=[]
def illuminate(style):
    global dark_world
    if 'Lighting study' not in s:
        return
    import backlight
    backlight.set_look(style if style in backlight.looks else 'day')
    night=style in ('dark','low','check','black','keys','print')
    bpy.data.collections['Review • Horizon and fill'].hide_render=night or day_env[0]
    s.objects['Studio • matte sweep'].hide_render=night or day_env[1]
    if prefix+'Test framing' in bpy.data.node_groups:
        control=bpy.data.node_groups[prefix+'Test framing'].nodes['Framing']
        control.outputs[0].default_value=0. if style=='wide' else 1.
    if night:
        if dark_world is None:
            dark_world=bpy.data.worlds.new('H01 night preview')
            dark_world.use_nodes=True
            background=dark_world.node_tree.nodes['Background']
            background.inputs[0].default_value=(.0028,.0054,.0119,1.)
            background.inputs[1].default_value=.336
        s.world=dark_world
    elif current in inside:
        s.world=day_world
    for lamp,(power,c) in zip(lamps,nominal):
        if night:
            lamp.data.energy=power*(.351 if current in ('pilot','detail') else .201)
            lamp.data.color=(c[0]*.606,c[1]*.832,c[2])
        else:
            lamp.data.energy=power
            lamp.data.color=c

current=None
for task in jobs:
    assert re.fullmatch('[A-Za-z0-9]+[.](original|clay|clean|used|off|lit|dark|low|check|wide|black|keys|print)',task)
    k,style=task.split('.')
    assert original==(style=='original')
    if current!=k:
        for o in lamps:
            bpy.data.objects.remove(o,do_unlink=True)
        lamps.clear()
        ratio=cabin(k) if k in inside else outside(k)
        r.resolution_x=int(width)
        r.resolution_y=round(int(width)/ratio)
        nominal=[(o.data.energy,list(o.data.color)) for o in lamps]
        current=k
    if k in inside:
        illuminate(style)
    if not original:
        switch(0. if style in ('clean','clay') else 1.)
    bpy.context.view_layer.material_override=clay if style=='clay' else None
    bpy.context.view_layer.update()
    r.filepath=str(dest/(task+'.png'))
    print('Photo',task,flush=True)
    bpy.ops.render.render(write_still=True)
    (dest/(task+'.json')).write_text(json.dumps(dict(
        source=sig,style=style,view=k,sha256=sha(Path(r.filepath)),
        recipe=dict(frame=s.frame_current,world=s.world.name,
            pose=[list(v)for v in cam.matrix_basis],lens=d.lens,shift=[d.shift_x,d.shift_y],
            size=[r.resolution_x,r.resolution_y],lamps=[lamp_record(o)for o in lamps],
            samples=s.cycles.samples,seed=s.cycles.seed,engine=r.engine,
            transform=s.view_settings.view_transform,look=s.view_settings.look,
            exposure=s.view_settings.exposure)),indent=1)+'\n')
