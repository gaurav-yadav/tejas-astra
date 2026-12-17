"""Observed silhouette breaks at the nose, spine, tips and tail.
Colour and interrupted outlines only. No functions or lighting arguments.
"""
from math import pi,tau,cos,sin
grey=finish('CoolMetal','a1a3a3',.426,.54)
finish('DarkEnamel','243441',.38,.09)
finish('ClearLens','acc1bc',.172,.17)
finish('RubyLens','773333',.21,.26)
finish('SmokeLens','3a5d61',.23,.26)
finish('Amber','c78229',.37,.09)
# Work on the three retained bent-outline pieces. The oblique projection in
# V05, V06 and C has a wider lean than the side-on view alone implies.
P=V((4.672,-.17,2.193))
B=V((5.154,-.594,2.806))
E=V((5.766,-.594,2.843))
T=V((5.85,-.594,2.848))
D1=(B-P).normalized();D2=(E-B).normalized()
def refit(n,a,b,ra,rb):
    o=ob(n);d=o.data;assert len(d.vertices)==32
    centres=[sum([v.co for v in d.vertices[i:i+16]],V())/16 for i in (0,16)]
    q=(centres[1]-centres[0]).normalized().rotation_difference((b-a).normalized())
    for k,v in enumerate(d.vertices):
        j=k//16
        v.co=(b if j else a)+(q@(v.co-centres[j]).normalized())*(rb if j else ra)
    d.update()
refit('Tip',E-D2*.025,T,.0423,.033)
for name in ('Projection','End'):ob(name).data.materials[0]=mat('DarkEnamel')
# A round transition over the corner. The curve is held in the plane of the
# two pieces so the highlight turns once and the dark silhouette stays fine.
bends=[]
a=B-D1*.093;b=B+D2*.093
edge=D1.cross(D2).normalized()
for j in range(9):
    t=j/8
    p=a*(1-t)**2+B*2*t*(1-t)+b*t*t
    m=(D1*(1-t)+D2*t).normalized()
    right=m.cross(edge)
    r=.0468+.001*sin(pi*t)
    bends.append([p+r*(edge*cos(i*tau/16)+right*sin(i*tau/16)) for i in range(16)])
small.ring('BentReturn',bends,'DarkEnamel')
# The starting extension is embedded in the plate and skin. The elbow's
# source end is shortened to stay inside the curved return.
refit('Projection',P,a+D1*.011,.060,.0455)
refit('End',b-D2*.01,E,.0454,.041)
def band(n,u,v,w,matkey):
    small.tube(n,[(B+D2*u,w*.967),(B+D2*(u+.002),w),(B+D2*(v-.002),w),(B+D2*v,w*.97)],matkey)
band('ElbowJoint',.101,.117,.0463,'Break')
band('BentIvoryBand',.376,.404,.0444,'CoolMetal')
band('BentCapDark',.49,.543,.0456,'Graphite')
band('BentCapPale',.54,.587,.0456,'SteelBand')
band('BentCapRoll',.585,.629,.0452,'CoolMetal')
band('BentCapRing',.631,.642,.0411,'Line')
small.tube('BentCapFace',[(T-D2*.017,.0352),(T,.033),(T+D2*.011,.023),(T+D2*.016,.008)],'Hardware')
def skin(x,y):return surf(ob('Body'),(x,y,3.8),(0,0,-1))
def patch_top(obj,name,x,y,w,h,material,up=.005):
    a=[V((x+w*cos(j*tau/24),y+h*sin(j*tau/24),3.9)) for j in range(24)]
    pts=[surf(obj,p,(0,0,-1))+V((0,0,up)) for p in a]
    pts.append(surf(obj,(x,y,3.9),(0,0,-1))+V((0,0,up)))
    o=small.mesh(name,pts,[(24,i,(i+1)%24)for i in range(24)],material,True)
    solid(o,.005,-1);return o
patch_top(ob('Body'),'BentBase',4.714,-.206,.104,.073,'Hardware',.004)
patch_top(ob('Body'),'BentSeal',4.716,-.207,.086,.064,'Line',.009)
# Guide C and E support the fine central extension. The width is boosted
# slightly so that its last highlight survives at ordinary image sizes.
small.tube('NoseFine',[(V((x,0,z)),rr)for x,z,rr in [(6.544,1.734,.019),
    (6.6,1.73,.0165),(6.645,1.731,.0134),(6.66,1.731,.0103),
    (6.857,1.735,.0081),(6.876,1.736,.0063)]],'CoolMetal')
small.tube('NoseFineCuff',[((6.593,0,1.73),.0185),((6.614,0,1.73),.0165),((6.644,0,1.731),.014)],'SteelBand')
# Compact double-sided facets by the nose colour break. Do not infer their use.
for sg,end in sides:
    foot=surf(ob('Body'),(4.75,sg,2.11),(0,-sg,0))
    p=V((4.798,foot.y+sg*.086,2.163))
    row1=[(4.69,foot.y-sg*.02,2.083),(4.79,foot.y-sg*.02,2.083),
          (4.798,foot.y-sg*.031,2.121),(4.697,foot.y-sg*.031,2.121)]
    row2=[(4.733,foot.y+sg*.039,2.113),(4.81,foot.y+sg*.039,2.113),
          (4.817,foot.y+sg*.04,2.145),(4.743,foot.y+sg*.04,2.145)]
    row3=[(4.767,p.y,p.z-.009),(4.821,p.y,p.z-.009),(4.822,p.y,p.z+.008),(4.773,p.y,p.z+.008)]
    small.ring('NoseTab'+end,[row1,row2,row3],'Hardware',False,True,.003)
    small.tube('NoseLine'+end,[(p-V((.018,0,0)),.0096),(p+V((.056,.012*sg,0)),.0088),
            (p+V((.198,.044*sg,0)),.004)],'CoolMetal',10)
