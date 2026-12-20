"""Build three local review atlases from original instrument artwork.
Run after print.mjs. Each side reuses identical drawings. The border is
extended from the artwork to prevent adjacent frames entering the edge.
"""
from pathlib import Path
import hashlib, json, math
from PIL import Image, ImageOps

root = Path.cwd()
cards = root/'.research/mac-visual-r13/art'
base = root/'production/flight/cockpit/instruments'
src = json.loads((cards/'inputs.json').read_text())
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for name,h in src['source'].items():
    assert digest(base/name)==h
assert src['keys'][0]['f']==1 and src['keys'][-1]['f']==673
states = {key['f']:key['gear'] for key in src['keys']}
for lo,hi,kind in [(250,251,'left'),(264,265,'nose'),(313,314,'right'),(315,316,'nose'),
                   (490,491,'nose'),(492,493,'left'),(541,542,'nose'),(555,556,'right')]:
    assert states[lo][kind] != states[hi][kind]
summary=dict(source=src['source'],inputs=digest(cards/'inputs.json'),generator=digest(Path(__file__)),
             renderer=digest(Path(__file__).with_name('print.mjs')),fps=24,step=src['step'],
             samples=[x['f'] for x in src['keys']],displays={})
for side in ('left','centre','right'):
    cache={}
    frames=[]
    last=None
    for key in src['keys']:
        h=key['tiles'][side]
        idx=cache.setdefault(h,len(cache))
        if last!=idx:
            frames.append([key['f'],idx])
            last=idx
    n=len(cache)
    cols=math.ceil(math.sqrt(n))
    rows=math.ceil(n/cols)
    stride=min(400,4096//cols//8*8)
    margin=8
    size=stride-2*margin
    atlas=Image.new('RGB',(stride*cols,stride*rows),(6,20,20))
    assert max(atlas.size)<=4096
    fingerprints=[]
    for h,idx in cache.items():
        pic=cards/'tiles'/(h+'.png')
        assert digest(pic)==h
        im=Image.open(pic).convert('RGB')
        assert im.size==(768,768)
        tile=im.resize((size,size),Image.Resampling.LANCZOS)
        fingerprints.append(hashlib.sha256(tile.tobytes()).hexdigest())
        x,y=idx%cols*stride+margin,idx//cols*stride+margin
        atlas.paste(tile,(x,y))
        for start,end in [(0,margin),(size+margin,stride)]:
            u=0 if start==0 else size-1
            strip=tile.crop((u,0,u+1,size)).resize((margin,size),Image.Resampling.NEAREST)
            atlas.paste(strip,(x-margin+start,y))
        w=atlas.crop((x-margin,y,x-margin+stride,y+size))
        for dy,sy in [(-margin,0),(size,size-1)]:
            atlas.paste(w.crop((0,sy,stride,sy+1)).resize((stride,margin)),(x-margin,y+dy))
    path=cards/(side+'.png')
    atlas.save(path,compress_level=7)
    check=Image.open(path)
    assert all(hashlib.sha256(check.crop((i%cols*stride+margin,i//cols*stride+margin,
                  i%cols*stride+margin+size,i//cols*stride+margin+size)).tobytes()).hexdigest()==f
               for i,f in enumerate(fingerprints))
    summary['displays'][side]=dict(file=path.name,sha256=digest(path),grid=[cols,rows],
        extent=list(atlas.size),tile=size,margin=margin,count=n,frames=frames,drawings=list(cache),
        tile_sha256=fingerprints)
    print(side,atlas.size,n,'tiles',len(frames),'changes',path.stat().st_size,'bytes',flush=True)
(cards/'manifest.json').write_text(json.dumps(summary,indent=1)+'\n')
