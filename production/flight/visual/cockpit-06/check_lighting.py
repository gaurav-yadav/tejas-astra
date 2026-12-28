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

def compare_night(root,satin=False):
    from_file='Tejas-Cockpit-06'
    def audited(name,revision):
        data=json.loads((root/(name+'.json')).read_text())
        assert data['revision']==revision
        assert sha256((root/(name+'.blend')).read_bytes()).hexdigest()==data['study']
        assert sha256((root.parents[1]/'Tejas-Mk1.blend').read_bytes()).hexdigest()==data['source']
        return data
    start=audited(from_file,'r5y')
    end=audited(from_file+'-Satin','r6b') if satin else audited(from_file+'-Used','r6')
    rows={}
    for job in ('panel.night','glass.night'):
        a,x=read(root/'yellowsaved'/(job+'.json'))
        b,y=read(root/('satinnight' if satin else 'usednight')/(job+'.json'))
        assert a['study']==start['study'] and b['study']==end['study']
        assert a['source']==start['source'] and a['job']==job
        assert all(a[k]==b[k] for k in ('source','recipe','job','size','samples','seed','engine'))
        rows[job]=dict(maxDelta=int(np.abs(x-y).max()),changedPixels=int(np.any(x!=y,axis=2).sum()),
                       recipe=a['recipe'],size=a['size'],samples=a['samples'])
    return dict(before=start['study'],after=end['study'],results=rows)

if __name__=='__main__':
    import sys
    path=Path('.research/phase6')
    if sys.argv[1:] in (['night'],['satinnight']):
        report=compare_night(path,sys.argv[1]=='satinnight')
    else:
        report=compare(path,*sys.argv[1:])
    print(json.dumps(report,indent=2))
    if any(row['maxDelta']>1 for row in report['results'].values()):
        raise SystemExit('Review the pixel differences')
