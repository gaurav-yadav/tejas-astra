"""Assemble 19 and 20 evidence from matched.py and studio.py.
Hand picks are in photo grid pixels. Model marks are projected independently.
No reference image is copied into the review directory.
"""
from pathlib import Path
import json,hashlib,math
import numpy as np
from PIL import Image
here=Path(__file__).resolve().parent
ev=Path('production/evidence')
dst=ev/'mac-visual-r20'
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
folders={k:ev/('mac-visual-r'+k)for k in ['19','20']}
digests={k:sha(v/('Tejas-Mk1-visual-r'+k+'.blend'))for k,v in folders.items()}
assert digests['19']==load(dst/'study.json')['direct_parent_sha256']
assert digests['20']==load(dst/'reopen.json')['sha256']
height=ev/'mac-visual-r09/height.json'
fit=ev/'mac-visual-r08/near/registration.json'
picked=load(height)['cases']
cams=load(fit)
labels=['crown','foot','rim','main','contact','solid']
photo={k:dict(zip(labels,v['ref']))for k,v in picked.items()}
for k in ('runR','runL'):
    rec=cams['views'][k]
    x,y=rec['crop_xywh'][:2]
    a,b=rec['points']['nose'+k[-1]]
    photo[k]['nose']=[(a-x)/rec['display_divisor'],(b-y)/rec['display_divisor']]
photo['hal']['nose']=[386,360]
photo['nw']=dict(crown=[838,29],foot=[853,134],rim=[874,178],main=[606,246],contact=[606,263],solid=[165,174],nose=[374,250])
photo['pf']=dict(crown=[99,113],foot=[105,235],rim=[95,286],main=[408,305],solid=[876,103],nose=[667,245])
photo['v02']=dict(crown=[575,45],foot=[585,133],rim=[599,168],solid=[36,150])
def distances(p):
    a,b=p['rim'],p['solid']
    r=np.array(b)-a
    normal=np.array([-r[1],r[0]])*(1 if r[0]>0 else -1)/np.linalg.norm(r)
    results={}
    for u,v,name in [('crown','foot','fin'),('rim','main','stance'),('crown','contact','height')]:
        if v not in p:continue
        d=np.array(p[v])-p[u]
        results[name]=[round(float(d[1]),2),round(float(d@normal),2)]
    return results

def extra_transform(q):
    out=np.array(q['transform'])
    if 'photo' in q:
        if q['anchor']=='body':out[2,3]-=q['root_z']
    elif q['anchor']=='floor':
        out=np.array(q['world_camera'])
    return out
def sources(early,late,script):
    records={}
    for v,folder in zip(['19','20'],[early,late]):
        directory=Path('.research')/folders[v].name/'shots'/folder
        records[v]={}
        for key in sorted(directory.glob('*.json')):
            m=load(key)
            if m['lens'] in ['wheel','sideR']:continue
            assert m['image']==sha(key.with_suffix('.png'))and m['source']==digests[v]
            assert m.get('wrapper',m['capture'])==sha(here/script)
            assert m.get('base',m['capture'])==sha(Path('production/flight/motion/capture.py'))
            records[v][key.stem]=key,m
    assert records['19'].keys()==records['20'].keys(),records['19'].keys()^records['20'].keys()
    for name in records['19']:
        a,b=(records[v][name][1] for v in ('19','20'))
        for k in ['size','anchor','frame','tanks','samples','light','span','projection','lens_mm','type','shift','photo_digest','crop','grid','angle']:
            assert a.get(k)==b.get(k),(name,k)
        err=float(np.max(abs(extra_transform(a)-extra_transform(b))))
        assert err<.00001,(name,err)
        row={'anchor':a['anchor'],'size':a['size'],'frame':a['frame'],'name':name.split('-')[0],
             'tanks':a.get('tanks',False),'light':a.get('light','day')}
        checks[name]=dict(max_camera_delta=err)
        for v in ['19','20']:
            f,m=records[v][name]
            checks[name][v]=m
            dest=dst/'views'/(v+'-'+name+'.webp')
            if not dest.exists():
                with Image.open(f.with_suffix('.png'))as im:
                    assert list(im.size)==m['size']
                    im.convert('RGB').save(dest,'WEBP',quality=95,method=5)
            row[v]=str(dest.relative_to(dst))
            packed[row[v]]=sha(dest)
        if 'photo'in a:
            key={'groundR':'runR','groundL':'runL','groundH':'hal'}.get(a['lens'],a['lens'])
            src=Path('References')/a['photo']
            assert sha(src)==a['photo_digest']
            with Image.open(src)as ref:native=list(ref.size)
            row.update(ref='../../../'+str(src),native=native,crop=a['crop'],grid=a['grid'])
            refs[row['ref']]=a['photo_digest']
            if key in photo:
                marks={'ref':photo[key]}
                for v,r in [('19',a),('20',b)]:marks[v]={k:r['points'][k]for k in marks['ref']}
                row.update(marks=marks,metrics={k:distances(val)for k,val in marks.items()})
                if key in ('runR','runL','hal','nw'):
                    for v,p in marks.items():
                        p['nose']=[round(x,2)for x in p['nose']]
                if key in ('runR','runL')and key==a['lens']:
                    assert max(abs(np.asarray(marks['20']['rim'])-marks['ref']['rim']))<.04
                    for tag in ('19','20'):
                        for view in ['views','alternative']:
                            opt=cams[view][key]
                            data=checks[name][tag]['landmarks']
                            projected={}
                            for k in marks['ref']:
                                pt=np.array(data[k])
                                xy=np.array(opt['translation'])+((pt-[0,0,2.02])@np.array(opt['basis']).T)[:2]*[opt['scale'],-opt['scale']]
                                projected[k]=list(np.round((xy-np.array(opt['crop_xywh'][:2]))/opt['display_divisor'],3))
                            checks[name].setdefault('sensitivity',{}).setdefault(view,{})[tag]=distances(projected)
                readings[a['lens']]={k:row[k]for k in ('grid','marks','metrics')}
                print(name,[(v,[round(x[0],1)for x in measurements.values()])for v,measurements in row['metrics'].items()])
        rows[name]=row

checks={};rows={};readings={};packed={};refs={}
(dst/'views').mkdir(exist_ok=True)
sources('basis19','basis20','matched.py')
sources('still19','stilld','studio.py')
assert len(rows)==43 and len(packed)==86
def store(name,data):
    (dst/name).write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
store('captures.json',dict(sources=digests,build=sha(Path(__file__)),pairs=len(rows),webp=packed,photos=refs,cameras=checks))
store('height.json',dict(sources=digests,grid_picks=sha(height),projection=sha(fit),records=readings,
    meaning='Distances list the image vertical first and the component perpendicular to the projected rim-to-solid-nose line second. Both are grid pixels. Positive y points down. Contact uses the near hub projected at floor height. The crown pick averages the highest mesh vertices. No overall dimensions inferred from photography.'))
(dst/'views.js').write_text('const plates='+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+';\n')
