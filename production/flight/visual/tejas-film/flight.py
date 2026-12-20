"""Travelling cameras and a rigid parent for presentation. All paths are artistic.
The aircraft's own root still carries compression. The floor stays at world z=0.
"""
from math import radians,sin,cos,pi,sqrt,exp
from mathutils import Euler,Vector as V,Quaternion
from cut import ease,ramp,mix,FPS
from light import aim

def track(shot,frame,z):
    name=shot.name
    u=shot.position(frame)
    k=ease(u,.44)
    t=(frame-shot.start)/FPS
    wheel=None
    spin=Quaternion()
    offset=V((0,0,0))
    def pose(x=0.,h=0.,pitch=0.,bank=0.,yaw=0.,hinge=False,y=0.):
        nonlocal spin,offset
        spin=Euler(tuple(radians(a) for a in (bank,-pitch,yaw)),'XYZ').to_quaternion()
        offset=V((x,y,h))
        if hinge:
            p=V((-1.54,0,.3475))
            offset+=p-spin@p

    def local(target):
        return offset+spin@(V(target)+V((0,0,z)))

    def view(p,t,lens,stop,roll=0.,bias=0.,focus=None):
        p,t=V(p),V(t)
        focus_at=V(focus) if focus is not None else t
        return offset,spin,p,aim(p,t,roll),lens,(focus_at-p).length+bias,stop,wheel

    def orbit(t,vec,width,lens,stop=5.,roll=0.,bias=0.,follow=0.,focus=None):
        target=local(t)
        ray=V(vec)
        if follow:
            ray=Quaternion().slerp(spin,follow)@ray
        p=target+ray.normalized()*(lens*width/36)
        return view(p,target,lens,stop,roll,bias,local(focus) if focus is not None else None)

    if name=='canopy':
        zt=2.672-.372*ramp(.08,.92,u)
        return orbit((2.692+.683*k,.03,zt),(-.327+1.121*k,1.,-.078+.04*k),
                     5.423+2.695*k,75.,2.27,1.3-1.46*k,focus=(2.89,.205,2.61))
    if name=='pair':
        # The hub roll on this view is the original film curve.
        x=2.041*max(u,0)**1.766
        pose(x=x)
        return orbit((1.99+.33*k,0.,1.129-.26*k),(1.,.371-.741*k,-.070-.008*k),
                     5.64-1.739*k,51.,3.62,-.68+.76*k,focus=(2.74,0,.846))
    if name=='jetpipe':
        x=-58.+10.*t+1.61*t*t
        pose(x=x)
        wheel=x+58.
        return orbit((-5.927+.46*k,-.01,2.001+.096*k),
                     (-1.,-.811+.762*k,.084+.128*k),3.002+1.764*k,79.,3.45,-1.1+2.4*k,focus=(-6.14,-.169,2.025))
    if name=='rotate':
        x=-76.+21.75*t+1.281*t*t
        lift=max(0.,u-.528)
        h=28.32*lift*lift
        pitch=10.62*ramp(.124,.673,u)+1.46*ramp(.673,1.,u)
        pose(x,h,pitch,hinge=True)
        wheel=x+76.-max(0.,t-2.6)**2*4.92
        return orbit((.37+.638*(1.-k),0,1.989+.23*k),(.515-1.014*k,-1.,-.017-.012*k-.089*ramp(.618,1.,u)),
                     17.82-1.32*sin(pi*u)+.761*k,68.,3.45,-.31+1.32*k)
    if name=='short':
        h=4.84*(1.-u)+.62
        pose(-114.+t*27.,h,6.7+1.61*k,hinge=True)
        targ=local((-.374,0.,1.912))
        p=V((57.,-31.2,2.084))
        return view(p,targ,273.-56.*k,5.36,.42)
    if name=='settle':
        x=-11.+27.064*t-1.017*t*t
        a=11./29.
        h=.62*max(0.,a-u)/a
        pitch=8.31*(1.-ramp(a+.052,1.,u))
        pose(x,h,pitch,hinge=True)
        v=t-(shot.count-1)*a/FPS
        wheel=26.27*max(0.,v)-1.015*max(0.,v)**2
        return orbit((-1.73+.85*k,-.672,0.908+.183*k-.21*h),(-.413+.684*k,-1.,-.033),
                     5.491+.552*k,91.,3.41,.2-.523*k,focus=(-1.54,-1.35,.694))
    if name=='brakes':
        pose(13.+19.54*t-1.083*t*t,0,1.12*(1.-ramp(.0,.23,u)),hinge=True)
        wheel=40.+19.54*t-1.083*t*t
        return orbit((-4.611-.243*k,.216,2.334+.081*k),
                     (-.241-1.044*k,1.,.314+.123*k),2.916+1.166*k,78.,4.7,-1.4+1.798*k,
                     focus=(-4.567,.929,2.441))
    if name=='coast':
        x=70.+11.54*t-.922*t*t
        pose(x=x)
        wheel=x-5.
        return orbit((-3.018+1.68*k,.041,2.298-.127*k),(-1.,.492-.644*k,.213-.063*k),
                     12.79+1.97*k,66.,5.4,.631-.66*k,bias=-1.2)
    if name=='home':
        pose(117.,0.)
        return orbit((-3.891-.374*k,.08,2.454+.166*k),(.829+.361*k,-1.,-.073-.012*k),
                     26.9+.161*k,40.,1.96,.03,focus=(1.8,-.115,2.344))
    return sky_track(name,u,k,t,pose,orbit,local,view)

