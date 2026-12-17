"""Same weak-perspective projection for old and new artwork. All picks are by eye.
The fit rotates, translates and uniformly scales a projected render. It never
stretches or alters a photograph. Image residuals describe a camera study.
"""
from math import atan2,sin,cos,pi
import numpy as np
# Keys are stable landmarks of the P5 parent. X longitudinal, Y to port.
landmarks=dict(nose=(6.60,0,1.73),rim=(-6.58,0,2.02),cap=(-5.79,0,4.4),
    rear=(-6.50,0,2.69),noseBreak=(4.82,0,1.88),bend=(5.182,-.38,2.82),
    blade=(-1.07,0,2.91),glass=(2.834,0,2.98),toe=(4.7,0,2.29),
    brow=(3.555,0,2.838),back=(2.20,0,2.849),serial=(-5.12,0,3.49),
    rmark=(3.115,-.58,2.058),lmark=(3.115,.58,2.058),noseBase=(2.73,0,.086),
    nearTyre=(-1.54,-1.353,.086),farTyre=(-1.54,1.353,.086),
    capR=(-4.42,-4.10,1.98),capL=(-4.42,4.10,1.98),
    aftSill=(2.21,-.41,2.46),fwdSill=(3.54,-.43,2.336),
    sideStripe=(3.675,-.536,1.758),aftStripe=(-5.275,-.53,2.311),
    collar=(-5.785,0,2.02),crest=(-3.74,-.154,2.635),
    tailFlash=(-5.01,-.09,3.165),ridge=(-3.23,0,2.81))
# Photo grid width, horizontal & vertical angle estimates, landmarks, optional crop.
# Horizontal angle is measured from the starboard side towards the nose.
picks={
 'v01':(1030,-7,-1,dict(nose=(1033,401),rim=(60,386),cap=(115,169),glass=(746,303),rmark=(779,377),blade=(448,304)),(0,96,1030,482)),
 'v02':(1030,169,-2,dict(nose=(108,411),rim=(675,426),cap=(650,306),glass=(280,362),lmark=(276,407),blade=(460,372)),(74,260,706,510)),
 'v03':(1030,173,60,dict(nose=(84,397),rim=(907,378),cap=(897,287),glass=(341,343),capR=(697,205),lmark=(328,411)),(25,153,981,579)),
 'v04':(1030,-27,-53,dict(nose=(925,317),rim=(360,381),cap=(305,310),capR=(507,176),capL=(430,552)),(238,134,981,578)),
 'v05':(1030,85,-1,dict(nose=(630,305),glass=(575,63),noseBase=(564,556),nearTyre=(312,545),farTyre=(705,547),rmark=(487,252)),(0,0,1030,579)),
 'v06':(1030,72,-1,dict(nose=(876,300),glass=(676,65),noseBase=(684,567),nearTyre=(320,567),rmark=(616,252),bend=(706,91)),(0,0,1030,579)),
 'v07':(1010,21,2,dict(glass=(380,146),rmark=(381,345),brow=(492,171),aftSill=(216,246),sideStripe=(511,432),bend=(754,174)),(0,69,963,499)),
 'v08':(1010,-7,4,dict(glass=(731,107),aftSill=(596,210),back=(571,132),fwdSill=(823,261),rmark=(806,304),sideStripe=(937,396)),(138,50,1010,464)),
 'v09':(1010,-22,0,dict(rim=(194,309),rear=(208,181),collar=(347,303),crest=(684,158),ridge=(814,112),tailFlash=(471,57)),(70,0,995,485)),
 'v10':(1010,-35,0,dict(rim=(73,297),rear=(88,177),aftStripe=(301,315),tailFlash=(316,61),blade=(713,102),ridge=(485,117)),(0,8,809,463)),
 'event':(1280,-25,15,dict(nose=(1110,422),rim=(157,517),cap=(205,283),capR=(510,571),glass=(846,358),rmark=(883,434),blade=(547,387)),(89,229,1180,647)),
 'opposite':(1050,137,4,dict(nose=(150,419),rear=(749,362),cap=(728,226),glass=(386,311),lmark=(405,389),capL=(905,406),noseBase=(391,527)),(74,169,980,555))
}
def fit(key):
    width,yaw,elevation,locs,crop=picks[key]
    pts=np.asarray([landmarks[k]for k in locs]);pixels=np.asarray(list(locs.values()),float)
    # Constrain the view to the observed side and the plausible camera band.
    def solve(a,e):
        v=np.radians([a,e]);s,b=np.sin(v);c,d=np.cos(v)
        right=np.array([c,s,0.])
        up=np.array([-s*b,c*b,d])
        basis=np.stack((right,-up))
        v=pts@basis.T
        p=v-v.mean(axis=0)
        q=pixels-pixels.mean(axis=0)
        den=(p*p).sum()
        r=(p*q).sum()/den
        t=(p[:,0]@q[:,1]-p[:,1]@q[:,0])/den
        scale=np.hypot(r,t)
        matrix=np.array([[r,-t],[t,r]])@basis
        shift=pixels.mean(axis=0)-matrix@pts.mean(axis=0)
        delta=pts@matrix.T+shift-pixels
        err=np.mean(np.sum(delta**2,axis=1))
        # Foreshortening cannot recover the exact lens. Keep near-side views
        # and distant shots within a small band of the visual estimate.
        penalty=(((yaw-a)*.68)**2+((elevation-e)*1.3)**2)*(.65 if key in ('v04','v03','event','opposite') else 1)
        return err+penalty,(matrix,shift,scale,delta)
    a,e=yaw,elevation
    for step,radius in [(1,9),(.1,10)]:
        _,a,e,val=min((loss,m,n,sol)for i in range(-radius,radius+1)for j in range(-radius,radius+1)
            for m,n in [(a+step*i,e+step*j)] for loss,sol in [solve(m,n)])
    matrix,shift,scale,delta=val
    r,u=matrix[0]/scale,-matrix[1]/scale
    x0,y0,x1,y1=crop
    middle=(np.array([x1+x0,y1+y0])*.5-shift)/scale
    target=r*middle[0]-u*middle[1]
    return dict(pixel_grid_width=width,crop=crop,scale=float(scale),direction=np.cross(r,u).tolist(),
        right=r.tolist(),up=u.tolist(),target=target.tolist(),span=float((x1-x0)/scale),
        picks=locs,errors={k:np.round(d,1).tolist() for k,d in zip(locs,delta)})
if __name__=='__main__':
    for key in picks:
        a=fit(key);print(key,round(a['scale'],2),np.round(a['direction'],3),a['errors'])
