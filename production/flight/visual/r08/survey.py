"""Extra cameras for the whole-aircraft inspection on the selected artwork.
08 checks visual 06 without a duplicate copy. 09 can compare a trial made
directly from 06. 10 checks the final study without saving any scene changes.
Use: -- 08 review medium day plan profileL profileR
"""
from pathlib import Path
import bpy,sys,hashlib,json
assert bpy.app.background
code=sys.argv[sys.argv.index('--')+1]
assert code in ('08','09','10')
root=Path.cwd()
review=root/('production/evidence/mac-visual-r'+code)
prior='06' if code in ('08','09') else Path(json.loads((review/'study.json').read_text())['file']).stem[-2:]
parent=root/('production/evidence/mac-visual-r'+prior)/('Tejas-Mk1-visual-r'+prior+'.blend')
if code in ('08','10'):assert Path(bpy.data.filepath)==parent
src=Path(__file__).resolve().parents[1]/'lighting.py'
text=src.read_text()
entry=__file__
try:
    __file__=str(src)
    exec(compile(text[:text.rindex('exec(compile(recipe,')],str(src),'exec'))
finally:
    __file__=entry
plate=root/'production/evidence/mac-visual-r08/bank.json'
if not plate.exists():plate=root/'.research/mac-visual-r08/p21.json'
matches.update(json.loads(plate.read_text())['views'])
original=depth_lenses
def depth_lenses(inside,outside,open_views):
    original(inside,outside,open_views)
    for side,sign in [('L',1),('R',-1)]:
        outside.update({
          'under'+side:((-.28,sign*.71,-.41),(-1.054,sign*.72,1.507),14.174,1896,964),
          'rearJoin'+side:((-.114,sign*.996,-.044),(-5.203,sign*.495,2.208),3.073,1688,914),
          'rise'+side:((-.022,sign,.065),(-4.766,0,3.477),4.296,1756,1024),
          'track'+side:((.187,sign,.073),(-1.527,sign*1.309,.441),1.075,1448,1112),
          'beak'+side:((.158,sign*.931,-.138),(3.285,.472*sign,1.943),2.173,1592,956),
          'tray'+side:((.419,sign*.697,-.384),(1.591,sign*.643,1.712),3.546,1648,1036),
          'carry'+side:((.081,sign,-.181),(-2.069,sign*1.865,1.404),6.83,1792,830),
          'rearHi'+side:((-.659,sign*.943,.556),(-.568,sign*.102,2.176),14.826,1920,1096),
          'sideHigh'+side:((.018,sign*.984,.077),(-.101,0.,2.246),14.71,2072,896),
          'closeRoof'+side:((-.464,sign*.341,-1),(-1.41,sign*.72,1.44),3.131,1480,1164)})
fix("w,h=(z*2 for z in match['crop_xywh'][2:])","w,h=(z*(1 if key=='p21' else 2) for z in match['crop_xywh'][2:])")
fix("prior='%02d'%(int(code)-1)",'prior='+repr(prior))
fix('for item in jobs:split_job(item)',"""paired.update(carryPairR='carryR',carryPairL='carryL',tankV02='v02',
    tankUnderL='underL',tankUnderR='underR',tankRearL='rearHiL',tankRearR='rearHiR')
for item in jobs:split_job(item)""")
fix('    pose_lighting(key,interior,gaze)','''    pose_lighting(key,interior,gaze)
    if key=='p21' and light=='day':
        # A single low white light grazing the starboard bank. Studio control
        # at the same exposure. This is an appearance comparison only.
        for name in lights:s.objects[name].data.energy*=.126
        studio.node_tree.nodes['Background'].inputs[1].default_value=.407
        gradient=studio.node_tree.nodes['Studio falloff'].color_ramp
        gradient.elements[0].color,gradient.elements[1].color=((.687,.729,.787,1),(.42,.48,.615,1))
        sun.rotation_euler=(-Vector((1.00,-.58,.067))).to_track_quat('-Z','Y').to_euler()
        sun_data.energy=2.28
        sun_data.angle=radians(1.6)
    if key.startswith(('under','rearJoin','beak','tray','carry','closeRoof')):sweep.hide_render=True''')
fix('base_recipe=sha(base),','base_recipe=sha(base),light_recipe=sha(src),bank_registration=sha(plate),')
exec(compile(recipe,str(base),'exec'))
