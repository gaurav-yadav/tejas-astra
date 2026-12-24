"""V4. Articulate the visible links around the main wheels.

Use 0268–0270 for the curved lines and forward silhouette, 0293–0295
for the bands, painted sleeve, dark centre and overlapping side views.
No connection diagram implied. The dimensions live in the V3 art frame.
"""
from math import sin,cos,tau
from mathutils import Vector as V
import bpy
from nose_leg import Relief, slab
from main_face import paint
from sleeve import reshape

CAST,TRIM,DARK,BARE,COAT,LINE,TIP=range(7)


def band(part,a,b,rows,n=16):
    p=V(a)
    d=(V(b)-p).normalized()
    part.sweep([p+d*x for x,r,j in rows],[r for x,r,j in rows],[j for x,r,j in rows[:-1]],n)


def sleeve(obj,root,paints):
    mat=root.matrix_world.inverted()@obj.matrix_world
    assert obj.active_material.name=='M_TJ_V01_CuffEnamel'
    pts=[mat@v.co for v in obj.data.vertices]
    base=sum(pts[:16],V())/16
    top=sum(pts[16:],V())/16
    assert abs(base.z-.73492)<.001
    length=(top-base).length
    # Stay inside the cuff's old envelope. The narrow metal section
    # ends below the first existing band. Keep the original enamel above.
    part=Relief()
    profile=[(0,.050,DARK),(.005,.056,CAST),(.061,.056,CAST),
             (.067,.061,DARK),(.072,.061,TRIM),(.077,.047,BARE),
             (.370,.047,BARE),(.377,.047,DARK),(.379,.057,DARK),
             (.385,.058,TRIM),(.391,.064,CAST),(.404,.066,TRIM),
             (.409,.065,CAST),(.420,.065,CAST),
             (.426,.065,CAST),(.508,.064,COAT),
             (.515,.065,CAST),(.520,.065,CAST),(.555,.064,CAST),
             (.590,.065,DARK),(.598,.065,CAST),(.688,.065,CAST),
             (.709,.065,-1),(length-.005,.063,CAST),(length,.06,CAST)]
    band(part,base,top,[(x,r,k+1)for x,r,k in profile],24)
    reshape(obj,root,part,paints)
    assert obj.active_material.name=='M_TJ_V01_CuffEnamel'


def shape_return(scene,root,side,sg,paints):
    obj=lambda k:scene.objects['SM_TJ_'+k+'_'+side]
    leg=obj('Leg')
    T=root.matrix_world.inverted()@leg.matrix_world
    top=sum((T@v.co for v in list(leg.data.vertices)[16:]),V())/16
    # Short dark foot rather than an unbroken light cylinder crossing
    # the inner face. All lengths are for this art mesh only.
    part=Relief()
    rings=[(-1.535,1.127,.628,.041,COAT),(-1.532,1.123,.669,.048,COAT),
           (-1.521,1.113,.699,.043,DARK),(-1.517,1.107,.712,.043,TRIM),
           (-1.512,1.103,.719,.041,CAST),(-1.484,1.054,.802,.039,CAST),
           (-1.455,1.011,.887,.041,COAT),(-1.441,1.003,.909,.045,COAT),
           (-1.409,.978,.972,.044,TRIM),(-1.402,.969,.988,.039,DARK),
           (-1.399,.966,.995,.039,BARE),(-1.364,.923,1.101,.039,DARK),
           (-1.36,.921,1.112,.050,TRIM),(-1.357,.918,1.122,.051,CAST),
           (-1.326,.878,1.22,.052,COAT),(-1.323,.871,1.233,.052,CAST),
           (-1.255,.793,1.458,.055,CAST),(-1.248,.789,1.474,.055,TRIM),
           (-1.237,.784,1.490,.055,CAST),(-1.157,.698,1.716,.053,-1)]
    part.sweep([(x,sg*y,z) for x,y,z,r,k in rings]+[top],
               [r for x,y,z,r,k in rings]+[.055],[k+1 for x,y,z,r,k in rings],20)
    reshape(leg,root,part,paints)
    def place(name,a,b,r,slot):
        ob=obj(name)
        assert ob.type=='CURVE' and ob.data.users==1
        local=ob.matrix_world.inverted()@root.matrix_world
        for p,(x,y,z) in zip(ob.data.splines[0].points,[a,b],strict=True):
            p.co.xyz=local@V((x,sg*y,z))
        ob.data.bevel_depth=r
        ob.material_slots[0].material=paints[slot]
    place('BrightCore',(-1.500,1.141,.633),(-1.368,.985,1.034),.036,COAT)
    foot=V((-1.445,1.128,.734919))
    axis=(V((-1.256,.790,1.475))-foot).normalized()
    for i,t in enumerate([.421,.566,.79]):
        place('MainBand'+str(i),foot+(t-.012)*axis,foot+(t+.012)*axis,.069,CAST)


