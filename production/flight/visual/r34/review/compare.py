"""Nested photo crops, per-model annotation points and lossless views for 34.
Read source images locally. Only original model renders enter the package.
"""
from pathlib import Path
import json,hashlib
from PIL import Image
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(Path(f).read_text())
base=Path('production/evidence')
here=Path(__file__).resolve().parent
stack='port star lima vacantL vacantR panel portFace starFace lower cornerL cornerR left right low panelDim open starFaceSun portFaceSun acrossL acrossR aboveL aboveR pilot forward'.split()
# First group is in native crop pixels. Other points picked on the
# model at half width, 276 pixels down, then mapped to the full render.
markers={
    'port':([[259,282],[201,307],[119,287]],[[363,113],[280,152],[163,111]],[[363,113],[280,149],[168,120]]),
    'star':([[201,229],[146,258],[334,205]],[[274,48],[196,85],[457,9]],[[274,48],[196,83],[456,16]]),
    'lima':([[205,309],[173,319],[320,313]],[[310,190],[254,196],[454,174]],[[310,190],[254,201],[455,178]]),
    'vacantL':([[183,222],[144,229],[86,209]],[[327,119],[256,123],[158,80]],[[327,119],[256,128],[162,86]]),
    'vacantR':([[141,224],[101,230],[236,236]],[[244,126],[178,128],[406,114]],[[244,126],[178,133],[406,116]])}
def marks(k):
    ref,before,after=markers[k]
    title='left ring' if k in ('port','vacantL')else 'right dark circle'
    return ref,[[(2*x,552+2*y)for x,y in row]for row in (before,after)],['middle of five keys','pale ledge',title]
def compare(edition,keys,landmarks,pack,tag='bank'):
    dest=base/('mac-visual-r'+str(edition))
    out=dest/'views'
    out.mkdir(exist_ok=True)
    poses={};pictures={};renders={};origins={};guides={}
    for n in (edition-1,edition):
        name=f'mac-visual-r{n}'
        folder=base/name
        study=read(folder/'study.json')
        digest=sha(folder/study['file'])
        assert digest==study['sha256']==read(folder/'reopen.json')['sha256']
        if n==edition:assert study['direct_parent_sha256']==origins[n-1]
        origins[n]=digest
        for k in keys:
            f,=list((Path('.research')/name/'shots'/tag).glob(k+'-*.json'))
            d=read(f)
            im=f.with_suffix('.png')
            assert d['projection']=='PERSP' and d['lens']==k and d['source']==digest and d['image']==sha(im)
            assert d['capture']==sha(here/'see.py') and d['calibration']==sha(here/'register.py')
            assert d['base']==sha(here.parents[2]/'motion/capture.py') and d['eyes']==sha(here.parents[2]/'cockpit/views.py')
            assert d['size'][0]==1152 and d['samples']==7
            match={a:b for a,b in d.items()if a not in ('image','source')}
            assert match==poses.setdefault(k,match)
            target=out/f'{n}-{k}.webp'
            with Image.open(im)as pic:
                assert list(pic.size)==d['size'] and pic.mode=='RGB'
                if not target.exists():pic.save(target,method=4,lossless=True)
                with Image.open(target)as disk:assert disk.convert('RGB').tobytes()==pic.tobytes()
            key='views/'+target.name
            pictures.setdefault(k,dict(frame=d['frame'],size=d['size']))[str(n)]=key
            renders[key]=dict(source=digest,render=d['image'],sha256=sha(target))
    for k,d in poses.items():
        if 'photo'not in d:continue
        src=Path(d['photo']);crop=d['crop']
        assert d['photo_digest']==sha(src)
        with Image.open(src)as photo:native=list(photo.size)
        assert native==d['fit']['original_frame']
        ref,rows,names=landmarks(k)
        w,h=d['size'];zone=[0,0,w,h]
        x,y,cw,ch=crop
        assert 0<=x<x+cw<=native[0] and 0<=y<y+ch<=native[1] and w*ch==h*cw
        assert all(0<=u<cw and 0<=t<ch for u,t in ref) and len(ref)==len(names)
        loc={}
        for n,marks in zip((edition-1,edition),rows,strict=True):
            assert len(marks)==len(names)and all(0<=u<w and 0<=t<h for u,t in marks)
            loc[n]=marks
        guides[k]=dict(photo=str(src),sha256=sha(src),reference=ref,crop=crop,zone=zone,location=loc,names=names)
        pictures[k].update(ref='../../../'+str(src),native=native,reference=ref,crop=crop,location=loc,zone=zone,names=names)
    assert len(set(keys))==len(keys)==len(poses) and len(renders)==2*len(keys)
    assert len(guides)==5 and len(set(t['photo']for t in guides.values()))==3
    (dest/'views.js').write_text('const pictures='+json.dumps(pictures,indent=1)+';\n')
    (dest/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,guides=guides,
        pack=sha(pack),shared=sha(__file__),view_record=sha(dest/'views.js'),comparisons=len(pictures),
        limit='Five marked views from three sources, with separate annotations on each render. Both Frontlines crops share one pose. The two vacant cockpit crops share another. The small window checks in the fit record refer to the starting 33 model.'),indent=1)+'\n')
    print('Paired',edition,len(keys),len(renders),len(guides))
if __name__=='__main__':
    compare(34,stack,marks,__file__)
