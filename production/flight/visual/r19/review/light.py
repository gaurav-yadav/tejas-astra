"""Brighter world through the same surfaces. Leave aircraft illumination, eye
and exposure alone. Synthetic camera-visible sky and runway up by 2.25 stops.
"""
from pathlib import Path
import hashlib
path=Path('production/flight/visual/r18/review/oblique.py')
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3784be38ced4071b88885d81bc94f0f6dd35bce7a1f1989602f6b9aa949c91f'
src=path.read_text()
level="""sky=2**2.25
c.haze.node_tree.nodes['Background.001'].inputs['Strength'].default_value*=sky
for mat in bpy.data.materials:
    if not mat.name.startswith('Review · ') or not mat.node_tree:continue
    for shader in mat.node_tree.nodes:
        if shader.type=='EMISSION':shader.inputs['Strength'].default_value*=sky
"""
assert src.count('for k in jobs:')==1
src=src.replace('for k in jobs:',level+'for k in jobs:').replace('pose=dict(source=','pose=dict(sky_scale=sky,source=')
exec(compile(src,str(path),'exec'))