def upper_dress(scene,root,side,paints):
    # The wide old rings interrupt the small continuous polished area
    # visible in both 0293 and SP18. Ease them into the lower cuff.
    def item(key):
        return scene.objects['SM_TJ_'+key+'_'+side]
    for i,amount in enumerate((.646,.637,.883)):
        ob=item("MainCuffCatch"+str(i))
        T=root.matrix_world.inverted() @ ob.matrix_world
        inv=T.inverted()
        vs=ob.data.vertices
        assert len(vs)==80 and ob.data.users==1
        for start in range(0,80,20):
            row=list(vs)[start:start+20]
            c=sum((T@v.co for v in row),V())/20
            for v in row:
                v.co=inv@(c+amount*(T@v.co-c))
        ob.data.update()
    # The rear diagonal showed as a flat white streak. Narrow and
    # darken it where it descends behind the banded post.
    ob=item("Strut")
    T=root.matrix_world.inverted() @ ob.matrix_world
    a,b=(sum((T@v.co for v in row),V())/16 for row in (list(ob.data.vertices)[:16],list(ob.data.vertices)[16:]))
    assert abs(a.z-1.021)<.001
    part=Relief()
    profile=[(0,.037,DARK),(.012,.041,TRIM),(.044,.043,COAT),
             (.052,.038,CAST),(.157,.038,CAST),(.160,.041,TRIM),
             (.179,.042,DARK),(.182,.038,BARE),(.304,.038,BARE),
             (.309,.043,TRIM),(.315,.047,COAT),(.328,.047,CAST),
             (.341,.045,COAT),(.518,.045,CAST),(.527,.048,DARK),
             (.532,.047,CAST),(.714,.046,CAST),((b-a).length,.045,CAST)]
    band(part,a,b,[(d,r,k+1) for d,r,k in profile],16)
    reshape(ob,root,part,paints)


