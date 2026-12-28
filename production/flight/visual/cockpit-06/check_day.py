"""Compare R5 reopened RGB to direct R5 art and prior R3 night frames."""
from pathlib import Path
import json
from pixels import read
import numpy as np

def inspect(root):
    audit=json.loads((root/'DaylightProof.json').read_text())
    assert audit['revision']=='r5'
    jobs={'markings':('warning.sun caution.sun guard.sun bridge.sun pilot.day','markedcopy','r5'),
          'memory':('panel.night glass.night','nightcopy','r3')}
    rows={}
    for folder,(views,reopened,revision) in jobs.items():
        for job in views.split():
            a,x=read(root/folder/(job+'.json'))
            b,y=read(root/reopened/(job+'.json'))
            assert a['revision']==revision and b['revision']=='reopen' and b['study']==audit['study']
            assert a['job']==job and a['source']==audit['source']
            assert all(a[k]==b[k] for k in ('source','size','samples','seed','engine','job'))
            delta=np.abs(x-y)
            rows[job]=dict(baseline=revision,size=a['size'],samples=a['samples'],
                           mean=float(delta.mean()),maximum=int(delta.max()),
                           changedPixels=int(np.any(delta,axis=2).sum()),
                           originalPNG=a['sha256'],reopenedPNG=b['sha256'])
    return dict(study=audit['study'],views=rows)

if __name__=='__main__':
    result=inspect(Path('.research/phase6'))
    print(json.dumps(result,indent=2))
    if any(r['maximum']>1 for r in result['views'].values()):
        raise SystemExit('Review differences greater than one code value')
