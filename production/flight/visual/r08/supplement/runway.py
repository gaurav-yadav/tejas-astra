"""Additional 07/08 hold evidence. Independent near-side cameras and an eye-turn check.
Use 08 review on 06 or 09 review on a verified 09. Reuse the exact setup.
"""
from pathlib import Path
import bpy,sys,json,hashlib
assert bpy.app.background
source=Path(__file__).resolve().parents[1]/'survey.py'
recipe_source=source.read_text()
supplement_entry=__file__
try:
    __file__=str(source)
    exec(compile(recipe_source[:recipe_source.rindex('exec(compile(recipe,')],str(source),'exec'))
finally:
    __file__=supplement_entry
near=root/'production/evidence/mac-visual-r08/near/registration.json'
near_doc=json.loads(near.read_text())
assert near_doc['sha256']==json.loads((root/'production/evidence/mac-visual-r06/study.json').read_text())['sha256']
matches.update(near_doc['views'])
# A family of eye tests. Same point, tilt and stored cockpit card layout.
fix('import views\n',"""import views
for end,direction in [('L',1),('R',-1)]:
    for title,azimuth,angle in [('wide',144,112),('cross',115,92),('glance',95,92)]:
        views.LOOKS[title+end]=(azimuth*direction,-11,angle)
""")
fix("w,h=(z*(1 if key=='p21' else 2) for z in match['crop_xywh'][2:])","""w,h=(z*(1 if key=='p21' else 2) for z in match['crop_xywh'][2:])
        if key in ('runR','runL'):
            assert abs(s.objects['TJ • Root'].matrix_world.translation.z-near_doc['root_z'])<1.e-5
            w,h=[int(z*(2/match['display_divisor']))for z in match['crop_xywh'][2:]]""")
fix('bank_registration=sha(plate),','bank_registration=sha(plate),near_registration=sha(near),survey=sha(source_recipe),')
source_recipe=Path(__file__).resolve().parents[1]/'survey.py'
# The registered eye is in world coordinates. The review camera inherits
# the aircraft's vertical offset. Transform the eye into that parent's space.
fix("eye.location=Vector(match['eye'])","eye.location=Vector(match['eye'])\n        if key in ('runR','runL'):\n            assert eye.parent==s.objects['TJ • Root']\n            eye.location=eye.parent.matrix_world.inverted() @ Vector(match['eye'])")
exec(compile(recipe,str(base),'exec'))
