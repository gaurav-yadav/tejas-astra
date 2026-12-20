"""Pack comparable old and new grip views. Reference photos remain local."""
import json,hashlib,sys
from pathlib import Path
from PIL import Image
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
here=Path(__file__).resolve().parent
ev=Path('production/evidence/mac-visual-r22')
out=ev/'views'
out.mkdir(exist_ok=True)
base=here.parents[2]/'motion/capture.py'
preview='--preview' in sys.argv
data={};shots={};matrices={};sources={}
for n in [21,22]:
    rev='mac-visual-r'+str(n)
    folder=ev.with_name(rev)
    stamp=sha(folder/f'Tejas-Mk1-visual-r{n}.blend')
    assert stamp==read(folder/'study.json')['sha256']==read(folder/'reopen.json')['sha256']
    sources[n]=stamp
    for path in sorted((Path('.research')/rev/'shots'/('hand'+str(n))).glob('*.json')):
        m=read(path);k=m['lens'];file=path.with_suffix('.png')
        assert stamp==m['source']and m['image']==sha(file)
        if k=='panel':assert m['capture']==sha(base)
        else:assert sha(here/'take.py')==m['capture'] and sha(base)==m['base']
        signature={a:m[a] for a in m if a not in ('source','image','picks')}
        assert matrices.setdefault(k,signature)==signature
        row=data.setdefault(k,dict(size=m['size'],frame=m['frame']))
        dst=out/f'{n}-{k}.webp'
        if not dst.exists()or dst.stat().st_mtime<file.stat().st_mtime:
            with Image.open(file)as im:
                assert list(im.size)==row['size']
                im.save(dst,quality=97,method=4)
        row[str(n)]=str(dst.relative_to(ev))
        shots[dst.name]=dict(m,output=sha(dst))
        if 'reference'in m:
            ref='../../../References/'+m['reference']
            assert sha(ev/ref)==m['digest'] and sha(here/'gripfit.py')==m['solver']
            q=m['registration']
            x,y,w,h=q['crop']
            with Image.open(ev/ref)as im:W,H=im.size
            assert 0<=x<x+w<=W and 0<=y<y+h<=H
            row.update(native=[W,H],crop=q['crop'],ref=ref,grid=[w,h],reference=q['photo'],names=q['labels'])
            row['marks'+str(n)]=m['picks']
finished={k:v for k,v in data.items()if '21'in v and '22'in v}
print(len(finished),'pairs',len(shots),'records')
if not preview:
    assert len(finished)==11 and len(shots)==22
    assert read(ev/'study.json')['direct_parent_sha256']==sources[21]
    assert read(ev/'grip-check.json')['source']==read(ev/'display-check.json')['source']==sources[22]
    report=dict(sources=sources,script=sha(__file__),shots=shots,
        limit='The cropped camera estimates use earlier artwork and subjective points. The camera matrices stay fixed within each pair. Only the central dot is reprojected from the changing mesh. The other landmarks are approximations on the fixed surroundings.')
    (ev/'captures.json').write_text(json.dumps(report,indent=1)+'\n')
(ev/'views.js').write_text('const pictures='+json.dumps(finished,indent=1)+';\n')
