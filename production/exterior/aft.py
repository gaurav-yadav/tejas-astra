"""Chase-view finish. Only the visible outer and inner sheet treatment is represented."""
from math import cos,sin,tau
rim=ob('Rim').data
recess=ob('RearRecess').data
recess.flip_normals()
# Preserve the base and end landmarks. A modest bell at the shoulders and a
# fine turn leave the dark inner face visible all the way around the mouth.
for i in range(40):
    th=tau*i/40
    for j,(x,w,h) in enumerate([(-5.76,.552,.522),(-5.857,.55,.516),(-6.477,.445,.417),(-6.58,.414,.387),(-6.58,.398,.372)]):
        rim.vertices[j*40+i].co=(x,w*cos(th),2.02+h*sin(th))
    recess.vertices[i].co=rim.vertices[160+i].co
    recess.vertices[i+40].co=(-5.87,.329*cos(th),2.02+.308*sin(th))
# Let the silver finish reach the very edge, leaving the darker joints local.
for k in range(40):
    rim.polygons[80+k].material_index=rim.polygons[40+k].material_index
    rim.polygons[120+k].material_index=5
rim.update();recess.update()
for n,j in [('RearBead',3),('CollarLine',1)]:
    c=ob(n).data;c.bevel_depth=.003
    for k,p in enumerate(c.splines[0].points):p.co=(*rim.vertices[j*40+k].co,1)
for i in range(0,40,2):
    c=ob('RearDivision_%02d'%i).data
    c.bevel_depth=.0025 if i%4==0 else .00115
    for j,p in enumerate(c.splines[0].points):p.co=(*rim.vertices[(j+1)*40+i].co,1)
# Alternating tabs form the dark notches seen in the V09/10 end silhouette.
# Ten broad catches echo the inherited painted sectors. This count is an art
# simplification. It is not given as an observed or measured repeat count.
finish('RimNotch','353b3f',.427,.45)
finish('RimCool','737879',.476,.49)
finish('RimFoil','b5a793',.548,.324)
finish('RimLining','9c8a77',.59,.263)
finish('RimRelief','796b60',.633,.25)
def rr(x,w,h,t):return (x,w*cos(t),2.02+h*sin(t))
vs=[];fs=[];inds=[]
for k in range(10):
    angle=tau*k/10
    rows=[(-6.483,.448,.421,.026),(-6.491,.447,.418,.043),
          (-6.567,.423,.396,.067),(-6.579,.419,.392,.072),
          (-6.58,.401,.375,.069),(-6.558,.394,.368,.065)]
    for j,(x,w,h,half) in enumerate(rows):
        v=len(vs)
        for u in (-1,0,1):vs.append(rr(x,w+.0015*(1-abs(u)),h+.0015*(1-abs(u)),angle+half*u))
        if not j:continue
        for i in range(2):
            b=v+i;fs.append((b-3,b,b+1,b-2));inds.append(1 if j in (1,4)else 0)
tabs=rear.mesh('RimEdgeReturns',vs,fs,['RimNotch','RimCool'],True,indices=inds)
solid(tabs,.003,-1)
# The old inner wall had outward normals on every longitudinal face. Over it,
# a narrow set of folded strips catches indirect sky light without emission.
for key,hx in [('InnerPetal','c1af9a'),('InnerPetalLight','cbb9a7')]:
    m=mat(key);m.diffuse_color=colour(hx)
    m.node_tree.nodes['Color'].outputs[0].default_value=colour(hx)
    m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.21
vs=[];fs=[];inds=[]
for k in range(20):
    centre=(k+.5)*tau/20
    for j,t in enumerate((.002,.044,.32,.73,.977)):
        v=len(vs)
        for u,delta in ((-.97,.005),(-.86,.010),(-.72,.009),(0,.006),(.78,.009),(.97,.005)):
            depth=delta*(.66+.34*sin(pi*t))+.003
            angle=centre+u*tau/40
            vs.append(rr(-6.58+.71*t,.398-.069*t-depth,.372-.064*t-depth,angle))
        if not j:continue
        for i in range(5):
            b=v+i;fs.append((b-6,b,b+1,b-5))
            inds.append(2 if (i==0 or j==4)else 0 if i in (1,4) else 1 if k%3==0 else 3)
