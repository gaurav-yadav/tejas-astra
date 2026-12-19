"""Render a genuine close crop of the two small instruments from the saved pilot perspective.
Call -- tag 1792 6. The stock capture also saves panel:373 at full width.
"""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
sys.argv.append('panel:373')
import capture as c
from capture import bpy,r,s,info,source,sha,out,cabin,views,root
assert r.resolution_x==1792 and r.resolution_y==1008
manifest=json.loads(source.with_name('inputs.json').read_text())
r.use_persistent_data=False
r.use_border=True
r.use_crop_to_border=True
crop=320,560,1472,848
x0,y0,x1,y1=crop
# Offset slightly inside the integer bin to tolerate a single-precision round trip.
r.border_min_x,r.border_max_x=[(n+.125)/r.resolution_x for n in (x0,x1)]
r.border_min_y,r.border_max_y=[(n+.125)/r.resolution_y for n in (y0,y1)]
for item in manifest['keys']:
    f=item['f']
    if not 349<=f<=445:continue
    dest=out/f'band-{f:04d}.png'
    ident=dest.with_suffix('.json')
    if ident.exists():
        old=json.loads(ident.read_text())
        assert old['source']==info['sha256'] and old['image']==sha(dest) and old['author']==sha(__file__)
        continue
    s.frame_set(f)
    s.camera=cabin
    c.light(True,False)
    views.aim(cabin,'panel')
    bpy.context.view_layer.update()
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    data=dict(source=info['sha256'],image=sha(dest),frame=f,
        lens='panel',crop=crop,size=[x1-x0,y1-y0],full=[r.resolution_x,r.resolution_y],
        samples=s.cycles.samples,author=sha(__file__),capture=sha(c.__file__),
        transform=[list(row)for row in root.matrix_world.inverted() @ cabin.matrix_world])
    ident.write_text(json.dumps(data,indent=1)+'\n')
assert sha(source)==info['sha256']
