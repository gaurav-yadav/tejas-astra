"""Direct edits on retained P5-r02 rings. X toward nose and +Y to port.
The loop guides are local visual choices, not measurements of an aircraft.
"""
from math import sin,cos,exp,tau,pi
def mix(t):
    t=max(0.,min(1.,t));return t*t*(3-2*t)
def cubic(seq,u):
    i=math.floor(u);t=u-i
    a,b,c,d=[V(seq[j%len(seq)])for j in range(i-1,i+3)]
    return .5*(2*b+t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-a-3*c+d))))
# The opening has a flatter inner edge and a rounder outer arc than the old oval.
# Each row describes a point on the outside turn. Keep the centreward web separate.
outline=[(1.904,1.247,1.749),(1.915,1.181,1.932),(1.957,1.038,2.038),
         (1.981,.854,2.041),(1.997,.749,1.972),(2.004,.744,1.762),
         (1.995,.762,1.542),(1.973,.84,1.419),(1.950,1.041,1.429),(1.918,1.18,1.551)]
def opening(s,i,depth,inset):
    u=(i if s==1 else (20-i)%40)/4
    p=cubic(outline,u)
    dr=(cubic(outline,u+.001)-cubic(outline,u-.001))
    nyz=V((0,dr.z,-dr.y)).normalized()
    p-=inset*nyz
    return V((p.x-depth,s*p.y,p.z))
