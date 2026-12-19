"""Use the outer columns of round keys to estimate three cameras.
Check the small window centres and the span of the light keys separately.
Pixel picks are approximate. The real lens centre and distortion are unknown.
"""
from math import sin,cos,pi
import numpy as np
# Positions in full frames. For each principal display, approximate first
# and last round key on each side. Some are partly covered. The short data
# group for LIMA only uses the right panel. Four points per side determine
# the pose along with the central key in each horizontal row.
# Check the two outboard windows separately. All sizes below are pixels.
references={
    'front':('Frontlines-03m28s6.png',(1280,720),
        [(350,392),(558,382),(350,494),(564,485),(454,336),(459,548),
         (844,355),(1033,332),(858,454),(1051,425),(930,295),(963,500)],
        [(312,357),(310,447),(1053,293),(1070,375)],
        [2.958,.055,2.462,.01,-.03,-.093,682.]),
    'lima':('LIMA-03m18s.png',(1920,1080),
        [(895,947),(1042,954),(892,1014),(1039,1022),(970,912),(964,1054)],
        [(1080,921),(1079,985)],
        [2.69,-.155,2.83,-.01,-.058,.0166,895.]),
    'empty':('DDR-2019-cockpit.jpg',(853,1280),
        [(162,452),(313,458),(164,526),(309,522),(238,414),(236,551),
         (504,475),(650,492),(490,540),(634,554),(587,445),(560,576)],
        [(123,412),(127,477),(685,462),(670,522)],
        [2.59,.02,2.92,-.02,-.536,.08,860.])
}
crops={'port':('front',(201,266,416,364)),'star':('front',(762,266,416,364)),
       'lima':('lima',(758,744,384,336)),'vacantL':('empty',(53,328,328,287)),
       'vacantR':('empty',(420,348,328,287))}
def panel(u,v,d):
    a=11*pi/180
    return (3.422+v*sin(a)-d*cos(a),-u,2.38+v*cos(a)+d*sin(a))
def marks(sg):
    x=sg*.151
    p=[panel(x+j*.0662,-.025+k*.036975,.03135)
        for k in (1,-1) for j in (-1,1)]
    return p+[panel(x,-.025+k*.0662,.0317) for k in (1,-1)]
def windows(sg):
    return [panel(sg*.2407,-.009+k*.0266,.0212) for k in (1,-1)]
def frame(q):
    x,y,z,yaw,pitch,roll,f=q
    right=np.array([sin(yaw),-cos(yaw),0.])
    axis=np.array([cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)])
    up=np.cross(right,axis)
    return np.array([cos(roll)*right+sin(roll)*up,-sin(roll)*right+cos(roll)*up,-axis]).T
def project(q,pts,half):
    p=(np.asarray(pts)-q[:3])@frame(q)
    assert np.max(p[:,2])<-.011
    return p[:,:2]/(-p[:,2:])*[q[6],-q[6]]+half
def solve(k):
    name,size,keys,outer,q0=references[k]
    sides=[1] if k=='lima'else[-1,1]
    pts=np.array([p for sg in sides for p in marks(sg)])
    check=np.array([p for sg in sides for p in windows(sg)])
    centre=np.asarray(size)*.5
    xy=np.array(keys,float)
    initial=np.array(q0)
    step=np.array([.067,.09,.063,.22,.2,.079,105.])
    if k=='empty':step=np.array([.14,.131,.173,.19,.27,.084,151.])
    weights=np.ones(len(pts))
    if k=='front':weights[[3,6,8]]=.48 # grip and centre display obscure parts
    if k=='empty':weights[[6,8]]=.4
    if k=='lima':weights[[0,2]]=.67
    def loss(t):
        q=initial+step*t
        return np.r_[((project(q,pts,centre)-xy)*weights[:,None]/5.).ravel(),t]
    t=np.zeros(7)
    for _ in range(32):
        e=loss(t)
        jac=np.stack([(loss(t+d)-e)*1e5 for d in np.eye(7)*1.e-5],axis=1)
        t-=.7*np.linalg.lstsq(jac,e,rcond=None)[0]
    q=initial+t*step
    p=project(q,pts,centre)
    h=project(q,check,centre)
    return q,dict(original_frame=size,photo=keys,model=p.round(1).tolist(),weights=weights.tolist(),
        sides=sides,per_side=['first left','first right','last left','last right','middle upper','middle lower'],
        distance_px=np.linalg.norm(p-xy,axis=1).round(1).tolist(),
        holdout_photo=outer,holdout_r33=h.round(1).tolist(),holdout_error_px=np.linalg.norm(h-outer,axis=1).round(1).tolist(),
        starting_guess=q0,regularisation=step.tolist(),eye_angles_focal=q.tolist(),
        limit='Estimated key centres used. Small window centres withheld. Unknown distortion, crop and lens centre. All coordinates in full photo pixels. Model positions from the authored screen layout.')
if __name__=='__main__':
    for k in references:
        q,m=solve(k)
        print(k,q.round(4),m['distance_px'],m['holdout_r33'],m['holdout_error_px'])
        print(m['model'])
