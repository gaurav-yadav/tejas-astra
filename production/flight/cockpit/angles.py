"""Matched r03 and r04 inspection stills. Use a fresh background process per file.

These are visual checks. The two LIMA cameras and the right-hand taxi view
approximate how the aircraft appears in the photos. The real lenses are unknown.
Use -- low for the two portrait camera hypotheses in the undated oblique
view. The first has an intact counterpart. Two labelled cutaways hide the
seat foreground and throttle from camera rays. Use -- high for the H1
cutaway with those same foreground exclusions. Use -- installed for two
perspective checks on the 2021 Bengaluru photographs. Use -- guide17 for
LA-5022 from the opposite direction. These use the original canopy poses
in studio light. The 'unlit' view
shares the usual seated eye. The three test textures are suppressed in memory
for these views only. No blend is saved and no earlier evidence overwritten.
"""
from pathlib import Path
import hashlib, json, sys
from math import radians, cos, sin, tan
from mathutils import Vector as V, Quaternion
import bpy

base=Path.cwd()
sys.path.insert(0,str(base/'production/flight/cockpit'))
import views
out=base/'production/evidence/mac-cockpit-r04'
src=Path(bpy.data.filepath)
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
record=json.loads((out/'study.json').read_text())
assert bpy.app.background and src in (out/record['file'],base/record['direct_parent'])
old=src.parent!=out
version='r03' if old else 'r04'
digest=record['direct_parent_sha256' if old else 'sha256']
assert sha(src)==digest
s=bpy.context.scene
s.frame_set(1)
cam=s.camera
assert cam.name=='Review • Eye' and cam.data.sensor_fit=='HORIZONTAL' and cam.data.sensor_width==36
r=s.render
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.use_motion_blur=False
r.use_persistent_data=True
r.film_transparent=False
r.resolution_percentage=100
s.cycles.use_denoising=True
s.cycles.seed=5
s.cycles.use_animated_seed=False
stage=bpy.data.collections[views.STAGE]
day=s.world
studio=bpy.data.worlds['Studio • cool horizon']
floor=s.objects['Studio • matte sweep']
floor.animation_data_clear()
floor.hide_render=True
for side in ('left','right','centre'):
    s.objects['SM_TJ_In_Display_'+side].material_slots[0].material=bpy.data.materials['M_TJ_Study_DarkGlass']

# Eye in aircraft coordinates, yaw, pitch, film roll, horizontal FOV in degrees.
perspective={
    'layout':((2.902,0,2.542),0,-7.4,0,94),
    'depth':((2.923,.179,2.598),-21,-15,1,84),
    'mount':((2.661,-.135,2.845),-.96,-3.99,-3.46,97.62),
    'mount2':((2.690,-.155,2.830),-.60,-3.35,-.95,94),
    'unlit':(views.EYE,0,-17,0,views.FOV),
    'trim':((3.112,.287,2.722),-39,-12,0,59),
    'trimR':((3.112,-.287,2.722),39,-12,0,59),
    'grip':((2.986,.152,2.470),-28,-31,0,50),
    'seat':((3.315,-.26,2.699),154,-1.5,0,72),
    'webbing':((3.277,.14,2.672),-157,-21,0,81),
}
# The second side mirrors the inspection camera only. The airframe is not mirrored.
views.ORTHO.update({
    'taxi':((-.47862,-.878,.00643),(3.10541,-.03004,2.58338),2.11969,1150,644),
    'taxiL':((-.47862,.878,.00643),(3.10541,.03004,2.58338),2.11969,1150,644),
    'seatR':((-.10,-1,.146),(2.677,0,2.658),1.078,1240,870),
    'seatL':((-.10,1,.146),(2.677,0,2.658),1.078,1240,870)
})
jobs=[*perspective,'taxi','taxiL','seatL','seatR']
# Separate packet for the undated photograph, whose identity and optical
# distortion are uncertain. The second fit leaves the keypad entirely out
# of the registration. See RESEARCH.md for the image-plane comparison.
args=sys.argv[sys.argv.index('--')+1:]
assert args in ([],['low'],['high'],['installed'],['guide17'])
diagnostic=args in (['low'],['high'])
installed=args in (['installed'],['guide17'])
if args==['low']:
    perspective['oblique']=((2.8776,.3709,2.4254),-35.6616,-2.262,.8571,44.808)
    perspective['intact']=perspective['oblique']
    perspective['plane']=((2.804,.3076,2.3533),-28.8087,4.5695,-4.2516,46.3925)
    jobs=['intact','oblique','plane']
elif args==['high']:
    perspective['front-left']=((2.6935,.3578,2.7248),-28.1845,-25.2526,5.9935,31.8115)
    jobs=['front-left']
