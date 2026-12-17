"""Aft wing level in V01/02/05/09, NW and PF, judged against the rim centre.
The drop is a conservative visual estimate. Keyed edges travel with their
existing rest frames. No edit to the keyframes or wing plan outline.
"""
drop=.191
def sweep_offset(x,y):
    y=abs(y)
    # Preserve the shoulder and the lower opening including its rear return.
    # The smooth, nearly linear spanwise term avoids a kink in the head-on
    # view. The extra aft term only reaches full strength at the edge gaps.
    span=max(0,min(1,(y-.993)/3.108))*mix((y-.96)/.389)
    w=span+(1-span)*mix((-x-2.445)/1.742)
    return w*(drop+.028*mix((.953-y)/.36))
for sg,end in sides:
    d=ob('Wing'+end).data
    for v in d.vertices:
        p=v.co;p.z-=sweep_offset(p.x,p.y)
        # A/D show the little fixed ledge touching the collar just aft of
        # the pale strip. Bridge the old bare gap at the root only. The last
        # row next to the movable inner panel is unchanged.
        if p.x<-5.309 and abs(p.y)<.942:
            t=mix((.946-abs(p.y))/.432)
            p.x=max(-5.751,p.x-.358*t)
            p.z-=.021*t
    d.update()
    for n in ('LeadingJoint1','LeadingJoint15','LeadingBreak16','LeadingBreak24','TipCap','InnerEdgeReturn','OuterEdgeReturn'):
        a=ob(n+end)
        assert a.parent==root
        for sp in a.data.splines:
            for v in sp.points:v.co.z-=sweep_offset(v.co.x,v.co.y)
    for n in ('InnerEdge','OuterEdge'):
        # Move the unkeyed reference frame and the attached surface as a unit.
        # The surface vertices and its existing alignment stay together.
        a=ob(n+end);frame=a.parent.parent
        assert not frame.animation_data and frame.parent==root
        assert all(abs(sweep_offset(p.co.x,p.co.y)-drop)<.00001 for p in a.data.vertices)
        frame.location.z-=drop
    # Retain the pale stripe just above the inboard wing, as in V09 and NW.
    # The small marks above are more widely spread here than in the parent.
    for n,delta in [('AftStrip',.212)]+[('RearMark%d%d'%(i,j),[.113,.065,.020][j])for i in range(2)for j in range(3)]:
        d=ob(n+end).data
        for v in d.vertices:
            p=v.co;p.z-=delta
            p.y=surf(ob('Body'),(p.x,sg*2,p.z),(0,-sg,0)).y+sg*.0034
        d.update()
    # The very thin rolled border visible in A runs almost the width of
    # the pale rectangle. Seat both long edges on the curved shell.
    pts=[]
    for x0,s0 in [(-5.1245,1),(-5.4255,-1)]:
        for j in range(9):
            a=math.pi*(j/8-.5)
            x=x0+.018*s0*math.cos(a)
            z=2.099+s0*.021*math.sin(a)
            p=surf(ob('Body'),(x,sg*2,z),(0,-sg,0))
            p.y+=sg*.0026;pts.append(p)
        for j in range(1,13):
            x=x0-s0*.301*j/13
            p=surf(ob('Body'),(x,sg*2,2.099+s0*.021),(0,-sg,0))
            p.y+=sg*.0026;pts.append(p)
    rear.curve('AftStripEdge'+end,pts,.003,'Break',True)
update()
record('wings','Lowered the high aft wing-to-body junction relative to the rim in 01, 02, 09 and both profile checks. Extended the fixed ledge back to the collar as seen in A/D. Preserved the forward root, tip planform, span and openings.')
record('edges','Shifted both pairs of edge rest frames with the wing and re-seated the pale strips. Original keyed rotations preserved.')
