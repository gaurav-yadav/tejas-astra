"""Shroud check. Fit a small camera adjustment to the keypad, holding out
the shroud, the braces and one column of keys. Movements are penalised
relative to the older mounts and the separate DDR display fit. This is
a local perspective approximation to cropped, distorted pictures.
"""
from pathlib import Path
import sys,json,hashlib,numpy as np
prior=Path('production/evidence/mac-cockpit-r04/angles-r04.json')
base=Path('production/flight/visual/r34/review/register.py')
sys.path.insert(0,str(base.resolve().parent))
import register as fit
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
model=dict(upper=[3.34258,.05888,2.51726],lower=[3.33514,.05888,2.42962],pitch=.01472)
# Use visible columns and rows only. Picks are approximate button centres
# in the originals. First digit is the row, second is the column, zero based.
picks={
 'a1':('LIMA-00m12s5.jpg',(510,618,384,336),
     {'02':[640,818],'04':[678,821],'06':[716,823],'08':[755,826],
      '62':[642,927],'64':[678,931],'66':[717,932],'68':[754,935]},
     {'28':[755,863],'48':[754,899]}),
 'a2':('LIMA-03m07s5.jpg',(560,668,416,364),
     {'02':[692,851],'04':[729,855],'06':[767,860],'08':[805,862],
      '62':[692,961],'64':[729,964],'66':[766,968],'68':[804,971]},
     {'28':[805,901],'48':[805,937]}),
 'a3':('LIMA-03m36s.jpg',(544,712,416,364),
     {'02':[721,893],'04':[759,895],'06':[797,897],'08':[835,897],
      '60':[690,1000],'62':[728,1003],'64':[764,1005],'66':[801,1006],'68':[840,1008]},
     {'28':[837,934],'48':[839,971]}),
 'vacant':('DDR-2019-cockpit.jpg',(224,220,448,392),
     {'00':[363,423],'02':[403,426],'04':[442,430],'06':[482,434],'08':[520,437],
      '60':[354,522],'62':[391,524],'64':[429,527],'66':[466,530],'68':[502,533]},
     {'28':[514,470],'48':[507,503],'20':[361,455],'40':[357,490]})}
def position(key):
    row,col=map(int,key)
    p=(np.array(model['upper'])*(6-row)+np.array(model['lower'])*row)/6
    p[1]-=model['pitch']*col
    return p
def pose(key):
    path,box,marks,test=picks[key]
    if key=='vacant':
        v,guess=fit.solve('empty')
        size=[853,1280]
        original='DDR. Display keys from 34.'
        src=sha(base)
    else:
        mounts=json.loads(prior.read_text())['views']
        a=mounts['mount' if key=='a3' else 'mount2']['camera'].copy()
        if key=='a1':a.update(origin=[2.690,-.155,2.748],pitch=1.5,roll=-.95,hfov=90.)
        yaw,pitch,roll,hfov=np.radians([a[k] for k in ('yaw','pitch','roll','hfov')])
        size=[1920,1080]
        v=np.array([*a['origin'],yaw,pitch,roll,960/np.tan(hfov*.5)])
        original='LIMA mount from cockpit 04 with the adjustments in visual 18.'
        src=sha(prior)
    # The panel is locally almost planar. Keep the depth and roll near
    # the initial estimates rather than solving a free seven-parameter fit.
    scale=np.array([.027,.041,.035,.054,.049,.039,59.])
    if key=='vacant':scale*=.65
    uv=lambda q,m:fit.project(q,[position(k)for k in m],np.array(size)*.5)
    def loss(t):
        return np.r_[((uv(v+t*scale,marks)-np.array(list(marks.values())))/4.1).ravel(),t]
    t=np.zeros(7)
    for _ in range(18):
        a=loss(t)
        jac=np.stack([(loss(t+d)-a)*1e6 for d in np.eye(7)*1.e-6],axis=1)
        t-=.74*np.linalg.lstsq(jac,a,rcond=None)[0]
    q=v+t*scale
    def check(m):
        est=uv(q,m)
        return dict(picks=m,estimated=est.round(2).tolist(),errors_px=np.linalg.norm(est-list(m.values()),axis=1).round(2).tolist())
    return q,dict(method=original,initial=v.tolist(),scale=scale.tolist(),prior=src,
        projection=q.tolist(),native=size,keys=check(marks),holdout=check(test),photo=path,crop=box,
        nominal=uv(v,marks).round(2).tolist(),regression=sha(base),artwork=model,
        limitations='Near-planar key positions. Three crops from one video. Uncertain optics, occupancy and variant. The shroud itself is outside the fit.')
if __name__=='__main__':
    for key in picks:
        q,m=pose(key)
        p=fit.project(q,[[3.334,0,2.596],[3.342,.070,2.558],[3.342,-.070,2.558]],np.array(m['native'])*.5)
        print(key,q.round(3),m['keys']['errors_px'],m['holdout']['errors_px'],p.round(1).tolist())
