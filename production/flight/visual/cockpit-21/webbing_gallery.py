"""Check original Cycles captures, reuse the matching V87 frames and verify the V88 viewer."""
from pathlib import Path
import argparse
import json
import re

from PIL import Image
import webbing_views as view
from webbing_views import spec,parent
import flank_gallery as old
import station_gallery as station
from flank_gallery import c08,c09,sha,require,read,preview,fingerprint,POSE

OUT=spec.PARENT.parent/'cockpit-21'
MODEL=spec.SOURCE.with_name('Tejas-Mk1-V88.blend')
SPEC={job:(w,n) for w,n,jobs in view.GROUPS.values() for job in jobs}


def source_key(job):
    if job in view.ADDITIONS:
        return 'webbing'
    return 'views' if job in view.station.NEW else 'shared'


def base():
    prev=read(spec.PARENT/'captures.json')
    first=prev.pop('pairs')
    old_header,earlier=old.base()
    require(prev==old.header(old_header) and prev['aircraft']['after']==spec.V87,'V87 captures')
    for job in view.REPEAT:
        old.setup(job,first[job],earlier)
    return prev,first


def header(prev):
    data=read(OUT/'manifest.json')
    motion=read(OUT/'motion.json')
    require(sha(MODEL)==data['aircraft_sha256']==motion['aircraft_sha256']
            and motion['frames']==673 and data['v87']==spec.V87,'V88 source')
    require(set(data['parts'])==set(spec.NAMES) and all(
        entry['pixels']=={k:spec.PIXELS[k] for k in spec.FILES[family]}
        for family,entry in data['regions']['sheets'].items()),
            'V88 geometry or textures')
    page=(OUT/'review.html').read_text(encoding='utf8')
    for key,expected in [('jobs',view.JOBS),('localPairs',view.NEW)]:
        matched=re.search(r'const '+key+r'\s*=\s*(\[.*?\]);',page,re.S)
        require(matched and json.loads(matched.group(1))==list(expected),key+' index')
    require(list(SPEC)==list(view.JOBS) and len(view.REPEAT)==17 and
            len(view.NEW)==30 and all(name in page for name in c08.SHOTS.values()),'Routes')
    return dict(prev,aircraft=dict(before=spec.V87,after=data['aircraft_sha256']),
                webbing=sha(Path(view.__file__)),prior_captures=sha(spec.PARENT/'captures.json'))


def frame(job,side):
    if side=='before' and job in view.REPEAT:
        return old.frame(job,'after')
    return OUT/'frames'/(job+'.'+side+'.webp')


def setup(job,pair,prior):
    if job in view.REPEAT:
        require(all(pair[k]==prior[job][k] for k in POSE) and
                pair['before']==prior[job]['after'],job+' reused frame')
        return
    if job not in view.ADDITIONS:
        station.check_job(job,pair)
        return
    name=job.split('.')[0]
    width,samples=SPEC[job]
    s=pair['settings']
    require(s['view']==job and fingerprint(s)==pair['matched'] and s['frame']==1
            and s['size']==[width,round(width/view.DETAIL[name][-1])] and
            s['samples']==samples,job+' settings')
    c09.matched_pose(job,pair)


def verify():
    prev,prior=base()
    data=read(OUT/'captures.json')
    pairs=data.pop('pairs')
    require(data==header(prev) and list(pairs)==list(SPEC),'Missing or stale pairs')
    local=set()
    for job,pair in pairs.items():
        setup(job,pair,prior)
        for side in c08.SIDES:
            path=frame(job,side)
            if path.is_relative_to(OUT):
                local.add(path)
            record=pair[side]
            require(sha(path)==record['webp'] and re.fullmatch('[0-9a-f]{64}',record['png'])
                    and record['seconds']>0,path)
            with Image.open(path) as im:
                require(im.size==tuple(pair['settings']['size']) and im.format=='WEBP',path)
                im.load()
                require(max(n for _,n in im.getextrema())>10,'Empty '+str(path))
    require(len(local)==77 and local==set((OUT/'frames').glob('*.webp')),'Local images')
    for view_name,(at,energy) in view.STRIPS.items():
        daylight=pairs[view_name+'.day']['settings']
        grazing=pairs[view_name+'.graze']['settings']
        require(all(daylight[k]==grazing[k] for k in ('pose','lens','seed','grip','frame')),
                view_name+' alternate light changed camera')
        extra=[o for o in grazing['lights'] if o not in daylight['lights']]
        require(len(extra)==1 and len(grazing['lights'])==len(daylight['lights'])+1 and
                extra[0][0]=='AREA' and
                max(abs(a-b) for a,b in zip(extra[0][3:],(energy,.15,.016)))<1e-6,
                view_name+' missing strip')
    rest=pairs['clearance.day']
    for name in view.study.STICK:
        cur=pairs[name+'.day']
        require(all(rest['settings'][k]==cur['settings'][k] for k in ('pose','lens','size','lights')),
                name+' moving camera')
        if name!='clearance':
            require(cur['moving']!=rest['moving'],name+' fixed grip')
    print('PASS V88',len(pairs),'pairs,',len(local),'local and',len(view.REPEAT),'V87 images')


def pack(folder):
    folder=folder.resolve()
    require(folder.is_relative_to(spec.ROOT/'.research'),'Local research only')
    prev,prior=base()
    data=header(prev)
    pairs=data['pairs']={}
    (OUT/'frames').mkdir(parents=True,exist_ok=True)
    for job in view.JOBS:
        pair={}
        if job in view.REPEAT:
            pair={k:prior[job][k] for k in POSE}
            pair['before']=prior[job]['after']
        for side in c08.SIDES:
            if side in pair:
                continue
            info=c08.source(folder,job,data,side)
            require(info['views']==data[source_key(job)] and info['study']==data['study']
                    and not info.get('neutral'),job+' stale capture')
            if not pair:
                pair.update({k:info[k] for k in POSE})
            require(all(pair[k]==info[k] for k in POSE),job+' mismatched capture')
            out=preview(folder/side/(job+'.png'),frame(job,side),pair['settings']['size'])
            pair[side]=dict(png=info['image'],webp=out,seconds=info['seconds'])
        setup(job,pair,prior)
        pairs[job]=pair
    (OUT/'captures.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf8')
    verify()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--renders',type=Path,help='Publish the release comparison from raw captures')
    args=parser.parse_args()
    if args.renders:
        pack(args.renders)
    else:
        verify()
