"""Replace the visual segmentation of the V32 rear metal.

The apron sequence at 04:42 to 04:45 shows dark end breaks at roughly
clock positions, with pale folded edges in between. All offsets, widths,
pressing and the relation of the two sets are art estimates in model space.
Keep the inherited H01 ID, finish, transforms and overall opening.
"""
from math import sin, cos, pi
import bpy
from mathutils import Vector as V
from cutline import get

SHEET='H01 • Twenty sheet faces and folded edges'  # historical object path
COUNT=12
# Use twelve separate regions of the team's twenty-region H01 wear artwork.
# No stretch across a boundary or change to the original packed atlas.
STRIPS=(2,8,13,5,11,0,16,9,14,18,3,19)
RINGS=((-6.58,.414,.387),(-6.477,.445,.417),(-5.857,.550,.516))


def outward(x):
    a,b=RINGS[:2] if x<RINGS[1][0] else RINGS[1:]
    t=(x-a[0])/(b[0]-a[0])
    return tuple(p+t*(q-p)for p,q in zip(a[1:],b[1:],strict=True))


def point(x,r,s,h,sector):
    t=sector*(2*pi/COUNT)
    return V((x,(r+h)*cos(t),2.02+(s+h)*sin(t)))


class Patch:
    def __init__(self,obj):
        self.obj=obj
        assert obj.data.users==1 and obj.parent.name=='TJ • Root'
        self.local=obj.matrix_basis.inverted()
        self.verts=[]
        self.uv=[]
        self.faces=[]
        self.slots=[]
        self.smooth=[]

    def add(self,co,*coords):
        self.verts.append(self.local@co)
        self.uv.append(coords)
        return len(self.verts)-1

    def face(self,quad,slot,smooth=True):
        self.faces.append(quad)
        self.slots.append(slot)
        self.smooth.append(smooth)

    def finish(self,layers):
        m=self.obj.data
        assert [uv.name for uv in m.uv_layers]==list(layers)
        while m.uv_layers:m.uv_layers.remove(m.uv_layers[-1])
        m.clear_geometry()
        m.from_pydata(self.verts,[],self.faces)
        for f,i,s in zip(m.polygons,self.slots,self.smooth,strict=True):
            f.material_index=i
            f.use_smooth=s
        for j,name in enumerate(layers):
            layer=m.uv_layers.new(name=name,do_init=False)
            for loop in m.loops:
                layer.uv[loop.index].vector=self.uv[loop.vertex_index][j]
        m.uv_layers.active=m.uv_layers[layers[0]]
        m.uv_layers.active.active_render=True
        m.update()
        assert not m.validate()
        area=min(f.area for f in m.polygons)
        assert area>1.e-10
        return dict(vertices=len(m.vertices),faces=len(m.polygons),area=area,
                    layers=list(layers),sectors=COUNT)