def setco(d,i,v):d.vertices[i].co=v
for sg,end in sides:
    cheek=ob('Cheek'+end).data;lip=ob('Lip'+end).data;inside=ob('Mouth'+end).data
    # Preserve the back of the cheek, including the existing animated-well cuts.
    for i in range(40):
        q=opening(sg,i,.052,0)
        shift=q-cheek.vertices[i].co
        for j in range(7):
            p=cheek.vertices[j*40+i].co
            blend=1-mix(j/6.5)
            p+=blend*shift
        for j,(dx,inset) in enumerate(((.052,0),(.013,.0025),(0,.0078),(.01,.014),(.052,.018),(.145,.025))):
            setco(lip,40*j+i,opening(sg,i,dx,inset))
        setco(inside,i,lip.vertices[200+i].co)
        # A quiet, shadowed return behind the rim closes to a dark, very small centre.
        p=opening(sg,i,.737,.066)
        p.y=sg*max(.805,abs(p.y))
        setco(inside,40+i,p)
        inner=V((1.103,sg*.979,1.749))
        setco(inside,80+i,inner+.005*(p-inner))
    # A small backing covers the open centre of the preserved last ring.
    # This prevents a pinhole to the sky without touching the parent's UVs.
    plug=fore.mesh('InletBacking'+end,
             [(1.092,sg*.979+.032*cos(i*tau/16),1.749+.032*sin(i*tau/16))for i in range(16)],
             [tuple(range(16))],'Depth')
    solid(plug,.002,-1)
    inside.flip_normals()
    for m in (cheek,lip,inside):m.update()
    assert all((lip.vertices[k].co-cheek.vertices[k].co).length<.00001 for k in range(40))
    assert all((lip.vertices[200+k].co-inside.vertices[k].co).length<.00001 for k in range(40))
    d=ob('CheekSeam'+end).data
    for i,p in enumerate(d.splines[0].points):p.co=(*cheek.vertices[40+i].co,1.)
    d.bevel_depth=.0028
    # A crescent of shade, a returned edge and a skin made of two rails. Keep the
    # little triangular area behind it dark from the front and open off-axis.
    web=ob('ShoulderWeb'+end).data
    rail=ob('ShoulderReturn'+end).data;rail.bevel_depth=.0125
    line=ob('ShoulderShade'+end).data;line.bevel_depth=.0105
    seam=[(1.905,.24,1.48),(1.898,.438,1.49),(1.965,.643,1.539),
          (2.026,.713,1.625),(2.051,.729,1.735),(2.055,.724,1.856),
          (2.06,.721,1.966),(2.063,.722,2.055),(2.071,.725,2.126)]
    for i,(x,y,z) in enumerate(seam):
        outer=V((x,sg*y,z))
        rail.splines[0].points[i].co=(*outer,1)
        line.splines[0].points[i].co=(x-.031,sg*(y+.005),z,1)
        setco(web,2*i,outer)
        setco(web,2*i+1,(x-.32,sg*(y-.097),z+.023))
    web.update()
    # Fill only the dark step where the sweep meets the belly. Keep the upper
    # slot distinct from the skin and the outer mouth. Avoid a projecting hook.
    rows=[]
    for j,(x,y,z) in enumerate(seam[:8]):
        z1=z+.007
        px=2.017+.034*mix((1.75-z)/.212)
        f=surf(ob('Body'),(px,sg*1.5,z1),(0,-sg,0))
        hide=mix((z-1.673)/.265)
        delta=.024+.218*hide
        rows.append([V((x-delta,sg*(y-.008),z)),
                     V((x-delta-.023,sg*(.76*y+.24*abs(f.y)),z1-.005)),
                     V((x-delta+.007,sg*(.42*y+.58*abs(f.y)),z1-.003)),
                     V((px-.020,sg*(abs(f.y)+.002),z1+.004)),f-V((0,sg*.032,0))])
    a=fore.mesh('DividerHeel'+end,[v for row in rows for v in row],
          [(j*5+i,j*5+i+5,j*5+i+6,j*5+i+1)[::sg]for j in range(7)for i in range(4)],'Satin',True)
    solid(a,.005)
    for p,q in zip(curvepoints('ShoulderTop'+end),[(2.07,sg*.722,2.111),(1.98,sg*.914,2.100)]):p.co=(*q,1)
    # The band next to the leading edge is a joined return. Some original wing
    # row indices no longer correspond across sides after earlier panel cuts.
    wing=ob('Wing'+end).data
    for v in wing.vertices:
        x,y,z=v.co;span=abs(y)
        if x<1.25 or span>1.17:continue
        local=mix((1.16-span)/.63)
        lead=mix((x-1.34)/1.16)
        v.co.x-=(.034*local-.013*exp(-((span-.685)/.174)**2))*lead
        if span<.813:
            v.co.z+=.010*lead*local
    # Round the leading line by sliding the control vertices fore and tucking
    # the underside. Hold the same trailing edges, panel splits and paint UVs.
    for y in sorted({abs(v.co.y)for v in wing.vertices if v.co.x>1.9}):
        row=sorted([v for v in wing.vertices if abs(v.co.y)==y],key=lambda v:-v.co.x)
        if len(row)<5 or y>1.17:continue
        p=row[0].co;w=mix((1.173-y)/.433)
        for v in row[1:3]:
            r=v.co
            if .02<p.x-r.x<.10:
                r.x+=(p.x-r.x)*.48*w
                r.z=p.z+(r.z-p.z)*(1-.263*w)
    wing.update()
    owner=ob('Wing'+end)
    line=owner.vertex_groups.new(name='Short inner leading line')
    edgeRows=sorted({abs(v.co.y)for v in wing.vertices if v.co.x>1.784})
    for y in edgeRows:
        foremost=max((v for v in wing.vertices if abs(v.co.y)==y),key=lambda v:v.co.x)
        line.add([foremost.index],.97-.88*mix((y-.792)/.39),'REPLACE')
    b=owner.modifiers.new('Root rounding','BEVEL')
    b.limit_method='VGROUP';b.vertex_group=line.name
    b.width=.012;b.segments=3;b.profile=.575
    b.use_clamp_overlap=True
