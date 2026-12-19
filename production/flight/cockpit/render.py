"""Render read-only comparisons in Blender. -- rNN [before|after] shot ... . No scene saves."""
from pathlib import Path
import bpy, sys, json, hashlib, math, re
ROOT=Path.cwd();HERE=ROOT/'production/flight/cockpit';TEMP=ROOT/'.research/mac-cockpit'
sys.path.insert(0,str(HERE))
import views
tag,mode,*jobs=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch(r'r\d\d',tag) and mode in ('before','after') and jobs
out=ROOT/'production/evidence'/('mac-cockpit-'+tag)
before=mode=='before'
src=Path(bpy.data.filepath)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if before:
    assert src==ROOT/'Tejas-Mk1.blend'
    study=json.loads((ROOT/'production/evidence/P5-r04/study.json').read_text())
else:
    study=json.loads((out/'study.json').read_text())
    assert src==out/study['file']
    assert study['source_sha256']==sha(ROOT/'Tejas-Mk1.blend')
    assert study['cameras']==json.loads(json.dumps(views.LOOKS)) and list(views.EYE)==study['eye_root']
assert bpy.app.background and sha(src)==study['sha256']
scene=bpy.context.scene
scene.frame_set(1)
root=scene.objects['TJ • Root']
floor=scene.objects['Studio • matte sweep']
floor.animation_data_clear()
if before:
    stage=views.stage(scene)
    cam=views.place_camera(scene,stage,'Review • Eye')
else:
    stage=bpy.data.collections[views.STAGE]
    cam=scene.camera
    assert cam.name=='Review • Eye'
    assert sha(TEMP/'tests/browser.json')==sha(out/'browser.json')
    faces=json.loads((out/'browser.json').read_text())
    for i,side in enumerate(['left','right','centre']):
        m=bpy.data.materials['M_TJ_Study_Display_'+side]
        t=m.node_tree.nodes['Test preset']
        assert hashlib.sha256(t.image.packed_file.data).hexdigest()==faces['screens']['level']['hashes'][i]
studio=bpy.data.worlds['Studio • cool horizon']
day=scene.world
studio_ramp=[tuple(e.color) for e in studio.node_tree.nodes['Studio falloff'].color_ramp.elements]
light={o.name:(o.data.energy,tuple(o.data.color))for o in scene.objects if o.type=='LIGHT'}
base_bg=day.node_tree.nodes['Background'].inputs[1].default_value
r=scene.render;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
r.resolution_percentage=100;r.film_transparent=False;r.use_motion_blur=False
r.use_persistent_data=True
scene.cycles.use_denoising=True;scene.cycles.seed=5;scene.cycles.use_animated_seed=False
if not before:
    panels=[bpy.data.materials['M_TJ_Study_Display_'+side].node_tree.nodes['Test preset'] for side in ('left','right')]
    originals=[p.image for p in panels]
for job in jobs:
    spec=job.split('+')
    view=spec[0];shade='shade' in spec
    assert not ('open' in spec and 'mid' in spec)
    f=73 if 'open' in spec else 49 if 'mid' in spec else 1
    outside=view in views.ORTHO
    seq=spec[1] if len(spec)>1 and spec[1] in ['climb','descent','zero','lost','restored'] else 'level'
    assert not before or seq=='level'
    filename=('before-' if before else '')+job.replace('+','-')+'.png'
    dest=out/filename
    assert not dest.exists(),dest
    scene.frame_set(f)
    stage.hide_render=outside
    scene.world=studio if outside else day
    floor.hide_render=not (view=='quarter')
    floor.location.z=0
    for n,(energy,color)in light.items():
        ob=scene.objects[n]
        ob.data.energy=energy*(.235 if shade else 1)
        ob.data.color=color
    w,h=views.aim(cam,view)
    if outside:
        grad=studio.node_tree.nodes['Studio falloff'].color_ramp
        grad.elements[0].color=(.48,.642,.848,1);grad.elements[1].color=(.116,.238,.39,1)
        studio.node_tree.nodes['Background'].inputs[1].default_value=.406
        if view=='quarter':
            # Exact parked camera and studio arrangement of P5-r04/new_qR_001.
            assert job==jobs[-1]
            scene.objects['Key'].data.color=(1,.975,.942)
            scene.objects['Key'].data.energy=907;scene.objects['Fill'].data.energy=421
            studio.node_tree.nodes['Background'].inputs[1].default_value=.373
            for element,rgb in zip(grad.elements,studio_ramp):element.color=rgb
            floor.rotation_euler.z=math.atan2(cam.location.x,-cam.location.y)
            w,h=1500,784
        scene.cycles.samples=9 if view!='quarter' else 5
    else:
        day.node_tree.nodes['Background'].inputs[1].default_value=base_bg*(.38 if shade else 1)
        scene.cycles.samples=16 if view in ('forward','panel') and seq=='level' else 9
        if view not in ('forward','panel'):w,h=1440,810
    if not before:
        for i,side in enumerate(('left','right')):
            if seq=='level':panels[i].image=originals[i]
            else:
                file=TEMP/'faces'/(seq+'-'+side+'.png')
                assert sha(file)==faces['screens'][seq]['hashes'][i]
                panels[i].image=bpy.data.images.load(str(file),check_existing=True)
    r.resolution_x=w;r.resolution_y=h
    r.filepath=str(dest)
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    print('CAPTURE',filename,study['sha256'],seq,sha(dest),flush=True)
assert sha(src)==study['sha256']
