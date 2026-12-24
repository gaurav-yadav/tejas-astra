"""V10. Original surface artwork on the fixed skin around the two brakes.

Use with the V9 skin. Work in two oblique projections in model space,
matching the painted corners to the existing aperture. All dot counts,
wear and shifts in sheen are estimates. No photographic pixels are used.
"""
from pathlib import Path
from math import pi, sin, cos, tau

FILE = 'V10-quarters.png'
START = 1.68
SPAN = 4.096
HEIGHT = 1.024
OFFSET = .305
SIZE = (4096, 2048)


def flank(s, port):
    # The second coordinate follows the side of the aircraft rather
    # than the image horizon. It increases towards the wing.
    rng = s.r

    def local(x, y):
        return x, y + OFFSET + (0 if port else HEIGHT)

    def line(path, w, c):
        s.line([local(*u) for u in path], w, c)

    def tint(path, a, b):
        # Little paint variation. Most of the change is in roughness.
        s.poly([local(*u) for u in path], (a, b, 128))

    def wear(x, d, length, width, tone, shift=0.):
        s.streak(*local(x, d), length, width, tone, shift)

    def run(a, b, count, skip=(), polish=(), diameter=.0095, fade=.17):
        for i in range(count):
            if i in skip:
                continue
            step = i / max(count-1, 1)
            x, d = [v + (w-v)*step + rng.uniform(-.00056, .00056) for v, w in zip(a, b)]
            r = diameter * rng.uniform(.438, .584)
            gleam = i in polish
            if rng.random() < fade and not gleam:
                continue
            u, v = local(x, d)
            if gleam:
                s.ellipse(u, v, r*1.23, r*1.19, (102,147,91))
                s.ellipse(u, v, r, r, (235,54,181))
                s.ellipse(u, v, r*.70, r*.71, (228,69,165))
                s.ellipse(u+r*.16, v-r*.21, r*.49, r*.48, (251,53,171))
                if rng.random() > .28:
                    s.line([(u-.43*r,v+.21*r),(u+.36*r, v-.10*r)], .0014, (99,127,118))
            elif rng.random() < .34:
                s.dot(u,v,r,kind='flush',dark=rng.randint(54,94),angle=rng.random()*pi)
            else:
                s.dot(u,v,r,dark=rng.randint(46,78),kind='small')
            if rng.random() < .33:
                wear(x+.002,d,rng.uniform(.014,.056),.0029,rng.uniform(9,27),rng.uniform(-.003,.003))

    # Subtle panel-scale changes, including a soft buffed patch behind
    # the small glint on the starboard side of LA-5021 (f20180).
    tint([(2.57,.138),(2.94,.102),(3.16,.129),(3.28,.320),(2.68,.387)],164,134)
    tint([(3.176,-.168),(3.724,-.185),(3.851,.307),(3.282,.319)],171,121)
    tint([(3.751,-.149),(4.102,-.184),(4.071,.094),(3.812,.127)],167,135)
    tint([(4.135,.352),(4.261,.304),(5.014,.25),(5.244,.232),
          (5.306,.304),(5.214,.412),(4.358,.455)],165,136)
    tint([(5.018,-.197),(5.165,-.184),(5.348,.168),(5.31,.194),(5.019,.24)],170,119)
    for i in range(78):
        x = rng.uniform(2.64,4.09)
        d = rng.uniform(-.136,.298)
        if 3.188 < x < 3.878 and not port:
            d = .062 + rng.gauss(0,.043)
            a = rng.uniform(-17,9)
        else:
            a = rng.uniform(-5,6)
        width = rng.uniform(.004,.058)
        wear(x,d,rng.uniform(.075,.358),width,a,rng.uniform(-.031,.039))
    for x, d in ((2.488,.204),(3.141,.042),(4.561,.343),(5.174,.211)):
        wear(x,d,.193,.021,14,-.006)
        wear(x+.009,d-.003,.100,.004,19,-.001)
        wear(x+.022,d-.009,.096,.002,-17,-.004)

    # 0104 and 0296. The fine line along the lower edge of the brake
    # continues in each direction. The projected height changes with taper.
    fore = [(2.124,.419),(2.76,.393),(3.239,.372),(3.702,.346),(4.125,.314),(4.261,.3034)]
    last = [(5.014,.2481),(5.218,.231),(5.31,.219),(5.343,.205)]
    for path in (fore,last):
        line(path,.004,(178,108,144))
        line(path,.0022,(116,159,77))
    line([(3.708,.346),(3.755,.422),(3.746,.484)],.0020,(137,144,98))
    line([(5.343,.205),(5.371,.299),(5.372,.347)],.0018,(128,147,93))
    run((2.227,.396),(2.826,.372),14,(5,11),(10,) if port else (),.008)
    run((2.891,.370),(3.665,.328),18,(3,8,10,12),(13,) if port else (2,9,15),.0086)
    run((3.24,.393),(3.665,.365),11,(6,),(7,),.0081,.131)
    run((3.735,.364),(4.061,.338),8,(1,6),(),.0082,.121)
    run((3.737,.324),(4.053,.3),8,(2,),(5,) if port else (),.009)
    run((3.774,.428),(3.785,.473),3,(),(),.008)
    run((4.241,.325),(5.001,.268),17,(3,13),(1,5,10) if port else (4,5,16),.0092,.058)
    run((5.055,.264),(5.285,.241),6,(3,),(5,) if port else (),.0087)
    run((4.116,.337),(4.188,.331),3,(),(1,),.0094)
    run((5.04,.054),(5.034,.198),4,(1,),(),.0077)
    wear(4.233,.302,.441,.011,11,-.031)
    wear(4.76,.270,.204,.0028,19,-.015)
    wear(4.274,.317,.1,.0022,-29,-.008)
    wear(5.029,.243,.224,.0063,14,-.022)

    # At f02530 the left side has sparse single points. At 0841 the right
    # has brighter marks running across the fixed bridges between the tabs.
    run((4.130,-.088),(4.111,.213),10,(3,4,5,7),
        (1,6,8) if not port else (2,8),.0115 if not port else .0087,.1)
    run((4.131,-.122),(4.222,-.123),4,(1,),() if port else (0,2,3),.00925)
    run((4.122,.056),(4.239,.05),5,(),(1,3,4) if not port else (0,),.0118,.062)
    if not port:
        run((4.122,.08),(4.232,.074),5,(3,),(0,2),.009)
    run((4.123,.250),(4.242,.241),5,(),(0,2,4) if not port else (),.0114,.042)
    run((4.119,.296),(4.236,.289),5,(3,),(2,4) if not port else (1,),.0096)
    wear(4.089,.051,.116,.0086,-18,-.004)
    wear(4.104,.217,.080,.0056,24,-.002)
    wear(4.11,.227,.036,.0033,-21)
    if not port:
        wear(4.107,.084,.142,.0054,16,-.004)
        wear(4.112,.261,.120,.007,-16,-.008)

    # Only a few short glints across the shoulder. These marks are spaced
    # from the yellow V6 paint, hood and previous vertical seam rows.
    run((2.289,-.133),(2.508,-.114),6,(2,),(),.008)
    run((2.568,.184),(2.605,.354),6,(1,),() if not port else (3,),.0075)
    run((3.256,-.098),(3.268,.085),5,(),(3,) if not port else (),.0085)
    run((3.508,-.119),(4.019,-.163),12,(2,8),(),.0077,.32)
    run((3.307,.119),(3.693,.108),8,(4,),(),.0079,.18)
    for i in range(19):
        x = rng.uniform(2.60,4.09)
        d = rng.uniform(.023,.320)
        line([(x,d),(x+rng.uniform(.002,.011),d+.0004)],
             rng.uniform(.0008,.0022),(rng.randint(180,211),rng.randint(84,117),128))


    # 0104 and f02530 resolve a red circle above the port shoulder.
    # 0841 and Singapore show a lighter circle ahead of the right hood.
    x, d = (1.953,.093) if port else (2.270,.236)
    u, v = local(x,d)
    s.ellipse(u,v,.052,.048,(143,143,102))
    s.ellipse(u,v,.049,.045,(170,132,139))
    s.ellipse(u,v,.046,.042,(162,120,116))
    for i in range(10):
        ang=tau*(i+.13)/10
        if i in (6,7) and not port:
            continue
        s.dot(u+.041*cos(ang),v+.037*sin(ang),.0036,48,'small')
    if port:
        s.ellipse(u,v,.017,.014,(86,114,61))
        s.ellipse(u,v,.012,.010,(111,96,99))
        s.dot(u-.0024,v,.0062,46,'head')
        line([(x-.024,d-.003),(x-.014,d-.003)],.0025,(241,86,157))
        for i in range(4):
            length=(.072,.051,.068,.04)[i]
            line([(1.873-length,.073+i*.006),(1.873,.073+i*.006)],
                 .0021,(87,149,122))
        line([(1.791,.061),(1.876,.061),(1.885,.084),(1.804,.084),(1.791,.061)],
             .0024,(96,144,101))
        line([(1.77,.053),(1.786,.071)],.0033,(96,134,111))
        line([(1.77,.071),(1.786,.053)],.0033,(96,134,111))
    else:
        for i in range(44):
            angle=rng.random()*tau
            dist=rng.random()*.035
            s.ellipse(u+dist*cos(angle),v+dist*sin(angle),.0014,.0011,
                      (rng.randint(137,185),108,122))
        # The yellowish rub stops at the first vertical row.
        wear(3.134,.037,.65,.052,31,-.012)
        wear(3.184,.041,.32,.016,19,-.01)
        wear(3.618,.044,.25,.012,-26,-.016)
        wear(3.642,.041,.20,.007,-28,-.007)
    line([(2.292,-.089),(2.334,.082),(2.366,.24),(2.385,.418)],
         .002,(118,142,91))
    run((2.329,.026),(2.396,.397),11,(5,9),(),.0078,.13)
    if port:
        line([(1.804,.239),(2.033,.247),(2.363,.232)],.002,(127,133,102))
        run((1.792,.257),(2.335,.249),13,(4,),(),.0079,.15)


