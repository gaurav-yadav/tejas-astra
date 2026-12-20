"""Compare the actual saved source, paint swap and return in a small common view set."""
from pathlib import Path
from PIL import Image
import json,sys,hashlib
import numpy as np
base=Path('.research/texture-t01')
trials=[base/key for key in sys.argv[1:4]]
def read(p):return json.loads(p.read_text())
a,b,c=[read(p/'study.json')for p in trials]
assert a['inherited']==b['inherited']==c['inherited']
assert a['livery']==c['livery'] and a['packed_additions']==c['packed_additions']
assert a['sha256']==b['swap']['previous'] and b['sha256']==c['swap']['previous']
assert b['swap']['changed_images']==c['swap']['changed_images']==['TJ • T01 • Livery Covers','TJ • T01 • Livery Tail']
for folder,doc in zip(trials,(a,b,c)):
    assert read(folder/'reopen.json')['sha256']==doc['sha256']==hashlib.sha256((folder/doc['binary']).read_bytes()).hexdigest()
report=dict(parent=a['parent'],steps=[dict(sha256=d['sha256'],skin=d['livery']['skin'])for d in (a,b,c)],
            changed_images=b['swap']['changed_images'],identity_restored=True,
            inherited=a['inherited'],views={})
for key in ('runL','runR','doorL','doorR'):
    files=[folder/'preview'/(key+'.png') for folder in trials]
    rows=[read(p.with_suffix('.json'))for p in files]
    assert rows[0]['recipe']==rows[1]['recipe']==rows[2]['recipe']
    for r,p,d in zip(rows,files,(a,b,c)):
        assert r['sha256']==hashlib.sha256(p.read_bytes()).hexdigest() and r['source']==d['sha256']
    x,y,z=[np.asarray(Image.open(p),dtype='i') for p in files]
    dif=np.abs(x-z)
    assert np.max(dif)<=1 and np.max(abs(x-y))>20
    report['views'][key]=dict(size=rows[0]['recipe']['size'],source_images=[r['sha256'] for r in rows],
                              max_return_channel_delta=int(dif.max()),different_pixels=int(np.any(dif,axis=2).sum()))
print(json.dumps(report,indent=1,ensure_ascii=False))
