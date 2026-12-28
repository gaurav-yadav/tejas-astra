"""Phase 6 cockpit appearance. Run from the repository root in background Blender."""
import bpy, sys, json, hashlib
from pathlib import Path
base=Path.cwd()
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'hardware-h01')]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

master=base/'Tejas-Mk1.blend'
source=Path(bpy.data.filepath).resolve()
expected='09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd'
assert bpy.app.background and source.is_relative_to((base/'.research').resolve())
assert not source.samefile(master) and sha(master)==sha(source)==expected
out=base/'.research/phase6'
out.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
if args[:1]==['reopen']:
    import re
    tag=args.pop(1)
    assert re.fullmatch('[A-Za-z0-9_-]+',tag) and out.resolve()==out
    study=out/(tag+'.blend')
    audit=json.loads((out/(tag+'.json')).read_text())
    assert study.resolve()==study and audit['source']==expected and sha(study)==audit['study']
    bpy.ops.wm.open_mainfile(filepath=str(study),load_ui=False,use_scripts=False)
    assert Path(bpy.data.filepath).samefile(study)

from hardware import root, prefix, scene
if args==['inspect']:
    mats={m.name:m for o in scene.objects if o.name.startswith(prefix) or any(x in o.name for x in ['Screen','MFD','Keypad']) for m in getattr(o.data,'materials',[]) if m}
    report={}
    for name,m in mats.items():
        bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.node_tree else None
        if not bs: report[name]=None;continue
        def value(i):
            if i.is_linked:return i.links[0].from_node.name
            return round(i.default_value,3) if i.type=='VALUE' else list(i.default_value)[:3]
        report[name]=[value(bs.inputs[k]) for k in ['Base Color','Roughness','Metallic','Normal']]
    (out/'materials.json').write_text(json.dumps(report,indent=1))
    (out/'all.json').write_text(json.dumps([m.name for m in bpy.data.materials]))
    print(scene.render.engine,scene.cycles.device,scene.view_settings.view_transform)
else:
    import re, time
    from mathutils import Matrix
    import backlight
    from surface import switch
    revision,folder,width,samples,*views=args
    assert re.fullmatch('[A-Za-z0-9_-]+',folder) and views
    dest=out/folder
    dest.mkdir(exist_ok=True)
    assert (scene.frame_current,scene.frame_end)==(1,673)
    assert prefix+'Cockpit illumination' in bpy.data.node_groups
    recipes=json.loads((base/'production/evidence/hardware-h01/study.json').read_text())['capture_recipes']
    if revision not in ('base','reopen'):
        import finishes
        finishes.apply('r2' if revision in ('r3','r4','r5','r5y','r6') else revision)
        if revision in ('r3','r4','r5','r5y','r6'):
            import cabin
            cabin.apply()
    import daylight
    if revision in ('r4','r5','r5y','r6'):daylight.apply()
    if revision in ('r5','r5y','r6'):
        import accents
        accents.apply(revision=='r5')
    if revision=='r6':
        import wear
        wear.apply()
    switch(1.)
    def insert(data):
        obj=bpy.data.objects.new('C06 • Study',data)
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
    c.use_denoising=True
    c.samples=int(samples)
    c.seed=45
    c.adaptive_threshold=.012
    c.max_bounces=7
    c.diffuse_bounces=3
    c.glossy_bounces=4
    c.sample_clamp_indirect=5
    day=scene.world
    night=bpy.data.worlds.new('C06 • Night')
    night.use_nodes=True
    bg=night.node_tree.nodes['Background']
    bg.inputs[0].default_value=(.0028,.0054,.0119,1.)
    bg.inputs[1].default_value=.336
    horizon=bpy.data.collections['Review • Horizon and fill']
    sweep=scene.objects['Studio • matte sweep']
    hidden=horizon.hide_render,sweep.hide_render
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
        horizon.hide_render=dark or hidden[0]
        sweep.hide_render=dark or hidden[1]
        backlight.set_look('dark' if dark else 'day')
        cam.matrix_basis=Matrix(cfg['pose'])
        cam.data.lens=cfg['lens']
        cam.data.shift_x,cam.data.shift_y=cfg['shift']
        lamps=[]
        for item in cfg['lamps']:
            assert item['type']=='AREA'
            data=bpy.data.lights.new('C06 • Reflection','AREA')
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
        info=dict(source=expected,recipe=recipe,revision=revision,job=job,engine=r.engine,seed=c.seed,
                  size=[r.resolution_x,r.resolution_y],samples=c.samples,
                  sha256=sha(image),elapsed=round(time.monotonic()-start,2))
        if revision=='reopen':
            info['study']=audit['study']
        (dest/(job+'.json')).write_text(json.dumps(info,indent=2)+'\n')
        print('DONE',job,info['elapsed'],flush=True)
        for lamp in lamps:bpy.data.objects.remove(lamp,do_unlink=True)
    if revision=='reopen':assert sha(study)==audit['study']
    assert sha(master)==sha(source)==expected
