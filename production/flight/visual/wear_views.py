"""Matched visual details of the rubber, surrounding finish and rear metal.
Uses the day, shade and two grazing lights of 05 in a disposable background scene.
"""
from pathlib import Path
import bpy
assert bpy.app.background
path=Path(__file__).with_name('relight.py')
source_text=path.read_text()
exec(compile(source_text[:source_text.index('exec(compile(recipe,')],str(path),'exec'))
base_lenses=depth_lenses
def depth_lenses(inside,outside,open_views):
    base_lenses(inside,outside,open_views)
    inside.update({
        'hand':((3.050,.083,2.359),(3.219,.002,2.307),35,1620,1096),
        'cap':((3.098,-.096,2.443),(3.213,.003,2.323),38,1480,1024),
        'leftGrip':((3.014,.147,2.52),(3.211,.226,2.378),35,1560,936),
        'panelLight':((3.083,-.149,2.478),(3.389,.068,2.359),52,1520,990),
        'panelLightR':((3.083,.149,2.478),(3.389,-.068,2.359),52,1520,990)})
    for side,sg in [('L',1),('R',-1)]:
        inside['lining'+side]=((2.973,.146*sg,2.594),(3.129,.406*sg,2.392),60,1552,992)
        outside.update({
            'rail'+side:((.327,sg,.794),(2.951,.392*sg,2.393),1.303,1600,936),
            'skin'+side:((.053,sg,.318),(-4.768,.48*sg,2.255),2.915,1696,972),
            'crown'+side:((-.536,sg,.625),(-5.821,.439*sg,2.145),2.49,1680,1040),
            'skirt'+side:((-.111,sg,-.594),(-4.797,.532*sg,1.848),3.278,1616,960),
            'inside'+side:((-.812,.27*sg,-.122),(-6.166,.107*sg,2.083),1.505,1536,1120),
            'contact'+side:((.357,sg,-.021),(-1.550,sg*1.289,.231),.903,1584,968)})
        open_views.update({'rail'+side,'lining'+side})
fix("    if quality == 'preview':","    if key.startswith(('skirt','insideL','insideR')):sweep.hide_render=True\n    if quality == 'preview':")
fix('base_recipe=sha(base),','base_recipe=sha(base),depth_recipe=sha(path),')
exec(compile(recipe,str(base),'exec'))
