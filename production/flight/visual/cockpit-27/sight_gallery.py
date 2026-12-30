"""Check original Cycles captures, reuse the matching V90 frames and verify the V91 viewer."""
from math import hypot
from pathlib import Path
import argparse
import json
import re

from PIL import Image
import sight_views as view
from sight_views import spec,parent
import arch_gallery as old
import station_gallery as station
from arch_gallery import c08,c09,sha,require,read,preview,fingerprint,POSE

OUT=spec.PARENT.parent/'cockpit-27'
MODEL=spec.SOURCE.with_name('Tejas-Mk1-V91.blend')
SPEC={job:(w,n) for w,n,jobs in view.GROUPS.values() for job in jobs}


def source_key(job):
    if job in view.ADDITIONS:
        return 'sight'
    return 'views' if job in view.station.NEW else 'shared'


def base():
    prev=read(spec.PARENT/'captures.json')
    first=prev.pop('pairs')
    old_header,earlier=old.base()
    require(prev==old.header(old_header) and prev['aircraft']['after']==spec.V90,'V90 captures')
    for job in view.REPEAT:
        old.setup(job,first[job],earlier)
    return prev,first


def header(prev):
    data=read(OUT/'manifest.json')
    motion=read(OUT/'motion.json')
    require(sha(MODEL)==data['aircraft_sha256']==motion['aircraft_sha256']
            and motion['frames']==673 and data['v90']==spec.V90,'V91 source')
    parent_record=spec.source()
    require(set(data['parts'])==set(spec.NAMES) and data['controls_uv']==parent_record["controls_uv"] and
            data['maps']==parent_record['maps'] and data['packed_images']==parent_record['packed_images'],
            'V91 geometry or texture records')
    page=(OUT/'review.html').read_text(encoding='utf8')
    for key,expected in [('jobs',view.JOBS),('localPairs',view.NEW)]:
        matched=re.search(r'const '+key+r'\s*=\s*(\[.*?\]);',page,re.S)
        require(matched and json.loads(matched.group(1))==list(expected),key+' index')
    require(list(SPEC)==list(view.JOBS) and len(view.REPEAT)==17 and
            len(view.NEW)==24 and all(name in page for name in c08.SHOTS.values()),'Routes')
    return dict(prev,aircraft=dict(before=spec.V90,after=data['aircraft_sha256']),
                sight=sha(Path(view.__file__)),prior_captures=sha(spec.PARENT/'captures.json'))


def frame(job,side):
    if side=='before' and job in view.REPEAT:
        return old.frame(job,'after')
    return OUT/'frames'/(job+'.'+side+'.webp')


def check_detail_camera(job,s,detail,width):
    """Check a C08 DETAIL camera in the parked aircraft's world frame."""
    eye,target,span,aspect=detail
    require(type(s.get('frame')) is int and s['frame']==1 and
            s.get('size')==[width,round(width/aspect)] and
            all(type(n) is int for n in s['size']),job+' frame or size')

    # C08 tracks -Z with Y up. At frame 1 the root lowers the local eye
    # by .266 without rotating the right, up and backward columns.
    x,y,z=(t-e for t,e in zip(target,eye,strict=True))
    horizontal=hypot(x,y)
    distance=hypot(horizontal,z)
    require(horizontal>0 and span>0,job+' invalid detail rig')
    cy,sy=x/horizontal,y/horizontal
    cp,sp=horizontal/distance,z/distance
    expected=((sy,-sp*cy,-cp*cy,eye[0]),
              (-cy,-sp*sy,-cp*sy,eye[1]),
              (0.,cp,-sp,eye[2]-.266),
              (0.,0.,0.,1.))
    # Captures store single-precision axes and a horizontal 36 mm sensor.
    pose=s.get('pose')
    require(isinstance(pose,list) and len(pose)==4 and
            all(isinstance(row,list) and len(row)==4 and
                all(type(a) in (int,float) and abs(a-b)<2e-6 for a,b in zip(row,ref))
                for row,ref in zip(pose,expected)),job+' camera pose')
    lens=s.get('lens')
    require(type(lens) in (int,float) and abs(lens-36*distance/span)<1e-4,job+' lens')


def setup(job,pair,prior):
    if job in view.REPEAT:
        require(all(pair[k]==prior[job][k] for k in POSE) and
                pair['before']==prior[job]['after'],job+' reused frame')
        return
    if job not in view.ADDITIONS:
        station.check_job(job,pair)
        return
    name,light=job.split('.')
    width,samples=SPEC[job]
    s=pair['settings']
    require(s.get('view')==job and fingerprint(s)==pair.get('matched') and s.get('samples')==samples,
            job+' settings')
    check_detail_camera(job,s,view.DETAIL[name],width)
    # The night rig omits the overhead card and both footwell bounces.
    world,count=('C08 • Midnight',2) if light=='night' else ('Review • Sea haze',5)
    require(s.get('world')==world and isinstance(s.get('lights'),list) and
            len(s['lights'])==count,job+' lighting')
    c09.matched_pose(job,pair)


def check_nights(pairs):
    for job in pairs:
        if not job.endswith('.night'):
            continue
        name=job.removesuffix('.night')
        daylight=pairs[name+'.day']['settings']
        night=pairs[job]['settings']
        # Inherited day and night shots can have different output widths.
        require(all(daylight[k]==night[k] for k in ('pose','lens','frame')),
                name+' alternate light changed camera')
        require(all(daylight.get(k) and night.get(k) and daylight[k]!=night[k]
                    for k in ('world','lights','panel')),name+' missing night lighting')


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
    for base_name in (k.split('.')[0] for k in view.JOBS if k.endswith('.rake')):
        first=pairs[base_name+'.day']['settings']
        rake=pairs[base_name+'.rake']['settings']
        require(all(first[k]==rake[k] for k in ('pose','lens','seed','frame','size')) and
                rake['lights']!=first['lights'],base_name+' missing rake')
    print('PASS V91',len(pairs),'pairs,',len(local),'local and',len(view.REPEAT),'V90 images')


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