def sheets():
    obj=bpy.data.objects[SHEET]
    assert len(obj.data.vertices)==7280
    skin=Patch(obj)
    assert [m.name for m in obj.data.materials]==[
        'H01 • Fold  /  satin silver','H01 • Underlap','H01 • Sheet  /  warm alloy']
    # Long, narrow step at either corner of the aft lip. A very small radius
    # catches the sun before each panel turns down into the dark backing.
    rows=[(-6.578,.158,.0095),(-6.576,.149,.0106),(-6.572,.143,.0112),
          (-6.554,.135,.0116),(-6.512,.126,.0114),(-6.490,.118,.0112),
          (-6.477,.111,.0110),(-6.473,.102,.0108),(-6.470,.092,.0106),
          (-6.467,.073,.0103),(-6.465,.028,.0101),(-6.463,.013,.0104),
          (-6.459,.009,.0106),(-6.432,.0074,.0104),(-6.274,.0062,.0087),
          (-6.102,.0059,.0072),(-5.938,.0059,.0059),(-5.879,.0063,.0051),
          (-5.865,.0064,.0048),(-5.862,.0077,.0041),(-5.861,.009,.0033)]
    cols=(0.,.011,.026,.126,.25,.375,.5,.625,.75,.874,.974,.989,1.)
    for i,tile in enumerate(STRIPS):
        top,under=[],[]
        for x,cut,h in rows:
            u=(x-rows[0][0])/(rows[-1][0]-rows[0][0])
            lip=1.-min(1.,abs(x+6.575)/.097)
            # The last edge is faintly biased, like the slight overlap in
            # f06769. The gap on the forward half remains narrow.
            start=cut*(1.04+.057*lip)
            end=1.-cut*(.96-.057*lip)
            r,s=outward(x)
            tt,bb=[],[]
            for j,w in enumerate(cols):
                v=start+w*(end-start)
                bevel=(.00134,.00036,.0)[min(j,len(cols)-j-1,2)]
                shade=(.00146+.00025*cos(i*3.7))*sin(pi*w)**2
                crown=h-bevel-shade*min(1.,(x-rows[0][0])*90.,(rows[-1][0]-x)*155.)
                uv=(.004+u*.992,(tile+.007+v*.986)/20.)
                # Retain the inherited fine edge impressions on uncut metal.
                old=(x+6.63-.034*min(1.,u*6.,(1.-u)*2.3),(i%2+.01+v*.98)*.5)
                tt.append(skin.add(point(x,r,s,crown,i+v),uv,old))
                bb.append(skin.add(point(x,r,s,max(.00077,crown-.0034),i+v),uv,old))
            top.append(tt)
            under.append(bb)
        for j in range(len(rows)-1):
            for k in range(len(cols)-1):
                fold=k in (0,len(cols)-2) or j in (0,len(rows)-2)
                skin.face((top[j][k],top[j][k+1],top[j+1][k+1],top[j+1][k]),0 if fold else 2)
                skin.face((under[j][k],under[j+1][k],under[j+1][k+1],under[j][k+1]),1,False)
            for k in (0,-1):
                side=(top[j][k],top[j+1][k],under[j+1][k],under[j][k])
                skin.face(side if k==0 else side[::-1],1,False)
        for k in range(len(cols)-1):
            for j in (0,-1):
                lip=(top[j][k],under[j][k],under[j][k+1],top[j][k+1])
                skin.face(lip if j==0 else lip[::-1],0,False)
    return skin.finish(('UV_H01','UV_Metal'))


def breaks():
    # A low dark tongue is glimpsed through each notch. The short fold on
    # the trailing end turns in towards the existing lining. Keep the
    # inherited sheet thickness modifier on these twelve open surfaces.
    obj=get('RimEdgeReturns')
    assert len(obj.data.vertices)==180 and len(obj.modifiers)==1
    patch=Patch(obj)
    ribs=[(-6.5796,.243,-.0037),(-6.5774,.242,-.0031),(-6.5758,.242,-.0034),
          (-6.545,.215,-.0038),(-6.510,.197,-.0039),(-6.477,.187,-.0040),
          (-6.462,.168,-.0039),(-6.451,.15,-.0037),(-6.442,.13,-.0043)]
    cols=(-1.,-.836,-.624,-.34,.0,.34,.624,.836,1.)
    for i in range(COUNT):
        strip=[]
        for j,(x,w,h)in enumerate(ribs):
            r,s=outward(max(x,-6.58))
            row=[]
            for f in cols:
                lift=h+.0005*abs(f)**2
                row.append(patch.add(point(x,r,s,lift,i+w*f),
                           (j/(len(ribs)-1),(i+.5+f*.445)/COUNT)))
            strip.append(row)
        for j in range(len(strip)-1):
            for k in range(len(cols)-1):
                patch.face((strip[j][k],strip[j][k+1],strip[j+1][k+1],strip[j+1][k]),
                           1 if j==0 else 0)
    return patch.finish(('UV_Base',))


