"""Place selected lossless holds alongside the films produced by pairfilm.py.
Run from the project root with study 43 or 44. Match every source tile
against its film transfer record, then verify assembled RGB after encoding.
"""
from pathlib import Path
from PIL import Image
import sys,hashlib,json
study=int(sys.argv[1])
picks={43:[1,15,26,41,61,80,95,110,121],44:[349,361,373,385,397,410,421,433,445]}[study]
folder=Path(f'production/evidence/mac-visual-r{study}')
dest=folder/'stills'
dest.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
meta=read(folder/'film.json')
source=read(folder/'film-frames.json')
assert meta['registration']==sha(folder/'film-frames.json')and source['sources']==meta['sources']
layout=meta['layout']
w,h=meta['cell']
out={}
for f in picks:
    index=source['index'].index(f)
    full=Image.new('RGB',(w*2,h*len(layout)//2))
    for j,k in enumerate(layout):
        p=Path('.research')/('mac-visual-r'+k[-2:])/'shots'/('lookturn'if study==43 else 'sweep44')/f'{k[:-2]}-{f:04}.png'
        assert sha(p)==source['sha256'][k][index]
        with Image.open(p)as im:
            assert im.mode=='RGB'and im.size==(w,h)
            full.paste(im,(w*(j%2),h*(j//2)))
    target=dest/f'{f:04d}.webp'
    if not target.exists():full.save(target,lossless=True,method=1)
    assert Image.open(target).convert('RGB').tobytes()==full.tobytes()
    out[f]=sha(target)
data=dict(transfer=meta['registration'],file=sha(Path(__file__)),layout=layout,sha256=out)
(folder/'stills.json').write_text(json.dumps(data,indent=1)+'\n')
print('Checked full RGB',len(out),full.size)
