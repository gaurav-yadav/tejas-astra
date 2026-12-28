"""Compare decoded memory renders to captures from a freshly reopened copy."""
import json
import sys
from pathlib import Path
from hashlib import sha256
from PIL import Image
import numpy as np

def read(path):
    meta=json.loads(path.read_text())
    png=path.with_suffix('.png')
    assert meta['sha256']==sha256(png.read_bytes()).hexdigest()
    with Image.open(png) as img:
        assert img.mode=='RGB' and list(img.size)==meta['size']
        return meta,np.asarray(img,dtype=np.int16)

def compare(folder,other,report):
    audit=json.loads(report.read_text())
    jobs=['panel.day','glass.day','panel.night','glass.night','grip.sun','web.sun']
    rows={}
    for job in jobs:
        a,x=read(folder/(job+'.json'))
        b,y=read(other/(job+'.json'))
        assert a['job']==job and a['revision']=='r3' and b['revision']=='reopen'
        assert b['study']==audit['study'] and a['source']==audit['source']
        assert all(a[k]==b[k] for k in ('source','size','samples','seed','engine','job'))
        delta=np.abs(x-y)
        rows[job]=dict(mean=float(delta.mean()),maximum=int(delta.max()),
                       changedPixels=int(np.any(delta,axis=2).sum()),
                       memoryPNG=a['sha256'],reopenedPNG=b['sha256'])
    return dict(source=audit['source'],study=audit['study'],samples=a['samples'],views=rows)

if __name__=='__main__':
    result=compare(*map(Path,sys.argv[1:]))
    print(json.dumps(result,indent=2))
    if any(row['maximum'] for row in result['views'].values()):
        raise SystemExit('Pixel differences found')
