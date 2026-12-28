"""Verify matched camera, lights and pixel output for the R5 smoke test."""
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from pixels import read

def compare(root,revision='r5'):
    assert revision in ('r5','r5y')
    tag,folders=('Tejas-Cockpit-06',('yellowdirect','yellowsaved')) if revision=='r5y' else (
        'DaylightProof',('proofdirect','proofsaved'))
    audit=json.loads((root/(tag+'.json')).read_text())
    assert audit['revision']==revision
    assert sha256((root/(tag+'.blend')).read_bytes()).hexdigest()==audit['study']
    assert sha256((root.parents[1]/'Tejas-Mk1.blend').read_bytes()).hexdigest()==audit['source']
    results={}
    for job in 'warning.sun bridge.sun panel.day glass.day panel.night glass.night'.split():
        a,x=read(root/folders[0]/(job+'.json'))
        b,y=read(root/folders[1]/(job+'.json'))
        assert a['revision']==revision and b['revision']=='reopen'
        assert b['study']==audit['study'] and a['source']==audit['source']
        assert a['job']==job and a['size'][0]==816 and a['samples']==16
        assert all(a[k]==b[k] for k in ('source','recipe','job','size','samples','seed','engine'))
        delta=np.abs(x-y)
        results[job]=dict(recipe=a['recipe'],direct=a['sha256'],saved=b['sha256'],
                          maxDelta=int(delta.max()),changedPixels=int(np.any(delta,axis=2).sum()))
    return dict(study=audit['study'],width=816,samples=16,results=results)

if __name__=='__main__':
    import sys
    report=compare(Path('.research/phase6'),*sys.argv[1:])
    print(json.dumps(report,indent=2))
    if any(row['maxDelta']>1 for row in report['results'].values()):
        raise SystemExit('Review the pixel differences')
