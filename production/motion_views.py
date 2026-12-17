"""Saved-candidate review stills and presentation shots. Nothing is saved back to the blend."""
import bpy,math,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
from math import radians,cos,sin,atan2,sqrt
src=Path(bpy.data.filepath)
assert bpy.app.background and src.stem.startswith('Tejas-P4-r')
out=src.parent/'evidence'/src.stem[6:]
sc=bpy.context.scene
rev=json.loads((out/'study.json').read_text())
assert hashlib.sha256(src.read_bytes()).hexdigest()==rev['sha256']
mode=sys.argv[sys.argv.index('--')+1]
def camera(n,point,direction,width,lens=97):
    d=bpy.data.cameras.new(n)
    a=bpy.data.objects.new(n,d)
    sc.collection.objects.link(a)
    d.type='PERSP' if lens else 'ORTHO'
    d.lens=lens or 55
    d.ortho_scale=width
    d.sensor_width=36
    d.clip_start=.02
    d.clip_end=500
    delta=Vector(direction).normalized()
    a.location=Vector(point)+delta*(width*d.lens/36 if lens else 35)
    a.rotation_euler=(-delta).to_track_quat('-Z','Y').to_euler()
    return a
for sg,s in [(1,'L'),(-1,'R')]:
    camera('gear'+s,(.85,0,1.055),(.48,sg,-.25),6.55,116)
    camera('low'+s,(.65,0,1.25),(.40,sg,-.78),7.6,105)
    camera('glass'+s,(3.02,-.16,2.69),(.38,sg,.355),3.53,89)
    camera('panel'+s,(-4.73,2.41*sg,2.17),(-.31,.27*sg,.87),4.8,119)
    camera('fin'+s,(-5.53,0,3.35),(-.47,sg,.24),3.23,112)
    camera('overall'+s,(0,0,1.96),(.735,sg,.31),14.5,80)
    camera('aft'+s,(0,0,1.96),(-.80,sg,.415),14.15,84)
    camera('rearward'+s,(.15,0,1.8),(-.59,sg,-.13),14.95,160)
camera('apron',(0,0,1.91),(1,-.092,-.023),10.42,172)
camera('allBays',(1.18,0,1.2),(.001,-.001,-1),6.62,0)
camera('fromFront',(.48,0,1.1),(1,-.046,-.25),5.65,104)
camera('glassFront',(2.96,-.28,2.66),(1,.24,.12),3.41,93)
camera('glassHigh',(2.98,-.36,2.55),(-.17,.13,1),3.8,0)
camera('backPanels',(-3.56,0,2.57),(-1,-.12,.35),10.9,89)
camera('fan',(-3.81,0,2.16),(-.58,.18,.94),10.5,80)
camera('wheelFace',(3.29,0,.705),(1,-.477,-.095),2.77,95)
camera('mainFace',(-.04,0,1.14),(-.12,-.05,-1),4.4,0)
camera('noseFace',(2.6,0,1.14),(.02,-.18,-1),2.64,0)
# Approximate perspective fit using visible landmarks in guide 17. This is
# intentionally independent of the canopy arc under review.
def guide17():
    cam=camera('guide17',(0,0,0),(1,0,0),10.,25.519)
    cam.location=(9.06453,-2.92195,1.50265)
    a,e,r=[radians(d) for d in (20.25566,4.57435,-4.39353)]
    fw=Vector((-cos(a)*cos(e),sin(a)*cos(e),sin(e)))
    rt=Vector((sin(a),cos(a),0))
    up=rt.cross(fw)
    from mathutils import Matrix
    cam.rotation_euler=Matrix((cos(r)*rt+sin(r)*up,-sin(r)*rt+cos(r)*up,-fw)).transposed().to_euler()
    return cam
guide17()
def shoot(f,n,label):
    sc.frame_set(f)
    sc.camera=sc.objects[n]
    target=out/(label+'.png')
    if target.exists():return
    sc.render.filepath=str(target)
    bpy.ops.render.render(scene=sc.name,write_still=True)
    print('CAPTURE',f,n,label,flush=True)
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.use_persistent_data=mode=='feature'
if mode=='test':
    sc.render.resolution_x=828;sc.render.resolution_y=524;sc.cycles.samples=4
    for s in sys.argv[sys.argv.index('--')+2:]:
        f,n=s.split(':')
        shoot(int(f),n,n+'_'+f)
