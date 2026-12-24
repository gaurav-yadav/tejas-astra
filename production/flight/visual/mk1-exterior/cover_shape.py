"""V18 • Reshape the eight underwing fairing pieces in place.

The old print and two-part attachment are retained. Lateral readings
are relative to the wing silhouette in AP, the 08:41 roll and the Das
photograph. These are positions on the model only. They do not describe
a physical aircraft system.
"""
import bpy
from mathutils import Vector
from cutline import get
from underwing import (Shell,CONTOUR,bottom,PAINT,SHADOW,RETURN,EDGE,FADE)

# Relative to the V17 mesh. Keep the short portion on its original
# animation parent. Heights still use the local underside of each wing.
SECTIONS={
    'Inner':(1.679,-2.031,-3.994,-4.484,.096,.179),
    'Outer':(2.677,-2.330,-4.002,-4.436,.091,.162),
}
# The close rear view has a round nose. The underside roll also
# shows a long taper in the highlight ahead of the sharpest reflection.
FRONT=((0.,.066,.016),(.009,.158,.041),(.029,.281,.088),
       (.093,.447,.197),(.202,.624,.363),(.345,.776,.569),
       (.511,.899,.767),(.664,.975,.905),(.794,1.,.977),
       (.891,.996,.996),(.951,.985,1.),(.985,.976,1.))
# The final portion returns to the skin with a rounded end.
TIP=((.225,.878,.934),(.343,.847,.887),(.537,.768,.777),(.711,.666,.636),
     (.838,.537,.485),(.919,.401,.346),(.967,.276,.224),
     (.992,.154,.114),(1.,.052,.038))


def reshape(obj,root,shape):
    m=obj.data
    assert obj.parent is not None and not obj.modifiers and m.users==1
    n=len(CONTOUR)
    assert len(m.vertices)==n*len(shape.rows)+2
    xf=obj.matrix_world.inverted()@root.matrix_world
    for j,row in enumerate(shape.rows):
        for i,point in enumerate(row):
            m.vertices[j*n+i].co=xf@Vector(point)
    for j,cap in ((0,-2),(len(shape.rows)-1,-1)):
        m.vertices[cap].co=sum((m.vertices[j*n+i].co for i in range(n)),Vector())/n
    m.update()
    assert not m.validate()
    # Both earlier maps still follow their original vertices. This
    # keeps the glints and end rims on the same side of the crease.
    return len(m.vertices)


def pair(name,side,root,graph):
    centre,start,join,end,w,h=SECTIONS[name]
    centre*=1 if side=='L' else -1
    fixed=get('Wing_'+side)
    parent=get(name+'Edge_'+side)
    where=bottom(fixed,root,graph)
    aft=bottom(parent,root,graph)
    front=Shell(centre,w,h)
    for t,k,d in FRONT:
        front.ring(where,start+(join-start)*t,k,d,-.003,PAINT)
    for dx,k,d,t,slot in [
        (.006,.974,1.,-.003,PAINT),(.002,.966,.996,-.003,PAINT),
        (0.,.948,.99,-.002,EDGE),(-.0007,.938,.981,.003,EDGE),
        (.001,.928,.972,.007,RETURN),(.006,.919,.966,.009,SHADOW),
        (.083,.892,.949,.010,SHADOW),(.098,.842,.906,.016,SHADOW)]:
        front.ring(where,join+dx,k,d,t,slot)
    def inset(x,y):
        return aft(min(x,-4.067),y)
    back=Shell(centre,w,h)
    for dx,k,d,t,slot in [
        (.028,.745,.856,.035,SHADOW),(.019,.834,.902,.026,RETURN),
        (.008,.865,.933,.021,RETURN),(-.028,.880,.944,.019,FADE),
        (-.051,.886,.945,.017,FADE),(-.069,.886,.943,.014,PAINT),
        (-.080,.884,.941,.002,PAINT),(-.088,.880,.938,-.003,PAINT)]:
        back.ring(inset,join+dx,k,d,t,slot)
    for t,k,d in TIP:
        back.ring(aft,join+(end-join)*t,k,d,-.003,PAINT)
    key=name+'_'+side
    first=get('V8_Cover'+key)
    last=get('V8_End'+key)
    assert first.parent==fixed and last.parent==parent
    return dict(front=reshape(first,root,front),back=reshape(last,root,back),
                centre=centre,start=start,end=end)


def apply():
    s=bpy.context.scene
    assert s.frame_current==1
    root=s.objects['TJ • Root']
    graph=bpy.context.evaluated_depsgraph_get()
    return {name+side:pair(name,side,root,graph) for name in SECTIONS for side in 'LR'}
