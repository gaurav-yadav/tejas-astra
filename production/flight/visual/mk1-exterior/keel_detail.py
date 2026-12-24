"""V12. Original pigment, highlights, pressed marks and nonuniform wear.
Fly-under 14:16.2–14:16.5. The end accents and dark oblong have visual
depth in the game. The source gives little evidence for exact relief.
"""
from math import sin,cos
from pathlib import Path

FILE='V12-web.png'
# The centre sheet has a spare band on either side for the four door tips.
ORIGIN=(-2.5,-.47)
BOUNDS=(*ORIGIN,2.20,.94)

def artwork():
    from surface_art import Sheet
    d=Sheet(BOUNDS,(2640,1128),20533,2)
    d.poly([(-2.428,-.34),(-1.726,-.226),(-1.685,-.19),
            (-1.678,.199),(-1.722,.265),(-2.423,.328)],(162,137,132))
    d.trace([(-2.357,-.325),(-2.347,-.09),(-2.347,.110),(-2.335,.328)],.0025,93,86)
    d.trace([(-1.606,-.247),(-1.606,-.098),(-1.64,-.063),(-1.64,.084),(-1.606,.121),(-1.606,.245)],.002,120)
    for s in (-1,1):
        d.run((-2.340,s*.041),(-2.344,s*.298),6,.0033,62)
        d.run((-1.619,s*.131),(-1.619,s*.226),3,.0032,79,drop=0)
        d.run((-1.583,s*.221),(-.981,s*.221),12,.0035,67)
        d.run((-.97,s*.215),(-.97,s*.060),4,.0038,54)
        d.run((-.842,s*.207),(-.842,s*.061),4,.0036,59)
    d.hatch(-2.235,-.208,.14,.102,.013,168,108)
    d.hatch(-2.209,-.062,.131,.13,.011,164,121)
    d.hatch(-2.217,.068,.118,.106,.006,158,111)
    d.hatch(-2.037,-.213,.126,.114,.009,165,114)
    d.box(-2.033,-.161,.040,.007,(234,102,141),.0014)
    d.ellipse(-2.029,-.161,.006,.004,(251,82,159))
    d.run((-2.322,-.114),(-2.319,.121),5,.0033,78,'flush')
    for x,y in [(-2.246,-.148),(-2.211,-.037),(-2.209,.098),(-2.087,-.221)]:
        d.line([(x,y),(x+.04,y)],.0032,(145,120,114))
        d.line([(x+.008,y+.007),(x+.03,y+.007)],.0025,(187,107,137))
    # The dark V1 double patch and four strips sit over these discontinuous
    # footprints. Keep the stepped highlights narrow so the openings stay crisp.
    d.hatch(-2.013,.104,.126,.308,.009,118,71,.0027,151)
    for i in range(4):
        x=-1.439+i*.0814
        d.box(x,0,.023,.262,(127,154,81),.01)
        for s in (-1,1):
            a=s*.119
            d.line([(x-.010,a*.6),(x-.010,a)],.0025,(192,119,155))
            d.streak(x+.012,a,-.087,.015,8+i*1.3)
        d.streak(x,.02,-.095,.124,9)
    d.hatch(-1.845,.134,.092,.065,.029,147,102,.0019,136)
    d.hatch(-1.713,.155,.082,.076,.012,161,89)
    d.hatch(-1.713,-.150,.08,.075,.013,161,114)
    d.trace([(-1.732,-.143),(-1.732,-.085)],.0025,78,73)
    d.line([(-1.739,-.124),(-1.739,-.111)],.005,(113,134,110))
    for x,y,a in [(-2.19,.058,-.69),(-1.888,-.208,.55),(-1.713,.152,-.46)]:
        d.dot(x,y,.027,93,'dome',a)
        d.streak(x-.013,y,-.082,.021,15)
    for x,y in [(-1.674,.147),(-1.687,.115),(-1.697,.089),(-1.715,.052),
                (-1.652,.128),(-1.662,.095),(-2.085,-.064)]:
        d.dot(x,y,.0057,63,'head',d.r.random()*3.14)
    # The much fainter strips either side of the forward catch.
    d.hatch(-.907,0,.135,.433,.018,166,129,.0019,119)
    d.dot(-.912,-.005,.021,72,'dome')
    d.dot(-.928,-.103,.014,39,'cup')
    d.dot(-.921,.097,.0091,35,'cup')
    d.trace([(-.939,-.1),(-.946,-.117)],.0036,79)
    d.box(-.95,-.103,.017,.007,(219,80,146),.002)
    d.run((-.735,-.218),(-.735,.214),7,.0029,88)
    for x,y,l,r,i in [(-2.037,.179,-.218,.064,19),(-2.036,-.015,-.242,.036,16),
                      (-1.845,.139,-.110,.031,22),(-1.65,-.171,-.166,.040,13),
                      (-.912,-.104,-.089,.017,15),(-.928,.097,-.129,.048,16),
                      (-.888,-.001,-.227,.045,8),(-1.63,.121,-.144,.058,18)]:
        d.streak(x,y,l,r,i)
    # Two narrower outboard ends. Independent dark nick and return edge
    # accents from f20529 and f20533, distinct from the painted numbers.
    for s in (-1,1):
        for outer,x,y,r in [(False,-.701,.401,.044),(True,-.693,.767,.029)]:
            if outer:x-=.81
            y-=.366 if outer else 0.
            def pts(items):return [(x+dx*r,s*(y+dy*r))for dx,dy in items]
            band=[(-.26,-.99),(.10,-.73),(.28,-.50),(.39,-.17),
                  (.38,.11),(.29,.46),(.096,.708),(-.244,.989)]
            d.line(pts(band),.0072,(87,144,96))
            d.line(pts(band[1:-1]),.0046,(51,142,76))
            d.ellipse(x+.413*r,s*(y-.064*r),.175*r,.214*r,(60,83,96))
            d.ellipse(x+.464*r,s*(y-.095*r),.116*r,.148*r,(141,76,152))
            d.line(pts([(.417,-.223),(.56,-.160)]),.0028,(211,66,150))
            d.streak(x-.019,s*y,-.154,.018,17)
            d.streak(x-.013,s*(y-r*.94),-.11,.008,20)
            for i in range(13):
                dx=d.r.uniform(-.46,-.038)
                dy=s*(y+d.r.uniform(-.71,.71)*r)
                d.streak(x+dx,dy,-d.r.uniform(.02,.08),d.r.uniform(.0018,.0055),d.r.uniform(-10,14))
    return d

