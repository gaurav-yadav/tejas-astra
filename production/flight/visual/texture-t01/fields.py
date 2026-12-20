"""Original numerical masks for T01, in bottom-origin Blender UV space.
All coordinates below refer to the art and its existing UV projections. They
describe the treatment of this mesh, not dimensions of an aircraft.
"""
import numpy as np
import bpy

def unit(a):
    return np.clip(a, 0, 1)
def fade(a):
    t = unit(a)
    return t*t*(3-2*t)
def bell(x):
    return np.exp(-x*x)
def grid(w,h):
    return (np.arange(w,dtype='f')[None,:]+.5)/w,(np.arange(h,dtype='f')[:,None]+.5)/h

def field(seed,w,h):
    # Coherent noise with independent length and width, centred on 0.
    rng=np.random.default_rng(seed)
    def noise(cols,rows):
        u,v=grid(w,h)
        x,y=u*cols,v*rows
        i,j=x.astype('i'),y.astype('i')
        tx,ty=fade(x-i),fade(y-j)
        p=rng.standard_normal((rows+1,cols+1),dtype='f')
        a=p[:,i.ravel()]*(1-tx)+p[:,i.ravel()+1]*tx
        return (a[j.ravel(),:]*(1-ty)+a[j.ravel()+1,:]*ty).astype('f')
    return rng,noise

