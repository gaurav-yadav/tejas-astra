"""Build the centre test sheet in the original 13 slot order. Match every
sample, each transition and the extended border, even at held frames.
Run after render.mjs with strip or column as the first argument.
"""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
import numpy as np
variant=sys.argv[1]
assert variant in ('column','strip')
folder=Path('.research/mac-visual-r40/art-'+variant)
orig=Path('production/evidence/mac-visual-r13')
here=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
new=read(folder/'inputs.json')
prior=read(orig/'inputs.json')
model=read(orig/'manifest.json')
assert new['variant']==variant and new['source']==prior['source']==model['source']
assert new['art']==H(here/'layout.js')
assert new['baseline']==H(orig/'inputs.json')==model['inputs']
previous=model['displays']['centre']
assert previous['count']==41
blocks={}
for before,after in zip(prior['keys'],new['keys'],strict=True):
    assert before['tiles']['centre']==after['before']
    assert before['f']==after['f']and before['gear']==after['gear']
    assert after['centre']==blocks.setdefault(after['before'],after['centre'])
assert list(blocks)==previous['drawings']
assert len(set(blocks.values()))==len(blocks)
cols,rows=previous['grid']
n=previous['tile']
pad=previous['margin']
step=n+2*pad
assert (n,pad,cols,rows)==(384,8,7,6)
atlas=Image.new('RGB',(cols*step,rows*step),(6,20,20))
digest=lambda tile:hashlib.sha256(tile.tobytes()).hexdigest()
hashes=[]
for i,tag in enumerate(blocks.values()):
    file=folder/'tiles'/(tag+'.png')
    assert H(file)==tag
    with Image.open(file)as source:
        assert source.size==(768,768)
        tile=source.convert('RGB').resize((n,n),Image.Resampling.LANCZOS)
    hashes.append(digest(tile))
    expanded=np.pad(np.asarray(tile),((pad,pad),(pad,pad),(0,0)),mode='edge')
    atlas.paste(Image.fromarray(expanded),(i%cols*step,i//cols*step))
art=folder/'centre.png'
atlas.save(art,compress_level=7)
with Image.open(art)as saved:
    assert list(saved.size)==previous['extent']
    for i,tag in enumerate(hashes):
        x,y=i%cols*step+pad,i//cols*step+pad
        assert digest(saved.crop((x,y,x+n,y+n)))==tag
deck=dict(previous,sha256=H(art),drawings=list(blocks.values()),tile_sha256=hashes)
assert all(u!=v for u,v in zip(hashes,previous['tile_sha256'],strict=True))
for k in new['keys']:
    slot=next(i for t,i in reversed(deck['frames'])if t<=k['f'])
    assert deck['drawings'][slot]==k['centre']
report=dict(variant=variant,prior=H(orig/'manifest.json'),inputs=H(folder/'inputs.json'),
            layout=H(here/'layout.js'),renderer=H(here/'render.mjs'),packer=H(Path(__file__)),
            fps=model['fps'],samples=model['samples'],step=model['step'],centre=deck)
(folder/'manifest.json').write_text(json.dumps(report,indent=1)+'\n')
print(variant,art,H(art),len(report['samples']),len(set(hashes)))
