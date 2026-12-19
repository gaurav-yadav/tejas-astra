"""Isolated value test, never a saved change to visual 03."""
import bpy,hashlib,sys
from pathlib import Path
source=Path(bpy.data.filepath)
assert bpy.app.background and hashlib.sha256(source.read_bytes()).hexdigest()=='eb49712046d852492e5457c4184c2d1ddf78f4d854dfcdc88741ea3a98b0c220'
assert sys.argv[sys.argv.index('--')+1:][:3]==['03','alt-web','medium']
swatches={'Web':'676454','WebEdge':'86846c','Belt':'484f44'}
for k,val in swatches.items():
    sz=[(x/255+.055)**2.4/1.055**2.4 for x in bytes.fromhex(val)]
    ramp=bpy.data.materials['M_TJ_V03_'+k].node_tree.nodes['Color Ramp'].color_ramp
    for i,pt in enumerate(ramp.elements):
        pt.color=(*(c*(.906+.188*i) for c in sz),1.)
base=Path(__file__).with_name('photograph.py')
recipe=base.read_text().replace("script=sha(Path(__file__)),quality=quality","script=sha(Path(__file__)),temporary_webbing_only=swatches,base_recipe=sha(base),quality=quality")
exec(compile(recipe,str(base),'exec'))
