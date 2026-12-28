"""Make phone JPEGs and verify the published image sets in a local checkout."""
from pathlib import Path
import hashlib
import tempfile
import json
import re
import sys
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parents[4]
dest=root/'production/evidence/cockpit-07'
src=root/'.research/phase7'
v80='09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read(folder,key):
    meta=json.loads((src/folder/(key+'.json')).read_text())
    path=src/folder/(key+'.png')
    assert meta['job']==key and meta['source']==v80 and sha(path)==meta['sha256']
    with Image.open(path) as im:
        assert im.mode=='RGB' and list(im.size)==meta['size']
        pixels=np.array(im,dtype=np.int16)
    assert pixels.std()>4
    assert meta.get('blender') and meta.get('device'),(folder,key,'missing renderer')
    return meta,pixels

def publish(folder,revision,baseline,*views):
    assert views and len(set(views))==len(views)
    assert all(re.fullmatch('[A-Za-z0-9_-]+',v) for v in (folder,revision,baseline))
    assert all(re.fullmatch('[A-Za-z0-9]+[.][a-z]+',v) for v in views)
    target=dest/folder
    assert target.resolve()==target
    dest.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest) as work:
        staging=Path(work)/folder
        staging.mkdir()
        records=prepare(staging,folder,revision,baseline,views)
        if target.exists():
            # Extend a published set only when every previous image is identical.
            manifest=target/'captures.json'
            old=json.loads(manifest.read_text())
            assert set(target.iterdir())=={manifest,*(target/(m['job']+'.jpg') for m in old)}
            for row in old:
                name=row['job']+'.jpg'
                assert row in records and sha(target/name)==row['jpeg'],name
            added=[]
            try:
                for jpg in staging.glob('*.jpg'):
                    output=target/jpg.name
                    if not output.exists():
                        jpg.rename(output)
                        added.append(output)
                (staging/'captures.json').replace(manifest)
            except Exception:
                for output in added:output.unlink()
                raise
        else:
            staging.rename(target)
    print(folder,len(records),'verified sources')

def prepare(target,folder,revision,baseline,views):
    result=[]
    for key in views:
        m,a=read(folder,key)
        assert m['revision']==revision
        if baseline!='-':
            orig,b=read(baseline,key)
            for k in ('job','size','seed','samples','recipe','engine','source','blender','device'):
                assert m[k]==orig[k],(key,k)
            delta=np.abs(a-b)
            m.update(before=baseline,original=orig['sha256'],maxChange=int(delta.max()),
                     meanChange=round(float(delta.mean()),6),changedPixels=int((delta.max(axis=2)>0).sum()))
        jpg=target/(key+'.jpg')
        Image.fromarray(a.astype('uint8')).save(jpg,quality=94,subsampling=0,optimize=True)
        m['jpeg']=sha(jpg)
        result.append(m)
    (target/'captures.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

def verify():
    assert sha(root/'Tejas-Mk1.blend')==v80
    pages=list(dest.glob('*.md'))
    for doc in pages:
        for url in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
            if not url.startswith(('http:', 'https:','#')):
                assert (doc.parent/url.split('#')[0]).exists(),url
    records={}
    for path in dest.glob('*/captures.json'):
        for row in json.loads(path.read_text()):
            name=path.parent/(row['job']+'.jpg')
            assert row['source']==v80 and name not in records and sha(name)==row['jpeg']
            with Image.open(name) as im:
                im.load()
                assert list(im.size)==row['size']
            records[name]=row
    assert records and set(dest.glob('*/*.jpg'))==set(records)
    for name,row in records.items():
        if 'before' in row:
            prev=records[dest/row['before']/name.name]
            assert prev['sha256']==row['original']
            for k in ('job','size','seed','samples','recipe','engine','source','blender','device'):
                assert prev[k]==row[k],(name,k)
    print(len(records),'verified captures and',len(pages),'gallery pages')

if __name__=='__main__':
    assert sha(root/'Tejas-Mk1.blend')==v80
    if sys.argv[1:]:publish(*sys.argv[1:])
    else:verify()
