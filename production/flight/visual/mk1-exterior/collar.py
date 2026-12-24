"""Visible front-post collars, the dark break along the lamp casing and small catches.

AW f01134 and f06408. Paint and clip positions are interpretations for close views.
"""
import bpy
from math import acos, cos, sin
from mathutils import Vector
from nose_leg import Relief, finish, slab


def post():
    part=Relief()
    # Soft return on the lower exposed band. The small lips sit over
    # the original band edges. Keep the rotating fork independent.
    def ring(rings):
        # A closed arc across the exposed front only. Fill the back
        # with a flat chord buried in the post, ahead of the steered stays.
        count=19
        start=len(part.points)
        across=Vector((.986513,0,.16366))
        for i,(z,r,k) in enumerate(rings):
            aim=acos(.035/r)
            c=Vector((2.656-.1659*(z-.758),0,z))
            for j in range(count):
                a=aim*(2*j/(count-1)-1)
                part.points.append(c+r*cos(a)*across+Vector((0,r*sin(a),0)))
            if i:
                b=start+i*count
                for j in range(count):
                    h=(j+1)%count
                    part.faces.append(((b-count+j,b-count+h,b+h,b+j),rings[i-1][2],j<count-1))
        part.faces.append((tuple(reversed(range(start,start+count))),rings[0][2],False))
        end=len(part.points)
        part.faces.append((tuple(range(end-count,end)),rings[-1][2],False))
    ring([(.771,.088,2),(.773,.091,0),(.776,.091,1),(.779,.0893,0),
          (.797,.0893,0),(.802,.091,1),(.805,.091,3),(.809,.0896,0),
          (.813,.088,0),(.814,.073,0),(.818,.073,1),(.821,.071,3),
          (.824,.071,3),(.828,.074,0),(.845,.074,0),(.851,.041,0)])
    ring([(.847,.087,0),(.853,.090,1),(.858,.090,0),(.862,.0894,0),
          (.882,.0894,0),(.885,.090,3),(.888,.090,0),(.891,.085,0),
          (.893,.068,0),(.896,.068,0),(.900,.048,0)])
    # Flat-backed segment on the forward face. Both top tabs remain
    # physically seated on the post, with visible room around them.
    slab(part,(2.676,0,.893),(2.655,0,1.016),.034,.013,0,.006,end=.92)
    for z in (.884,.959):
        x=2.634-.166*(z-.893)
        part.sweep([(x+.041,0,z),(x+.087 if z<.90 else x+.052,0,z),
                    (x+.092 if z<.90 else x+.056,0,z)],
                   [.006,.007,.004],[1,3],6)
    for sg in (1,-1):
        # Dark countersunk returns low on the collar.
        part.boss(2.648,.869,sg,[(.081,.012),(.091,.011),(.094,.009),(.095,.006)],
                  [0,2,1],8)
        # Fine dark seams at the front and rear of the two bands.
        part.boss(2.66,.79,sg,[(.079,.009),(.092,.009),(.093,.005)],[1,2],6)
    # Very small colour witness seen in the side crop, subdued and asymmetric.
    part.boss(2.628,.954,1,[(.045,.020),(.059,.020),(.065,.015),(.068,.012),
                            (.069,.007)],[0,2,4,1],10)
    return part


def casing(sg):
    # All four pieces sit on the same animated housing. Keep off the glass,
    # lamp bars, light masks and other moving objects.
    part=Relief()
    for dy in (.049,-.049):
        y=sg*(.143+dy)
        slab(part,(2.756,y,.829 if dy>0 else .844),(2.756,y,1.004),.003,.004,1,.001)
        for z in (.845 if dy>0 else .853,.918,.994):
            part.boss(2.750,z,sg,[(.143+dy-.003*(1 if dy>0 else -1),.0044),
                                  (.143+dy+.001*(1 if dy>0 else -1),.0044),
                                  (.143+dy+.003*(1 if dy>0 else -1),.0045),
                                  (.143+dy+.004*(1 if dy>0 else -1),.003)],
                      [0,1,2],8)
    # A dark step and dull plate on the visible back of each case.
    slab(part,(2.695,sg*.165,.869),(2.691,sg*.165,.963),.010,.004,1,.0015,end=.88)
    slab(part,(2.691,sg*.165,.877),(2.688,sg*.165,.959),.007,.0038,0,.0014,end=.90)
    return part


def apply():
    s=bpy.context.scene
    root=s.objects['TJ • Root']
    leg=s.objects['SM_TJ_FrontLeg']
    assert s.frame_current==1
    paints=[finish('Stone',(.143,.174,.170),.29,.462),
            finish('Seal',(.026,.032,.032),.25,.526),
            finish('Clip',(.382,.383,.346),.52,.344),
            finish('Wash',(.108,.117,.103),.56,.406),
            finish('Stamp',(.063,.297,.199),.16,.431)]
    case=finish('Almond',(.583,.547,.469),.14,.414)
    from weather import grain
    grain(case,amount=.14,scale=174,relief=.00011)
    grain(paints[0],amount=.24,scale=137)
    jobs=[('Collar',leg.parent,post())]
    for side,sg in [('L',1),('R',-1)]:
        frame=s.objects['SM_TJ_LightFrame_'+side]
        assert frame.data.users==1 and frame.active_material.name=='M_TJ_Cast'
        frame.data.materials[0]=case
        jobs.append(('Case_'+side,frame.parent,casing(sg)))
    counts={}
    for key,ctrl,part in jobs:
        name='SM_TJ_V3_Nose'+key
        assert name not in s.objects
        counts[name]=part.attach(name,ctrl,root,leg.users_collection[0],paints)
    return dict(added=list(counts),triangles=sum(counts.values()),material=case.name)
