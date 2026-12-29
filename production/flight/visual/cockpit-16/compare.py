"""Build a local, paired record for the whole aircraft and the isolated art copy."""
from pathlib import Path
import argparse
import re
import json
import sys

import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import pilot_views as rig
from selection import ROOT,EVIDENCE,SOURCE,V85,destination,digest,require,record
import gallery
import publish
import windows_baseline

OUT=EVIDENCE/'cockpit-16'
SIDES=('whole','cabin')
SIZE=[1720,720]
HEX='0123456789abcdef'


def header(folder):
    saved=record(folder/'isolation.json')
    require(saved['source']==V85==digest(SOURCE),'V85')
    return dict(aircraft=dict(whole=V85,cabin=saved['study']),isolation=digest(folder/'isolation.json'),
                render=digest(gallery.HERE/'render.py'),study=digest(Path(rig.study.__file__)),
                pilot_views=digest(Path(rig.__file__)),eye=digest(gallery.HERE/'cameras.py'),
                views=digest(gallery.seated_angles.VIEWS))


def oriented(name,settings):
    """Reconstruct the zero-roll seated eye independently from the measured pose."""
    config=gallery.seated_angles
    (x,z,lateral),_,_=config.parameters()
    angles={**config.ANGLES,**rig.study.ANGLES}
    yaw,pitch,fov=np.radians(angles[name])
    cy,sy=np.cos(yaw),np.sin(yaw)
    cp,sp=np.cos(pitch),np.sin(pitch)
    expected=[[sy,-sp*cy,-cp*cy,x],[-cy,-sp*sy,-cp*sy,lateral],
              [0.,cp,-sp,z+.70],[0.,0.,0.,1.]]
    pose=np.array(settings['pose'])
    require(pose.shape==(4,4) and np.allclose(pose,expected,atol=1e-5,rtol=0)
            and abs(settings['lens']-18/np.tan(fov/2))<1e-5,name+' seated camera')


def look(job,pair):
    name=job.split('.')[0]
    settings=pair['settings']
    raised=name in rig.RAISED
    require(settings['view']==job and settings['frame']==(73 if raised else 1) and
            settings['size']==SIZE and settings['samples']==20 and settings['seed']==45 and
            settings['device']=='CPU' and pair['matched']==gallery.fingerprint(settings),job)
    published=rig.RAISED.get(name,name)
    if published in gallery.seated_angles.ANGLES or published in rig.study.ANGLES:
        oriented(published,settings)
    elif published in gallery.SHOTS:
        base=record(gallery.REVIEW/'captures.json')['pairs'][published+'.day']['settings']
        require(all(settings[k]==base[k] for k in ('pose','lens')),job+' attachment to fitted angle')
    else:
        raise ValueError('No reference eye for '+job)
    publish.matched_pose(job,pair)
    require(abs(settings['grip'][0][3]-(3.262 if name=='portFull' else 3.207))<.0001,
            job+' lever')


def compare_png(paths):
    # Pixel differences include changes to the view outside and indirect
    # lighting, plus sample and denoising variation. They do not score quality.
    def read(path):
        with Image.open(path) as img:
            require(img.mode=='RGB' and list(img.size)==SIZE,path)
            return np.asarray(img,dtype=np.int16)
    delta=np.abs(read(paths[0])-read(paths[1]))
    return dict(mean_abs_channel=round(float(np.mean(delta)),5),
                pixels_peak_above_24=int((delta.max(axis=-1)>24).sum()))


