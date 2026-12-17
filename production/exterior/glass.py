"""Follow the existing screen, moving glass, sill and canopy control."""
# The barrel-shaped sill in the source catches a broad rope-like highlight.
# Keep its upper contact in place and fair the outside down into the body.
for sg,end in sides:
    d=ob('Sill'+end).data
    assert len(d.vertices)==31*40
    for j in range(31):
        row=list(d.vertices)[40*j:40*j+40]
        x=row[0].co.x;cy=abs(row[10].co.y);zt=row[10].co.z
        cz=row[0].co.z;dz=zt-cz
        weight=mix((4.52-x)/.88)
        if weight<.001:continue
        # Skin on the outboard side of the pre-existing aperture.
        y_outer=cy+.036
        p=surf(ob('Body'),(x,y_outer*sg,4),(0,0,-1))
        foot=min(p.z-.009,cz-.014)
        for i,v in enumerate(row):
            t=2*math.pi*i/40
            a=math.copysign(abs(math.cos(t))**.52,math.cos(t))
            b=math.copysign(abs(math.sin(t))**.5,math.sin(t))
            z=zt-.001-((1-b)*.5)*(zt-.001-foot)
            y=cy-.010+.040*a+.017*max(0,a)*(1-b)*.5
            # The lower edge turns inboard under the flank.
            y-=.023*mix((-b-.58)/.42)
            v.co=v.co.lerp(V((x,sg*y,z)),weight)
    if sg<0:d.flip_normals()
    d.update()
    for n,r in [('Seal',.0055),('CanopyRail',.0105),('CanopyFlange',.0118),('CanopyLiner',.0105)]:
        ob(n+end).data.bevel_depth=r
    # Sill joint follows the step instead of reading as a heavy underline.
    a=ob('SillJoint'+end);a.data.materials[0]=mat('Line')
for n in ['SillPad0','SillPad1']:
    a=ob(n)
    # Tuck the two dark pivots into the narrower frame, leaving them stationary.
    a.location.y+=.010
# Reduce the outside width of the frame only. Keep the moving part's front and
# the stationary screen's inside return where motion was approved.
for name,seal,shave,trim in [('AftFrame','AftFrameSeal',.013,.008),('Bow','BowSeal',.017,.006)]:
    m=ob(name).data
    for j,v in enumerate(m.vertices):
        u=(j%41)*math.pi/40
        if j<41:v.co.x-=shave
        v.co.z-=trim*math.sin(u)
        v.co.y*=.993
    m.update()
    d=ob(seal).data;d.bevel_depth=.0052
    for j,p in enumerate(d.splines[0].points):
        p.co.x-=shave+.007
        p.co.z-=trim*math.sin(j*math.pi/40)
        p.co.y*=.993
ob('CanopyArch').data.bevel_depth=.013
# A smoother rise of the dorsal highlight directly behind the canopy. The
# endpoints, cockpit joint and distant fin root keep their old coordinates.
def lift(p):
    w=mix((2.18-p.x)/.94)*mix((p.x+1.18)/2.12)*mix((p.z-2.414)/.222)
    p.z+=.054*w
for v in ob('Spine').data.vertices:lift(v.co)
for p in curvepoints('SpineBreak'):lift(p.co)
ob('Spine').data.update()
# The existing blade has a tiny sky gap under its base. Seat the bottom edge
# into the raised spine while retaining the height above the skyline.
for v in ob('Blade').data.vertices:
    if v.co.z<2.72:v.co.z-=.046
ob('Blade').data.update()
update()
record('glass','Reshaped sill sections into the body, thinned rail trim and narrowed the bows. Retained the original movable glazing and keyframes.')
record('profile','Smoothed the rise behind the glass and seated the short dark dorsal blade.')
# Add folded cloth and layered trim as authored by the isolated cabin artist.
artist('cabin.py',cabin)
for a in list(cabin.items):
    m=a.data
    if a.name.endswith(('L','R')) and not a.name.endswith(('_L','_R')):
        a.name=a.name[:-1]+'_'+a.name[-1]
    # Folds sit on the underlying low-poly upholstery and deck. Narrow edge
    # returns add a real silhouette through the opening at 73.
    n=a.name[6:];sg=1 if n.endswith('_L')else -1
    if n.endswith('_R'):m.flip_normals()
    if 'Brow' in n:
        for v in m.vertices:
            p=v.co
            p.z=max(surf(ob('GlareShield'),(max(p.x,3.552),p.y,3.1),(0,0,-1)).z+.005,p.z)
        m.materials[0]=mat('Break')
    elif 'LapFold' in n:
        for i,v in enumerate(m.vertices):v.co.z-=.021-.003*math.sin(i*.48)
    elif 'AftLayer' in n:
        for v in m.vertices:
            p=v.co
            p.z=surf(ob('AftDeck'),(p.x,p.y,3.2),(0,0,-1)).z+.005
        m.materials[0]=mat('Line')
    elif 'Drape' in n or 'Shoulder' in n:
        for i,v in enumerate(m.vertices):
            p=v.co
            p.x=2.846+.28*(2.60-p.z)+(.014 if 'Drape'in n else .006)-.007*(i%2)
        if 'Drape'in n:m.materials[0]=mat('Liner')
    elif 'Side' in n:
        for v in m.vertices:v.co.y=sg*.275
    m.update()
    solid(a,.012 if 'Shoulder' in n else .007)
    bevel(a,.0019)
