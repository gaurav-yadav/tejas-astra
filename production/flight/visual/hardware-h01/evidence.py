"""Assemble the local H01 contact views from saved Blender renders.
PNG files and their sidecars stay in .research. Only loss-minimized WebP
copies of original renders are made for the viewer. No reference art is read.
"""
from pathlib import Path
import argparse,hashlib,json,os
from PIL import Image
root=Path.cwd()
work=root/'.research/hardware-h01'
public=root/'production/evidence/hardware-h01'
model_name='Tejas-Mk1-hardware-h01.blend'
master=root/'Tejas-Mk1.blend'
plan={
    "panel": "original clay clean used off lit dark low check black keys print",
    "keys": "original clay clean used off dark black",
    "profile": "original clay clean used",
    "legend": "original used dark black",
    "edge": "original clay clean used dark black",
    "stem": "original clay clean used dark check black",
    "dial": "original used dark check black",
    "fixing": "original used",
    "grip": "original used dark check black",
    "action": "original used dark black",
    "pilot": "original clay clean used off dark low black wide",
    "sunSeat": "original used",
    "detail": "original used dark black",
    "glass": "original clay clean used off dark black print wide",
    "bezel": "original clay clean used dark black print",
    "mount": "original clay clean used dark black",
    "bRight": "original clay clean used dark black print",
    "rake": "original used",
    "bank": "original used",
    "bFace": "original used dark black",
    "bLow": "original used",
    "chart": "original used dark black print",
    "bBottom": "original used",
    "glint": "original used",
    "plate": "original clay clean used",
    "rivet": "original clean used",
    "line": "original used",
    "sill": "original used",
    "nose": "original used",
    "metal": "original clay clean used",
    "lip": "original clean used",
    "aft": "original used",
    "tail": "original used"
}
# Recapture each whole series whose camera could see the changed chart.
# Keep the other shots attributed to the original saved H01, including
# the independent studies and all unchanged key and light isolation tests.
chart_views={'bLow','pilot','sunSeat','detail','glass','bBottom'}
capture_folder={'first':'selected','selected':'adjusted'}
first_commit='6931f51e7d244bb06d86af4b10dbdf265c6a5204'
early=('keys','profile','face','bezel','rake')
night={'low','dark','black','check','keys','print'}
test={'A':'d4','B':'d5'}
def read(p):
    return json.loads(p.read_text())

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write(p,text):
    if p.exists() and p.read_text()==text:
        return
    stage=p.with_suffix(p.suffix+'.tmp')
    stage.write_text(text)
    stage.replace(p)

def entries():
    for view,looks in plan.items():
        for variant in looks.split():
            origin='selected' if view in chart_views or view=='chart' else 'first'
            yield view,variant,'r45' if variant=='original' else origin,variant
    for view in early:
        for look in ('clean','clay'):
            for profile in test:
                yield 'study'+view,profile+look,profile,look

def digest(j):
    return hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()

def generate(folder,partial=False):
    s=work/'proof'
    target=folder/'frames'
    target.mkdir(parents=True,exist_ok=True)
    record=read(work/'audit/compare-trim2.json')
    before=read(work/'audit/review.json')
    after=read(work/'audit/trim2.json')
    sources={'r45':sha(master),'selected':sha(public/model_name),'first':sha(work/'prior'/model_name)}
    assert sources['r45']==record['r45'] and sources['selected']==record['branch']==after['source']
    assert sources['first']==before['source']
    assert set(before)==set(after) and {k for k in before if before[k]!=after[k]}=={'source','packed'}
    chart='H01 • test-centre.png'
    assert set(before['packed'])==set(after['packed'])
    assert {k for k,v in before['packed'].items() if v!=after['packed'][k]}=={chart}
    assert after['packed'][chart]==sha(root/'production/art/Tejas-Mk1/Hardware/test-centre.png')
    for tag,path in test.items():
        sources[tag]=sha(work/path/model_name)
    by_view={}
    frames={}
    recipes={}
    poses={}
    missing=[]
    for name,mode,origin,look in entries():
        view=name.removeprefix('study')
        src=s/capture_folder.get(origin,origin)/(view+'.'+look+'.png')
        sidecar=src.with_suffix('.json')
        if not sidecar.is_file():
            missing.append(name+'.'+mode)
            continue
        shot=read(sidecar)
        assert shot['view']==view and shot['style']==look
        assert shot['source']==sources[origin] and shot['sha256']==sha(src),src
        if origin=='selected' and view in chart_views:
            old=read(s/'selected'/sidecar.name)
            assert old['recipe']==shot['recipe'] and old['source']==sources['first']
        r=shot['recipe']
        assert r['samples']==25 and r['size'][0]==1552 and r['frame']==1 and r['engine']=='CYCLES'
        key=view+('/night' if mode in night else '/day')
        assert recipes.setdefault(key,r)==r,(key,{k for k in r if r[k]!=recipes[key][k]})
        posed={k:v for k,v in r.items() if k not in ('world','lamps')}
        assert poses.setdefault(view,posed)==posed,view
        dst=target/(name+'.'+mode+'.webp')
        # File names remain human readable and evidence can be unpacked offline.
        if not dst.is_file() or dst.stat().st_mtime_ns<src.stat().st_mtime_ns:
            temp=dst.with_suffix('.partial')
            with Image.open(src) as ref:
                assert ref.mode=='RGB' and list(ref.size)==r['size']
                ref.save(temp,format='WEBP',quality=96,method=5)
            temp.replace(dst)
        with Image.open(dst) as out:
            assert list(out.size)==r['size'] and out.format=='WEBP'
            out.load()
        rel=dst.relative_to(folder).as_posix()
        frames[rel]=dict(origin=origin,view=name,mode=mode,rig=key,png=shot['sha256'],webp=sha(dst))
        card=by_view.setdefault(name,dict(shape=r['size'],looks=[],origins={}))
        assert card['shape']==r['size'] and mode not in card['looks']
        card['looks'].append(mode)
        card['origins'][mode]=origin
    if not partial:
        assert not missing,missing
        assert len(frames)==len(set(x for x in entries()))
        assert len(by_view)==len(plan)+len(early)
        assert {p.name for p in target.glob('*.webp')}=={Path(k).name for k in frames}
    # These files contain no paths to the owner’s computer.
    data=dict(title='Tejas Mk1 · Hardware H01',model=model_name,
              sources=sources,views=by_view,partial=bool(missing))
    write(folder/'plates.js','window.H01 = '+json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    if not missing:
        complete={**data,'blender':'5.1.1','shader_controls':'See the README for controls and assumptions',
                  'centre_chart':{'first_commit':first_commit,'retaken_views':sorted(chart_views),
                                  'first':before['packed'][chart],'selected':after['packed'][chart]},
                  'capture_recipes':recipes,'frames':frames,'audit':record,
                  'photo_script':sha(work/'prior/photo.py'),
                  'chart_photo_script':sha(Path(__file__).with_name('photo.py'))}
        write(folder/'study.json',json.dumps(complete,ensure_ascii=False,indent=1)+'\n')
    print(len(by_view),'viewpoints,',len(frames),'frames,',len(recipes),'lighting setups,',len(missing),'pending')
    return frames

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--draft',action='store_true',help='Allow partial results while rendering.')
    args=p.parse_args()
    generate(public,args.draft)