def lining():
    # Darker folded intervals alternate with the broad warm centres. The
    # phase follows the dots on the left of the near-rear view at 04:42.
    obj=get('RimFoldedLining')
    assert len(obj.data.vertices)==600 and len(obj.modifiers)==1
    patch=Patch(obj)
    ribs=(.052,.057,.119,.324,.599,.818,.974)
    folds=((.004,.006),(.028,.0095),(.067,.0091),(.112,.0083),
           (.138,.0087),(.168,.0101),(.191,.0103),(.283,.0094),
           (.394,.0087),(.50,.0083),(.606,.0087),(.717,.0094),
           (.809,.0103),(.832,.0101),(.862,.0087),(.888,.0083),
           (.933,.0091),(.972,.0095),(.996,.006))
    for i in range(COUNT):
        strip=[]
        for t in ribs:
            x=-6.58+.71*t
            r,s=.398-.069*t,.372-.064*t
            row=[]
            for v,h in folds:
                row.append(patch.add(point(x,r,s,-h,i+v-.5),(t,(i+v)/COUNT)))
            strip.append(row)
        for j in range(len(strip)-1):
            for k in range(len(folds)-1):
                margin=min(k,len(folds)-2-k)
                tone=2 if margin==0 else 0 if margin<6 else [1,3,0,3,1,0,3][i%7]
                patch.face((strip[j][k],strip[j+1][k],strip[j+1][k+1],strip[j][k+1]),tone)
    return patch.finish(('UV_Base',))


def divisions():
    # Old seam curves crossed the new end gaps and could poke through the
    # exposed dark underlaps. Re-seat them on the dark backing, stopping
    # at the step. Reuse the twenty object IDs across twelve lines.
    ids=[get(f'RearDivision_{i:02}')for i in range(0,40,2)]
    rim=get('Rim')
    j=0
    for i in range(COUNT):
        # Interpolate along the *faceted* backing, not the ideal ellipse.
        a=i*40/COUNT
        k=int(a)
        def locate(r):
            base=k+40*r
            return rim.data.vertices[base].co.lerp(rim.data.vertices[base+1].co,a-k)
        front=locate(1)
        aft=locate(2)
        runs=[(.003,.932)] if i%3==0 else [(.003,.5420),(.5422,.932)]
        for lo,hi in runs:
            d=ids[j].data
            assert len(d.splines)==1 and d.users==1
            pts=d.splines[0].points
            d.bevel_depth=.00079
            for p,t in zip(pts,(lo,(lo+hi)*.5,hi),strict=True):
                p.co=(*front.lerp(aft,t),1.)
            j+=1
    assert j==len(ids)
    return j


def finish():
    # Flight frames have especially fine dark breaks. Keep the shaded
    # metal evident when light falls on the apron view of the recess.
    shadow=bpy.data.materials['H01 • Underlap']
    piece=bpy.data.materials['H01 • Returns  /  heat shadow']
    assert shadow.users==2 and piece.users==1
    shadow.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.094,.101,.112,1.)
    mix=piece.node_tree.nodes['Mix (Legacy)']
    assert mix.type=='MIX_RGB' and not any(p.is_linked for p in mix.inputs[1:])
    mix.inputs[1].default_value=(.139,.159,.179,1.)
    mix.inputs[2].default_value=(.218,.205,.191,1.)
    return [piece.name,shadow.name]


def apply():
    assert bpy.app.background
    # The old outer facets can show in the steps. Give only those facets
    # the existing recessed finish, leaving the rolled band at both ends.
    rim=get('Rim')
    assert len(rim.data.polygons)==160 and len(rim.data.materials)==7
    rim.data.materials.append(bpy.data.materials['H01 • Underlap'])
    # Narrow the backing at the last two stations so the joint is recessed.
    for i in range(80,160):
        x,a,b=RINGS[1 if i<120 else 0]
        p=rim.data.vertices[i].co
        assert abs(p.x-x)<1.e-6
        p.y*=1.-.0094/a
        p.z=2.02+(p.z-2.02)*(1.-.0094/b)
    rim.data.update()
    facets=[f for f in rim.data.polygons if 40<=f.index<120]
    assert len(facets)==80 and all(f.material_index in (0,2,3,4)for f in facets)
    for f in facets:f.material_index=7
    return dict(sheet=sheets(),returns=breaks(),lining=lining(),divisions=divisions(),tones=finish(),
                recessed=len(facets),
                photo=['f06769','f06772','f06824','f20530'])
