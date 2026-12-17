"""Record exact clean pixel comparisons and the tested views on the reviewed branch."""
from pathlib import Path
from PIL import Image,ImageChops
import json,hashlib
root=Path(__file__).resolve().parents[2]
base=root/'production/evidence'
a,b=[base/f'P5-r0{i}'for i in (3,4)]
def load(d,k):return json.loads((d/(k+'.json')).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
info=load(b,'study')
assert sha(root/'Tejas-Mk1.blend')==info['sha256'], 'This comparison is for the P5-r04 master only'
assert info['source_sha256']==load(a,'study')['sha256']
assert set(x.name for x in a.glob('*.png'))==set(x.name for x in b.glob('*.png'))
prior=load(base/'P5-r02','gear-checks')
motion=load(b,'gear-checks')
assert prior['checks']==motion['checks'] and motion['sha256']==info['sha256']
assert all(not s['intersections']for s in motion['sampled'].values())
report=dict(source=info['sha256'],previous=info['source_sha256'],motion_checked_with_optional_pair=True,
    frames_sampled={k:len(v['frames'])for k,v in motion['sampled'].items()},
    retained_gear_results=True,controls=[],clean_equal=[],clean_different=[],optional=[],files={})
for p in sorted(b.glob('*.png')):
    name=p.name;old=a/name
    with Image.open(p) as m, Image.open(old) as n:
        assert m.size==n.size and m.mode==n.mode=='RGB'
        d=ImageChops.difference(m,n)
        assert all(y>x for x,y in m.getextrema())
        diff=d.getbbox() is not None
        if name.startswith('old_'):
            assert not diff and sha(p)==sha(old)
            report['controls'].append(name)
        elif 'opt_'in name:report['optional'].append(name)
        else:report['clean_different' if diff else 'clean_equal'].append(name)
        report['files'][name]=dict(sha256=sha(p),pixels=list(m.size))
print({k:len(v)for k,v in report.items()if isinstance(v,(list,dict))},'changed clean',report['clean_different'][:4])
report['scope']='Full RGB decode of each image. The controls show r02. Clean r04 compared to r03. The optional pair was changed and is assessed visually. Image identity does not validate a photographic fit.'
out=b/'comparison.json'
if out.exists():assert json.loads(out.read_text())==report
else:out.write_text(json.dumps(report,indent=2)+'\n')