# The side-on reference has a narrower, broken outline above the seat.
# Upholstery and restrained details are interpretations of occluded areas.
finish('Canvas','817c63',.804)
finish('CushionEdge','464c41',.72)
for sg,end in sides:
    def pairs(path,half):
        return [[(x,sg*(y-half),z),(x,sg*(y+half),z)]for x,y,z in path]
    def trimstrip(name,points,width,material,thick):
        q=pairs(points,width/2)
        a=cabin.mesh(name+end,[p for row in q for p in row],[(j,j+1,j+3,j+2)[::sg]for j in range(0,len(q)*2-2,2)],material,True)
        solid(a,thick);bevel(a,thick*.3)
    trimstrip('SeatFold',[(2.682,.156,2.591),(2.755,.151,2.624),(2.824,.135,2.633),
      (2.896,.118,2.613),(2.917,.105,2.57),(2.939,.102,2.504),(2.951,.11,2.445),
      (2.978,.119,2.344),(2.997,.142,2.3),(3.04,.147,2.27)],.044,'Canvas',.009)
    # The head cushion casts its own shadow. There is no occupant.
    path=[(2.589,.109,2.695),(2.581,.14,2.662),(2.611,.149,2.605),(2.693,.149,2.596),(2.764,.135,2.611),(2.768,.114,2.692)]
    trimstrip('HeadPadSide',path,.028,'CushionEdge',.019)
    pts=[(2.783,sg*.097,2.598),(2.789,sg*.104,2.662),(2.779,sg*.093,2.704),
         (2.767,sg*.061,2.721),(2.766,0,2.722)]
    cabin.curve('HeadSeam'+end,pts,.0031,'CushionEdge')
    # Two quiet deck lips break up the volume in the three-quarter rear view.
    path=[(2.26,.264,2.359),(2.366,.259,2.359),(2.519,.26,2.359),(2.648,.259,2.33)]
    for i,(x,y,z) in enumerate(path[:3]):
        path[i]=(x,y,surf(ob('AftDeck'),(x,sg*y,3.2),(0,0,-1)).z+.004)
    trimstrip('RearCushionEdge',path,.045,'Liner',.016)
    # Slanted coaming edge / dark satin fabric trim under the screen.
    cabin.curve('BrowEdge'+end,[(3.47,sg*.252,2.511),(3.465,sg*.217,2.534),
        (3.465,sg*.164,2.548),(3.465,sg*.061,2.555),(3.465,0,2.555)],.0062,'Line')
record('interior','Integrated cabin artist ribbons and trim. Draped the folds onto the existing upholstery and added shaped head-pad and brow edges. Hidden details are provisional.')
# A, V05, V07 and guide 17 show a layered, raised silhouette immediately
# behind the fixed screen. Use a transparent edge and dark side cheeks only.
# It is a blank artist's plate, with no display, reticle or instruments.
glass=mat('Optical').copy()
glass.name='M_TJ_CabinGlint'
for n in glass.node_tree.nodes:
    if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.705,.833,.788,1)
a=cabin.mesh('CabinGlassEdge',[(3.692,-.104,2.597),(3.692,.104,2.597),
     (3.636,.095,2.714),(3.634,.069,2.728),(3.634,-.069,2.728),(3.636,-.095,2.714)],[(5,4,3,2,1,0)],'CabinGlint')
for sg,end in sides:
    a=cabin.mesh('CabinUpperBorder'+end,[(x,sg*y,z)for x,y,z in [(3.596,.103,2.577),
       (3.611,.098,2.658),(3.631,.096,2.719),(3.657,.095,2.678),
       (3.695,.104,2.615),(3.765,.119,2.54)]],[tuple(range(6))[::sg]],'Graphite')
    solid(a,.011);bevel(a,.0032)
    cabin.curve('CabinGlassRim'+end,[(3.629,sg*.094,2.705),
       (3.619,sg*.102,2.674),(3.608,sg*.107,2.626),(3.596,sg*.111,2.579)],.0047,'Break')
    # Restrain the square pad silhouette with a short textile piping line.
    cabin.curve('SeatCushionSeam'+end,[(3.166,sg*.032,2.258),(3.147,sg*.128,2.258),
         (3.128,sg*.172,2.251),(3.122,sg*.19,2.231)],.0036,'CushionEdge')
record('interior','Added a blank reflective crest at the coaming for the interrupted windscreen outline in 17 and V05. No instruments or display.')
