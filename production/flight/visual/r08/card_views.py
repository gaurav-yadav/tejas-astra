"""Check the six local test states through the glass in the saved art.
Blender background only. -- 08 day (or shade). Use the prior capture's
verified static cards in memory and do not save a modified Blender file.
"""
import bpy,sys,json,hashlib,time,re
from pathlib import Path
root=Path.cwd()
evidence=root/'production/evidence'
faces=root/'.research/mac-cockpit/faces'
cards_file=evidence/'mac-cockpit-r04/browser.json'
cards=json.loads(cards_file.read_text())['screens']
sys.path.insert(0,str(root/'production/flight/cockpit'))
import views
code,mode=sys.argv[sys.argv.index('--')+1:]
assert code in {'08','10'} and mode in {'day','shade'} and bpy.app.background
out=evidence/('mac-visual-r'+code)
model=Path(bpy.data.filepath)
meta=json.loads((out/'study.json').read_text())
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def packed(i):return hashlib.sha256(i.packed_file.data).hexdigest()
assert (out/meta['file']).resolve()==model and digest(model)==meta['sha256']
s=bpy.context.scene
assert s.frame_current==1 and s.camera.name=='Review • Eye'
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=True,local=True,packed=False)
nodes=[bpy.data.materials['M_TJ_Study_Display_'+side].node_tree.nodes['Test preset']for side in ('left','right','centre')]
saved=[t.image for t in nodes]
assert [packed(i) for i in saved]==cards['level']['hashes']
assert set(cards)=={'level','climb','descent','zero','lost','restored'}
for k,d in cards.items():
    assert d['hashes'][2]==packed(saved[2])
    for j,side in enumerate(('left','right')):
        assert digest(faces/(k+'-'+side+'.png'))==d['hashes'][j]
assert cards['lost']['hashes'][:2]!=cards['zero']['hashes'][:2]!=cards['restored']['hashes'][:2]
dest=out/'cards'
dest.mkdir(exist_ok=True,parents=True)
log=dest/(mode+'.json')
assert not log.exists()
render=s.render
render.image_settings.file_format='PNG'
render.image_settings.color_mode='RGB'
render.resolution_percentage=100
render.film_transparent=False
render.use_motion_blur=False
render.use_persistent_data=True
s.cycles.use_denoising=True
s.cycles.seed=5
s.cycles.use_animated_seed=False
s.cycles.adaptive_threshold=.035
s.cycles.samples=16
s.objects['Studio • matte sweep'].animation_data_clear()
s.objects['Studio • matte sweep'].hide_render=True
bpy.data.collections[views.STAGE].hide_render=False
w,h=views.aim(s.camera,'forward')
assert (w,h)==(1920,1080) and (s.camera.location-views.V(views.EYE)).length<1e-5
render.resolution_x,render.resolution_y=w,h
s.world.node_tree.nodes['Background'].inputs[1].default_value=.348*(.38 if mode=='shade' else 1)
lamps={}
for o in s.objects:
    if o.type!='LIGHT':continue
    if mode=='shade':o.data.energy*=.235
    lamps[o.name]=o.data.energy
bpy.context.view_layer.update()
record=dict(file=model.name,sha256=meta['sha256'],script=digest(Path(__file__)),browser=digest(cards_file),blender=bpy.app.version_string,
  pose=s.frame_current,light=mode,world=s.world.name,world_fill=s.world.node_tree.nodes['Background'].inputs[1].default_value,
  eye=[list(m)for m in s.camera.matrix_world],gaze=views.LOOKS['forward'],exposure=s.view_settings.exposure,
  resolution=[w,h],samples=s.cycles.samples,lights=lamps,images={},
  note='Only two card image inputs change during capture. The central unavailable card, geometry, light, view and stored materials are held for each set. No runtime connected.')
for state in ('level','climb','descent','zero','lost','restored'):
    start=time.monotonic()
    for j,side in enumerate(('left','right')):
        nodes[j].image=saved[j] if state=='level' else bpy.data.images.load(str(faces/(state+'-'+side+'.png')),check_existing=True)
    hashes=[packed(t.image) if t.image.packed_file else digest(Path(t.image.filepath)) for t in nodes]
    assert hashes==cards[state]['hashes'] and nodes[2].image==saved[2]
    bpy.context.view_layer.update()
    file=dest/(state+'-'+mode+'.png')
    assert not file.exists()
    render.filepath=str(file)
    bpy.ops.render.render(write_still=True)
    elapsed=round(time.monotonic()-start,2)
    record['images'][state]=dict(file=file.name,sha256=digest(file),cards=hashes,labels=cards[state]['labels'],seconds=elapsed)
    print('CARD',file.name,elapsed,flush=True)
for p,im in zip(nodes,saved):p.image=im
assert [packed(n.image)for n in nodes]==cards['level']['hashes']
assert digest(model)==meta['sha256']
with log.open('x')as f:json.dump(record,f,indent=2,ensure_ascii=False)
