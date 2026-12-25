"""V46 · shorten the light opening under each numbered main cover.

Appearance study of 0270 and AW21_0242. Refit existing shells on the
frame-one copy, preserving wheel locations and all four end faces of
each seated joint. The shape away from the two views is provisional.
"""
import bpy
from mathutils import Vector
from cutline import get


def blend(t):
    return min(max(t,0.),1.)


def joint(i,p,upper,lower):
    # Preserve the clipped ends within the liner and the buried foot.
    if i<496:
        j=i%248
        if 40<=j<56:return Vector((0.,0.,0.))
        return upper if i>=248 else lower
    if i<544:
        return lower*(0.,.21,.81,1.)[(i-496)//12]
    return upper*(1.,.93,.74,.51,.27,.115,0.)[(i-544)//12]


def casting(i,p,upper,lower):
    x,y,z=p
    if i<240:return upper
    if i<276:
        return upper*blend((.95-z)/.126)+Vector((0.,-.014*blend((1.04-y)/.082),-.002))
    if i<516:return lower
    if i<576:
        return lower*(1.,.895,.825,.783,.568,.557)[(i-516)//10]
    if i<704:
        if i<608 or i>=672:return upper*blend((.916-z)/.111)
        return lower*blend((.873-z)/.195)
    if i<1128 or 1192<=i<1224 or 1320<=i<1690:
        return lower*blend((x+1.514)/.169)
    if i<1192:
        return lower*blend((.865-z)/.197)
    if i<1320:
        w=blend((z-.617)/.119)
        return upper*w+lower*(1-w)*blend((x+1.476)/.136)
    return lower*blend((x+1.514)/.169)


def dress(i,p,upper,lower):
    if i<236:
        return lower*blend((.797-p.z)/.173)*blend((p.x+1.53)/.16)
    return lower*blend((p.x+1.504)/.149)


def barrel(i,p,upper,lower):
    row=i//20
    offset=(0.,.012,.023,.030,.043,.087,.09,.087,.061,.044,.034,.007,.004)
    y=offset[row] if row<len(offset)else 0.
    return Vector((.51*y,y,0.))


def collar(i,p,upper,lower):
    row=i//24
    offset=(.023,.024,.038,.038,.038,.036,.018,.017,.017,.017,.015,.014,.014,.012,.01)
    y=offset[row] if row<len(offset)else 0.
    return Vector((.31*y,y,0.))


def tab(i,p,upper,lower):
    return Vector((.009,.035,0.))


def change(o,fn,sg,scene):
    matrix=scene.objects['TJ • Root'].matrix_world.inverted()@o.matrix_world
    inv=matrix.inverted().to_3x3()
    upper=Vector((-.007,-.037,.068))
    lower=Vector((-.008,.004,.092))
    changed=0
    largest=0.
    assert o.data.users==1 and o.parent.name=='CTRL_TJ_MainSupport_'+o.name[-1]
    for v in o.data.vertices:
        p=matrix@v.co
        p.y*=sg
        d=fn(v.index,p,upper,lower).copy()
        # Ease the diagonal toward the inboard edge, keeping both ends.
        if ((fn is casting and (516<=v.index<576 or 608<=v.index<672 or 1128<=v.index<1192)) or
                (fn is joint and v.index<40)):
            d.y-=.017*blend((p.z-.632)/.126)*blend((.924-p.z)/.079)
        if d.length<.0000001:continue
        changed+=1
        largest=max(largest,d.length)
        if d.y>0. and fn in (joint,casting,dress):d.y*=blend((.96-p.y)/.061)
        d.y*=sg
        v.co+=inv@d
    o.data.update()
    assert not o.data.validate()
    return dict(changed=changed,largest=largest)


def offset(i,p,upper,lower):
    # Follow the turn behind the opening as well as its visible edge.
    # The first small wire section stays anchored on the axle.
    if i>=226:
        y=(0.,.059,.083,.076,.065,.061,.065)[(i-226)//8]
    elif i>=162:
        y=.016+.049*blend((-p.x-1.407)/.224)
    else:
        y=.073-.008*blend((p.z-.653)/.241)
    return Vector((.046*y,y,0.))


def core(o,sg,scene):
    # Bring the partly visible rear strip along with the post. It occupies
    # the lower corner of the opening in the view next to the tyre.
    m=scene.objects['TJ • Root'].matrix_world.inverted()@o.matrix_world
    inv=m.inverted().to_3x3()
    pts=o.data.splines[0].points
    assert o.data.users==1 and len(pts)==2 and o.parent.name=='CTRL_TJ_MainSupport_'+o.name[-1]
    upper='MainLinkUpper' in o.name
    assert abs((m@pts[0].co.xyz).z-(.905 if upper else .634))<.026
    spans=(.022,.059) if 'BrightCore' in o.name else ((.065,.016) if upper else (.073,.065))
    for p,t in zip(pts,spans):
        p.co.xyz+=inv@Vector(((.325 if 'BrightCore' in o.name else .046)*t,sg*t,0.))
    return dict(changed=2)


def drum(scene,side,sg):
    # The 21 view separates two outside bands and a darker middle detail.
    # Keep one continuous turned silhouette. Ends, depth, and the small
    # bolt on the near face are artistic completions of the visible band.
    import nose_leg
    host=get('V4_MainTie_'+side)
    paint=list(host.data.materials)
    assert [mat.name.split('_')[-1]for mat in paint]==['Enamel','Nickel','Wash','LegCast','Return']
    enamel,nickel,wash,cast,rim=range(5)
    body=nose_leg.Relief()
    x,z=-1.288,.703
    profile=[
        (.918,.026,rim),(.920,.036,cast),(.922,.041,cast),
        (.925,.045,enamel),(.935,.046,enamel),(.937,.045,cast),
        (.939,.047,cast),(.941,.055,enamel),(.944,.056,cast),
        (.955,.057,cast),(.957,.056,cast),(.959,.054,rim),
        (.962,.054,cast),(.996,.054,cast),(.999,.054,rim),
        (1.002,.056,cast),(1.005,.057,cast),(1.021,.056,cast),
        (1.024,.055,rim),(1.026,.047,rim),(1.028,.047,cast),
        (1.038,.047,enamel),(1.041,.044,cast),(1.043,.036,rim),
        (1.0435,.032,wash),(1.043,.024,wash)]
    body.boss(x,z,sg,[(y,r) for y,r,t in profile],[t for y,r,t in profile[:-1]],22)
    pin=[(.046,.012),(.053,.014),(.055,.014),(.056,.012),(.057,.009),(.058,.007),(.057,.003)]
    body.sweep([(x+dx,.979*sg,z-.012)for dx,r in pin],[r for dx,r in pin],
               [cast,rim,cast,cast,nickel,cast],6,fixed=(1,0,0))
    return body.attach('SM_TJ_V46_Drum_'+side,host.parent,scene.objects['TJ • Root'],
                       host.users_collection[0],paint)


def apply():
    scene=bpy.context.scene
    assert bpy.app.background and scene.frame_current==1
    log={}
    for side,sg in [('L',1),('R',-1)]:
        for base,n,fn in [('V1_Joint',628,joint),('V4_MainTie',1744,casting),
                          ('V4_MainLine',284,dress),('V4_MainArm',282,offset),('Leg',420,barrel),('Cuff',600,collar),
                          ('MainCuffCatch0',80,tab),('MainCuffCatch1',80,tab)]:
            o=get(base+'_'+side)
            assert len(o.data.vertices)==n
            log[o.name]=change(o,fn,sg,scene)
        for base in ('BrightCore','MainLink','MainLinkUpper'):
            ob=get(base+'_'+side)
            log[ob.name]=core(ob,sg,scene)
        log['drum_'+side]=drum(scene,side,sg)
    return log
