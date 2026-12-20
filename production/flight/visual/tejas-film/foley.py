"""Picture-specific sound design. This is a composite, not a Tejas field recording."""
import numpy as np
from audio import HZ,TAU,bus,clock,put,db,decode,room,noise,colour,envelope,automation,gain_ref

def effects():
    rng=np.random.default_rng(24097)
    fx,close=bus(),bus()

    def source(track,at,offset,seconds,level,fade,tail,lo,hi,panner=None):
        a=decode('sound/%s.mp3'%track,offset,seconds)
        a=colour(a,lo,hi)
        t=clock(len(a)/HZ)
        a*=envelope(t,fade,tail)[:,None]
        if panner:
            pan=automation(t,panner)
            a[:,0]*=np.sqrt(1.-pan)
            a[:,1]*=np.sqrt(1.+pan)
        put(fx,at,a,level)

    def air(at,dur,level,lo,hi,rise,fall,tilt=-.42,pan=0.,dest=fx):
        t=clock(dur)
        ease=envelope(t,rise,fall)
        bed=noise(rng,len(t),lo,hi,tilt)
        side=noise(rng,len(t),lo,hi,tilt)
        rnd=automation(t,[(i*.161,rng.uniform(.73,1.01)) for i in range(int(dur/.161)+2)])
        pair=np.stack([bed*.94+side*.3,bed*.94-side*.3],1)
        put(dest,at,pair*(ease*rnd)[:,None],level,pan)

    def click(at,size=1.,level=-28.,pan=0.,dest=close):
        # Short mechanical impacts with a lower resonant body and an offset return.
        for delay,m,power in [(0.,1.,0.),(.029*size,1.41,-6.5)]:
            t=clock(.112*size)
            x=t/(size*m)
            dry=noise(rng,len(t),363./size,8223./size)
            a=1.13*dry*np.exp(-493.*x)
            for freq,amp,decay in [(357.,1.06,128.),(849.,.63,179.),(2443.,.245,133.),(3555.,.26,235.)]:
                a+=np.sin(TAU*freq*x)*amp*np.exp(-decay*x)
            put(dest,at+delay,a*envelope(t,.00035,.012),level+power,pan)

    def servo(at,dur,level,start,end,pan):
        t=clock(dur)
        e=envelope(t,.172,.246)
        freq=np.linspace(start,end,len(t))*(.53+.47*e+.006*np.sin(TAU*7.*t))
        u=np.cumsum(freq*(TAU/HZ),dtype='d')
        a=.66*np.cos(u)+.29*np.sin(2.01*u)+.163*np.sin(5.*u)+noise(rng,len(t),270,3170)*.685
        put(close,at,a*e,level,pan)
        air(at+.021,dur,level-5.,910.,8110.,.079,.17,pan=-pan,dest=close)

    def pressure(at,level,base=55.,pan=0.,length=.432):
        t=clock(length)
        a=noise(rng,len(t),46.,586.)*np.exp(-24*t)
        a+=np.sin(TAU*(base*t+1.016*(1.-np.exp(-58*t))))*np.exp(-14.*t)
        put(close,at,a*envelope(t,.002,.073),level,pan)

    def whistle(at,dur,level,points):
        t=clock(dur)
        hz=automation(t,points)*(1.+.0007*np.sin(t*9.))
        p=np.cumsum(TAU*hz/HZ,dtype='d')
        a=.77*np.sin(p)+.47*np.sin(2.0021*p)+.36*np.sin(3.91*p)+.14*np.sin(7.421*p)
        put(fx,at,a*envelope(t,.66,.97),level)

    # Inside. A soft air bed and relay returns leave space for the first notes.
    air(.008,15.37,-44,57,374,.74,.5)
    air(.31,14.91,-51,721,5290,.83,.31)
    whistle(.36,14.97,-51,[(0.,133.),(1.6,280.),(3.47,293.),(14.97,294.)])
    source(491407,1.04,.18,14.53,-22.,3.2,1.24,70.,3640.)
    for at,size,level,pan in [(.51,.895,-26,-.22),(1.21,.731,-33,.2),(2.22,1.23,-27,.1),
                               (4.258,1.,-25,.27),(5.302,.93,-30,.31),(6.245,.742,-33,-.28)]:
        click(at,size,level,pan)
    for at,hz in [(2.39,879.),(2.509,1174.66),(4.356,659.26)]:
        t=clock(.159)
        a=(np.sin(TAU*hz*t)+.128*np.sin(TAU*2.*hz*t))*np.exp(-4.9*t)
        put(close,at,a*envelope(t,.008,.071),-39.,.1)
    air(9.28,1.42,-39,62,1247,.704,.72,pan=-.14)
    air(13.1,2.97,-35,64,2190,1.98,1.13)

    # Outside canopy. A little whine continues as the dolly crosses the nosewheel.
    source(343746,14.37,72.12,11.47,1.,.851,3.11,62.,6450.,[(0.,-.21),(4.,.2),(8.,0.)])
    source(491407,14.23,7.27,8.90,-16.2,.86,1.204,217.,9360.)
    air(14.49,9.73,-38.,64.,3340.,.63,1.58)
    whistle(14.38,11.8,-42.,[(0.,278.),(4.,326.),(7.56,392.),(10.,612.)])
    servo(15.177,3.86,-37,312,241,-.22)
    click(15.179,1.7,-30.,-.11)
    click(19.018,2.04,-23.,.12)
    pressure(19.032,-22.,84.,.08)
    click(19.16,1.35,-27.,.22)
    air(19.251,4.23,-35.,126.,1180.,1.65,1.31)
    for i in range(5):
        pressure(20.493+.446*i-.021*i*i,-41+i*1.46,92.,-.123)
    # Takeoff gain builds to the rotation shot, then drops as the camera climbs.
    source(343746,16.87,6.58,19.31,-8.15,6.2,6.13,57.,11270.,
           [(0.,-.23),(7.,.041),(9.,-.23),(13.,.29),(19.,.28)])
    air(21.119,9.73,-25.8,41,317,2.36,2.98,-.74)
    air(22.142,4.14,-30.18,242,8280.,1.75,1.95,-.31)
    air(23.702,6.22,-30.9,342,2970,1.31,1.83)
    air(24.217,2.99,-28,44.,740.,.681,1.87)
    pressure(22.504,-16.1,57.,0.)
    whistle(21.043,6.48,-36.,[(0.,313.),(1.3,352.),(3.36,613.),(5.9,425.)])
    air(26.976,4.02,-29.5,232.,7220.,1.37,2.421,pan=.29)

    # Fold and pass. The source crossover is at about 6.85 s in air show flyby.
    air(29.489,5.84,-30.3,81.,2170.,.64,1.86)
    servo(30.41,3.66,-39.,282.,196.,-.1)
    for a,p in [(30.36,.34),(33.16,.21),(34.55,-.32),(34.766,.23)]:
        click(a,2.76,-27.,p)
        pressure(a+.026,-27.,91.,p)
    source(40625,30.044,0.,15.61,-4.0,5.73,5.3,42.,13140.,
           [(0.,-.43),(6.43,-.51),(7.38,.463),(10.,.33),(15.,0.)])
    air(36.139,2.23,-23.,61.,721.,.811,1.412,-.38,pan=.162)
    air(36.677,1.70,-33.,285.,9330.,.286,1.39,-.27,pan=.297)
    air(38.26,5.92,-32.7,92.,2360.,.87,1.76,pan=-.251)
    source(343746,39.416,47.34,13.26,-9.41,2.71,3.28,49.,9170.)
    air(40.745,8.92,-38.,291.,5840.,1.28,3.17,pan=.162)
    air(45.49,7.94,-30.8,62.,3176.,1.864,2.17,-.56)
    servo(47.717,3.76,-39.,214.,178.,.231)
    for a,p in [(47.907,.22),(50.917,-.32),(51.67,.31),(51.81,-.26)]:
        click(a,2.33,-29.,p)
        pressure(a+.006,-28.,71.,p)

    # Short final, spin-up chirp, long roll and upper airbrakes.
    source(343746,49.726,1.61,11.403,-8.51,2.62,2.23,72.,8210.,
           [(0.,-.15),(6.,-.27),(8.1,.19),(12.,.3)])
    air(54.387,6.52,-29.,183.,3291.,2.651,2.114)
    air(56.152,9.20,-24.7,42.,283.,1.21,3.26,-.64)
    for at,pan,level in [(57.186,.22,-15.72),(57.233,-.36,-19.31)]:
        pressure(at,level,63.,pan)
        click(at+.011,3.72,level-6.,pan)
        t=clock(.416)
        freq=automation(t,[(0.,688.),(.051,1380.),(.179,1099.),(.419,686.)])
        u=np.cumsum(freq*(TAU/HZ),dtype='d')
        n=noise(rng,len(t),970,4381)
        chirp=.78*np.sin(u+.59*np.sin(t*166))+.221*np.sin(u*2.02)+n*.38
        put(close,at+.004,chirp*envelope(t,.043,.283),level-10.9,pan)
    air(57.189,7.911,-29.,164.,3244.,.026,3.763,-.52)
    for j in range(17):
        pressure(57.25+.298*j+.009*j*j,-37.-.42*j,67.,(-1)**j*.306)
    click(59.018,2.68,-24.,-.276)
    servo(59.038,1.869,-34.,147.,192.,.172)
    air(58.996,4.859,-29.65,171.,5260.,1.764,1.822)
    pressure(60.97,-23.72,97.,-.12)
    source(343746,58.962,55.28,10.89,-6.2,2.64,4.35,54.,7760.)
    servo(62.817,1.89,-39.,191.,128.,-.165)
    click(64.817,2.32,-27.21,.16)
    air(64.14,5.766,-39.,98.,2573.,1.043,1.18)
    servo(65.956,2.83,-45.,168.,256.,.29)
    fx+=close+.129*room(close,rng,seconds=.691,delay=.009,low=123,top=5520)
    return colour(fx,28,16560)

if __name__=='__main__':
    from audio import save
    save('effects.wav',effects())
