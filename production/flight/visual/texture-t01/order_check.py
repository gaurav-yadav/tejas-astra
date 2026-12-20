"""Compare applying wear before paint with applying paint before wear."""
from pathlib import Path
import hashlib, json, sys
import numpy as np
from PIL import Image

root=Path('.research/texture-t01')
def get(path):
    return json.loads(path.read_text())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

base,finish,paint,first,second=(root/k for k in sys.argv[1:])
docs=[get(p/'study.json') for p in (base,finish,paint,first,second)]
full,line,slate,a,b=docs
for entry,path in zip(docs,(base,finish,paint,first,second)):
    assert entry['sha256']==get(path/'reopen.json')['sha256']==sha(path/entry['binary'])
assert a['swap']['previous']==line['sha256'] and b['treatment']['previous']==slate['sha256']
assert line['treatment']['previous']==slate['swap']['previous']==full['sha256']
assert a['treatment']['source']==b['treatment']['source']==line['treatment']['source']
assert a['materials']==b['materials']==line['materials']
assert a['livery']==b['livery']==slate['livery']
assert a['packed_additions']==b['packed_additions']==slate['packed_additions']
assert a['inherited']==b['inherited']==full['inherited']
assert a['recipe']==b['recipe']==full['recipe']
proof=dict(initial=full['sha256'],wear_then_paint=[line['sha256'],a['sha256']],
           paint_then_wear=[slate['sha256'],b['sha256']],skin=a['livery']['skin'],
           finish=a['treatment']['name'],same_material_records=len(a['materials']),
           same_new_packed_images=len(a['packed_additions']),views={})
for key in ('blade','runR'):
    ps=[p/'art'/(key+'.png') for p in (first,second)]
    rows=[get(p.with_suffix('.json')) for p in ps]
    assert rows[0]['recipe']==rows[1]['recipe']
    for img,row,entry in zip(ps,rows,(a,b)):
        assert row['source']==entry['sha256'] and row['sha256']==sha(img)
    x,y=[np.array(Image.open(p),dtype='i') for p in ps]
    diff=np.abs(x-y)
    assert diff.max()<=1,(key,diff.max())
    proof['views'][key]=dict(size=rows[0]['recipe']['size'],images=[sha(p) for p in ps],
                         max_channel_delta=int(diff.max()),different_pixels=int(np.any(diff,axis=2).sum()))
print(json.dumps(proof,indent=1))
