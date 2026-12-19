"""Run photograph.py with the reserved overhead 'high' view removed.
This scratch process only renders seated perspectives. Reject orthographic keys.
"""
from pathlib import Path
import sys,json,math
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd()/'production/flight/cockpit')]
import views
overhead=views.ORTHO.pop('high')
assert len(overhead)==5
import photograph as take
assert not set(views.ORTHO).intersection(views.LOOKS)
for meta in take.out.glob('*.json'):
    x=json.loads(meta.read_text())
    if x.get('lens')!='high':continue
    assert take.s.camera.type=='CAMERA' and take.s.camera.data.type=='PERSP'
    assert max(abs(x['transform'][i][3]-value-add)
               for i,(value,add) in enumerate(zip(views.EYE,take.offsets['high'])))<1.e-5
    assert abs(math.degrees(take.s.camera.data.angle_x)-66)<1.e-3
    x.update(wrapper=take.sha(__file__),camera_type='PERSP')
    meta.write_text(json.dumps(x,indent=1)+'\n')
