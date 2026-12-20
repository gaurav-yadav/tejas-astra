"""Validate the local synchronized 36 sequence and emit review sheets.
Run with a track and optional frame range to inspect a partial render.
No images of source aircraft are used by this program.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import sys,math,json,hashlib
import numpy as np
from cameras import CUTS as PLAN,TRACKS as CAMS,REVISION as DIGEST,filekey,shot
HERE=Path(__file__).resolve().parent
ROOT=Path.cwd()
TEMP=ROOT/'.research/mac-visual-r36/cut'
RAW=TEMP.parent/'shots'
STUDY=ROOT/'production/evidence/mac-visual-r36'
OUT=STUDY.parent/'mac-flight-36'
FRAMES=673
RATE=24
W,H=1280,720
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(Path(f).read_text())
def save(path,d):
    path.write_text(json.dumps(d,indent=1,ensure_ascii=False)+'\n')
assert DIGEST==sha(STUDY/'Tejas-Mk1-visual-r36.blend')==read(STUDY/'study.json')['sha256']==read(STUDY/'reopen.json')['sha256']
CUTS={t:[[v[0],v[1]]for v in PLAN[t]]for t in CAMS}
source_files=dict(wrapper=HERE/'shoot.py',script=HERE/'cameras.py',stage=HERE.parents[1]/'visual/r14/review/track.py',
    capture=HERE.parent/'capture.py',optics=HERE.parents[1]/'cockpit/views.py')
MADE={k:sha(v)for k,v in source_files.items()}
def location(t,f):
    return RAW/('take1'if t in ('whole','detail')else 'take2')/(filekey(t,f)+'.png')
def inspect(t,f):
    name,anchor,field=shot(t,f)
    p=location(t,f)
    d=read(p.with_suffix('.json'))
    assert d['image']==sha(p) and d['source']==DIGEST and d['frame']==f and d['track']==t,p
    assert all(d[n]==h for n,h in MADE.items()),p
    assert d['lens']==name and d['anchor']==anchor and d['field']==json.loads(json.dumps(field)),p
    assert d['samples']==8 and d['size']==[W,H] and d['tanks']==(t=='paired')
    assert d['light']=='day' and abs(d['sun']-{'eye':0.,'floor':1.54,'air':1.54,'cross':3.25}[anchor])<1e-5
    # The cameras are either in world space at ground level or relative to
    # the aircraft. Only its vertical offset changes in the saved cycle.
    world=np.asarray(d['world_camera'])
    pose=np.asarray(d['transform'])
    relative=world.copy()
    relative[2,3]-=d['root_z']
    assert np.allclose(relative,pose,atol=2.e-5)and abs(np.linalg.det(pose[:3,:3])-1)<2.e-6,p
    if anchor=='floor':
        assert d['floor']==0 and abs(d['travel']+.347594*d['angle'])<2.e-6
    else:assert d['floor']is None and d['travel']is None
    if anchor=='eye':
        assert d['projection']=='PERSP' and d['eye']==[2.913,0,2.681]
        assert np.allclose(pose[:3,3],d['eye'],atol=2.e-6)
        yaw,tilt,_=map(math.radians,field)
        target=[math.cos(yaw)*math.cos(tilt),math.sin(yaw)*math.cos(tilt),math.sin(tilt)]
        assert np.allclose(-pose[:3,2],target,atol=2.e-6)
    else:
        assert d['projection']=='ORTHO' and abs(d['span']-field[2])<1.e-5
        v=np.asarray(field[0])/np.linalg.norm(field[0])
        mat=world if anchor=='floor'else pose
        assert np.allclose(mat[:3,2],v,atol=3.e-6)
        assert np.allclose(mat[:3,3],np.asarray(field[1])+35*v,atol=2.e-5)
    return p,d
def index(count=FRAMES):
    assert 1<=count<=FRAMES
    out=dict(source=DIGEST,frames=count,rate=RATE,tile_size=[W,H],layout=CAMS,checks=MADE,
        scripts=dict(index=sha(__file__)),sequences={t:[]for t in CAMS},cuts=CUTS,
        basis='The camera script defines the field at each frame. Each image digest refers to an uncompressed-pixel PNG capture. The review films encode these same frames in both orders.')
    for t in ('clean','pair'):
        record=read(STUDY/f'scrub-{t}.json')
        assert record['sha256']==DIGEST and record['frames']==record['reverse_frames']==FRAMES
        assert not record['reverse_mismatches']
    for f in range(1,count+1):
        bundle=[]
        for t in CAMS:
            p,d=inspect(t,f)
            out['sequences'][t].append(d['image'])
            bundle.append(d)
        for k in ('root_z','angle'):
            assert len({v[k]for v in bundle})==1,(f,k)
        assert bundle[0]['travel']==bundle[2]['travel']==bundle[3]['travel']
    return out
def sheets(t,start,stop):
    assert t in CAMS and 1<=start<=stop<=FRAMES
    folder=TEMP/t
    folder.mkdir(exist_ok=True)
    prev=None;name=None;changes=[]
    for f in range(start,stop+1):
        p,d=inspect(t,f)
        with Image.open(p)as im:
            assert im.mode=='RGB'and im.size==(W,H)
            tile=im.resize((232,131),Image.Resampling.LANCZOS)
            a=np.asarray(im.convert('L').resize((384,216),Image.Resampling.BOX),np.int16)
        slot=(f-start)%48
        y,x=divmod(slot,6)
        if slot==0:
            sheet=Image.new('RGB',(6*234,8*149),(12,20,27))
            draw=ImageDraw.Draw(sheet);first=f
        sheet.paste(tile,(234*x,149*y))
        draw.text((234*x+4,149*y+131),f'{f}  {d["lens"]}',fill=(229,190,112)if name!=d['lens']else(201,229,232))
        if name==d['lens']:
            delta=np.abs(a-prev)
            changes.append([f,name,round(float(delta.mean()),5),int(delta.max()),int((delta>10).sum())])
        prev=a;name=d['lens']
        if slot==47 or f==stop:
            sheet.crop((0,0,sheet.width,(y+1)*149)).save(folder/f'{first:04d}-{f:04d}.jpg',quality=95,subsampling=0)
    stats=dict(source=DIGEST,track=t,start=start,stop=stop,changes=changes,
        fields=['destination frame','shot','mean luma change','maximum','pixels changing by more than ten'],
        limit='384 by 216, 8-bit luma. Camera changes between shots omitted. Use for locating frames to inspect by eye.')
    save(folder/f'motion-{start:04d}-{stop:04d}.json',stats)
    print(t,start,stop,'largest changes',sorted(changes,key=lambda p:p[2],reverse=True)[:5])
if __name__=='__main__':
    name=sys.argv[1]
    start,stop=map(int,sys.argv[2:])if len(sys.argv)>2 else(1,FRAMES)
    sheets(name,start,stop)
