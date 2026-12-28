"""Render matched material studies on a hash-checked scratch aircraft."""
import hashlib, sys, json, re, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import bpy, base, source, out, sha, expected, protect, apply

args=sys.argv[sys.argv.index('--')+1:]
device='CPU'
if args[-2:]==['--cycles-device','METAL']:
    device='METAL'
    args=args[:-2]
revision,folder,width,samples,*views=args
assert re.fullmatch('[A-Za-z0-9_-]+',folder) and views and len(set(views))==len(views)
assert all(re.fullmatch('[A-Za-z0-9]+[.][a-z]+',v) for v in views)
dest=out/folder
assert dest.resolve()==dest
dest.mkdir(exist_ok=True)
reopened=revision in ('reopen','pilot','stage','assembled')
if reopened:
    if revision=='assembled':
        import assemble
        assemble.inputs()
        result=assemble.check_saved(assemble.OUTPUT)
        study=assemble.OUTPUT/assemble.AIRCRAFT
        audit=dict(source=result['master'],study=result['aircraft'])
        if len(set(views))!=len(views) or any((dest/(v+ext)).exists() for v in views for ext in ('.png','.json')):
            raise FileExistsError('Keep existing captures. Choose a fresh folder.')
    else:
        tag='Cabin07' if revision=='reopen' else 'Pilot07'
        audit=json.loads((out/(tag+'.json')).read_text())
        study=out/(tag+'.blend')
    assert study.resolve()==study and audit['source']==expected and sha(study)==audit['study']
    bpy.ops.wm.open_mainfile(filepath=str(study),load_ui=False,use_scripts=False)
    assert Path(bpy.data.filepath).samefile(study)
    if revision=='stage':
        from scenery import restore
        restore()
else:
    apply(revision)

from hardware import scene, root
from mathutils import Matrix
from surface import switch
import backlight, daylight, angles
recipes=json.loads((base/'production/evidence/hardware-h01/study.json').read_text())['capture_recipes']

def capture():
    switch(1.)
    def insert(data):
        obj=bpy.data.objects.new('C07 • Study',data)
        scene.collection.objects.link(obj)
        obj.parent=root
        return obj
    for o in scene.objects:
        if o.type=='LIGHT':o.hide_render=True
    cam=insert(bpy.data.cameras.new('Study'))
    scene.camera=cam
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.sensor_width=36
    cam.data.clip_start=.0017
    cam.data.clip_end=240
    r=scene.render
    r.engine='CYCLES'
    r.resolution_percentage=100
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.use_persistent_data=True
    r.film_transparent=r.use_stamp=r.use_motion_blur=False
    c=scene.cycles
    c.device='GPU' if device=='METAL' else 'CPU'
    c.use_denoising=True
    c.samples=int(samples)
    c.seed=45
    c.adaptive_threshold=.012
    c.max_bounces=7
    c.diffuse_bounces=3
    c.glossy_bounces=4
    c.sample_clamp_indirect=5
    day=scene.world
    night=bpy.data.worlds.new('C07 • Night')
    night.use_nodes=True
    bg=night.node_tree.nodes['Background']
    bg.inputs[0].default_value=(.0028,.0054,.0119,1.)
    bg.inputs[1].default_value=.336
    backdrop=(bpy.data.collections.get('Review • Horizon and fill'),scene.objects.get('Studio • matte sweep'))
    hidden=[(o,o.hide_render) for o in backdrop if o is not None]
    if revision!='pilot':assert len(hidden)==2
    for job in views:
        view,light=job.split('.')
        dark=light=='night'
        if daylight.controls in bpy.data.node_groups:daylight.daylight(not dark)
        import portraits
        close=view in portraits.frames or (view[-3:].isdigit() and view[:-3] in portraits.frames)
        cfg=portraits.setup(view,light) if close else recipes[view+'/'+light]
        cam.data.dof.use_dof=close
        if close:
            cam.data.dof.focus_distance=cfg['focus']
            cam.data.dof.aperture_fstop=36
            cam.data.dof.aperture_blades=9
        scene.world=night if dark else day
        for o,old in hidden:o.hide_render=dark or old
        backlight.set_look('dark' if dark else 'day')
        cam.matrix_basis=Matrix(cfg['pose'])
        cam.data.lens=cfg['lens']
        cam.data.shift_x,cam.data.shift_y=cfg['shift']
        lamps=[]
        for item in cfg['lamps']:
            assert item['type']=='AREA'
            data=bpy.data.lights.new('C07 • Reflection','AREA')
            data.shape='RECTANGLE'
            data.size,data.size_y=item['size']
            data.color=item['tint']
            data.energy=item['watts']
            obj=insert(data)
            obj.matrix_basis=Matrix(item['pose'])
            lamps.append(obj)
        r.resolution_x=int(width)
        r.resolution_y=round(int(width)*cfg['size'][1]/cfg['size'][0])
        image=dest/(job+'.png')
        r.filepath=str(image)
        start=time.monotonic()
        bpy.context.view_layer.update()
        # Match the actual lighting and colour settings independently of job names.
        def pose(obj):
            return [list(row) for row in obj.matrix_basis]
        optics=cam.data
        view=scene.view_settings
        settings=dict(frame=scene.frame_current,pose=pose(cam),lens=optics.lens,
                      film=[optics.sensor_fit,optics.sensor_width,optics.shift_x,optics.shift_y],
                      dof=[optics.dof.use_dof,optics.dof.focus_distance,optics.dof.aperture_fstop,
                           optics.dof.aperture_blades] if close else [False],
                      world=scene.world.name,lights=[
                          [o.data.type,pose(o),list(o.data.color),o.data.energy,o.data.shape,
                           o.data.size,o.data.size_y] for o in lamps],
                      grade=[view.view_transform,view.look,view.exposure,view.gamma],
                      panel=backlight.looks['dark' if dark else 'day'],
                      cycles=[c.use_denoising,c.adaptive_threshold,c.max_bounces,c.diffuse_bounces,
                              c.glossy_bounces,c.sample_clamp_indirect])
        recipe=hashlib.sha256(json.dumps(settings,sort_keys=True).encode()).hexdigest()
        bpy.ops.render.render(write_still=True)
        info=dict(source=expected,blender=bpy.app.version_string,device=device,recipe=recipe,revision=revision,job=job,engine=r.engine,seed=c.seed,
                  size=[r.resolution_x,r.resolution_y],samples=c.samples,
                  sha256=sha(image),elapsed=round(time.monotonic()-start,2))
        if reopened:
            info['study']=audit['study']
        (dest/(job+'.json')).write_text(json.dumps(info,indent=2)+'\n')
        print('DONE',job,info['elapsed'],flush=True)
        for lamp in lamps:bpy.data.objects.remove(lamp,do_unlink=True)
    if reopened:assert sha(study)==audit['study']
    protect()

capture()
