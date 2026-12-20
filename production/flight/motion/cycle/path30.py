"""One consecutive 673-frame viewing pass. Scene transforms and time
remain untouched. The offsets below only describe studio cameras.
Each pair is the first and last camera within a cut. Ground shots
use world coordinates. Other shots follow the body. No tank override."""
CUTS=[
 (1,84,'opening','ground',((.91,.92,.28),(2.93,.035,2.207),6.45),((.33,1,.241),(3.32,0,2.54),5.66)),
 (85,144,'closure','seat',(67,-8,92),(22,-14,89)),
 (145,192,'steer','ground',((1,.103,.047),(2.527,0,.713),4.46),((1,.103,.047),(2.527,0,.713),4.46)),
 (193,240,'rise','ground',((.308,-1,.091),(.06,-.04,2.29),14.32),((.308,-1,.091),(.06,-.04,2.29),14.32)),
 (241,345,'fold','body',((.36,1,-.46),(.03,-.11,1.68),14.323),((.306,1,-.81),(.03,-.096,1.54),14.09)),
 (346,398,'instruments','seat',(14.8,-25,55),(-4,-28,63)),
 (399,456,'trailing','body',((-1,-.47,.416),(-3.229,.313,2.476),9.86),((-1,-.23,.39),(-3.182,.21,2.422),9.965)),
 (457,576,'lower','body',((-.469,-1,-.693),(.079,-.138,1.96),14.41),((-.274,-1,-.436),(.053,-.08,1.789),14.281)),
 (577,638,'brake','ground',((-.295,-1,.386),(-4.85,-.46,2.414),3.46),((-.127,-1,.43),(-4.785,-.463,2.414),3.36)),
 (639,673,'finish','ground',((-1,.85,.266),(-.699,-.48,1.955),12.486),((-1,.77,.27),(-.756,-.477,1.965),12.432))]
def shot(f):
    a,b,name,anchor,x,y=next(v for v in CUTS if v[0]<=f<=v[1])
    t=(f-a)/(b-a)
    u=t*t*(3-2*t)
    def interpolate(i,j):
        if isinstance(i,tuple):return tuple(interpolate(k,l)for k,l in zip(i,j))
        return round(i+u*(j-i),7)
    return name,anchor,interpolate(x,y)
FRAMES=[f for a,b,*_ in CUTS for f in range(a,b+1)]
assert FRAMES==list(range(1,674))
