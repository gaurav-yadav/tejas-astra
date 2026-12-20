"""Left side cross-check of the right-side matches. No part of the
intake, wing root or their junction enters the solve. Camera scales and
distances are proxies for matching the pictures in model coordinates.
"""
from pathlib import Path
from PIL import Image
import sys,hashlib,math,json,numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'r37/review/front'))
import fit
h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
r37=Path('production/evidence/mac-visual-r37/front-poses.json')
prior=json.loads(r37.read_text())
assert prior['script']==h(fit.__file__)
coords=prior['coordinates'].copy()
coords.update(roundL=[3.115,.511,2.058],flagL=[-4.97,.085,3.1534],fin=[-5.35,0,4.54])
# Full native image pixels. The left roundel and stripe use mirrored art
# proxies. Ground points are kept for sensitivity, not the primary pose.
frames={
 'meena':dict(photo='Intakes-20/Meena-450.png',box=[677,216,416,432],tanks=False,
  initial=[-.328,-.005,.005,274,760,378,.016],
  picks=dict(radome=(296,456),canopy=(594,107),bow=(530,132),roundL=(701,368),
    joinU=(440,292),joinD=(456,548),joinL=(571,424),flagL=(1011,123),
    tipFR=(69,443),mainL=(1110,716),lamps=(596,670))),
 'singapore':dict(photo='Intakes-20/PIB-Singapore.jpg',box=[485,287,208,216],tanks=True,
  initial=[-.475,.014,-.04,96,540,372,.07],
  picks=dict(radome=(264,414),point=(226,420),canopy=(498,271),bow=(481,280),
    tip=(274,261),elbow=(327,272),roundL=(548,368),joinU=(411,335),
    joinD=(426,446),joinL=(461,397),flagL=(698,304),fin=(700,224),
    tipFL=(961,376),noseW=(534,530),tankL=(716,443),mainL=(735,480)))}
weights=dict(radome=1,point=1.7,canopy=1.4,bow=1.35,tip=1.7,elbow=2,roundL=1.25,
       joinU=1.7,joinD=1.7,joinL=1.8,flagL=1.5,fin=1.6,tipFR=2.2,tipFL=2.1)
def solve(name,mode):
    frame=frames[name]
    top=frame['picks']
    keys=list(top)
    p=np.array([coords[k]for k in keys])
    target=np.array([top[k]for k in keys])
    start=np.array(frame['initial'])
    near=name=='singapore'
    use={k:1/w for k,w in weights.items()}
    if mode=='ground':
        for k in top:use.setdefault(k,.41)
    if mode=='outline':
        use={k:t for k,t in use.items()if not k.startswith('join')}
    if mode=='parallel':start[6]=0.
    if mode in ('up','down'):
        start[1]=solve(name,'weighted')['v'][1]+math.radians(2 if mode=='up'else -2)
    w=np.array([use.get(k,0)for k in keys])
    step=np.array([.135,.11,.055,start[3]*.18,start[3]*.67,start[3]*.53,.035 if near else .02])
    if mode in ('up','down'):step[1]=0.
    if mode=='parallel':step[6]=0.
    def pose(q):
        v=start+step*q
        if mode!='parallel':v[6]=np.clip(v[6],.004,.14 if near else .06)
        return v
    def error(q):
        d=(fit.project(pose(q),p)-target)*w[:,None]/(start[3]*.055)
        return np.r_[d.flatten(),q*[.52,.62,.93,.68,.13,.15,1.]]
    q=np.zeros(7)
    damping=.03
    for _ in range(50):
        d=error(q)
        jac=np.array([(error(q+e*.00001)-d)*100000 for e in np.eye(7)]).T
        cand=q-np.linalg.solve(jac.T@jac+np.eye(7)*damping,jac.T@d)
        if np.linalg.norm(error(cand))<np.linalg.norm(d):
            q=cand;damping=max(.000001,damping*.38)
        else:damping*=4
    v=pose(q)
    pred=fit.project(v,p)
    d=pred-target
    basis=fit.basis(v)
    back=1./v[6] if v[6] else 1000.
    rms=np.mean(np.sum(d[w>0]**2,axis=1))**.5
    return dict(v=v.tolist(),basis=basis.tolist(),range_art=back,origin=(fit.focus+back*basis[2]).tolist(),
        used=[k for k in keys if k in use],picks=top,rms_native_px=round(float(rms),3),
        predicted=dict(zip(keys,pred.round(3).tolist())),delta=dict(zip(keys,d.round(2).tolist())))
def build():
    port={}
    for name,d in frames.items():
        photo=Path('References')/d['photo']
        with Image.open(photo)as im:native=list(im.size)
        fits={mode:solve(name,mode)for mode in ('weighted','ground','outline','parallel','up','down')}
        a=fits['weighted']
        print(name,np.round(a['v'],4),a['rms_native_px'],a['delta'])
        port[name]=dict(fits=fits,photo=d['photo'],photo_sha256=h(photo),size=native,
               frame=1,tanks=d['tanks'],local=d['box'])
    return dict(script=h(__file__),prior=h(r37),coordinates=coords,views={**port,**prior['views']},
        limit='Artwork camera proxies for comparisons only. Earlier production type and Singapore equipment differ. New photos are left quarter. Supplementary up and down fits hold the estimated elevation two degrees either side of the main pose.')
if __name__=='__main__':
    a=build()
    if len(sys.argv)>1:
        p=Path(sys.argv[1])
        if p.exists():assert json.loads(p.read_text())==json.loads(json.dumps(a))
        else:
            with p.open('x')as f:f.write(json.dumps(a,indent=1)+'\n')
