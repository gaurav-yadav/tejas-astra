"""Render camera subregions of existing long-baseline matches.
No local position or scale adjustment. Use -- tag 896 8 runR runL hal nw pf
"""
from pathlib import Path
import sys,hashlib,json
import bpy
from mathutils import Matrix
src=Path('production/flight/visual/r14/review/track.py')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='4f18ebb3855acfd1db74d505d5f28ab572eb09c4bf1042bf5cd8464a29d92de9'
exec(compile(src.read_text().split('for job in jobs:')[0],str(src),'exec'))
cam=c.cam
rects={'runR':(801,325,209,152),'runL':(307,249,181,132),'hal':(306,260,184,132),
       'nw':(318,173,134,98),'pf':(578,166,145,106)}
for k in jobs:
    f=241 if k=='pf' else 1
    ref=Path('.research/mac-visual-r27/shots/stance')/f'{k}-{f:04d}.json'
    d=json.loads(ref.read_text())
    assert d['source']=='fe8325460a39cd2f06ddb0d5df525cb5200765e01a73d335e5fb5c7cebf9b1bc'
    assert d['image']==c.sha(ref.with_suffix('.png'))and c.sha(Path('References')/d['photo'])==d['photo_digest']
    s.frame_set(f)
    assert abs(root.location.z-d['root_z'])<1.e-6
    track.hide_render=d['floor']is None
    c.light(False,False)
    s.camera=cam
    cam.data.type=d['type']
    if cam.data.type=='ORTHO':cam.data.ortho_scale=d['span']
    else:cam.data.lens=d['lens_mm']
    cam.data.shift_x,cam.data.shift_y=d['shift']
    cam.data.sensor_width=36
    cam.matrix_world=Matrix(d['transform'])
    bpy.context.view_layer.update()
    x,y,w,h=rects[k]
    W,H=d['grid']
    scale=4
    r.resolution_x=W*scale
    r.resolution_y=H*scale
    r.use_border=r.use_crop_to_border=True
    # The extra quarter pixel keeps integer truncation on the desired side.
    r.border_min_x=(x+.25/scale)/W
    r.border_max_x=(x+w+.25/scale)/W
    r.border_min_y=(H-y-h+.25/scale)/H
    r.border_max_y=(H-y+.25/scale)/H
    dest=c.out/f'{k}-{f:04}.png'
    outmeta=dest.with_suffix('.json')
    if outmeta.exists():
        record=json.loads(outmeta.read_text())
        assert record['capture']==c.sha(__file__) and record['source']==c.info['sha256'] and record['image']==c.sha(dest)
        continue
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    import struct
    size=struct.unpack('>II',dest.read_bytes()[16:24])
    assert size==(w*scale,h*scale),size
    record=dict(source=c.info['sha256'],image=c.sha(dest),capture=c.sha(__file__),parent=c.sha(ref),
                 stage=c.sha(src),base=c.sha(c.__file__),grid=d['grid'],rect=rects[k],scale=scale,
                 field=[list(row) for row in cam.matrix_world],lens=k,frame=f,
                 floor=d['floor'],size=size,samples=s.cycles.samples)
    outmeta.write_text(json.dumps(record,indent=1)+'\n')
assert c.sha(c.source)==c.info['sha256']