def pack(label,values):
    name='TJ • T01 • '+label
    assert name not in bpy.data.images
    h,w=values[0].shape
    data=np.ones((h,w,4),dtype='f')
    for i,channel in enumerate(values):
        assert np.isfinite(channel).all()
        data[:,:,i]=unit(channel)
    image=bpy.data.images.new(name,width=w,height=h,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(data.ravel())
    image.update()
    image.filepath_raw='//paint/T01-'+label.replace(' ','-')+'.png'
    image.file_format='PNG'
    image.pack()
    assert image.packed_file
    return image

def keypad():
    """R fingertip polish, G broken lip, B traces at the outer seat of each key."""
    n=1024
    rng,noise=field(54,n,n)
    u,v=grid(n,n)
    grain=noise(441,439)
    scuff=.54*noise(96,91)+.31*noise(227,310)+.18*grain
    rubbed=np.zeros((n,n),'f')
    edge=np.zeros_like(rubbed)
    seat=np.zeros_like(rubbed)
    mesh=bpy.data.objects['SM_TJ_In_KeypadButtons'].data
    uv=mesh.uv_layers['UV_V04_Labels'].data
    found=0
    for f in mesh.polygons:
        poly=np.array([uv[i].uv for i in f.loop_indices])
        if poly.min()<0: continue
        found+=1
        mid=poly.mean(0)
        zone=np.s_[max(0,int(mid[1]*n)-57):int(mid[1]*n)+57,
                   max(0,int(mid[0]*n)-57):int(mid[0]*n)+57]
        x,y=u[:,zone[1]],v[zone[0],:]
        # Intersect half-spaces of each real cap polygon, including the four arrows.
        inside=np.full((len(y),x.size),1.,'f')
        for a,b in zip(poly,np.roll(poly,1,axis=0)):
            normal=(b-a)[::-1]*[-1,1]
            normal*=np.sign((mid-a)@normal)/np.linalg.norm(normal)
            np.minimum(inside,(x-a[0])*normal[0]+(y-a[1])*normal[1],out=inside)
        dx,dy=mid+rng.uniform(-.008,.008,2)
        thumb=bell((x-dx)/rng.uniform(.021,.034))*bell((y-dy)/rng.uniform(.021,.030))
        g=scuff[zone]
        hot=unit(thumb*(.97+.19*g)*rng.uniform(.54,1.10)+.075*g)
        # Wear is concentrated on a fraction of a rim. Both orientation
        # and use differ from button to button, even within a single key row.
        theta=rng.uniform(-np.pi,np.pi)
        reach=((x-mid[0])*np.sin(theta)+(y-mid[1])*np.cos(theta))/.035
        patch=unit(.52+.71*reach+.22*g)*rng.uniform(.17,1.28)
        lip=bell((inside-.0018-.0006*g)/.00235)*unit(.48+.79*g)*patch
        # Small diffuse outer contact marks, briefer at the cleaner corners.
        rim=bell((inside+.0042)/.0061)*unit(.65+.55*g)*rng.uniform(.55,1.26)
        np.maximum(rubbed[zone],hot*fade((inside+.002)/.004),out=rubbed[zone])
        np.maximum(edge[zone],lip,out=edge[zone])
        np.maximum(seat[zone],rim,out=seat[zone])
    assert found==38
    # Faint, interrupted marks at the existing screen aperture and lower lip.
    for ylo,yhi,xlo,xhi in [(.364,.809,.354,.839),(.176,.938,.015,.98)]:
        d=np.maximum(np.maximum(u-xhi,xlo-u),np.maximum(v-yhi,ylo-v))
        seat+=bell((d-.0018)/.0053)*unit(.42+.82*scuff)
    return pack('Key contacts',(rubbed,edge,seat))

def surrounds():
    """Shared bezel face UV. R seats, G broken edge finish, B button touch."""
    n=1024
    rng,noise=field(8242,n,n)
    u,v=grid(n,n)
    x,y=abs(u-.5),abs(v-.5)
    q=.65*noise(110,133)+.41*noise(384,377)+.23*noise(18,15)
    seats=np.zeros((n,n),'f')
    tops=np.zeros_like(seats)
    for i in range(5):
        xx=u-.5-(i-2)*.14
        yy=y-.461
        dd=np.maximum(abs(xx)-.029,abs(yy)-.024)
        seats+=bell((dd-.001)/.011)
        tops+=bell(xx/.024)*bell(yy/.021)
    for i in range(4):
        xx=x-.456
        yy=v-.5-(i-1.5)*.17
        dd=np.hypot(xx,yy)
        seats+=bell((dd-.027)/.012)
        tops+=bell(dd/.023)
    a=np.maximum(x,y)
    at_edge=bell((a-.492+.00093*q)/.0037)+.74*bell((a-.401-.001*q)/.0036)
    # Brief scuffs on handled corners, sparse along the undisturbed straights.
    for _ in range(76):
        vertical=rng.random()>.5
        s,t=(u,v) if vertical else (v,u)
        px=rng.choice((.009,.098,.902,.991))+rng.normal(0,.0025)
        py=rng.uniform(.033,.966)
        rise=rng.uniform(-.28,.28)
        at_edge+=bell((s-px+rise*(t-py))/.00096)*bell((t-py)/rng.uniform(.004,.028))*rng.uniform(.3,1.)
    return pack('Bezel contact',(seats*unit(.77+.27*q),at_edge*unit(.29+.82*q),tops*unit(.86+.13*q)))

def petals():
    """R lengthwise value, G changing gloss and B edge oxide. One turn wraps
    twenty separate petal patterns, including the quieter inboard ends."""
    w,h=640,2560
    x,t=grid(w,h)
    rng,noise=field(414,w,h)
    fine=noise(32,1630)
    strand=.47*noise(3,480)+.29*noise(10,802)+.24*fine
    shade=.44*noise(4,60)+.36*noise(12,184)+.20*noise(42,662)
    # A single continuous drawing around the elliptical rim. A small variation
    # in every petal keeps the inherited two-cell line plate from repeating.
    k=(t*20).astype(int)
    a=t*20-k-.5
    turn=abs(a)
    def per(lo,hi):
        return rng.uniform(lo,hi,(20,1)).astype('f')[k[:,0]]
    tail=fade((.337+per(-.082,.07)-x+.035*shade+.039*strand)/.28)
    side=bell((.484-turn)/.063)
    edge=bell((.493-turn)/.019)
    dull=bell((x-.686)/.14)*unit(.47+.55*shade)
    roots=bell((x-.731)/.038)
    strip=bell((a-per(-.33,.33))/.15)*per(-.09,.078)
    patch=.6*noise(9,76)+.4*noise(21,181)
    bristle=strand*per(.35,1.14)*unit(.55+.68*patch+.36*shade)
    body=.566+per(-.083,.105)+.054*shade+.057*bristle+.046*patch+.8*strip
    body-=.202*tail+.169*side+.095*edge+.073*dull
    # Intermittent rubbed stripes run along, never across, the panel.
    polish=bell((turn-.337)/.046)*unit(.57+.4*shade)
    body+=.078*polish+.038*roots
    rough=.43+.089*shade-.061*bristle+.055*patch+.156*tail-.186*polish+.136*side
    deposit=.58*tail+.16*shade+.08*bristle+.42*dull+.23*side
    return pack('Petal grain',(body,rough,deposit))

# Same coordinates as the model's inherited paint.py and UV_Wings projection.
LEAD=[(.79,2.44),(.946,2.26),(1.102,2.04),(1.272,1.72),(1.456,1.24),
      (1.64,.78),(2.064,-.15),(2.488,-1.03),(2.7,-1.45),(3.212,-2.39),
      (3.724,-3.29),(4.004,-3.78),(4.1,-3.93)]
BOUND=[(-4.41,1.14),(-2.962,1.176),(-.498,1.276),(.736,1.299),(1.139,1.287)]
def interp(q,pairs):
    return np.interp(q,*zip(*pairs)).astype('f')

def wings():
    """One half per upper surface. R value delta, G satin response, B warm film.
    Sparser at tips and between the streaks. Markings have their own plate.
    """
    w,h=2048,1024
    u,v=grid(w,h)
    x,y=u*8.46-5.56,v*4.23
    sides=[]
    for i in (0,1):
        rng,noise=field(181+i*75,w,h)
        distance=interp(y,LEAD)-x
        boundary=y-interp(x,BOUND)
        soft=.52*noise(14,10)+.31*noise(36,21)+.17*noise(95,54)
        speck=.51*noise(141,89)+.31*noise(308,149)+.18*noise(670,517)
        sweep=.51*noise(107,9)+.29*noise(295,31)+.20*noise(788,62)
        brush=.28*soft+.44*sweep+.28*speck
        run=np.zeros_like(soft)
        # Photo M shows soft spanwise discolouration in loose bands. These are
        # original strokes, independent of the source illumination and cast shadow.
        for px,py,dx,dy,wt in [
            (-.12,1.73,.192,.52,.55),(-.55,1.91,.15,.50,.78),
            (-1.22,2.32,.26,.60,.48),(-1.84,2.54,.265,.55,.74),
            (-2.48,2.9,.32,.61,.44),(-3.12,3.22,.21,.64,.61),(-3.58,3.48,.28,.36,.43),
            (-2.06,1.35,.11,.44,.33),(-3.44,1.52,.25,.46,.34)]:
            px+=rng.uniform(-.13,.13)
            py+=rng.uniform(-.13,.13)
            t=(y-py)/dy
            j=slice(max(0,int((px+5.56-dx*3.6)*w/8.46)),min(w,int((px+5.56+dx*3.6)*w/8.46)))
            cross=(x[:,j]-px+.092*t+.046*soft[:,j])/dx
            run[:,j]+=wt*bell(cross)*bell(t)*rng.uniform(.77,1.3)
        run*=fade((distance-.18)/.34)
        rubbed=run*unit(.64+.57*brush+.48*sweep)
        # Duller inboard strips and a thin broken band behind the leading edge.
        edge=fade((.24-distance)/.012)
        rub=bell((distance-.292)/.047)*unit(.6+.8*sweep+.19*speck)
        roots=bell((boundary+.165)/.27)
        warm=unit(1.21*rubbed+.5*roots*unit(.37+soft*.49+brush*.49))
        # Rubbed access returns along the painted root. The shapes and breaks
        # are estimated from M, with placement relative to the inherited rule.
        halo=np.zeros_like(soft)
        layer=np.zeros_like(soft)
        for px,py,dx,dy in [(-.941,.138,.183,.119),(-2.359,.157,.213,.139),
                            (-3.551,-.126,.191,.083),(-.312,-.144,.179,.105)]:
            s=x-px+(y-1.35)*.206
            t=boundary-py
            d=np.maximum(abs(s)-dx,abs(t)-dy)
            halo+=.122*bell(d/.0054)+.038*bell(d/.035)*unit(.51+brush)
            layer+=fade(-d/.006)*rng.uniform(-.021,.03)
            for f in (-1,1):
                for pos in np.linspace(-dx+.018,dx-.018,6):
                    halo+=.20*bell((s-pos)/.0041)*bell((t-f*(dy-.012))/.0039)
        # Soft bands follow the existing root, slat return and trailing join.
        rear=interp(y,[(1.,-4.627),(2.03,-4.448),(2.514,-4.359),(3.705,-4.187),(3.921,-4.158)])
        halo+=.090*bell((x-rear-.019)/.067)*unit(.60+.82*brush+.32*speck)
        halo+=.125*bell((distance-.231)/.014)*unit(.52+.31*soft+.87*speck)
        # Unequal flats, covering a small subset of panels only.
        seam1=(x+3.31)-(y-1.64)*.248
        seam2=(x+1.684)-(y-1.69)*.208
        panel=fade((y-1.665-.038*(x+3.33))/.008)*fade((2.504-y+.017*(x+3.31))/.009)
        layer+=panel*fade(seam1/.012)*fade(-seam2/.013)*rng.uniform(.013,.026)
        # A handful of local returns near access covers, independent left/right.
        trace=0.
        for cx,cy,span in [(.223,1.711,.28),(-.711,1.464,.18),
                           (-2.96,1.209,.314),(-3.81,1.356,.216),(-4.34,2.49,.211)]:
            trace+=bell((x-cx+.05)/span)*bell((y-cy+.016)/.044)*unit(.58+.45*speck)
        val=.501+.024*soft+.013*speck+.027*sweep-.148*warm-.106*roots*unit(.38+brush)-halo+layer
        val+=.32*rub-.102*edge+.021*edge*speck-.197*trace
        rough=.597+.061*sweep+.043*soft-.039*edge-.167*rub-.076*roots+.17*warm+.025*speck+.3*halo
        valid=fade((distance+.12)/.11)*fade((y-.46)/.33)*fade((4.176-y)/.065)
        valid*=fade((x+5.53)/.135)
        sides.append([.5+(val-.5)*valid,.62+(rough-.62)*valid,valid*warm])
    return pack('Upper paint',[np.vstack(q) for q in zip(*sides)])

def stencils():
    """Re-use the project artist's r04 ink. Port and starboard occupy separate
    channels because the original UV shares both wings. Blue follows the red rule.
    """
    w,h=4096,2048
    u,v=grid(w,h)
    x,y=8.46*u-5.56,4.23*v
    copy=bpy.data.images['TJ • V04 • No-step']
    assert tuple(copy.size)==(1024,256)
    a=np.empty(len(copy.pixels),dtype='f')
    copy.pixels.foreach_get(a)
    letters=a.reshape(256,1024,4)[:,:,0]
    ink=[np.zeros((h,w),'f'),np.zeros((h,w),'f')]
    def word(cx,cy,theta,wide,tall,flip):
        zone=np.s_[int((cy-.17)*w/8.46):int((cy+.17)*w/8.46),
                   int((cx+5.56-.17)*w/8.46):int((cx+5.56+.17)*w/8.46)]
        co,si=np.cos(theta),np.sin(theta)
        for n in (0,1):
            for dx in (-.00069,0,.00069):
                for dy in (-.00069,0,.00069):
                    xx=x[:,zone[1]]-cx+dx
                    yy=y[zone[0],:]-cy+dy
                    s=(co*xx+si*yy)/wide*flip*(1 if n==0 else -1)
                    t=(-si*xx+co*yy)/tall
                    j=np.clip(((.5+s)*1024).astype('i'),0,1023)
                    i=np.clip(((.5+t)*256).astype('i'),0,255)
                    ink[n][zone]+=letters[i,j]/9.
    # M shows five marks immediately outboard of the boundary and smaller
    # groups inboard. Respect the position of the r45 line and existing graphics.
    for cx in (-.505,-1.025,-1.712,-2.309,-3.01):
        word(cx,float(interp(cx,BOUND))+.124,np.pi+.04,.194,.067,1)
    for cx in (-1.136,-2.278,-3.294):
        word(cx,float(interp(cx,BOUND))-.104,np.pi+.04,.182,.063,1)
    for cy in (2.14,2.831,3.544):
        cx=float(interp(cy,LEAD))-.119
        slope=float((interp(cy+.025,LEAD)-interp(cy-.025,LEAD))/.05)
        word(cx,cy,np.arctan(1/slope),.221,.069,1)
    line=unit((.00645-abs(y-interp(x,BOUND)))/.0023)
    line*=unit((x+4.403)*170)*unit((1.124-x)*170)
    return pack('Wing type',(*ink,line))

def flank():
    """In UV_Fuselage, soft tails at a few joins, mainly aft and low down."""
    w,h=2304,384
    u,v=grid(w,h)
    y=1.08+v*11.5/6
    sides=[]
    for j in (0,1):
        rng,noise=field(1139+j,w,h)
        x=5.15-u*11.5 if j==0 else u*11.5-6.35
        marks=np.zeros((h,w),'f')
        shift=np.zeros_like(marks)
        soft=.52*noise(24,5)+.32*noise(56,11)+.16*noise(103,19)
        feather=.51*noise(38,85)+.25*noise(128,137)+.24*noise(421,279)
        fleck=.58*noise(270,61)+.42*noise(810,188)
        for cx,cy,dx,dy,wt in [
            (-5.65,2.04,.236,.53,.67),(-4.995,1.939,.36,.11,.48),
            (-4.706,2.33,.41,.208,.42),(-4.11,2.22,.36,.316,.44),(-3.22,2.453,.26,.11,.39),
            (-.735,2.51,.29,.113,.36),(.356,2.465,.177,.078,.51),(1.244,2.391,.24,.087,.35),
            (2.167,1.693,.22,.24,.4),(2.576,1.625,.17,.126,.41),
            (3.015,1.593,.17,.064,.29),(4.38,1.787,.09,.291,.35),(4.773,1.859,.075,.23,.34)]:
            marks+=wt*bell((x-cx)/dx)*bell((y-cy)/dy)
        for x0 in (-5.181,-4.79,-4.073,-3.72,-2.566,-1.53,-.085,.63,2.175,2.528,3.26,4.37):
            for _ in range(rng.integers(2,6)):
                cx=x0+rng.uniform(-.035,.035)
                cy=rng.uniform(1.58,2.497 if x0<1.2 else 2.164)
                t=(cx-x)/rng.uniform(.065,.477)
                rad=rng.uniform(.004,.032)
                shift+=rng.uniform(.12,.58)*bell(t*np.where(t<0,11.,1.))*bell((y-cy+t*rng.uniform(-.019,.02))/rad)
        roll=fade((x+5.787)/.08)*fade((4.87-x)/.08)*fade((y-1.29)/.14)*fade((2.741-y)/.19)
        wear=unit((marks+shift)*unit(.71+.52*feather+.28*fleck))
        val=.5+roll*(.032*soft+.016*fleck+.023*feather-.39*wear)
        rough=.596+roll*(.047*soft+.036*fleck+.055*feather-.146*wear)
        sides.append((val,rough,wear*roll))
    return pack('Flank returns',[np.vstack(q)for q in zip(*sides)])
