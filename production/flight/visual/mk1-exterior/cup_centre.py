"""V36 · Visual surround at the rear cap.

Use the oblique f06769, f06808 and f06824 footage for the small dip in the
opening, patchy pale lower frame and a few short flecks. The hidden depth
and far side are art estimates. All geometry uses the saved model's space.
"""
from math import cos,sin,pi
import bpy
from cutline import get
from nose_leg import Relief,slab


def mouth(base):
    m=base.data
    assert base.parent.name=='TJ • Root' and len(m.vertices)==6046
    assert len(m.polygons)==6201 and len(m.materials)==6
    # The V1 rings start one segment clockwise of the horizontal. Keep
    # the body join, UVs, outer return and the dark backing at the far end.
    for start in (840,880,920,1014):
        assert abs(m.vertices[start+9].co.y)<1.e-6
        assert abs(m.vertices[start+29].co.y)<1.e-6
    for i in range(40):
        a=(i+1)*pi/20
        c,s=cos(a),sin(a)
        # A rounded brow, soft lower corners and short flat at the foot.
        # Retain the support loop for the rectangular inset below the rim.
        low=[(.0930,2.718),(.0921,2.703),(.0891,2.689),(.0835,2.674),
             (.0757,2.6615),(.066,2.6515),(.0548,2.6441),(.0402,2.6406),
             (.0278,2.637),(.0146,2.6265),(.0,2.6253)]
        y,z=low[min(i+1,19-i)] if i<20 else (.093*abs(c),2.718-.092*s)
        if c<0:y=-y
        m.vertices[840+i].co=(-6.212,.0865*c,2.718-.086*s)
        for start,x,k in [(880,-6.376,.969),(920,-6.381,1.)]:
            m.vertices[start+i].co=(x,y*k,2.718+k*(z-2.718))
        if 5<=i<=13:
            m.vertices[1014+i].co=(-6.372,(9-i)*.016,2.598)
        else:
            m.vertices[1014+i].co=(-6.375,.097*c,2.718-.095*s)
    # Dark field recesses behind the rim. The bright outline from the old
    # central tile should not run across the new light and dark deposits.
    m.update()
    for f in m.polygons:
        if 1054<=min(f.vertices) and max(f.vertices)<1134 and f.center.z<2.625:
            f.material_index=3
        if min(f.vertices)<840 or max(f.vertices)>=1094:continue
        if any(960<=i<1014 for i in f.vertices):
            f.material_index=4
        elif any(1014<=i<1054 for i in f.vertices) and max(f.vertices)>=1054:
            f.material_index=3
        elif min(f.vertices)>=920 and max(f.vertices)>=1014:
            f.material_index=3
        elif 880<=min(f.vertices) and max(f.vertices)<960:
            f.material_index=1
    m.update()
    assert not m.validate()
    return [840,960,1014,1054]


DARK,SHADOW,GREY,BRONZE,METAL,TURN,OLIVE,PALE,BLACK=range(9)


def relief(base):
    # A deliberately shallow arrangement of coloured strokes seen through
    # the opening. Coordinates are local to this model, including depth.
    r=Relief()
    def patch(y,z,w,h,back,front,tone,corner=.0017):
        assert front>back
        slab(r,(-6.-back,y,z),(-6.-front,y,z),w/2,h/2,tone,
             min(corner,.32*min(w,h)))
    def dot(y,z,rad,back,front):
        r.sweep([(-6.-d,y,z)for d in (back,front-.0007,front,front+.0001)],
                [rad,rad,rad*.746,rad*.438],[SHADOW,BRONZE,METAL],10,fixed=(-1,0,0))
    # Dark perimeter and upper ledge. The pale frame ends at different
    # distances on either side of the lower dark rectangle in f06808.
    patch(0.,2.592,.160,.051,.369,.384,DARK,.004)
    patch(.001,2.579,.119,.045,.370,.385,BLACK,.0031)
    patch(-.0015,2.592,.118,.051,.382,.3878,BRONZE,.0021)
    patch(.0498,2.589,.021,.051,.377,.389,TURN)
    patch(.048,2.567,.029,.0142,.379,.3894,TURN)
    patch(-.005,2.563,.079,.014,.380,.3888,BRONZE)
    patch(-.052,2.589,.0165,.042,.379,.3899,TURN)
    patch(.025,2.585,.0056,.059,.386,.3901,SHADOW,.0009)
    patch(.074,2.592,.012,.042,.376,.3875,SHADOW)
    patch(.063,2.588,.018,.014,.386,.392,DARK)
    patch(.076,2.579,.009,.015,.380,.389,BRONZE)
    patch(-.063,2.601,.013,.023,.384,.3891,OLIVE)
    # Centre field. The dark hole is broken by a small silver corner, a
    # shorter shaded mark and a dark centre, all shallow relief.
    patch(-.002,2.589,.076,.033,.385,.3927,SHADOW)
    patch(-.003,2.589,.066,.026,.391,.3936,DARK)
    patch(.017,2.589,.024,.017,.393,.3952,BRONZE)
    patch(.018,2.589,.013,.009,.394,.396,GREY)
    patch(-.020,2.587,.033,.013,.393,.3963,SHADOW)
    patch(-.001,2.590,.019,.006,.394,.3974,BLACK)
    patch(-.009,2.587,.008,.007,.395,.3981,BRONZE)
    dot(.018,2.589,.0027,.3952,.3963)
    dot(.053,2.568,.00349,.388,.3906)
    dot(.0345,2.568,.0031,.387,.3904)
    # A silver line across the top, darker end inserts, a faint angled fleck below.
    patch(-.002,2.616,.145,.0065,.379,.391,SHADOW)
    r.sweep([(-6.3928,y,2.6173)for y in (-.064,-.061,.056,.063)],
           [.0025,.0036,.0036,.0029],[BRONZE,METAL,TURN],10,fixed=(0,1,0))
    patch(-.065,2.617,.0092,.016,.385,.395,TURN)
    dot(-.065,2.618,.0027,.394,.396)
    patch(.0712,2.616,.016,.010,.384,.390,BRONZE)
    patch(-.0685,2.587,.009,.027,.38,.391,OLIVE)
    patch(-.0705,2.586,.0062,.024,.389,.393,PALE)
    slab(r,(-6.3907,-.055,2.567),(-6.3931,-.048,2.596),.00225,.00203,METAL,.00079)
    slab(r,(-6.3875,-.043,2.5635),(-6.3886,-.008,2.559),.00154,.00169,TURN,.00056)
    names=['V1_ChuteWell','V1_ChuteShadow','V1_ChuteEdge','V35_Dull spacer',
           'V35_Highlights','V1_ChuteReturn','V1_ChuteField','V35_Wiped paint','V35_Dark bore']
    mats=[bpy.data.materials['M_TJ_'+k] for k in names]
    return r.attach('SM_TJ_V36_LowerFrame',base,base.parent,base.users_collection[0],mats)


def apply():
    assert bpy.app.background
    base=get('FinBase')
    return dict(locations=mouth(base),relief=relief(base),
                photo=['f06769','f06808','f06824'])
