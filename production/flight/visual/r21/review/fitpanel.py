"""Rough crop from Frontlines 03:26. Register on eight uncertain screen
corners only, with mild camera regularisation. No geometry fitting. Check
the keypad, trim and grip outside the fit. Coordinates in picture pixels.
"""
import math,numpy as np
from pathlib import Path
from math import sin,cos
def frame(q):
    x,y,z,yaw,pitch,roll,f=q
    right=np.array([sin(yaw),-cos(yaw),0.])
    axis=np.array([cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)])
    up=np.cross(right,axis)
    return np.array([cos(roll)*right+sin(roll)*up,-sin(roll)*right+cos(roll)*up,-axis]).T

def match(data):
    # Manual picks on a 1036-wide inspection copy. Remove the black bars.
    xy=np.array([[309,493],[446,484],[443,338],[307,347],
                 [707,450],[841,436],[816,306],[696,320],
                 [372,253],[468,263],[738,246],[854,300],[866,364],[539,394]],float)
    xy=xy*1280/1036-[0,90]
    ls=['L lower outer','L lower inner','L upper inner','L upper outer',
        'R lower inner','R lower outer','R upper outer','R upper inner',
        'Left standby','Keypad left foot','Keypad right foot','Upper strip','Lower strip','Grip cap top']
    left,right=[data['Display_'+k]for k in ('left','right')]
    housing=data['KeypadHousing'][8:16]
    grip=data['GripCap']
    hold=[data['Standby_L'][56:64].mean(0),
          housing[np.argmin(housing[:,2]-housing[:,1])],housing[np.argmin(housing[:,2]+housing[:,1])],
          data['WindowStrip_R'][56:64].mean(0),data['WindowStrip_R'][184:192].mean(0),
          grip[grip[:,2]>grip[:,2].max()-.001].mean(0)]
    landmarks=np.concatenate([left,right,np.array(hold)])
    def project(q):
        p=(landmarks-q[:3])@frame(q)
        assert np.max(p[:,2])<-.03
        return p[:,:2]/(-p[:,2:])*[q[6],-q[6]]+[640,270]
    initial=np.array([2.945,.035,2.446,.0,-.04,-.093,635.])
    sigma=np.array([.085,.08,.071,.18,.18,.093,153.])
    scale=np.array([1.,.56,.47,1.,.46,.66,.78,.66])
    def residual(z):
        q=initial+sigma*z
        return np.r_[((project(q)[:8]-xy[:8])*scale[:,None]/7).ravel(),z]
    z=np.zeros(7)
    for i in range(32):
        e=residual(z)
        jac=np.stack([(residual(z+d)-e)*1e5 for d in np.eye(7)*1.e-5],axis=1)
        z-=.74*np.linalg.lstsq(jac,e,rcond=None)[0]
    q=initial+z*sigma
    p=project(q)
    return q,dict(keys=ls,photo=xy.round(2).tolist(),model=p.round(2).tolist(),
          weights=scale.tolist(),distance=np.linalg.norm(p-xy,axis=1).round(1).tolist(),
          origin=q[:3].tolist(),rotation_deg=np.degrees(q[3:6]).tolist(),
          hfov=math.degrees(2*math.atan(640/q[6])),prior=initial.tolist(),regularisation=sigma.tolist(),
          limit='Eight estimated face corners. Remaining six checks withheld. Barrel distortion, camera mounting, shadows and aircraft fit unresolved.')