update()
# The oval and its light-catching bars are laid only on the body. A separate
# tapered inset rides the transition at its foot, supported from both sides.
finish('HalfShade','414f59',.59)
finish('ReturnGrey','5f707d',.47)
finish('GrilleWell','313f48',.73)
finish('GrilleEdge','758690',.43,.13)
for sg,end in sides:
    def seat(u,v,lift):
        x=1.039-.108*u
        z=2.354+.046*v+.005*u
        q=surf(ob('Body'),(x,sg*2,z),(0,-sg,0))
        q.y+=sg*lift
        return q
    def sp(a):return math.copysign(abs(a)**.75,a)
    d=ob('Oval'+end).data;d.materials[0]=mat('GrilleWell')
    setco(d,0,seat(0,0,.0025))
    rim=ob('OvalRim'+end).data;rim.bevel_depth=.0024;rim.materials[0]=mat('GrilleEdge')
    for i in range(32):
        u,v=sp(cos(tau*i/32)),sp(sin(tau*i/32))
        rim.splines[0].points[i].co=(*seat(u,v,.004),1)
        for j in range(1,5):setco(d,1+(j-1)*32+i,seat(u*j/4,v*j/4,.0025))
    d.update()
    # Existing bar positions are evenly spaced on the surface. Give them the
    # slight lean seen in V08. Keep the frame quieter than the bars.
    for j in range(-2,3):
        bar=ob('OvalBar%d'%j+end).data
        bar.bevel_depth=.00405;bar.materials[0]=mat('GrilleEdge')
        for i,p in enumerate(bar.splines[0].points):
            v=(i-5)/5*(1-abs(j*.319)**(2/.75))**(.75/2)
            p.co=(*seat(.314*j+.07*v,v*.959,.006),1)
    # The low inlet below the oval appears foreshortened in V08. A tapered
    # trough follows the visible shoulder, with a recessed-looking cast edge.
    skin=ob('Body');wing=ob('Wing'+end);cheek=ob('Cheek'+end)
    def height(x,y):
        results=[]
        for item in (skin,wing,cheek):
            hit,p,*_=item.ray_cast(V((x,sg*y,3.2)),V((0,0,-1)))
            if hit:results.append(p.z)
        return max(results)
    rows=[]
    for j in range(23):
        t=j/22
        x=.478+1.115*t
        h=2.271-.036*t
        skin_y=abs(surf(skin,(x,sg*2,h),(0,-sg,0)).y)
        w=.027+.103*(1-(1-t)**2.2)
        # The rear tapers into the shoulder. The blunt end catches a slim highlight.
        scale=mix(t/.36)*(.99-.61*mix((t-.921)/.079))
        row=[]
        for y,delta in [(-.008,-.016),(.003,.000),(.015,.004),(.78*w,.003),(.98*w,.007),(w+.006,.000),(w+.014,-.013)]:
            by=skin_y+y
            z=height(x,by)
            row.append((x,sg*by,z+scale*(delta+.005+.004*t)-.003*(1-scale)))
        rows.append(row)
    # High contrast is restricted to a very narrow depth change at the mouth.
    verts=[p for row in rows for p in row];faces=[];inds=[]
    for j in range(len(rows)-1):
        for k in range(6):
            a=7*j+k
            faces.append((a,a+7,a+8,a+1)[::sg])
            inds.append(([0,1,2,2,1,0] if j<20 else [0,1,3,3,1,0])[k])
    obj=fore.mesh('ShoulderRamp'+end,verts,faces,['Satin','ReturnGrey','HalfShade','Break'],True,indices=inds)
    solid(obj,.002,-1)
    # Tuck either end into the surface so that no free strip catches the sky.
    for j in (0,22):
        for k in range(7):obj.data.vertices[j*7+k].co.z-=.008
    obj.data.update()
record('cheeks','Reprofiled both existing lip loops, cheeks and inside returns. Preserved paired paint layers, turned the aperture normals inward, reshaped the divider and backed the opening.')
record('wings','Rounded the short inner leading edge by position, preserving the distant span and the keyed edge groups.')
record('small','Conformed the lighter grilles to the body again and added a separate low shaded shoulder inset on each side.')