# Small swept underside silhouette visible in the two side views.
def vane(n,x,y,z,dx,h,w,back,c):
    rows=[]
    for t,k in ((0,1.),(.75,.68),(1.,.50)):
        xx=x-back*t;half=dx*k/2;d=w*k/2
        rows.append([(xx-half,y-d,z+h*t),(xx+half,y-d,z+h*t),(xx+half,y+d,z+h*t),(xx-half,y+d,z+h*t)])
    return small.ring(n,rows,c,False,True,min(.0028,w*.2))
vane('LowerBlade',4.677,0,1.491,.052,-.112,.023,.048,'Hardware')
# Dorsal outlines are visible in V07/08, B and E. V08 shows two low pale
# marks and an amber interruption in front of the dark upper blade.
for name,x,size,h,w,lean,c in [('WhiteBreak',.466,.072,.051,.022,.036,'CoolMetal'),
        ('AmberBreak',1.23,.047,.047,.021,.017,'Amber'),('CrownPost',1.943,.035,.082,.024,.01,'Hardware')]:
    z=surf(ob('Spine'),(x,0,3.5),(0,0,-1)).z
    vane(name,x,0,z-.009,size,h+.009,w,lean,c)
small.tube('CrownPostTip',[((1.931,0,z+.075),.022),((1.933,0,z+.083),.024),
    ((1.938,0,z+.09),.014)],'CoolMetal',12)
patch_top(ob('Spine'),'BladeFoot',-1.077,0,.16,.046,'Line',.002)
record('profile','Reshaped the offset bent silhouette in front and side projection. Added a curved elbow, small metallic tip bands, paired nose accents, a fine nose extension and three dorsal interruptions.')
# The single fin terminates in a plate, a stepped pale head and an aft dot.
for sg,end in sides:
    rows=[]
    for x,y,hw,hh,z in [(-6.053,.036,.013,.008,4.233),(-6.01,.045,.022,.011,4.231),
                         (-5.827,.061,.024,.011,4.228),(-5.765,.056,.012,.008,4.227)]:
        rows.append([(x,sg*(y+hw*cos(i*tau/10)),z+hh*sin(i*tau/10))for i in range(10)])
    rear.ring('CapStrip'+end,rows,'CoolMetal')
    # Paint the leading portion of the two existing short tips, leaving their
    # inherited outer contour, span and rear panel controls undisturbed.
    wing=ob('Wing'+end)
    a=[];idx=[];fs=[]
    for j,(x,dy) in enumerate([(-3.982,.009),(-4.024,.033),(-4.103,.037),(-4.158,.031),(-4.204,.009)]):
        b=len(a)
        for i in range(5):
            q=i/4
            y=4.096-dy*q
            v=surf(wing,(x,sg*y,2.5),(0,0,-1))
            v.z+=.0027+.008*sin(q*pi)*sin(j*pi/4)
            a.append(v)
        if j:
            for i in range(4):
                k=b+i;fs.append((k-5,k,k+1,k-4)[::sg])
                idx.append(0 if j==1 or i==3 else 1)
    lamp=small.mesh('TipGlass'+end,a,fs,['Break','RubyLens' if sg>0 else 'SmokeLens'],True,indices=idx)
    solid(lamp,.011,-1)
    for x,z in [(-6.363,4.161)]:
        q=surf(ob('Fin'),(x,sg,z),(0,-sg,0))
        rear.tube('FinGlint'+end,[(q-V((0,sg*.005,0)),.027),(q+V((0,sg*.011,0)),.026),(q+V((0,sg*.02,0)),.016)],'ClearLens',12)
    # The small dark upright shape and low opening visible near the rear
    # wing-to-body blend are broad appearance cues only.
    q=skin(-3.112,sg*.61)
    path=[q-V((0,0,.009)),q+V((-.016,sg*.012,.026)),q+V((-.026,sg*.029,.042))]
    small.tube('AftGlint'+end,list(zip(path,[.031,.028,.022])),'Hardware',12)
    small.tube('AftGlintLens'+end,[(path[-1]-V((0,0,.004)),.022),(path[-1]+V((-.006,sg*.005,.008)),.017)],'ClearLens',12)
    v=[];f=[]
    for j,(x,y,h) in enumerate([(-2.982,.488,.004),(-2.91,.488,.023),(-2.784,.485,.041),(-2.759,.485,.038)]):
        for delta,dz in [(-.043,-.009),(-.034,h),(.029,h-.004),(.04,-.008)]:
            p=skin(x,sg*(y+delta));p.z+=dz;v.append(p)
        if j:
            for i in range(3):
                b=4*j+i;f.append((b-4,b,b+1,b-3)[::sg])
    f.append((12,13,14,15)[::-sg])
    a=small.mesh('BackInlet'+end,v,f,['Satin','Depth'],False,indices=[0]*(len(f)-1)+[1])
    solid(a,.0022,-1)
# Two pale highlights aft on the underside. No animation or emission.
z=surf(ob('Body'),(-4.568,0,0),(0,0,1)).z
small.tube('LowerBezel',[((-4.568,0,z+.01),.078),((-4.568,0,z-.014),.067),((-4.568,0,z-.022),.058)],'Line')
small.tube('LowerGlass',[((-4.568,0,z-.018),.051),((-4.568,0,z-.03),.045),((-4.568,0,z-.039),.027),((-4.568,0,z-.042),.009)],'ClearLens')
vane('LowerAmber',-4.73,0,z+.017,.045,-.063,.021,.006,'Amber')
record('small','Added fin glints, thin tip inserts, aft flashes, lower lens, crest fittings and small rear shoulder breaks. Lens colours are cosmetic estimates. The original light actions are unchanged.')