def paint(k,rgb,metal,rough):
    import bpy
    m=bpy.data.materials.new('M_TJ_V12_'+k)
    m.use_nodes=True
    n=m.node_tree.nodes['Principled BSDF'].inputs
    m.diffuse_color=(*rgb,1);m.metallic=metal;m.roughness=rough
    n['Base Color'].default_value=m.diffuse_color
    n['Metallic'].default_value=metal;n['Roughness'].default_value=rough
    return m

def details(root,web):
    from mathutils import Vector as V
    from nose_leg import Relief
    from underlay import lower_skin
    from cutline import get
    A=Relief()
    z=lower_skin('V1_CentreSkin')
    mat=[paint('Pale',(.198,.251,.278),.11,.553),paint('Slate',(.147,.184,.206),.14,.512),
         paint('Dark',(.009,.014,.02),.16,.48),paint('Steel',(.415,.44,.434),.68,.30),
         paint('Notch',(.036,.049,.059),.26,.46)]
    def profile(x,y,shape,slots,ratio=1,n=16):
        # The short flared bases sink into the host. The visible rim
        # follows the local surface tangent, including at the broad crown.
        normal=V(((z(x+.002,y)-z(x-.002,y))/.004,
                  (z(x,y+.002)-z(x,y-.002))/.004,-1)).normalized()
        p=V((x,y,z(x,y)))
        A.sweep([p+normal*t for t,r in shape],[r for t,r in shape],slots,n,ratio,fixed=normal)
    for x,y,r in [(-2.19,.058,.0159),(-1.888,-.208,.018),
                  (-.911,-.006,.0128),(-1.713,.152,.0158)]:
        profile(x,y,[(-.002,r),(.002,r*1.05),(.004,r*.83),(.0079,r*.49),(.0085,r*.27)],[1,0,0,0],.96,12)
    profile(-1.845,.134,[(-.002,.035),(.004,.038),(.009,.036),(.012,.030),
                         (.011,.026),(.009,.023),(.007,.019)],[1,0,0,1,4,2],.632)
    profile(-.923,-.101,[(-.0021,.014),(.004,.013),(.007,.009),(.008,.006)],[0,1,4],.81,12)
    profile(-.923,.097,[(-.0018,.010),(.002,.0095),(.0026,.006)],[1,4],.748,10)
    A.sweep([(-1.849,.124,z(-1.845,.134)-.007),(-1.842,.144,z(-1.845,.134)-.009)],
            [.0033,.0032],3,8)
    # The painted bracket on the fixed skin is close to the transverse
    # end of the panel. Bring it directly onto the fixed web.
    marks=get('V2_KeelMarks').data
    old=lower_skin('Body')
    for v in marks.vertices:
        x,y,h=v.co
        if x<-.21 and y>.125:
            xx=x-.145;yy=y+.008
            v.co=(xx,yy,h+z(xx,yy)-old(x,y))
    marks.update()
    return A.attach('SM_TJ_V12_CentreHeads',root,root,web.users_collection[0],mat)

def apply():
    import bpy,coating
    from cutline import get
    s=bpy.context.scene;s.frame_set(337);bpy.context.view_layer.update()
    root=get('Body').parent;inv=root.matrix_world.inverted()
    web=get('V1_CentreSkin')
    im=coating.texture('TJ • V12 • Closed belly',FILE)
    uv='UV_V12Web'
    mat=coating.layer(bpy.data.materials['M_TJ_DoorPaint'],'V12Web',uv,im,contrast=1.,
                      rough=.76,relief=.0043,strength=.46)
    for ob in [web,get('V05_DoorFairing_L'),get('V05_DoorFairing_R')]:
        T=inv@ob.matrix_world
        def project(p,points):
            r=[]
            for point in points:
                x,y,z=T@point
                if abs(y)>.6:
                    x-=.81;y-=.366 if y>0 else -.366
                a=(x-ORIGIN[0])/BOUNDS[2];b=1-(y-ORIGIN[1])/BOUNDS[3]
                assert 0<a<1 and 0<b<1,(ob.name,x,y)
                r.append((a,b))
            return r
        coating.attribute(ob,uv,project)
        ob.data.materials[0]=mat
    marks=get('V1_LowerSlots').data
    marks.materials[0]=paint('ApertureRim',(.023,.032,.041),.18,.59)
    marks.materials[1]=paint('Aperture',(.003,.0045,.0073),.04,.74)
    marks.materials[3]=paint('Divider',(.425,.444,.423),.66,.317)
    tris=details(root,web)
    s.frame_set(1);bpy.context.view_layer.update()
    return dict(image=im.name,triangles=tris,source=['f20529','f20533'],interpretation='Local relief, colour and contours')

if __name__=='__main__':
    artwork().save(Path(__file__).resolve().parents[4]/'.research'/'mk1-exterior'/'art'/FILE)