if mode in ('screen','feature','hero'):
    exec((src.parent/'motion_studio.py').read_text(),globals())
    cam=sc.objects.get('Review • cut camera') or filmcam()
    sweep=studio()
    sc.render.resolution_x={'screen':848,'feature':1024,'hero':1920}[mode]
    sc.render.resolution_y=sc.render.resolution_x*9//16
    sc.cycles.samples={'screen':4,'feature':4,'hero':18}[mode]
    sc.render.image_settings.compression=15
    opts=sys.argv[sys.argv.index('--')+2:]
    if mode=='feature':
        out=out/'frames'
        out.mkdir(exist_ok=True)
        frames=range(int(opts[0]),int(opts[1])+1)
    else:frames=map(int,opts)
    for f in frames:
        _,_,_,floor,orient=shot(f)
        sweep.hide_render=not bool(floor)
        sweep.rotation_euler.z=orient
        shoot(f,cam.name,('%04d'%f) if mode=='feature' else mode+'_%03d'%f)
if mode=='evidence':
    # Hold the camera at the first Franklin projection. The photographic
    # subject recedes, so the remaining frames support changes in outline only.
    from mathutils import Matrix
    right=Vector((.61267792,-.78402983,-.09961421));up=Vector((.14344898,-.01363035,.98956385))
    back=right.cross(up)
    target=right*((260-316.5281)/23.10357)+up*((173.8634-146.25)/23.10357)
    refcam=camera('guide13',target,back,520/23.10357,0)
    refcam.rotation_euler=Matrix((right,up,back)).transposed().to_euler()
    camera('wheelsBelow',(1.08,0,1.20),(.0,-.001,-1),6.82,0)
    camera('lowerSide',(1,0,1.24),(.23,-1,-.24),6.45,105)
    camera('front_straight',(0,0,2.08),(1,0,0),10.72,0)
    camera('finishTop',(0,0,2.06),(.001,.001,1),16.20,0)
    camera('bothRear',(-4.02,0,2.25),(-1,.035,.258),10.6,92)
    camera('lineup',(.76,0,1.72),(0,-1,.006),9.45,0)
    camera('FinEdge',(-5.26,0,3.24),(-1,-.39,.145),4.89,100)
    sc.render.resolution_x=864;sc.render.resolution_y=576;sc.cycles.samples=4
    def run(prefix,cam,frames):
        for f in frames:shoot(f,cam,prefix+'_%03d'%f)
    for prefix,cam in [('lower','lowR'),('lowerLeft','lowL'),('below','wheelsBelow'),('frontGear','fromFront')]:
        run(prefix,cam,[241,265,289,313,337])
    for prefix,cam in [('port','glassL'),('starboard','glassR'),('openTop','glassHigh')]:
        run(prefix,cam,[25,37,49,61,73])
    run('openFront','glassFront',[25,49,73])
    run('guide17','guide17',[25,73])
    run('guide06','V06 study',[145])
    run('guide05','V05 study',[145])
    run('guide08','V08',[25])
    run('guide03','V03 study',[337])
    run('sideRef','Study profile',[337])
    sc.render.resolution_y=486
    run('franklin','guide13',[241,279,285,289,293,297,308,321,337])
    run('shoulder','V08',[25])
    sc.render.resolution_y=576
    for prefix,cam in [('rearPanels','fan'),('rearLevel','bothRear'),('finPort','finL'),('finStarboard','finR')]:
        run(prefix,cam,[349,355,361,367,373,397,421])
    run('rearLevel','bothRear',[445])
    for side in ['L','R']:run('wing'+side,'panel'+side,[349,373,421])
    run('finEnd','FinEdge',[349,373,397,421,445])
    run('lamps','wheelFace',[105,108,110,113,115])
    run('turn','wheelFace',[145,157,169,181,193])
    run('roll','gearL',[145,157,169,181,193])
    run('settle','lineup',[577,583,589,595,601])
    run('contact','apron',[577,589,601])
    run('closing','glassL',[97,109,121,133,145])
    run('reverse','lowR',[469,493,517,541,565])
    run('lastOpening','lowL',[257,297,321,329])
    for cam in ('quarter','side','opposite','top','front_straight','rear','grazing','overallL','aftR','upper','back','underside','cockpit','wheels'):
        run(cam,cam,[1,337])
    # Instrument a second world for the silhouette and glass check without
    # saving any of these QA lighting changes back to the candidate.
    nt=sc.world.node_tree
    bg=nt.nodes.get('Background')
    bg.inputs[0].default_value=(.525,.71,.97,1)
    bg.inputs[1].default_value=1.22
    for s in ['L','R']:run('sky'+s,'glass'+s,[25,37,49,61,73])
    bg.inputs[0].default_value=(.011,.017,.024,1)
    bg.inputs[1].default_value=.71
    for s in ['L','R']:run('dark'+s,'glass'+s,[25,37,49,61,73])







