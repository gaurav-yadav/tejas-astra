"""Temporary camera direction in the current Blender review aircraft.
The eye stays in its saved position. These are editorial angles and fields
of view, chosen to exercise the panel. No seat or action changes are saved.
"""
# Scene frame, look left, pitch up, horizontal field. Degrees.
STOPS=[(277,0,-17,92),(285,0,-17,92),(333,16,-27,57),(345,16,-27,57),
       (381,0,-37,61),(401,0,-37,61),(443,-16,-26,55),(455,-16,-26,55),
       (499,0,-17,92),(505,0,-17,92)]
START,END=STOPS[0][0],STOPS[-1][0]
def gaze(f):
    assert START<=f<=END
    for (a,*pre),(b,*post) in zip(STOPS,STOPS[1:]):
        if f>b:continue
        t=(f-a)/(b-a)
        u=t*t*t*(10+t*(-15+t*6))
        return tuple(round(x+(y-x)*u,6)for x,y in zip(pre,post))