elif installed:
    # Viewport matches the rectangular source crop. Fit using external
    # landmarks only. Leave the seat, HUD and moving rim out of the fit.
    perspective['bengaluru-side']=((7.980183,12.343978,1.933802),-111.567125,2.918733,-1.587209,15.557368)
    perspective['bengaluru-open']=((7.224154,1.556010,2.078276),-157.103137,7.995264,2.289372,26.542034)
    comparison={
        'bengaluru-side':((342,275,400,224),(-.07455434,-.00703352),1600),
        'bengaluru-open':((106,255,1024,822),(-.07629032,.08788390),1536),
    }
    if args==['guide17']:
        perspective['guide17']=((8.804319,-2.651326,1.615876),153.268308,9.856663,-7.299827,29.202226)
        comparison={'guide17':((480,160,464,324),(-.11811135,-.01380643),1392)}
    jobs=list(comparison)
packet={'low':'portrait','high':'upper','installed':'bengaluru','guide17':'guide17'}.get(args[0] if args else '', 'angles')
manifest=out/(packet+'-'+version+'.json')
assert not manifest.exists()
# Diagnostic checks only. Stop near seat parts obscuring the panel in camera
# rays, without changing their light response or positions. No saved edit.
def reveal(scene):
    hidden=[]
    for o in scene.objects:
        if o.type!='MESH' or not o.name.startswith('SM_TJ_'):
            continue
        if (o.name.startswith(('SM_TJ_Seat','SM_TJ_Bolster','SM_TJ_Cushion','SM_TJ_Backrest',
                'SM_TJ_CabinLapFold','SM_TJ_CabinDrape','SM_TJ_CabinShoulder','SM_TJ_ShoulderPad'))
                or o.name=='SM_TJ_In_PowerGrip' or any(col.name.startswith('11F ') for col in o.users_collection)):
            o.visible_camera=False
            hidden.append(o.name)
    return sorted(hidden)

result={}
hidden=[]
for key in jobs:
    path=out/(('r03-' if old else '')+key+'.png')
    assert not path.exists(),path
    outer=key in views.ORTHO
    frame=73 if key in ('seatL','seatR','bengaluru-open','guide17') else 1
    s.frame_set(frame)
    stage.hide_render=outer or installed
    s.world=studio if outer or installed else day
    roll=0
    if outer or installed:
        grad=studio.node_tree.nodes['Studio falloff'].color_ramp
        grad.elements[0].color=(.48,.642,.848,1)
        grad.elements[1].color=(.116,.238,.39,1)
        studio.node_tree.nodes['Background'].inputs[1].default_value=.406
    if outer:
        w,h=views.aim(cam,key)
        if key in ('taxi','taxiL'):
            roll=1.708*(-1 if key=='taxiL' else 1)
        vec,target,span,_,_=views.ORTHO[key]
        settings=dict(projection='ortho',direction=vec,target=target,span=span,roll=roll)
    else:
        eye,yaw,tilt,roll,angle=perspective[key]
        a,t,f=map(radians,(yaw,tilt,angle))
        cam.location=eye
        cam.data.type='PERSP'
        cam.data.lens=18/tan(f/2)
        direction=V((cos(a)*cos(t),sin(a)*cos(t),sin(t)))
        cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        w,h=1920,1080
        settings=dict(projection='perspective',origin=eye,yaw=yaw,pitch=tilt,roll=roll,hfov=angle)
    if roll:
        cam.rotation_euler=(cam.rotation_euler.to_quaternion()@Quaternion((0,0,1),radians(roll))).to_euler()
    width=(3840 if key in ('mount','mount2') else 1920 if key in ('layout','depth','unlit')
           else 1725 if key.startswith('taxi') else 1488 if outer else 1440)
    if installed:
        rect,shift,width=comparison[key]
        w,h=rect[2:]
        cam.data.shift_x,cam.data.shift_y=shift
        settings.update(source_crop=rect,shift=shift)
    if diagnostic:
        w,h,width=(660,593,1320) if key=='front-left' else (834,1131,1112)
        if key in ('oblique','front-left'):
            hidden=reveal(s)
        settings['hidden_from_camera']=hidden
    r.resolution_x=width
    r.resolution_y=round(width*h/w)
    r.use_border=r.use_crop_to_border=False
    if key.startswith('mount'):
        # Common rect in the full 1920 × 1080 frame of A3, doubled for inspection.
        x,y,cw,ch=440,386,920,694
        r.use_border=r.use_crop_to_border=True
        r.border_min_x=x/w
        r.border_max_x=(x+cw)/w
        r.border_min_y=1-(y+ch)/h
        r.border_max_y=1-y/h
        settings['crop_at_1920']=(x,y,cw,ch)
    r.filepath=str(path)
    s.cycles.samples=20 if key in ('mount','layout','depth','unlit') else 16
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    result[key]=dict(file=path.name,sha256=sha(path),f=frame,camera=settings,
                     full_frame=[r.resolution_x,r.resolution_y],samples=s.cycles.samples)
    print('INSPECTION',version,key,path.name,result[key]['sha256'],flush=True)
assert sha(src)==digest
with manifest.open('x') as f:
    json.dump(dict(revision=version,sha256=digest,test_graphics=False,views=result),f,indent=2)
    f.write('\n')
