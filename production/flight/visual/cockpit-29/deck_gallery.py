"""Check original Cycles captures, reuse the matching V91 frames and verify the V92 viewer."""
from pathlib import Path
import argparse
import json
import re

from PIL import Image
import deck_views as view
from deck_views import spec,parent
import sight_gallery as old
import station_gallery as station
from sight_gallery import check_detail_camera,check_nights,c08,c09,sha,require,read,preview,fingerprint,POSE

OUT=spec.PARENT.parent/'cockpit-29'
MODEL=spec.SOURCE.with_name('Tejas-Mk1-V92.blend')
SPEC={job:(w,n) for w,n,jobs in view.GROUPS.values() for job in jobs}


def source_key(job):
    if job in view.ADDITIONS:
        return 'deck'
    if job in view.left.NEW:
        return 'flanks'
    if job in parent.ADDITIONS:
        return 'sight'
    return 'views' if job in view.station.NEW else 'shared'


def base():
    prev=read(spec.PARENT/'captures.json')
    first=prev.pop('pairs')
    old_header,earlier=old.base()
    require(prev==old.header(old_header) and prev['aircraft']['after']==spec.V91,'V91 captures')
    for job in view.REPEAT:
        old.setup(job,first[job],earlier)
    track=read(OUT.parent/'cockpit-17/captures.json')['pairs']['trackL.day']
    require(first['trackL.day']['settings']==track['settings'],'Track camera or grip pose')
    return prev,first


def header(prev):
    data=read(OUT/'manifest.json')
    motion=read(OUT/'motion.json')
    require(sha(MODEL)==data['aircraft_sha256']==motion['aircraft_sha256']
            and motion['frames']==673 and data['v91']==spec.V91,'V92 source')
    parent_record=spec.source()
    require(set(data['parts'])==set(spec.NAMES) and data['controls_uv']==spec.layout_hash() and
            data['regions']['original']==parent_record['maps'] and data['regions']['rgb']==spec.PIXELS and
            data['packed_images']==parent_record['packed_images'] and
            all(data['maps'][k]==v for k,v in parent_record['maps'].items() if k!='C08') and
            {k for k,v in parent_record['maps']['C08'].items()
             if data['maps']['C08'][k]!=v}==set(spec.FILES),
            'V92 geometry or texture records')
    page=(OUT/'review.html').read_text(encoding='utf8')
    for key,expected in [('jobs',view.JOBS),('localPairs',view.NEW)]:
        matched=re.search(r'const '+key+r'\s*=\s*(\[.*?\]);',page,re.S)
        require(matched and json.loads(matched.group(1))==list(expected),key+' index')
    require(list(SPEC)==list(view.JOBS) and len(view.REPEAT)==25 and
            len(view.NEW)==18 and all(name in page for name in c08.SHOTS.values()),'Routes')
    return dict(prev,aircraft=dict(before=spec.V91,after=data['aircraft_sha256']),
                deck=sha(Path(view.__file__)),prior_captures=sha(spec.PARENT/'captures.json'))


def frame(job,side):
    if side=='before' and job in view.REPEAT:
        return old.frame(job,'after')
    return OUT/'frames'/(job+'.'+side+'.webp')


def setup(job,pair,prior):
    if job in view.REPEAT:
        require(all(pair[k]==prior[job][k] for k in POSE) and
                pair['before']==prior[job]['after'],job+' reused frame')
        return
    if job not in view.ADDITIONS and job not in view.left.NEW:
        station.check_job(job,pair)
        return
    name,light=job.split('.')
    width,samples=SPEC[job]
    s=pair['settings']
    require(s.get('view')==job and fingerprint(s)==pair.get('matched') and s.get('samples')==samples,
            job+' settings')
    rig=view.DETAIL if job in view.ADDITIONS else view.left.DETAIL
    check_detail_camera(job,s,rig[name],width)
    # The night rig omits the overhead card and both footwell bounces.
    world,count=('C08 • Midnight',2) if light=='night' else ('Review • Sea haze',5)
    require(s.get('world')==world and isinstance(s.get('lights'),list) and
            len(s['lights'])==count,job+' lighting')
    c09.matched_pose(job,pair)


def check_key_cameras(pairs,receipt):
    # The sightline proof is useful only if the viewer shows those same rays.
    # Match the recorded grip and actual camera, including projection and crop.
    flank=OUT.parent/'cockpit-19/captures.json'
    track=OUT.parent/'cockpit-17/captures.json'
    require(receipt['source_sha256']==sha(flank) and receipt['track_sha256']==sha(track),
            'Stale key camera source')
    views=receipt['views']
    require(set(views)=={'mouldHi','mid','mould','runL','seatGuide','wallL','wallFull',
                         'postL','portIdle','portFull','left','lap','trackL'},'Key camera coverage')
    source=read(flank)['pairs']
    source['trackL.day']=read(track)['pairs']['trackL.day']
    for name in views:
        job=name+'.day'
        old=source[job]['settings']
        now=pairs[job]['settings']
        require(all(now[k]==old[k] for k in ('view','pose','lens','frame','size','grip')),
                job+' camera or grip differs from the key check')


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
    require(len(local)==len(view.JOBS)+len(view.NEW) and local==set((OUT/'frames').glob('*.webp')),'Local images')
    check_nights(pairs)
    check_key_cameras(pairs,read(OUT/'manifest.json')['keys'])
    print('PASS V92',len(pairs),'pairs,',len(local),'local and',len(view.REPEAT),'V91 images')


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
            setup(job,pair,prior)
            out=preview(folder/side/(job+'.png'),frame(job,side),pair['settings']['size'])
            pair[side]=dict(png=info['image'],webp=out,seconds=info['seconds'])
        pairs[job]=pair
    check_nights(pairs)
    check_key_cameras(pairs,read(OUT/'manifest.json')['keys'])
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