liner=rear.mesh('RimFoldedLining',vs,fs,['RimFoil','RimLining','RimRelief','InnerPetalLight'],True,indices=inds)
# A plain material on these new surfaces uses only base UVs.
finish('RimIvory','c4b29a',.56,.22)
liner.data.materials[3]=mat('RimIvory')
solid(liner,.003,-1)
# A thin leading band separates metal from paint. Its reflected colour comes
# from the studio, no bright disc or permanent glow on the inside.
def lathe(name,stations,material):
    rings=[[rr(x,w,h,tau*k/64) for k in range(64)]for x,w,h in stations]
    return rear.ring(name,rings,material,True,False)
c=lathe('RimInnerRoll',[(-6.573,.398,.372),(-6.578,.396,.37),(-6.568,.390,.364),(-6.548,.389,.363)],'RimFoil')
solid(c,.002,-1)
c=lathe('CollarEdge',[(-5.779,.554,.524),(-5.791,.557,.526),(-5.844,.555,.520),(-5.854,.552,.519)],'SteelBand')
c.data.flip_normals();solid(c,.003,-1)
# One fine fairing break on the rounded overhang and a contrasting end tile.
pts=[ob('FinBase').data.vertices[40*20+i].co.copy() for i in range(40)]
rear.curve('CrownCapSeam',pts,.0037,'Line',True)
# Tiny irregular dark patches in V09 resolve into a paired fourth row in A.
# Seat each patch on the body rather than on the wing.
for sg,end in sides:
    vs=[];fs=[]
    for j in range(2):
        x=-4.65-j*.139
        z=2.488
        loop=[]
        for i in range(16):
            a=tau*i/16
            dx=.026*math.copysign(abs(cos(a))**.61,cos(a));dz=.008*math.copysign(abs(sin(a))**.68,sin(a))
            p=surf(ob('Body'),(x+dx,sg*1.5,z+dz),(0,-sg,0));p.y+=sg*.002
            loop.append(tuple(p))
        b=len(vs)
        p=surf(ob('Body'),(x,sg*1.5,z),(0,-sg,0));p.y+=sg*.002
        vs.extend(loop+[p]);fs.extend([(b+16,b+(i+1)%16,b+i)[::sg]for i in range(16)])
    a=rear.mesh('RearMarkTop'+end,vs,fs,'Depth',True);solid(a,.003,-1)
    # The silver inset on the raised fairing has a dark end and a rolled border
    # in V09. Reuse its original patch and add the lower returned lip.
    pts=[]
    for x,z in [(-3.862,2.663),(-3.855,2.599),(-3.846,2.58),(-3.801,2.579),(-3.684,2.58),(-3.599,2.583),(-3.565,2.595),(-3.565,2.658)]:
        p=surf(ob('FinBase'),(x,sg,z),(0,-sg,0));p.y+=sg*.012
        pts.append(p)
    rear.curve('CrownTrim'+end,pts,.008,'Hardware')
    lip=ob('AftLip'+end).data
    for v in lip.vertices:
        p=v.co;p.y+=sg*.015*mix((-3.55-p.x)/.3)
    lip.update()
    # Sweep a shallow trim shape over the existing dark rectangle.
    q=[];faces=[]
    for j,x in enumerate([-3.852,-3.822,-3.698,-3.581,-3.563]):
        w=mix((-3.55-x)/.28)
        for h,z in [(.022,2.594),(.034,2.608),(.042,2.645),(.018,2.668)]:
            p=surf(ob('FinBase'),(x,sg,z),(0,-sg,0))
            q.append((x,p.y+sg*(.007+h*w),z))
        if j:
            for i in range(3):
                b=4*j+i;faces.append((b-4,b+0,b+1,b-3)[::-sg])
    a=rear.mesh('CrownReturn'+end,q,faces,'Hardware',True)
    solid(a,.005)
record('rear','Tapered the retained exit, turned the inner wall normals toward the cavity, added a rolled edge, contrasting terminal tabs and bands inside the dark recess. No glow or internal equipment.')
record('tail','Added a fine overhang seam, casing returns and the last paired row visible in A and V09.')
