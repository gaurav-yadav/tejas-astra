"""Appearance only. Fixed, removable raised profile inside the rear arc.

Compare port J, H, L with the IAF 32.8 s and right K open views. They
establish a raised, light-edged silhouette, a sloping top and a few slender
lines. No mechanical interpretation of the hidden portion. Width, colour,
small details and where the stationary and moving parts meet are provisional.
"""
from math import pi,cos,sin
from mathutils import Vector as V
from parts import Part, finish, s, root
import bpy

def apply():
    deck=s.objects['SM_TJ_AftDeck']
    assert deck.parent==root and len(deck.data.vertices)==40
    assert s.frame_current==1 and s.objects['SM_TJ_AftFrame'].parent.name=='CTRL_TJ_Canopy'
    group=bpy.data.collections['11E · Recesses and trim']
    result=[]
    def add(p):
        obj=p.finish()
        if p.name!='RearCover' and p.b:
            for mod in obj.modifiers:
                if mod.type=='BEVEL':mod.segments=1
        obj['Mac visual']='02 · Fixed rear cover study. J, H, K, L and IAF 00:32.8. Profile and finish estimated.'
        result.append(obj.name)
        return obj
    # Each face treatment is independent of the exterior paint and shared trim.
    finish('RearPorcelain','b7bdbb',.46,.07)
    finish('RearInset','787f82',.52,.09)
    finish('RearSide','657176',.51,.06)
    finish('RearPlate','465157',.53,.09)
    finish('RearLip','889a9e',.49,.12)
    finish('RearFitting','637b80',.44,.3)
    finish('RearCable','22282b',.6,.02)
    finish('RearCuff','497b7b',.48,.08)
    # The original shelf forms the base. The forward wall sits behind the pad.
    # Rounded shoulder, nearly vertical faces and a shallow slope to the front.
    def height(x):
        return 2.793-(x-2.215)*.426
    def cross(x,half,base,top,rad):
        y=half
        points=[(-y+.009,base),(y-.009,base),(y,base+.013)]
        for a in [j*pi/24 for j in range(13)]:
            points.append((y-rad+rad*cos(a),top-rad+rad*sin(a)))
        points.extend([(-u,v) for u,v in points[3:][::-1]])
        points.append((-y,base+.013))
        return [(x,u,v) for u,v in points]
    p=Part('RearCover',group,.0021)
    sections=[(2.194,.127,2.565),(2.211,.128,2.552),(2.234,.128,2.547),
              (2.401,.128,2.471),(2.423,.128,2.463)]
    p.rows([cross(x,y,z,height(x),.030) for x,y,z in sections],'RearPorcelain')
    cover=add(p)
    for f in cover.data.polygons:
        f.use_smooth=len(f.vertices)==4 and abs(f.normal.z)>.02
    # Muted, flat inset leaves a pale band on all four sides even at low resolution.
    for side,sign in [('L',1),('R',-1)]:
        p=Part('RearInset_'+side,group,0,lambda u,v,w:V((u,w*sign,v)))
        p.prism([(2.253,2.55),(2.391,2.501),(2.393,2.507),
                 (2.393,height(2.393)-.036),(2.389,height(2.389)-.032),
                 (2.255,height(2.255)-.032),(2.251,height(2.251)-.036),(2.251,2.555)],
                .1271,.1291,'RearInset')
        for x in (2.241,2.404):
            for z in (height(x)-.049,height(x)-.165):
                p.cyl(x,z,.1286,.00215,.0018,'RearSide',8)
        add(p)
    # Closed forward insert with a short upper return and a muted ribbed lower panel.
    p=Part('RearFront',group,.00028,lambda u,v,w:V((w,u,v)))
    p.box(0,2.592,2.425,.226,.195,.012,'RearPlate',.023)
    p.box(0,2.642,2.430,.214,.080,.006,'RearSide',.008)
    p.box(0,2.580,2.436,.219,.007,.013,'RearLip',.002)
    p.box(0,2.542,2.434,.206,.071,.008,'RearInset',.006)
    for sg in [-1,1]:
        for j in range(8):
            p.box(sg*(.042+.007*j),2.542,2.438,.0023,.048,.0031,'RearPlate')
        for y in (.105,.058):
            p.cyl(sg*y,2.583,2.442,.0035,.0025,'Spun',10)
    add(p)
    # Recessed pull visible in the sloped surface in K. Keep small enough to
    # clear the shell all the way through the inherited opening sweep.
    p=Part('RearTop',group,.00042,lambda x,y,z:V((x,y,height(x)+z)))
    p.box(2.383,0,.0008,.038,.081,.003,'RearSide',.005)
    p.box(2.383,0,.002,.025,.065,.003,'RearPlate',.004)
    p.box(2.378,0,.005,.009,.068,.007,'RearLip',.002)
    for sg in (-1,1):
        for x in (2.259,2.398):
            p.cyl(x,sg*.086,.0006,.0025,.0019,'Spun',12)
    add(p)
    # A pale, inset return under the larger stationary arc seen over the
    # shoulder. Only the part visible beyond the central cover is represented.
    for side,sg in [('L',1),('R',-1)]:
        def yz(y,z,x):return V((x,y*sg,z))
        p=Part('RearReturn_'+side,group,.00074,yz)
        p.prism([(.111,2.800),(.178,2.774),(.227,2.742),(.279,2.695),
                (.314,2.649),(.350,2.587),(.369,2.525),(.375,2.454),
                (.339,2.445),(.332,2.512),(.315,2.565),(.286,2.621),
                (.251,2.662),(.203,2.705),(.158,2.733),(.111,2.748)],
                2.182,2.201,'RearSide')
        p.prism([(.116,2.784),(.160,2.766),(.218,2.730),(.271,2.685),
                (.306,2.641),(.337,2.584),(.354,2.541),(.321,2.535),
                (.307,2.577),(.279,2.626),(.246,2.664),(.199,2.702),
                (.154,2.729),(.116,2.743)],2.199,2.2045,'RearLip')
        for y,z in [(.159,2.749),(.244,2.692),(.311,2.608)]:
            p.cyl(y,z,2.205,.004,.004,'Spun',12)
        p.box(.218,2.623,2.211,.209,.012,.022,'RearLip',.002)
        p.box(.267,2.569,2.21,.009,.109,.014,'RearSide',.002)
        add(p)
    # Slender curves rise from the existing shelf. They end on visible
    # surfaces in the study. No glass fittings or inferred mechanism.
    def hose(part,pts,radius):
        a,b,c,d=map(V,pts)
        rows=[]
        up=V((0,1,0))
        for i in range(13):
            t=i/12;w=1-t
            m=w**3*a+3*t*w*w*b+3*w*t*t*c+t**3*d
            tangent=(w*w*(b-a)+2*t*w*(c-b)+t*t*(d-c)).normalized()
            u=up.cross(tangent).normalized()
            v=tangent.cross(u).normalized()
            rows.append([m+radius*(cos(j*pi/4)*u+sin(j*pi/4)*v) for j in range(8)])
        part.rows(rows,'RearCable')
    for side,sg in [('L',1),('R',-1)]:
        p=Part('RearRuns_'+side,group,0)
        hose(p,[(2.506,.178*sg,2.437),(2.499,.164*sg,2.570),
                (2.456,.158*sg,2.648),(2.392,.126*sg,2.648)],.0047)
        hose(p,[(2.531,.105*sg,2.421),(2.535,.138*sg,2.535),
                (2.496,.142*sg,2.571),(2.429,.093*sg,2.578)],.0034)
        p.rod((2.391,.123*sg,2.649),(2.406,.134*sg,2.648),.0092,'RearFitting',12)
        p.rod((2.401,.1317*sg,2.6487),(2.413,.1368*sg,2.647),.0079,'RearCuff',12)
        p.rod((2.423,.091*sg,2.578),(2.445,.102*sg,2.576),.0083,'RearFitting',12)
        p.rod((2.439,.099*sg,2.576),(2.450,.105*sg,2.575),.0068,'RearCuff',12)
        obj=add(p)
        for f in obj.data.polygons:f.use_smooth=len(f.vertices)==4
    return dict(created=result,mode='Additive, stationary artist study. Existing deck and moving pieces unchanged.')
