"""Project two silhouette landmarks in the same camera used by photos.py.
Outputs are in source crop pixels, never in physical units.
"""
from pathlib import Path
import bpy
import json, hashlib
from math import radians,tan
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

s=bpy.context.scene
p=Path(bpy.data.filepath)
doc=json.loads(p.with_name('study.json').read_text())
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert bpy.app.background and sha(p)==doc['sha256']
rev=doc['revision']
dest=Path.cwd()/'.research/mac-visual-r12/fits'
tag={'mac-visual-r11':'matchbase','mac-visual-r12':'final'}[rev]
folder=Path.cwd()/'.research'/rev/'shots'/tag
s.frame_set(73)
root=s.objects['TJ • Root']
cam=s.camera
cam.data.sensor_fit='HORIZONTAL'
s.render.resolution_percentage=100
reference={
 'A':[[0,0,1280,720],[768,131],[421,263]],
 'B':[[0,0,1280,720],[842,160],[535,273]],
 'C':[[0,90,1040,728],[501,120],[515,276]],
 'bengaluru':[[106,255,1024,822],[467,298],[592,399]],
 'guide17':[[480,160,464,324],[199,92],[286,125]]}
out={}
def silhouette(names,w,h):
    best=[None,None,99999]
    graph=bpy.context.evaluated_depsgraph_get()
    for name in names:
        ob=s.objects.get('SM_TJ_'+name)
        if ob is None:continue
        o=ob.evaluated_get(graph)
        m=o.to_mesh()
        for v in m.vertices:
            loc=world_to_camera_view(s,cam,o.matrix_world@v.co)
            x,y=loc.x*w,(1-loc.y)*h
            if y<best[2]:best=[name,x,y]
        o.to_mesh_clear()
    return [best[0],round(best[1],1),round(best[2],1)]
for lens,(crop,rim,bow) in reference.items():
    w,h=crop[2:]
    path=folder/(lens+'-0073.json')
    x=json.loads(path.read_text())
    assert x['source']==doc['sha256']
    cam.matrix_world=root.matrix_world@Matrix(x['camera'])
    s.render.resolution_x,s.render.resolution_y=x['size']
    if 'hfov' in x:
        cam.data.type='PERSP'
        cam.data.lens=18/tan(radians(x['hfov'])/2)
        cam.data.shift_x,cam.data.shift_y=x['shift']
    else:
        cam.data.type='ORTHO'
        cam.data.ortho_scale=w/x['fit'][3]
        cam.data.shift_x=cam.data.shift_y=0
    bpy.context.view_layer.update()
    crest=silhouette(['CanopyArch','CanopyRail_L','CanopyFlange_L','CapRim_L','CanopyLiner_L'],w,h)
    fixed=silhouette(['Bow','BowSeal'],w,h)
    gap=round(fixed[2]-crest[2],1)
    print(lens,'source gap',bow[1]-rim[1],'model',gap,crest,fixed)
    out[lens]=dict(crop=crop,source_rim=rim,source_bow=bow,source_gap=bow[1]-rim[1],
                   model_rim=crest,model_bow=fixed,model_gap=gap,camera=sha(path))
(dest/(rev+'-projection.json')).write_text(json.dumps(dict(sha256=doc['sha256'],views=out),indent=1)+'\n')
