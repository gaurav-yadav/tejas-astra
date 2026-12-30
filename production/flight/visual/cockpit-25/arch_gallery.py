"""Check original Cycles captures, reuse the matching V89 frames and verify the V90 viewer."""
from pathlib import Path
import argparse
import json
import re

from PIL import Image
import arch_views as view
from arch_views import spec,parent
import relief_gallery as old
from relief_gallery import c08,c09,sha,require,read,preview,fingerprint,POSE

OUT=spec.PARENT.parent/'cockpit-25'
MODEL=spec.SOURCE.with_name('Tejas-Mk1-V90.blend')
SPEC={job:(w,n) for w,n,jobs in view.GROUPS.values() for job in jobs}


def source_key(job):
    if job in view.NEW:
        return 'arch'
    return 'views' if job in parent.station.NEW else 'shared'


def base():
    prev=read(spec.PARENT/'captures.json')
    first=prev.pop('pairs')
    old_header,earlier=old.base()
    require(prev==old.header(old_header) and prev['aircraft']['after']==spec.V89,'V89 captures')
    for job in view.REPEAT:
        old.setup(job,first[job],earlier)
    return prev,first


def header(prev):
    data=read(OUT/'manifest.json')
    motion=read(OUT/'motion.json')
    require(sha(MODEL)==data['aircraft_sha256']==motion['aircraft_sha256']
            and motion['frames']==673 and data['v89']==spec.V89,'V90 source')
    parent_record=spec.source()
    require(set(data['parts'])=={spec.PART} and
            data['parts'][spec.PART]['parent']==spec.CANOPY and
            data['canopy']['travel']['samples']==241 and data['canopy']['travel']['overlaps']==0 and
            data['maps']==parent_record['maps'] and data['packed_images']==parent_record['packed_images'],
            'V90 canopy or texture records')
    page=(OUT/'review.html').read_text(encoding='utf8')
    for key,expected in [('jobs',view.JOBS),('localPairs',view.NEW)]:
        matched=re.search(r'const '+key+r'\s*=\s*(\[.*?\]);',page,re.S)
        require(matched and json.loads(matched.group(1))==list(expected),key+' index')
    require(list(SPEC)==list(view.JOBS) and len(view.REPEAT)==17 and
            len(view.NEW)==20 and all(name in page for name in c08.SHOTS.values()),'Routes')
    return dict(prev,aircraft=dict(before=spec.V89,after=data['aircraft_sha256']),
                arch=sha(Path(view.__file__)),prior_captures=sha(spec.PARENT/'captures.json'))


def frame(job,side):
    if side=='before' and job in view.REPEAT:
        return old.frame(job,'after')
    return OUT/'frames'/(job+'.'+side+'.webp')


def high_camera(name,settings):
    """Compare the aircraft-relative R32 camera in the parked world space."""
    shot=view.poses()[name]
    # C08 parents the camera to TJ • Root and records matrix_world. The saved
    # V89 and V90 roots at frame 1 have identity axes and a Z offset of −.266.
    expected=[row.copy() for row in shot['transform']]
    expected[2][3]-=.266
    lens,pose=settings.get('lens'),settings.get('pose')
    require(settings.get('frame')==1 and type(lens) in (int,float)
            and abs(lens-shot['lens_mm'])<1.e-5 and isinstance(pose,list) and len(pose)==4
            and all(isinstance(row,list) and len(row)==4
                    and all(type(a) in (int,float) and abs(a-b)<2.e-6 for a,b in zip(row,ref))
                    for row,ref in zip(pose,expected)),name+' R32 camera')


def setup(job,pair,prior):
    if job in view.REPEAT:
        require(all(pair[k]==prior[job][k] for k in POSE) and
                pair['before']==prior[job]['after'],job+' reused frame')
        return
    name=job.split('.')[0]
    width,samples=SPEC[job]
    s=pair['settings']
    require(s['view']==job and fingerprint(s)==pair['matched'] and s['frame']==view.EXTERIOR.get(name,(1,))[0]
            and s['size']==[width,round(width/view.aspect(name))] and
            s['samples']==samples,job+' settings')
    c09.matched_pose(job,pair)
    if name in ('A2','A3'):
        high_camera(name,s)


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
    require(len(local)==57 and local==set((OUT/'frames').glob('*.webp')),'Local images')
    for base_name in ('leftAlt','angleR','linerR'):
        daylight=pairs[base_name+'.day']['settings']
        night=pairs[base_name+'.night']['settings']
        require(all(daylight[k]==night[k] for k in ('pose','lens','size','frame'))
                and daylight['world']!=night['world'],base_name+' alternate light')
    anchor=pairs['shut.day']['settings']
    for name in view.TRAVEL:
        step=pairs[name+'.day']['settings']
        require(all(step[k]==anchor[k] for k in ('pose','lens','size','seed')),
                name+' camera changed during opening')
    print('PASS V90',len(pairs),'pairs,',len(local),'local and',len(view.REPEAT),'V89 images')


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