def sky_track(name,u,k,t,pose,orbit,local,view):
    if name=='fold':
        pose(-127.+57*t,1141.+53.*t,12.11-4.34*k,-1.8+11.*k,y=340.)
        return orbit((.636-.421*k,0.,1.017+1.114*k),(.216+.431*k,-1.,-.268-.342*k),
                     10.49+7.64*ramp(.201,1.103,u),59.,5.27,4.67-.64*k)
    if name=='pass':
        # Panning from a fixed eye with a little lead and a late catch-up.
        x=-72.+149.*u
        pose(x,1551.+10.37*u,4.11+3.92*k,10.6+29.1*ramp(.31,.81,u))
        target=local((1.146-2.352*u,0.,1.917+.323*k))
        target.x+=.97*sin(2*pi*(u+.02))
        target.z+=.24*sin(2*pi*u)
        return view((0.,-23.73,1548.6),target,47.5,5.3,2.48-6.33*k)
    if name=='edges':
        pose(76.*t,1528.+5.1*t,5.2-1.3*k,20.81+9.82*k,-7.21*k,y=-120.-.73*t*t)
        return orbit((-4.53+.249*k,-2.407+2.58*k,1.837+.85*k),(-1.,-.216+.37*k,.091+.243*k),
                     4.92+9.122*k,58.,5.4,-12.57-4.771*k,follow=.94)
    if name=='delta':
        pose(292.+79.*t,1547.+4.19*t,3.9+3.5*k,31.+23.4*sin(pi*k)-4.93*k,-6.81-12.11*k,
             y=-142.-9.2*t-1.67*t*t)
        return orbit((-.482+.486*k,-.923+1.406*k,1.897),(-.543+1.121*k,-1.,.422+.184*sin(pi*k)),
                     23.681+1.18*sin(pi*k)-1.492*k,56.15,6.6,.67+5.681*k)
    if name=='extend':
        pose(541.+61.*t,1117.-21.8*t,3.91+2.36*k,6.18-8.91*k,2.539,y=0.)
        return orbit((.116+.028*k,0,2.433-.821*k),(-.497+1.137*k,1.,-.537+.316*k),
                     17.38-1.594*k,65.71,5.33,-2.97+3.871*k)
    raise ValueError(name)