def verify(out):
    data=record(out/'captures.json')
    pairs=data.pop('pairs')
    require(header(out)==data and tuple(pairs)==rig.JOBS,'wrong metadata or incomplete pairs')
    wanted=set()
    for job,pair in pairs.items():
        look(job,pair)
        for side in SIDES:
            key=pair[side]
            image=out/'frames'/(job+'.'+side+'.webp')
            wanted.add(image)
            require(digest(image)==key['webp'] and key['seconds']>0 and len(key['png'])==64 and
                    all(c in HEX for c in key['png']),image)
            with Image.open(image) as im:
                require(list(im.size)==SIZE and im.mode=='RGB',image)
                im.verify()
        diff=pair['png_difference']
        require(0<=diff['mean_abs_channel']<=255 and
                0<=diff['pixels_peak_above_24']<=SIZE[0]*SIZE[1],job)
    require(wanted==set((out/'frames').iterdir()),'unexpected files')
    for job,base in (('openPort','portIdle'),('openRight','starboardBank')):
        a,b=(pairs[n+'.day']['settings'] for n in (job,base))
        require(all(a[k]==b[k] for k in ('pose','lens','grip')),job+' closed-to-open')
    print('PASS',len(pairs),'paired views of the complete and pilot-only V85')


def check_source_bundle(out):
    """Connect the gallery to the same V85 copy, replay and historical game material."""
    full=record(EVIDENCE/'cockpit-14/manifest.json')
    cut=record(out/'isolation.json')
    replay=record(out/'replay.json')
    require(full['aircraft_sha256']==cut['source']==replay['aircraft']==V85
            and cut['study']==replay['study'],'replay pairing')
    art,maps=rig.spec.art()
    require(cut['members']==rig.spec.roster() and cut['types']==rig.spec.TYPES and
            len(art)==cut['station_meshes'] and len(cut['images'])==cut['packed_images']==36 and
            cut['station_triangles']==sum(item['triangles'] for item in art.values()),'selection')
    require(all(cut['images'][key]['sha256']==v for key,v in maps.items()),'art pages')
    rig.spec.check_replay(full,replay,cut['members'])
    require(replay['canopy']==full['canopy'] and replay['bindings']==cut['bindings'] and
            replay['sightlines']==dict(rockers=full['sightlines']['after'],
            shelf=full['sightlines']['shelf']['after']) and replay['same_framing_counts'],
            'motion, sightlines or framing')
    require(windows_baseline.collect(ROOT)==record(out/'baseline.json'),'archived R3 baseline')
    routes=re.findall(r'^ *\["([A-Za-z]+\.(?:day|night))",',(out/'review.html').read_text('utf8'),re.M)
    require(tuple(routes)==rig.JOBS,'viewer routes')
    print('PASS gallery, inventory, replay and R3 provenance')


def assemble(src,pilot,out):
    src,pilot,out=map(destination,(src,pilot,out))
    require(all(p.is_relative_to(ROOT/'.research') for p in (src,pilot,out)),'local study only')
    require(not out.exists(),'use a fresh output directory')
    meta=header(pilot)
    require(meta['aircraft']['cabin']==digest(pilot/'Tejas-Pilot-V85.blend'),'pilot binary')
    (out/'frames').mkdir(parents=True)
    (out/'isolation.json').write_bytes((pilot/'isolation.json').read_bytes())
    pairs=meta['pairs']={}
    for job in rig.JOBS:
        pair=pairs[job]={}
        paths=[]
        for side in SIDES:
            path=src/side/(job+'.png')
            info=gallery.source(src,job,meta,side)
            require(info['pilot_views']==meta['pilot_views'] and info['study']==meta['study'],path)
            for key in ('matched','settings','input','moving'):
                require(pair.setdefault(key,info[key])==info[key],job+' mismatched '+key)
            look(job,pair)
            dest=out/'frames'/(job+'.'+side+'.webp')
            paths.append(path)
            webp=gallery.preview(path,dest,SIZE)
            pair[side]=dict(png=info['image'],webp=webp,seconds=info['seconds'])
        pair['png_difference']=compare_png(paths)
        print(job,pair['png_difference'],flush=True)
    (out/'captures.json').write_text(json.dumps(meta,indent=2,allow_nan=False)+'\n',encoding='utf8')
    verify(out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--assemble',nargs=3,type=Path,metavar=('PNG_FOLDER','PILOT_FOLDER','OUTPUT'))
    mode.add_argument('--verify',type=Path,metavar='NEW_STUDY')
    a=p.parse_args()
    if a.assemble:
        assemble(*a.assemble)
    else:
        directory=destination(a.verify) if a.verify else OUT
        verify(directory)
        check_source_bundle(directory)
