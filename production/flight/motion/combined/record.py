"""Validate the four continuous r21 camera sequences against their saved
source, cut list, settings and one another. Run with project Python from
the project root. Ignore the setup render of wheel 145 outside the cut list.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import json,sys,hashlib,math
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=Path.cwd()
EVIDENCE=ROOT/'production/evidence'
OUT=EVIDENCE/'mac-combined-21'
STUDY=EVIDENCE/'mac-visual-r21'
RAW=ROOT/'.research/mac-visual-r21/shots'
TEMP=RAW.parent/'reel'
TEMP.mkdir(exist_ok=True)
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def save(p,v):
    p.write_text(json.dumps(v,indent=1,ensure_ascii=False)+'\n')
CAMS=['whole','station','paired','detail']
TAGS=['air','seat','pair','detail']
FRAMES=673
RATE=24
W,H=1152,648
CUTS={
 'whole':[(1,'parked'),(145,'roll'),(241,'pull'),(349,'flight'),(457,'reach'),(577,'settle')],
 'station':[(1,'seatLow'),(146,'panel')],
 'detail':[(1,'pivot'),(145,'lamp'),(193,'tread'),(241,'noseWell'),(349,'rearWing'),(457,'mainWells'),(577,'petal')]}
CUTS['paired']=[(f,v+'Opposite')for f,v in CUTS['whole']]
GROUND={'parked','roll','settle','pivot','lamp','tread','petal'}
DIGEST=read(STUDY/'study.json')['sha256']
assert DIGEST==sha(STUDY/'Tejas-Mk1-visual-r21.blend')==read(STUDY/'reopen.json')['sha256']
MADE={'capture':sha(HERE.parent/'capture.py'),'stage':sha(HERE.parents[1]/'visual/r14/review/track.py'),'wrapper':sha(HERE/'shoot.py')}
def lens(track,f):return next(v for first,v in reversed(CUTS[track])if first<=f)
def location(track,f):
    code=lens(track,f)+('Pair'if track=='paired'else '')
    return RAW/track/f'{code}-{f:04d}.png'
def inspect(track,f):
    im=location(track,f)
    d=read(im.with_suffix('.json'))
    assert d['image']==sha(im) and d['frame']==f and d['source']==DIGEST,(im,f)
    assert all(d[k]==v for k,v in MADE.items()),im
    assert d['track']==TAGS[CAMS.index(track)] and d['lens']==lens(track,f)
    assert d['size']==[W,H]and d['samples']==(5 if track=='station'else 6)
    assert d['projection']==('PERSP'if track=='station'else 'ORTHO') and d['light']=='day'
    assert d['tanks']==(track=='paired')
    if d['lens'].removesuffix('Opposite')in GROUND:
        assert d['floor']==0 and math.isfinite(d['travel'])
    else:assert d['floor']is None and d['travel']is None
    pose=np.array(d['camera'])
    assert np.allclose(np.cross(pose[:3,0],pose[:3,1]),pose[:3,2],atol=1e-5)
    local=pose.copy()
    local[2,3]-=d['root_height']
    assert np.allclose(np.array(d['transform']),local,atol=1.e-5),im
    return im,d
def index(count=FRAMES):
    notes=dict(source=DIGEST,rate=RATE,frames=count,tile_size=[W,H],layout=CAMS,
        checks=MADE,scripts=dict(index=sha(__file__)),sequences={},cameras={})
    for track in CAMS:
        notes['sequences'][track]=[]
        notes['cameras'][track]={}
    for f in range(1,count+1):
        bundle=[]
        for track in CAMS:
            path,d=inspect(track,f)
            bundle.append(d)
            notes['sequences'][track].append(d['image'])
            common={k:d[k]for k in ('lens','samples','projection','world','light','field','tanks','floor')}
            # Floor shots stay fixed relative to the stage. All other shots
            # ride with the body. This also detects camera jumps within cuts.
            pose=d['camera'] if d['floor']==0 else d['transform']
            common.update(pose=pose)
            before=notes['cameras'][track].setdefault(d['lens'],dict(first=f,**common))
            assert all(common[k]==before[k] for k in common if k!='pose')
            assert np.allclose(pose,before['pose'],atol=1e-5),[track,f]
        air,seat,pair,detail=bundle
        assert len({d['root_height'] for d in bundle})==1
        assert air['travel']==detail['travel']==pair['travel']
        for v1,v2 in zip(air['field'][:2],pair['field'][:2]):
            assert v1==[v2[0],-v2[1],v2[2]]
        assert air['field'][2]==pair['field'][2]
    return notes
def inspect_one(track,count):
    # Assemble contact sheets from every frame, plus a small comparison
    # of successive luma planes. Small changes need manual interpretation.
    dest=TEMP/track
    dest.mkdir(exist_ok=True)
    across,rows=7,8
    per=across*rows
    previous=None;prevref=None;change=[];home={};identical=[]
    for f in range(1,count+1):
        path,d=inspect(track,f)
        with Image.open(path)as src:
            assert src.size==(W,H)
            icon=src.convert('RGB').resize((192,108),Image.Resampling.LANCZOS)
            luma=np.asarray(src.convert('L').resize((384,216),Image.Resampling.BOX),np.int16)
        if previous is not None and prevref==d['lens']:
            delta=np.abs(luma-previous)
            change.append([f,d['lens'],round(float(delta.mean()),5),float(delta.max()),int(np.count_nonzero(delta>10))])
            if not delta.any():identical.append(f)
        if d['lens']not in home:home[d['lens']]=[f,luma]
        if (f-1)%per==0:
            sheet=Image.new('RGB',(across*194,rows*126),(10,20,28))
            ink=ImageDraw.Draw(sheet);start=f
        k=(f-1)%per;x=(k%across)*194;y=(k//across)*126
        sheet.paste(icon,(x,y))
        ink.text((x+3,y+108),str(f)+'  '+d['lens'],fill=(247,219,148)if d['lens']!=prevref else(205,231,225))
        if f%per==0 or f==count:
            sheet.save(dest/f'{start:04d}-{f:04d}.jpg',quality=94,subsampling=0)
        previous=luma;prevref=d['lens']
    results=dict(source=DIGEST,track=track,frames=count,same_luma=identical,
        fields=['frame','camera','mean absolute change in 8-bit luma','largest change','pixels over 10'],
        changes=change,scope='384 by 216 luma image. Camera changes are excluded. This locator does not establish correct movement.')
    save(dest/'motion.json',results)
    print(track,count,len(identical),'same, largest changes',sorted(change,key=lambda r:r[2],reverse=True)[:4])
if __name__=='__main__':
    if len(sys.argv)<2:raise SystemExit('Use one camera group or index, optionally followed by a test length.')
    track=sys.argv[1];count=int(sys.argv[2])if len(sys.argv)>2 else FRAMES
    assert 1<=count<=FRAMES
    if track=='index':
        record=index(count)
        save((OUT if count==FRAMES else TEMP)/'film-frames.json',record)
        print('Verified',count,'synchronized frames and',count*4,'source images')
    else:
        assert track in CAMS
        inspect_one(track,count)