def artwork():
    from surface_art import Sheet, BASE
    from PIL import Image, ImageDraw, ImageFilter
    path=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'/FILE
    s=Sheet((START,0,SPAN,2*HEIGHT),SIZE,100296)
    flank(s,True)
    flank(s,False)
    s.save(path, noise=(3.9,2.02,1.23),rough=1.6)
    # Fade the patch into the previous coating well before either
    # projected island ends. The rest of the aeroplane samples a flat texel.
    mask=Image.new('L',SIZE)
    ink=ImageDraw.Draw(mask)
    for j in (0,1):
        def point(x,d):
            return round((x-START)*1000),round((j*HEIGHT+OFFSET+d)*1000)
        ink.polygon([point(x,y) for x,y in
                    [(1.749,-.145),(3.202,-.13),(4.241,-.167),(5.364,-.171),
                     (5.61,.1),(5.585,.353),(5.136,.477),(3.612,.566),(1.747,.539)]],255)
    mask=mask.filter(ImageFilter.GaussianBlur(27))
    with Image.open(path) as paint:
        out=Image.composite(paint,Image.new('RGB',SIZE,BASE),mask)
    out.save(path,compress_level=7)


def apply():
    import bpy
    import coating
    b=bpy.context.scene.objects['SM_TJ_Body']
    assert b.parent.name=='TJ • Root' and b.data.users==1
    assert b.data.materials[0].name=='M_TJ_V6_Airframe'
    def project(ob):
        def uv(face,points):
            y=face.center.y
            if face.material_index or abs(y)<.095 or face.center.z<1.858 or face.center.x > -1.65:
                return [(.003,.003)]*len(points)
            offset=OFFSET + (0 if y>0 else HEIGHT)
            return [((-p.x-START)/SPAN,
                     1-(offset + .60*abs(p.y)-.80*(p.z-2.02))/(2*HEIGHT))
                    for p in points]
        return uv
    img=coating.texture('TJ • V10 • Brake surround',FILE)
    return coating.seat_rows([b],'V10Quarter',img,project,contrast=.99,rough=.741,
                             relief=.00387,strength=.452)


if __name__=='__main__':
    artwork()
