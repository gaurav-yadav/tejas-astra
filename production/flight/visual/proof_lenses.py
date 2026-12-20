"""Extra silhouette and underside views. Always from a saved study, never save changes."""
from pathlib import Path
import bpy
assert bpy.app.background
lensfile=Path(__file__).with_name('relight.py')
txt=lensfile.read_text()
exec(compile(txt[:txt.index('exec(compile(recipe,')],str(lensfile),'exec'))
regular=depth_lenses
def depth_lenses(inside,outside,open_views):
    regular(inside,outside,open_views)
    for side,sg in [('L',1),('R',-1)]:
        outside.update({
            'sil'+side:((.165,sg,-.132),(-.125,0,1.979),14.96,1888,836),
            'footprint'+side:((.35,sg,.149),(-1.548,sg*1.269,.318),.983,1520,944),
            'clearWing'+side:((-.41,sg*.74,-.442),(-.471,sg*2.099,1.361),6.87,1680,926)})
        inside['fitting'+side]=((3.184,-sg*.073,2.361),(3.083,sg*.070,2.27),48,1400,936)
        open_views.add('fitting'+side)
fix('for item in jobs:split_job(item)',"paired.update(withTankL='clearWingL',withTankR='clearWingR')\nfor item in jobs:split_job(item)")
fix("    if quality == 'preview':","    if key.startswith(('sil','clearWing')):sweep.hide_render=True\n    if quality == 'preview':")
fix('base_recipe=sha(base),','base_recipe=sha(base),depth_recipe=sha(lensfile),')
exec(compile(recipe,str(base),'exec'))
