"""View moving canopy reflections. Query the saved material or compare a
temporary alternative on 42 only. One isolated process per treatment.
"""
from pathlib import Path
from types import ModuleType
from mathutils import Vector as V
import bpy,sys,math,json,hashlib
program=Path('production/flight/motion/capture.py')
c=ModuleType('capture43')
c.__file__=str(program)
exec(compile(program.read_text().split('\nfor job in jobs:')[0],str(program),'exec'),c.__dict__)
s,cam,root,r,sha,sky=c.s,c.cabin,c.root,c.r,c.sha,c.haze
assert c.info['revision']in ('mac-visual-r42','mac-visual-r43')
m=s.objects['SM_TJ_Canopy'].material_slots[0].material
tree=m.node_tree
nodes=tree.nodes
def choose(label):
    return next(n for n in nodes if n.label==label)
def audition(mode):
    if mode=='saved':return
    assert c.info['revision']=='mac-visual-r42'
    if mode=='bare':
        s.objects['SM_TJ_Canopy'].hide_render=True
        return
    assert mode in ('gloss','weight','both')
    if mode in ('gloss','both'):
        mask=choose('Inward glass near seat')
        spec=choose('Sky reflection')
        port=spec.inputs['Roughness']
        n=nodes.new('ShaderNodeMix')
        n.data_type='FLOAT'
        n.inputs[2].default_value=port.default_value
        n.inputs[3].default_value=.046
        tree.links.new(mask.outputs[0],n.inputs[0])
        tree.links.new(n.outputs[0],port)
    if mode in ('weight','both'):
        weight=choose('Inside gloss at a slant')
        weight.inputs['To Min'].default_value=.341
        weight.inputs['To Max'].default_value=.146
        weight.inputs['From Min'].default_value=.535
        weight.inputs['From Max'].default_value=.965
treatment=c.jobs[0]
audition(treatment)
c.views.LOOKS.update(port=(78,-7,94),star=(-78,-7,94),
    glanceL=(48,-10,81),glanceR=(-48,-10,81),aftL=(115,3,90),aftR=(-115,3,90),
    coneR=(-49,-.5,62),coneL=(49,-.5,62),hood=(0,35,97),
    ridgeL=(85,15,86),ridgeR=(-85,15,86),beamL=(58,8,99),beamR=(-58,8,99))
backdrop=[o for o in c.stage.all_objects if o.name.startswith('Backdrop · ')]
assert len(backdrop)==8 and all(not o.visible_glossy for o in backdrop)
stage=[n.inputs[1]for n in sky.node_tree.nodes if n.type=='BACKGROUND']
stage.extend(n.inputs[1]for o in backdrop for n in o.material_slots[0].material.node_tree.nodes if n.type=='EMISSION')
strength=[p.default_value for p in stage]
s.camera=cam
r.use_persistent_data=False
def setup(name,light,shift):
    external=name in ('ext-L','ext-R','high')
    c.light(not external,False)
    assert light in ('day','hard','scene','dim','back')
    visible=light in ('scene','hard','back')
    for o in backdrop:o.visible_glossy=visible
    if not external:
        g=.23 if light=='dim'else 1.
        for obj,(power,_)in c.lights.items():s.objects[obj].data.energy=power*g
        for p,base in zip(stage,strength):p.default_value=base*g
        if light in ('hard','back'):
            t=-1 if light=='back'else 1
            c.sun.rotation_euler=V((.68,t*.9,-1.)).to_track_quat('-Z','Y').to_euler()
            c.sun.data.angle=math.radians(5)
            c.sun.data.energy=4.1
    c.views.aim(cam,name)
    if not external:
        cam.location=V(c.views.EYE)+V({'eye':(0,0,0),'left':(0,.067,.012),'right':(0,-.067,.012),'rear':(-.063,0,.015)}[shift])
    bpy.context.view_layer.update()
    return dict(horizon_gloss=visible,sun=c.sun.data.energy,world=s.world.name,origin=shift,
        recorded_camera=[list(row)for row in root.matrix_world.inverted()@cam.matrix_world],
        field=c.views.LOOKS.get(name,c.views.ORTHO.get(name)),type=cam.data.type,
        lens=cam.data.lens if cam.data.type=='PERSP'else cam.data.ortho_scale)
for job in c.jobs[1:]:
    k,light,shift,poses=job.split(':')
    for pose in poses.split(','):
        f=int(pose)
        s.frame_set(f)
        optic=setup(k,light,shift)
        path=c.out/f'{treatment}-{k}-{light}-{shift}-{f:04d}.png'
        info=path.with_suffix('.json')
        record=dict(aircraft=c.info['sha256'],art=m.name,script=sha(__file__),
            method=treatment,look=k,base=sha(program),eyes=sha(c.views.__file__),
            frame=f,samples=s.cycles.samples,lighting=light,size=[r.resolution_x,r.resolution_y],**optic)
        if info.exists():
            assert json.loads(info.read_text())==json.loads(json.dumps(dict(record,image=sha(path))))
            continue
        r.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        record.update(image=sha(path))
        with info.open('x')as file:json.dump(record,file,indent=1);file.write('\n')
assert sha(c.source)==c.info['sha256']
