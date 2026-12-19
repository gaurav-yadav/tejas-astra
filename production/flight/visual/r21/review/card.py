"""Inspect each display under the same bright reflection at three positions.
The removable white card is for the review only. It is camera-invisible and
contributes to glossy rays alone. No cards, lights or overrides are saved.
"""
from pathlib import Path
import bpy,json,sys
from mathutils import Vector,Matrix
i=sys.argv.index('--')+4
jobs=sys.argv[i:]
tag=sys.argv[i-3]
if tag.startswith('calibrate-'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    import coating
    coating.apply(tag.split('-')[-1])
sys.argv[i:]=['wheel:145']
sys.path.insert(0,str(Path('production/flight/motion').resolve()))
import capture as c
from capture import s,root,cabin,r,views,sha
s.frame_set(373)
r.use_persistent_data=False
s.camera=cabin
views.aim(cabin,'panel')
c.light(True,False)
bpy.context.view_layer.update()
light=bpy.data.lights.new('Test card','AREA')
light.shape='RECTANGLE'
light.size=.113
light.size_y=.32
light.color=(.77,.904,1.)
card=bpy.data.objects.new('Test card',light)
s.collection.objects.link(card)
card.parent=root
card.visible_camera=False
card.visible_diffuse=False
card.visible_transmission=False
card.visible_volume_scatter=False
for job in jobs:
    name,side,level=job.split(':')
    o=s.objects['SM_TJ_In_Display_'+side]
    to_body=root.matrix_world.inverted()@o.matrix_world
    corners=[to_body@v.co for v in o.data.vertices]
    centre=sum(corners,Vector())/4
    n=(corners[1]-corners[0]).cross(corners[2]-corners[1]).normalized()
    to_eye=(cabin.location-centre).normalized()
    ray=2*n.dot(to_eye)*n-to_eye
    assert ray.x<-.46
    card.location=centre+ray*.3
    card.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    light.energy=float(level)
    bpy.context.view_layer.update()
    dst=c.out/(name+'-0373.png')
    r.filepath=str(dst)
    bpy.ops.render.render(write_still=True)
    meta=dict(lens=name,frame=373,source=c.info['sha256'],image=sha(dst),size=[r.resolution_x,r.resolution_y],
        samples=s.cycles.samples,transform=[list(a)for a in root.matrix_world.inverted()@cabin.matrix_world],
        target=side,card=[list(row)for row in card.matrix_local],size_xy=[light.size,light.size_y],power=light.energy,
        projection=views.LOOKS['panel'],capture=sha(__file__),base=sha(c.__file__))
    dst.with_suffix('.json').write_text(json.dumps(meta,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
