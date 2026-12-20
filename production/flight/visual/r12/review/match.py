"""Long-lens estimate from visible stationary landmarks, in native image pixels.
No dimensions or real opening limit inferred. XY origin at source top left.
"""
from pathlib import Path
import json
import numpy as np

P = Path.cwd()
W = P/'.research/mac-visual-r12/fits'
A = dict(np.load(W/'mac-visual-r11.npz'))
REF = P/'References/Motion-19'
# Camera aims at the crown of the fixed bow. Hand picks on the model
# and in the photographs are all approximate. Fit no moving object.
ANCHOR = np.array([
  [3.550,0,2.846],           # fixed windscreen bow crest
  [3.547,.421,2.330],       # near bow foot
  [2.177,0,2.861],          # top of the dorsal transition
  [2.169,.414,2.438],       # near rear lip
  [4.698,0,2.284]])         # forward windscreen toe
WTS = np.array([1.5,1.5,1,1,.5])
# 1280x720 for 5014 and 5015, 1920x1080 for the last view.
# First two columns of the estimate are camera azimuth and elevation
# relative to aircraft X. Then roll, scale in pixels, and crown X Y.
CASES={
  'A':('LA5014_343.40.png',[49,-3,0,389,421,263],
       [(421,263),(567,457),(899,255),(976,452),(30,462)],
       [(369,183),(707,167),(212,310)]),
  'B':('LA5015_096.40.png',[57,-3,0,432,535,272],
       [(535,273),(710,505),(1080,292),(1170,508),(0,503)],
       [(466,196),(863,189),(288,348)]),
  'C':('Tribune-2026_08.28.png',[15,1,0,508,518,370],
       [(515,366),(733,629),(683,384),(870,638),(323,620)],
       [(319,256),(460,242),(47,434)])}


def basis(x):
    az, el, roll = np.deg2rad(x[:3])
    c,s=np.cos,np.sin
    eye=np.array([c(az)*c(el),s(az)*c(el),s(el)])
    u=np.array([-s(az),c(az),0])
    v=np.cross(eye,u)
    return np.array([u*c(roll)+v*s(roll),v*c(roll)-u*s(roll),eye])


def project(x,points):
    xy=(np.asarray(points)-ANCHOR[0])@basis(x)[:2].T
    return xy*[x[3],-x[3]]+x[4:6]


def fit(case,weights=WTS):
    _,initial,aim,_=CASES[case]
    def residual(x):
        return ((project(x,ANCHOR)-aim)*weights[:,None]).ravel()
    x=np.array(initial,dtype=float)
    for _ in range(20):
        d=np.eye(6)*1e-4
        jac=np.stack([(residual(x+h)-residual(x-h))/2e-4 for h in d],axis=1)
        x-=np.linalg.lstsq(jac,residual(x),rcond=None)[0]
    return x


def turn(pts,angle,centre=A['centre'],axis=A['axis']):
    n=axis/np.linalg.norm(axis)
    p=pts-centre
    a=np.deg2rad(angle)
    return centre + p*np.cos(a) + np.cross(n,p)*np.sin(a) + (p@n)[:,None]*n*(1-np.cos(a))


def rail(x,ang,centre=A['centre'],axis=A['axis']):
    # Same rail, approximate centres at the two extreme longitudinal stations.
    ends=np.array([[3.502,.414,2.363],[2.209,.411,2.461]])
    corners=project(x,turn(ends,ang,centre,axis))
    arch=project(x,turn(A['CanopyArch'],ang,centre,axis))
    return np.vstack((corners,arch[arch[:,0].argmin()]))


def inspect(x,case,ang,origin=A['centre'],axis=A['axis']):
    q=rail(x,ang,origin,axis)
    return (q-CASES[case][3]).round(1)


if __name__=='__main__':
    for case in CASES:
        x=fit(case)
        print(case,'camera',x.round(1),'fixed residuals',(project(x,ANCHOR)-CASES[case][2]).round().astype(int).tolist())
        for deg in [65,75,81,90,100,110,115]:
            d=inspect(x,case,deg)
            print(deg, d.astype(int).tolist())
