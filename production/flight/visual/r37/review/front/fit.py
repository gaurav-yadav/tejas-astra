"""Four frontal views. The primary fit excludes the intake, the ground
and both local wing edges. All visual picks are approximate source pixels.
No inference of lens or aircraft dimensions is intended.
"""
from pathlib import Path
import numpy as np, json, math,hashlib
from PIL import Image
root=Path.cwd()
E=root/'production/evidence'
old=E/'mac-visual-r08/near/registration.json'
xyz=json.loads(old.read_text())['coordinates']
# Fixed local artwork landmarks on 36/37. The wing tips, fixed bow,
# probe and main glass crown are read on the saved copy. Earlier poses
# have different wheel positions and a different fin. Do not include the
# model's vertical translation when comparing these local positions.
xyz.update(radome=[6.60,0,1.730],point=[6.876,0,1.736],canopy=[2.885,0,2.9802],
       bow=[3.551,0,2.846],tip=[5.854,-.594,2.847],elbow=[5.263,-.594,2.813],
       lamps=[2.79,0,.994],mainL=[-1.54,1.353,.614],mainR=[-1.54,-1.353,.614],
       noseW=[2.725,0,.4535],flagR=[-4.97,-.085,3.1534],
       tipFR=[-3.934,-4.1,1.786],tipFL=[-3.934,4.1,1.786],
       joinU=[4.82,0,2.284],joinD=[4.82,0,1.476],
       joinR=[4.82,-.465,1.88],joinL=[4.82,.465,1.88])
# Approximate camera starting points. Positions in local artwork space.
focus=np.array([2.5,0.,2.0])
cases={
 'v05':dict(photo='AviationWall/AW_00-14.jpg',initial=[.09,.00,-.02,614,2100,915,1/85],
   picks=dict(radome=(2343,1139),canopy=(2134,230),bow=(2163,313),tip=(1934,340),
      elbow=(1875,350),roundR=(1818,905),joinU=(2185,717),joinD=(2250,1354),
      joinR=(1927,1035),joinL=(2545,1043),mainR=(1158,1810),mainL=(2634,1844),
      lamps=(2114,1704),noseW=(2114,1956),tankR=(924,1464),tankL=(3170,1508)),
   band=[1650,803,950,1382],box=[1300,660,2080,1470]),
 'v06':dict(photo='AviationWall/AW_00-25.jpg',initial=[.244,.015,.025,652,2550,969,1/85],
   picks=dict(radome=(3258,1111),point=(3296,1124),canopy=(2600,247),
      tip=(2717,323),elbow=(2618,342),roundR=(2300,941),flagR=(1434,266),
      joinU=(2902,710),joinD=(2861,1361),joinR=(2597,1040),joinL=(3267,1050),
      mainR=(1165,1933),lamps=(2595,1742),noseW=(2587,2002),tankR=(1249,1520),tankL=(3434,1533)),
   band=[2000,833,1000,1433],box=[1570,680,2350,1490]),
 'aw04':dict(photo='Gear-17/AW04_015.jpg',initial=[.072,.21,.005,401,2094,1120,1/46],
   picks=dict(radome=(2250,1521),point=(2276,1559),canopy=(2110,805),bow=(2130,880),
      roundR=(1922,1222),flagR=(1856,488),joinU=(2136,1199),joinD=(2184,1576),
      joinR=(1971,1360),joinL=(2380,1342),mainR=(1543,1581),mainL=(2403,1588),
      noseW=(2115,1873),lamps=(2114,1696),tipFR=(351,1038),tipFL=(3430,1013)),
   band=[1800,1128,1200,1452],box=[1500,1050,1994,1563]),
 'open':dict(photo='IAF_2024_LA5022_open.jpg',initial=[.53,-.125,.03,141,740,446,1/11],
   picks=dict(radome=(1157,386),point=(1236,376),bow=(757,285),tip=(881,159),elbow=(816,205),
       roundR=(686,425),flagR=(519,415),tipFR=(204,522),mainR=(490,614),mainL=(696,612),
       noseW=(736,666)),band=[605,435,458,539],box=[513,380,703,577])}
def basis(v):
    a,e,r=v[:3]
    n=np.array([math.cos(a)*math.cos(e),-math.sin(a)*math.cos(e),math.sin(e)])
    u=np.array([math.sin(a),math.cos(a),0.])
    t=np.cross(n,u)
    return np.array([u*math.cos(r)+t*math.sin(r),t*math.cos(r)-u*math.sin(r),n])
def project(v,points):
    delta=(np.asarray(points)-focus)@basis(v).T
    plane=delta[:,:2]/(1.-v[6]*delta[:,2:])
    return v[4:6]+plane*[v[3],-v[3]]