def knee(part):
    # Face a broad low circular joint forward as in 0268-70. Its
    # short diagonal repeats the existing line below the door, with
    # a narrower step and daylight between it and the lower return.
    def button(c,axis,r):
        a=V(c)
        d=V(axis).normalized()
        m=[(-.64,.76,COAT),(-.47,.97,CAST),(-.33,1.,CAST),(.38,.968,CAST),
           (.49,.87,CAST),(.51,.63,TRIM),(.55,.57,DARK),(.55,.475,COAT),
           (.61,.46,TRIM),(.63,.352,TRIM),(.605,.278,LINE),(.50,.245,LINE)]
        part.sweep([a+d*(t*r)for t,s,k in m],[s*r for t,s,k in m],
                   [k for t,s,k in m[:-1]],20,fixed=d)
    button((-1.156,1.112,.787),(.96,.34,-.046),.053)
    # Wide cheek just behind the corner of the door. The rounded lug
    # projects below this shoulder in 0270, with wire detail farther out.
    # The face itself is improvised under the cast shadow.
    silhouette=[(.979,.933),(1.051,.966),(1.126,.862),(1.151,.797),
                (1.146,.773),(1.112,.745),(1.047,.756),(1.006,.794),(.971,.877)]
    start=len(part.points)
    m=len(silhouette)
    for off,scale in ((-.045,.88),(-.035,1.),(-.010,1.),(0,.93)):
        for y,z in silhouette:
            x=-1.153+.17*(z-.789)+.135*(1.11-y)+off
            part.points.append(V((x,1.050+(y-1.050)*scale,.854+(z-.854)*scale)))
    # The boundary traces clockwise in the yz plane.
    part.faces.append((tuple(range(start,start+m)),COAT,False))
    for k,shade in enumerate([COAT,CAST,COAT]):
        row=start+m*k
        for i in range(m):
            a=row+i
            b=row+(i+1)%m
            part.faces.append(((a,a+m,b+m,b),shade,False))
    part.faces.append((tuple(reversed(range(start+3*m,start+4*m))),CAST,False))
    # Round end of the canted small link. Preserve the slender opening.
    button((-1.309,.972,.640),(.93,.35,-.051),.027)
    p=V((-1.341,.961,.650))
    band(part,p,(-1.207,.91,.861),[(0,.022,DARK),(.035,.027,CAST),(.058,.027,CAST),
                (.072,.019,COAT),(.149,.018,CAST),(.153,.022,DARK)],10)
    # Strengthen the top leg as it disappears behind the cover.
    slab(part,(-1.181,1.094,.805),(-1.093,.986,.966),.037,.042,CAST,.009,end=1.14)
    slab(part,(-1.309,.968,.662),(-1.158,.883,.931),.026,.034,CAST,.009,end=.75)
    slab(part,(-1.338,.950,.662),(-1.223,.887,.866),.012,.019,COAT,.005,end=.70)
    slab(part,(-1.156,1.055,.836),(-1.089,1.002,.913),.018,.019,CAST,.004,end=.55)
    # Step across the cast beam, then the smaller dark relief exposing
    # the rounded central neck in the 0295 view.
    a=V((-1.47,1.099,.624))
    b=V((-1.298,1.105,.65))
    band(part,a,b,[(0,.036,COAT),(.007,.052,TRIM),(.023,.057,CAST),
         (.065,.058,COAT),(.069,.061,DARK),(.079,.061,CAST),
         (.085,.058,TRIM),(.088,.057,CAST),(.109,.053,COAT),(.121,.046,COAT)])
    # Pair of narrow ridges picking up a rim light along the arm.
    slab(part,(-1.438,1.052,.604),(-1.317,1.056,.64),.006,.009,TRIM,.0018,end=.65)
    slab(part,(-1.416,1.051,.652),(-1.299,1.053,.681),.007,.009,COAT,.0018,end=.72)


def markings():
    part=Relief()
    foot=V((-1.445,1.128,.734919))
    axis=(V((-1.256,.790,1.475))-foot).normalized()
    radial=V((-.736,.677,.043))
    radial=(radial-axis.dot(radial)*axis).normalized()
    around=axis.cross(radial)
    # Raised paint band on SP18. The dark rectangular note in the later
    # taxi views is retained without inventing a service legend.
    def mark(start,end,left,right,slot):
        rows=9
        base=len(part.points)
        for r in [.063,.066]:
            for d in [start,end]:
                for i in range(rows):
                    a=left+i*(right-left)/(rows-1)
                    part.points.append(foot+d*axis+r*(radial*cos(a)+around*sin(a)))
        def face(*ids):part.faces.append((tuple(base+j for j in ids),slot,False))
        for i in range(rows-1):
            face(i,i+rows,i+rows+1,i+1)
            face(2*rows+i,2*rows+1+i,3*rows+1+i,3*rows+i)
            face(i,i+1,i+1+rows*2,i+rows*2)
            face(rows+i,3*rows+i,3*rows+i+1,rows+i+1)
        face(0,rows*2,rows*3,rows)
        face(rows-1,2*rows-1,4*rows-1,3*rows-1)
    mark(.463,.507,-.446,.465,DARK)
    mark(.461,.479,-.729,-.581,LINE)
    band(part,foot,foot+axis,[(.598,.063,COAT),(.600,.066,TIP),
                              (.617,.066,CAST),(.619,.063,CAST)],28)
    # Pair of subdued side catches at different levels.
    for t,h in [(.455,.012),(.634,.016)]:
        v=foot+t*axis
        k=V((.86,.49,.03))
        k=(k-axis*k.dot(axis)).normalized()
        band(part,v,v+k,[(.064,h,DARK),(.077,h,COAT),(.082,h*.71,TRIM),(.083,h*.56,DARK)],8)
    return part


