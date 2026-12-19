"""Pack two compact dynamic faces and two static surface samples.
The small gutter repeats the outside colour of each card to protect the bezel.
"""
from pathlib import Path
from PIL import Image
import hashlib,json,math

root=Path.cwd()
code=Path(__file__).resolve().parent
source=root/'.research/mac-visual-r15/art'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
inputs=source/'inputs.json'
data=json.loads(inputs.read_text())
assert data['baseline']==sha(root/'production/evidence/mac-visual-r13/inputs.json')
assert data['samples']==sha(root/'production/flight/cockpit/instruments/samples.js')
assert data['author']==sha(code/'art.js')
recipe=dict(author=data['author'],sampling=sha(code/'render.mjs'),packing=sha(__file__),
            inputs=sha(inputs),maps={})
for k,n,m in [('left',132,6),('right',152,8),('key',260,4),('strip',96,4)]:
    drawings=[];frames=[]
    for key in data['keys']:
        if k not in key['tiles']:continue
        h=key['tiles'][k]
        if h not in drawings:drawings.append(h)
        index=drawings.index(h)
        if not frames or frames[-1][1]!=index:frames.append([key['f'],index])
    cols=math.ceil(len(drawings)**.5);rows=math.ceil(len(drawings)/cols)
    stride=n+2*m
    shape=[cols*stride,rows*stride]
    assert max(shape)<=2048
    img=Image.new('RGB',tuple(shape),(3,15,19))
    for j,h in enumerate(drawings):
        path=source/'tiles'/(h+'.png')
        assert sha(path)==h
        pic=Image.open(path).convert('RGB').resize((n,n),Image.Resampling.LANCZOS)
        x=(j%cols)*stride;y=(j//cols)*stride
        rgba=Image.new('RGB',(stride,stride))
        for box,size,at in [((0,0,n,n),(n,n),(m,m)),
            ((0,0,1,n),(m,n),(0,m)),((n-1,0,n,n),(m,n),(n+m,m))]:
            rgba.paste(pic.crop(box).resize(size,Image.Resampling.NEAREST),at)
        for yy,v in [(m,0),(n+m-1,n+m)]:
            rgba.paste(rgba.crop((0,yy,stride,yy+1)).resize((stride,m),Image.Resampling.NEAREST),(0,v))
        img.paste(rgba,(x,y))
    dest=source/(k+'.png');img.save(dest)
    recipe['maps'][k]=dict(name=k+'.png',image=sha(dest),shape=shape,columns=cols,step=stride,
              margin=m,tile=n,drawings=drawings,frames=frames)
    print(k,len(drawings),shape,len(frames))
(source/'manifest.json').write_text(json.dumps(recipe,indent=1)+'\n')