def align(key,mode='weighted'):
    case=cases[key]
    picks=case['picks']
    names=list(picks)
    src=np.array([xyz[k] for k in names])
    ref=np.array([picks[k] for k in names])
    v0=np.array(case['initial'])
    distant=key!='open'
    # Relative image pick weights, not survey tolerances.
    widths=dict(radome=1,point=1.2,bow=1.5,canopy=1.6,roundR=1.5,tip=1.65,elbow=1.9,
              tipFR=1.3,tipFL=1.3,flagR=1.7,joinU=2,joinD=2,joinR=2,joinL=2)
    if mode=='outline':
        widths={k:r for k,r in widths.items()if not k.startswith('join')}
    use=[k for k in names if k in widths]
    w=np.array([1./widths[k] if k in widths else 0. for k in names])
    if mode=='ground':
        w=np.maximum(.46,w)
        use=names[:]
    if mode=='parallel':
        v0[6]=0.
    # A soft prior reduces the distance/scale trade in tight video crops.
    # Both a second fit with low wheel weights and an orthographic fit are
    # provided for sensitivity. Neither camera uses any observed lip picks.
    unit=v0[3]*.052

    limits=np.array([.08,.115,.045,.22*v0[3],.7*v0[3],.55*v0[3],.013 if distant else .042])
    active=6 if mode=='parallel'else 7
    def pose(q):
        s=v0.copy()
        s[:active]+=limits[:active]*q[:active]
        s[6]=np.clip(s[6],0. if mode=='parallel'else .004,.057 if distant else .175)
        return s
    def residual(t):
        v=pose(t)
        e=(project(v,src)-ref)/unit
        return np.r_[(e*w[:,None]).ravel(),t[:active]*np.array([.45,.58,.84,.64,.15,.15,1.])[:active]]
    q=np.zeros(active)
    for _ in range(45):
        e=residual(q)
        J=np.stack([(residual(q+a)-e)*1.e5 for a in np.eye(active)*1.e-5],axis=1)
        step=np.linalg.lstsq(J,e,rcond=None)[0]
        q-=.90*step
        if np.linalg.norm(step)<1.e-6:break
    val=pose(q)
    pred=project(val,src)
    err={k:np.round(r,2).tolist()for k,r in zip(names,pred-ref,strict=True)}
    return dict(v=val.tolist(),basis=basis(val).tolist(),picks=picks,used=use,
       predicted={k:np.round(p,3).tolist()for k,p in zip(names,pred,strict=True)},delta=err)

def camera(k,mode):
    answer=align(k,mode)
    v=np.array(answer['v'])
    q=answer['basis'][2]
    back=(1./v[6]) if v[6] else 1000.
    answer.update(origin=(focus+back*np.asarray(q)).tolist(),range_art=back)
    return answer
def build():
    h=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
    src=E/'mac-visual-r37'
    digest=h(src/'Tejas-Mk1-visual-r37.blend')
    assert digest==json.loads((src/'reopen.json').read_text())['sha256']
    out=dict(source=digest,script=h(__file__),proxies=h(old),focus=focus.tolist(),coordinates={},views={},
       note='Reconstruction of approximate camera directions in artwork space. Body and equipment picks include proxies. The band and mouth are excluded from every fit. Do not interpret the pose or image-space ratios as aircraft specifications.')
    for k,d in cases.items():
        p=root/'References'/d['photo']
        with Image.open(p)as im:
            native=list(im.size)
        a,b,c,e=d['box']
        assert 0<=a<c<=native[0] and 0<=b<e<=native[1]
        for tag in d['picks']:out['coordinates'][tag]=xyz[tag]
        fits={m:camera(k,m)for m in ('weighted','ground','parallel','outline')}
        # The lower and more tightly cropped 17 offers no trustworthy
        # radome-outline bounds. Its outline and weighted fits coincide.
        out['views'][k]=dict(fits=fits,photo=d['photo'],size=native,photo_sha256=h(p),
            band=d['band'],local=[a,b,c-a,e-b],frame=73 if k=='open'else 1,tanks=k in ('v05','v06'))
        for mode,f in fits.items():
            e=np.mean([np.linalg.norm(f['delta'][q])**2 for q in f['used']])**.5
            f['rms_native_px']=float(round(e,2))
            if mode=='weighted':print(k,'controls',len(f['used']),'RMS',round(e,1),'px',np.round(np.degrees(f['v'][:3]),2))
    target=src/'front-poses.json'
    if target.exists():assert json.loads(target.read_text())==json.loads(json.dumps(out))
    else:
        with target.open('x')as f:json.dump(out,f,indent=1);f.write('\n')
if __name__=='__main__':build()
