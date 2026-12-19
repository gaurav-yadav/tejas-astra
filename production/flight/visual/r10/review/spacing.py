"""Manual image landmarks for the closed plates. All lengths are pixels on
the indicated viewing grids. No model coordinates or aircraft dimensions.
"""
from itertools import product
from math import dist
import json

# Lower forward, lower aft, upper aft, light centre, approximate start of metal.
# M and P grids are native pixels in the detail crops. V uses the wider frame
# because its detail crop cuts off the lower front and the collar.
points={"M":[[[191,324],[334,314],[361,136],[325,357],[416,308]],[[135,310],[279,282],[292,128],[317,296],[399,258]]],"P":[[[330,186],[238,302],[143,244],[252,330],[176,380]],[[347,130],[249,232],[168,186],[224,281],[164,320]]],"V":[[[515,251],[382,261],[355,193],[377,284],[277,269]],[[565,231],[430,241],[406,184],[384,262],[311,250]]]}
grids={'M':(507,394),'P':(455,410),'V':(883,463)}
before={'M':[(128,317),(281,287),(317,296),(399,258)],
        'P':[(354,131),(250,237),(224,281),(164,320)],
        'V':[(248,220),(146,259)]}
after_v=[(253,211),(146,259)]
photo_v=[(140,255),(127,310)]

def pins(k):
    titles=['Front corner at lower edge','Aft corner at lower edge','Light strip centre','Start of collar · approximate']
    if k=='V':
        # Read these two directly from the enlarged V09 detail view.
        w,h=531,330
        old,new=before[k],after_v
        ref=photo_v
        titles=titles[1:3]
    else:
        w,h=grids[k]
        old=before[k]
        ref,new=([row[i]for i in (0,1,3,4)]for row in points[k])
    def group(row):
        return [[s,round(100*x/w,3),round(100*y/h,3),round(100*u/w,3),round(100*v/h,3)]
                for s,(x,y),(u,v)in zip(titles,ref,row)]
    return group(new),group(old)

def project(row):
    a,b,c,d,e=row
    ux,uy=b[0]-a[0],b[1]-a[1]
    vx,vy=c[0]-b[0],c[1]-b[1]
    def coord(p):
        x,y=p[0]-b[0],p[1]-b[1]
        return (x*vy-y*vx)/(ux*vy-uy*vx)
    return coord(d),coord(e),((d[0]-b[0])*ux+(d[1]-b[1])*uy)/(ux**2+uy**2)

def record(row):
    a,b,c,d,e=row
    strip,metal,axis=project(row)
    varying=[]
    for s in product((-3,3),repeat=8):
        q=[(p[0]+s[2*i],p[1]+s[2*i+1])for i,p in enumerate(row[:4])]
        varying.append(project([*q,e])[0])
    return dict(points=row,lower_px=round(dist(a,b),1),aft_px=round(dist(b,c),1),
        strip=round(strip,3),collar=round(metal,3),strip_by_dot_product=round(axis,3),
        strip_corners_3px=[round(min(varying),3),round(max(varying),3)])

def write(review):
    result=dict(sha256=review.meta['digest'],
        method='Manually read on the indicated grids. The lower edge runs from 0 to 1. Take the aft corner as origin. The aft edge supplies the second axis. Positive values mean farther aft. A second check uses a simple orthogonal projection on the lower edge. Each surface is curved and at a different depth.',
        order=['forward lower','aft lower','aft upper','strip centre','collar near extension of lower edge'],
        sensitivity='For the strip, move both coordinates of every contributing point by plus or minus three display pixels in all 256 combinations. These are corner samples only. The exercise excludes camera, depth and source ambiguity. It is not a confidence interval.',
        units='Projected lower-edge lengths in the image. No physical distance or correction follows from these numbers.',
        plates={})
    for k,(a,b)in points.items():
        shot='v09'if k=='V'else 'detail'+k+'@337'
        recipe=review.pick(shot,'day','10')[1]
        inset=review.pick('detail'+k+(''if k=='V'else '@337'),'day','10')[1]['source_inset']
        assert recipe.get('air_brakes',0)==0
        result['plates'][k]=dict(grid=grids[k],source_crop=inset[1 if k=='V'else 2],
                shot=shot,photo=record(a),visual10=record(b))
    (review.base/'spacing.json').write_text(json.dumps(result,indent=1)+'\n')
