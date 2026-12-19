"""Camera study for three local crops. Fits approximate features of the
old handhold to hand picks. The camera and principal point stay fixed for
both versions, including the changed projection of the small centre dot.
"""
from math import sin,cos,radians,degrees,atan
from pathlib import Path
import numpy as np

# Photo, crop (x, y, w, h), prior view, image picks, per-coordinate uncertainty.
# B2 inspected at 718 px width. Distances and angles in priors are estimates.
DATA={
 'F':('Frontlines-03m26s.png',[493,394,422,236],
       [14,28,-4,.279,3620,224,160],
       [[224,160],[124,214],[297,146],[292,119]],[6,10,15,15]),
 'B2':('IAF-00m54s8.jpg',[550,260,870,620],
       [48,40,8,.305,7250,643,425],
       (np.array([[532,357],[389,454],[617,279],[521,155],[502,223],[434,188]])*870/718).tolist(),
       [12,47,47,38,26,26]),
 'H1':('airshow-panel.jpg',[285,365,195,182],
       [30,34,0,.244,1350,103,71],
       [[103,71],[64,92],[126,62],[122,48],[98,44],[94,36],[82,116]],[3,6,6,9,13,16,6])}
def plane(u,v,d):
    a=radians(16)
    return np.array([3.208+v*sin(a)-d*cos(a),-u,2.325+v*cos(a)+d*sin(a)])
anchor=plane(.004,.005,.0136)
points=np.array([anchor,plane(-.023,-.003,.0171),
    (3.212,-.027,2.340),(3.228,-.018,2.354),(3.217,-.004,2.347),(3.242,-.004,2.347),
    plane(-.014,-.022,.0095)])
labels=['centre dot','left crown','side highlight','upper step','near glint','far glint','lower pad']
def frame(q):
    a,e,t=np.deg2rad(q[:3])
    back=np.array([-cos(a)*cos(e),sin(a)*cos(e),sin(e)])
    u=np.array([-sin(a),-cos(a),0.])
    v=np.cross(back,u)
    return np.stack([cos(t)*u+sin(t)*v,-sin(t)*u+cos(t)*v,back],axis=1)
def project(landmarks,q):
    vec=(landmarks-anchor)@frame(q)
    return vec[:,:2]*[q[4],-q[4]]/(1.-vec[:,2:3]/q[3])+q[5:]
def solve(k):
    filename,crop,prior,picks,uncertainty=DATA[k]
    n=len(picks)
    sigma=np.array([21,17,14,.062,prior[4]*.23,crop[2]*.064,crop[3]*.064])
    if k=='F':sigma[:3]=[7,6,9]
    if k=='H1':sigma[:4]=[9,8,9,.022]
    def residual(z):
        pred=project(points[:n],prior+z*sigma)
        return np.r_[((pred-picks)/np.array(uncertainty)[:,None]).ravel(),z]
    z=np.zeros(7)
    for _ in range(30):
        e=residual(z)
        jac=np.stack([(residual(z+d)-e)*1e5 for d in np.eye(7)*1e-5],axis=1)
        z-=.75*np.linalg.lstsq(jac,e,rcond=None)[0]
    q=prior+z*sigma
    origin=anchor+q[3]*frame(q)[:,2]
    assert .115<q[3]<.68 and q[4]>0
    model=project(points[:n],q)
    return dict(key=k,file='Cockpit-19/'+filename,crop=crop,labels=labels[:n],
       position=origin.tolist(),orientation=frame(q).tolist(),params=q.tolist(),
       hfov=2*degrees(atan(crop[2]/(2*q[3]*q[4]))),uncertainty=uncertainty,prior=prior,
       photo=np.round(picks,2).tolist(),base=model.round(2).tolist(),
       residual=np.linalg.norm(model-picks,axis=1).round(1).tolist())
if __name__=='__main__':
    for k in DATA:
        item=solve(k)
        print(k,np.round(item['params'],3),np.round(item['position'],3),item['residual'])
