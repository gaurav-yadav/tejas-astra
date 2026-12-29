"""Small folded inner cheek panels on the existing Mk1 sidewall, in model mm."""
from math import hypot,pi


def stations(xyz):
    # Keep the jog in the right seal local instead of pulling the ledge up.
    rows = [xyz[k:k+7] for k in range(0,len(xyz),7)]
    return sorted((row[0][0],abs(row[0][1]),row[0][2]) for row in rows
                  if not 3180 < row[0][0] < 3217)


def anchor(profile,x):
    for (x0,y0,z0),(x1,y1,z1) in zip(profile,profile[1:]):
        if x0<=x<=x1:
            f = (x-x0)/(x1-x0)
            return y0+(y1-y0)*f,z0+(z1-z0)*f
    raise ValueError('Check ledge span')


def cross(x,forward):
    # Roll into the original sill section at either end. The front cheek
    # stands slightly proud of the rear fold. Neither spans the switch bank.
    ends = max(0.,(2818.-x)/68.,(x-3383.)/65.)
    ends = min(1.,ends)**1.6
    c = .86*float(forward)
    a = 23.3+c-.95*ends
    b = 35.2+c-1.62*ends
    k = 1.-ends*.19
    return [
        (-.73,-3.90,'recess'),(-.73,.32,'return'),(.20,1.22,'return'),
        (1.62,1.36,'rib'),(2.55,1.16,'rib'),(3.32,1.04,'return'),
        (4.15,1.21,'wall'),(a-6.4,.35,'wall'),(a-3.6,-.04,'wall'),
        (a-1.35,-.94,'return'),(a-.36,-1.63,'return'),(a,-2.71,'return'),
        (a,-3.31,'rib'),(a+.11,-3.80,'rib'),(a+.51,-4.18,'wall'),
        (b-1.12,-17.2*k,'wall'),(b-.45,-18.45*k,'return'),
        (b-.12,-20.1*k,'return'),(b,-22.8*k,'return'),
        (b-.20,-24.3*k,'return'),(b-.68,-24.9*k,'rib'),
        (b-5.75,-24.9*k,'recess'),(b-8.45,-15.1*k,'return'),
        (a-5.77,-8.05,'return'),(a-11.25,-4.98,'return')]


def panel(part,side,profile,start,end,forward):
    sign = 1 if side=='L' else -1
    coords = [(start,1.),(start+.42,.27),(start+1.48,.04),(start+2.25,0.)]
    along = {x for x,y,z in profile}|{2764.,2780.,2796.,2818.,3383.,3407.,3427.,3440.}
    coords += [(x,0.) for x in sorted(along) if start+4.<x<end-4.]
    coords += [(end-2.25,0.),(end-1.48,.04),(end-.42,.27),(end,1.)]
    rows = []
    for x,bevel in coords:
        half,base = anchor(profile,x)
        section = cross(x,forward)
        rows.append([(x,sign*(half-u+.44*bevel),base+h-.57*bevel) for u,h,key in section])
    first = len(part.shape.faces)+1
    part.rows(rows,'return',side_tile=side)
    for i in range(len(rows)-1):
        for j,(_,_,kind) in enumerate(section):
            face = first+i*len(section)+j
            if kind=='wall':
                part.shape.patches[face] = ('wall',side)
                part.shape.uvs[face] = [(u,(start-2720+v*(end-start))/735)
                                        for u,v in part.shape.uvs[face]]
            else:
                part.shape.patches[face] = (kind,None)
            if j in (1,3,4,6,12,14,20,21,22,23,24):
                part.shape.smooth[face] = False


def stud(part,side,profile,x,forward,angle):
    # Small projecting cheeks in the vacant reference have visible fixings.
    # Use local paint, washers and caps. Locations and profiles are artistic.
    sign = 1 if side=='L' else -1
    cross_section = cross(x,forward)
    u0,z0,_ = cross_section[14]
    u1,z1,_ = cross_section[15]
    w = hypot(u1-u0,z1-z0)
    du,dz = (u1-u0)/w,(z1-z0)/w
    u,z = u0+du*8.5,z0+dz*8.5
    def frame(a,b,h):
        half,base = anchor(profile,x+a)
        return x+a,sign*(half-u-du*b+dz*h),base+z+dz*b+du*h
    item = part.space(frame)
    item.disc(0,0,.11,5.45,.92,'rib',n=18,b=.19)
    item.turn(0,0,[(.28,4.12),(.64,4.46),(1.93,4.46),(2.43,3.76)],'alloy',
              n=6,smooth=False,phase=angle*pi/180)


def build(part,side,xyz):
    profile = stations(xyz)
    edges = (2749.,2951.,3218.,3448.) if side=='L' else (2749.,2927.,3196.,3448.)
    for index,(a,b) in enumerate(zip(edges,edges[1:])):
        panel(part,side,profile,a+.40,b-.40,index==2)
    for x,phase in ((3256.,7.),(3305.,32.),(3354.,24.)):
        stud(part,side,profile,x,True,phase+(8. if side=='L' else 0.))