def cheek():
    p=Relief()
    knee(p)
    # Strengthen the two narrow existing returns. Taper towards
    # the old joint and leave its visible round face exposed.
    beam=V((-1.464,1.072,.615))
    band(p,beam,(-1.339,.991,.634),[(0,.030,COAT),(.011,.037,CAST),
             (.025,.040,TRIM),(.031,.040,COAT),(.037,.035,CAST),(.080,.034,CAST),
             (.094,.035,COAT),(.097,.039,TRIM),(.111,.039,CAST),
             (.125,.038,CAST),(.146,.033,COAT),(.151,.031,COAT)],14)
    slab(p,(-1.446,1.039,.626),(-1.371,.985,.642),.004,.007,COAT,.0018,end=.75)
    slab(p,(-1.339,.992,.631),(-1.200,.902,.867),.022,.024,COAT,.006,end=.65)
    slab(p,(-1.343,1.012,.633),(-1.204,.922,.858),.005,.012,TRIM,.0019,end=.74)
    # Broad dark knee at the outer edge of the door. Three short
    # stepped shoulders connect it to the former slender vertical.
    slab(p,(-1.425,1.102,.614),(-1.284,1.106,.664),.041,.042,CAST,.012,end=.88)
    slab(p,(-1.293,1.106,.653),(-1.184,1.104,.781),.032,.039,COAT,.012,end=.76)
    slab(p,(-1.309,1.147,.667),(-1.187,1.143,.782),.009,.035,CAST,.004,end=.8)
    slab(p,(-1.284,1.067,.683),(-1.183,1.069,.782),.009,.014,TRIM,.003,end=.72)
    p.boss(-1.295,.663,1,[(1.048,.025),(1.052,.033),(1.083,.034),(1.125,.034),
                           (1.152,.033),(1.158,.028),(1.159,.022),(1.161,.014)],
           [TRIM,CAST,COAT,CAST,TRIM,COAT,DARK],16)
    p.boss(-1.295,.663,1,[(1.042,.008),(1.044,.013),(1.057,.013)],[TRIM,DARK],6)
    # Stepped transition from the hub into the lower beam.
    for x,z,base,rad in [(-1.41,.627,1.10,.038),(-1.361,.643,1.12,.044)]:
        p.boss(x,z,1,[(base-.048,rad*.83),(base-.035,rad),(base-.024,rad),
                      (base-.019,rad*.91),(base+.033,rad*.91),(base+.036,rad*.83)],
               [DARK,TRIM,CAST,CAST,DARK],16)
    # Canted raised face below the exposed near-side connection.
    slab(p,(-1.313,1.070,.649),(-1.411,1.071,.645),.011,.012,DARK,.003)
    p.sweep([(-1.45,1.095,.594),(-1.423,1.089,.571),(-1.402,1.078,.567),
             (-1.351,1.068,.583),(-1.319,1.071,.604),(-1.306,1.082,.643)],
             [.005,.004,.004,.004,.004,.005],[TRIM,LINE,LINE,TRIM,LINE],9)
    return p


