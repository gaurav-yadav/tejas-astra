"""Validate Cycles captures, produce viewing copies and a local evidence record."""
from pathlib import Path
from hashlib import sha256
import json
import re
import subprocess
import sys
import numpy as np
from PIL import Image
from sources import verify_capture

root=Path(__file__).resolve().parents[4]
src=root/'.research/phase6'
target=root/'production/evidence/cockpit-06'
master=json.loads((root/'production/evidence/mk1-exterior/log/V80.json').read_text())['saved']

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def publish(folder,views):
    assert re.fullmatch('[a-z0-9_-]+',folder)
    dest=target/folder
    dest.mkdir(exist_ok=True,parents=True)
    results=[]
    baseline=src/('cabinbase' if folder=='weave' else 'reference')
    for key in views:
        assert re.fullmatch('[A-Za-z0-9]+[.][a-z]+',key)
        data=json.loads((src/folder/(key+'.json')).read_text())
        verify_capture(target,folder,data)
        path=src/folder/(key+'.png')
        assert data['source']==master and data['job']==key and data['sha256']==digest(path)
        with Image.open(path) as img:
            assert list(img.size)==data['size'] and img.mode=='RGB'
            a=np.asarray(img)
            assert a.std()>5 and a.max()>65
            data['meanRGB']=a.mean(axis=(0,1)).round(2).tolist()
            data['whiteFraction']=round(float(np.all(a>=252,axis=2).mean()),6)
        if folder not in ('reference','cabinbase') and (baseline/(key+'.json')).is_file():
            ref=json.loads((baseline/(key+'.json')).read_text())
            if all(data[t]==ref[t] for t in ('job','samples','seed','size','engine','source')):
                with Image.open(baseline/(key+'.png')) as img:
                    data['meanAbsoluteChange']=round(float(np.abs(a.astype(np.int16)-np.asarray(img)).mean()),4)
        view=dest/(key+'.jpg')
        subprocess.run(['sips','-s','format','jpeg','-s','formatOptions','94',str(path),'--out',str(view)],
                       check=True,stdout=subprocess.DEVNULL)
        with Image.open(view) as jpg:
            assert list(jpg.size)==data['size']
        data['jpegSHA256']=digest(view)
        results.append(data)
    (dest/'captures.json').write_text(json.dumps(results,indent=2)+'\n')
    print(folder,len(results),'checked renders',round(sum(row['elapsed'] for row in results)),'render seconds')

if __name__=='__main__':
    assert digest(root/'Tejas-Mk1.blend')==master
    assert len(sys.argv)>2 and len(set(sys.argv[2:]))==len(sys.argv[2:])
    publish(sys.argv[1],sys.argv[2:])
