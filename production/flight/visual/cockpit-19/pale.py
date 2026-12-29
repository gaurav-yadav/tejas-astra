"""Pale port-side projection in the DDR 2019 and Udayblr 2016 cockpit photographs.

The silhouette is visible beside the left corner of the display. The lower
end disappears behind the edge in both views. Span, attachment and surface
details here are artistic estimates, in model mm. Fixed, with no bindings.
"""
from math import cos, sin, pi, tau


def _foot(deck):
    # Thin rolled gaiter at the outer edge of the deck, with a tapered opening.
    def rim(x0,x1,half,h):
        rr=min(half-.21,2.2)
        return [(xx+rr*cos(a),yy+rr*sin(a),h)
                for index,(xx,yy) in enumerate(((x1-rr,half-rr),(x0+rr,half-rr),
                                                 (x0+rr,-half+rr),(x1-rr,-half+rr)))
                for a in [(index+j/3)*pi/2 for j in range(4)]]
    deck.rows([rim(-8,11,4.32,-.55),rim(-8.5,11.5,4.77,.4),
               rim(-8.25,11.25,4.64,.88),rim(-7.83,10.83,4.12,1.32),
               rim(-5.35,5.8,3.42,1.78),rim(-4.91,5.46,3.22,2.18),
               rim(-4.47,5.26,3.13,2.32)],'darkmetal')
    deck.box(.5,.0,2.29,9.48,5.6,.48,'rubber',r=1.62,b=.18,n=3)
    deck.disc(8.12,0,1.44,1.29,.64,'steel',n=12,b=.13,tile='slot')


def _shank(part):
    # Broader painted cheeks around the two ends. Keep a shadow line in
    # the narrow inner face. Cap UVs are in the horizontal section plane.
    section=[(-1,-.53),(-.86,-.87),(-.62,-1),(.6,-1),(.87,-.86),
             (1,-.63),(1,.63),(.87,.86),(.6,1),(-.62,1),
             (-.86,.87),(-1,.53),(-1,.26),(-.93,.19),(-.93,-.19),(-1,-.26)]
    ledges=[(3322.25,260,2275.85,3.8,2.18),(3322.25,260,2277.50,3.91,2.36),
            (3322.34,260.6,2280.22,4.17,2.56),(3322.48,261.22,2282.42,4.16,2.55),
            (3322.52,261.52,2284.52,3.72,2.43),(3322.15,261.8,2292.12,3.14,2.28),
            (3321.35,262.15,2311.73,3.14,2.28),(3321,262.24,2316.53,3.27,2.46),
            (3320,262.44,2320.58,3.79,2.63),(3318.76,262.51,2323.65,4.81,2.78),
            (3317.24,262.52,2326.6,5.91,2.82),(3316.72,262.5,2329.4,6.38,2.87)]
    start=len(part.shape.faces)+1
    part.rows([[(cx+x*r,cy+y*s,h) for x,y in section] for cx,cy,h,r,s in ledges],
              'paint',side_tile='shank')
    for j in range(len(ledges)-1):
        index=start+j*len(section)
        part.shape.patches[index+13]=('panel',None)
        for k in (2,6,8,13):
            part.shape.smooth[index+k]=False


def _end(part):
    # The raised end projects inward from the left cheek, slightly towards
    # the camera. Rings of paint and shadow share vertices.
    end=part.space(lambda u,v,s:(3316.57+u-.094*s,262.7-s,2330.6+v+.047*s))
    profile=((-4.45,4.65,'panel'),(-3.72,5.85,'darkmetal'),(-3.21,6.21,'paint'),
             (-2.85,6.69,'paint'),(-2.04,6.96,'paint'),(2.19,6.96,'paint'),
             (3.28,6.52,'paint'),(3.54,6.07,'steel'),(4.16,6.07,'darkmetal'),
             (4.35,5.37,'darkmetal'),(5.15,5.37,'paint'),(5.65,5.99,'paint'),
             (7.11,6.37,'paint'),(16.1,6.87,'paint'),
             (16.99,7.00,'frame'),(17.23,6.69,'frame'),(17.61,6.69,'paint'),
             (17.97,7.18,'paint'),(18.51,7.36,'paint'),(20.4,7.51,'paint'),
             (26.78,7.48,'paint'),(28.43,7.29,'paint'),(29.04,6.86,'paint'),
             (29.55,6.41,'darkmetal'),(29.88,6.41,'paint'),(30.23,7.0,'paint'),
             (32.47,7.33,'paint'),(33.43,7.08,'paint'),(34.1,6.41,'paint'),
             (34.52,5.5,'paint'))
    faces=20
    start=len(part.shape.faces)+1
    end.turn(0.,0.,[(h,r) for h,r,_ in profile],'paint',n=faces)
    for j,(_,_,kind) in enumerate(profile[:-1]):
        idx=start+j*faces
        part.shape.patches[idx:idx+faces]=[(kind,'barrel' if kind=='paint' else None)]*faces
        if kind=='paint':
            for face in range(idx,idx+faces):
                part.shape.uvs[face]=[(v,1-u) for u,v in part.shape.uvs[face]]
    end.turn(0.,0.,[(34.4,3.14),(34.8,3.17),(35.1,2.84)],'frame',n=16)
    end.disc(0.,0.,35.02,2.22,.59,'steel',n=12,b=.18,tile='slot')
    washer=part.space(lambda u,v,s:(3321.1-s,262.0+u,2311.2+v))
    washer.turn(0.,0.,[(2.08,1.5),(3.2,1.85),(3.92,1.86),(4.19,1.62)],'steel',n=10,tile='fastener')


def apply(kit):
    from forms import Part
    shape=kit.parts['SidePanel_L']
    if ('paint','barrel') in shape.patches:
        raise ValueError('Repeated left fitting')
    item=Part(shape,lambda x,y,z:(x,y,z))
    _foot(item.space(lambda u,v,h:(3322.25+u,260+v,2274.14+h+u*.065)))
    _shank(item)
    _end(item)