def lines():
    p=Relief()
    # The double arc silhouetted against the light in 0270 is the main
    # cue. The exact far return behind the wheel is obscured in the film.
    p.sweep([(-1.396,1.031,1.004),(-1.368,1.089,.994),(-1.323,1.123,.953),
             (-1.288,1.171,.894),(-1.276,1.199,.823),(-1.287,1.202,.762),
             (-1.315,1.191,.718),(-1.355,1.168,.695),(-1.397,1.131,.667),
             (-1.423,1.112,.642)],[.010,.008,.006,.006,.006,.006,.006,.007,.008,.009],
            [CAST,TRIM,LINE,LINE,LINE,LINE,LINE,LINE,DARK],10)
    p.sweep([(-1.372,1.066,1.001),(-1.341,1.102,.976),(-1.312,1.147,.924),
             (-1.30,1.162,.879),(-1.296,1.171,.825),(-1.302,1.176,.798),
             (-1.315,1.157,.756),(-1.345,1.124,.715),(-1.398,1.113,.633)],
            [.0075,.006,.0045,.0045,.0045,.0045,.0045,.005,.006],
            [DARK,LINE,LINE,LINE,TRIM,LINE,DARK,LINE],8)
    slab(p,(-1.287,1.199,.833),(-1.302,1.168,.842),.0065,.008,TRIM,.002)
    band(p,(-1.371,1.084,.995),(-1.323,1.123,.953),
         [(0,.009,TRIM),(.008,.010,DARK),(.018,.010,BARE),(.022,.008,TRIM)],8)
    # A restrained line against the shorter diagonal in the far view.
    p.sweep([(-1.414,1.08,.593),(-1.41,1.045,.571),(-1.377,1.017,.576),
             (-1.35,.993,.597),(-1.325,.975,.632),(-1.312,.952,.686)],
            [.0045,.004,.004,.004,.004,.005],[LINE,TRIM,LINE,LINE,DARK],8)
    return p


def lower_dress():
    p=Relief()
    # Edge highlight and darker hinge on the bent rear lower outline.
    p.boss(-1.664,.912,1,[(1.042,.023),(1.047,.034),(1.078,.035),(1.104,.034),
                           (1.112,.025),(1.113,.019),(1.117,.012)],
           [DARK,CAST,COAT,TRIM,CAST,DARK],16)
    p.boss(-1.664,.912,1,[(1.036,.009),(1.040,.015),(1.05,.014)],[TRIM,DARK],6)
    slab(p,(-1.507,1.087,.697),(-1.655,1.077,.899),.015,.025,CAST,.004,end=.96)
    slab(p,(-1.651,1.068,.921),(-1.417,.991,.998),.015,.026,CAST,.004,end=.78)
    slab(p,(-1.628,1.083,.929),(-1.476,1.039,.981),.006,.009,TRIM,.002)
    p.sweep([(-1.576,1.095,.637),(-1.600,1.079,.702),(-1.636,1.063,.778),
             (-1.681,1.058,.848),(-1.697,1.06,.895),(-1.689,1.064,.92),
             (-1.649,1.079,.927)],[.006]*7,[DARK,LINE,LINE,LINE,TRIM,DARK],8)
    return p


def apply():
    s=bpy.context.scene
    root=s.objects['TJ • Root']
    assert s.frame_current==1
    paints=[paint('Enamel',(.188,.207,.205),.29,.448,.18),
            paint('Nickel',(.324,.324,.287),.57,.354,.28),
            paint('Wash',(.064,.070,.069),.38,.443,.27),
            paint('Polished',(.695,.736,.744),.69,.196,.041),
            paint('LegCast',(.113,.127,.123),.39,.473,.23),
            paint('Return',(.019,.022,.024),.09,.53,.11),
            paint('Catch',(.436,.351,.089),.27,.484,.206)]
    added={}
    for side,sg in [('L',1),('R',-1)]:
        ctrl=s.objects['CTRL_TJ_MainSupport_'+side]
        cuff=s.objects['SM_TJ_Cuff_'+side]
        sleeve(cuff,root,paints)
        upper_dress(s,root,side,paints)
        shape_return(s,root,side,sg,paints)
        for key,part in [('Tie',cheek()),('Line',lines()),('Arm',lower_dress()),('Cast',markings())]:
            if sg<0:
                for v in part.points:v.y*=-1
                part.faces=[(tuple(reversed(f)),k,smooth)for f,k,smooth in part.faces]
            name='SM_TJ_V4_Main'+key+'_'+side
            assert name not in s.objects
            added[name]=part.attach(name,ctrl,root,cuff.users_collection[0],paints)
    return dict(added=added,changed=[k+'_'+side for k in ['Cuff','Leg','BrightCore','MainBand0','MainBand1','MainBand2','Strut','MainCuffCatch0','MainCuffCatch1','MainCuffCatch2'] for side in 'LR'],provisional='Depth, tube path and finish. See 0268, 0270, 0293 and 0295.')
