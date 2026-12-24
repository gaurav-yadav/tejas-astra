"""Pale inserts near the nozzle. Plastic tone retained from V5.

0296 and 0841 show a pale rounded rectangle inside a larger dark shoe.
A few bright points are visible on the upper flange. Count and relief
are provisional. Mould this decorative strip against the fixed skin.
"""
import bpy
from math import pi,sin,cos
from mathutils.bvhtree import BVHTree
from shoulder import swatch
from scoops import Loft


def outline(length,height,r,x0,z0):
    # Short spans across the long edge to follow the skin.
    corners=[]
    for k,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        p=x0+sx*(length*.5-r)
        q=z0+sz*(height*.5-r)
        for i in range(7):
            angle=pi/2*(k+i/6)
            corners.append((p+r*cos(angle),q+r*sin(angle)))
        if k in (0,2):
            for j in range(1,13):
                corners.append((x0+sx*(length*.5-r)*(1-2*j/13),z0+sz*height*.5))
        else:
            corners.append((x0+sx*length*.5,z0))
    assert len(corners)==54
    return corners


def redraw(s,side,sg,tree,shades):
    obj=s.objects['SM_TJ_AftStrip_'+side]
    edge=s.objects['SM_TJ_AftStripEdge_'+side]
    g=obj.data
    assert g.users==edge.data.users==1 and len(g.vertices)==26
    assert g.materials[0].name=='M_TJ_PaleInsert' and obj.parent==edge.parent
    px,pz=-5.07,2.100

    def point(x,z,h):
        pos=tree.ray_cast((x,sg*1.7,z),(0,-sg,0))[0]
        assert pos and pos.y*sg>.54,(x,z)
        return x,pos.y+sg*h,z

    # Keep the narrow curve as a soft line of contact, tucked into the roll.
    spline,=edge.data.splines
    assert len(spline.points)==42 and spline.use_cyclic_u
    curve=outline(.338,.063,.0172,px,pz)
    spline.points.add(len(curve)-42)
    for p,(x,z)in zip(spline.points,curve,strict=True):
        p.co=(*point(x,z,.00043),1.)
        p.radius=1.
    edge.data.bevel_depth=.00155
    edge.data.bevel_resolution=1
    edge.data.update_tag()

    loft=Loft()
    stack=[]
    for l,h,r,zoff,depth in [
        (.335,.061,.017,0,-.0034),
        (.338,.063,.0172,0,.0012),
        (.336,.061,.0166,0,.0021),
        (.332,.058,.0153,0,.00265),
        (.303,.045,.010,-.0021,.0029),
        (.300,.042,.009,-.0021,.00248),
        (.298,.041,.0085,-.0021,.00277),
        (.296,.039,.008,-.0021,.00344),
        (.289,.036,.007,-.0021,.00368),
        (.242,.027,.006,-.0021,.00374),
        (.133,.018,.004,-.0021,.0037),
        (.054,.009,.002,-.0021,.00374)]:
        stack.append([point(x,z,depth) for x,z in outline(l,h,r,px,pz+zoff)])
    loft.add(stack,['Base','Roll','Rim','Flange','Base','Lip','Lip',
                    'Pale','Pale','Pale','Pale'],-sg)

    # Small pale points along the top carry much further than fine grooves.
    dots=[(px+.0356*(j-4),pz+.02336) for j in range(9)]
    for sign in (-1,1):
        dots.append((px+.159*sign,pz+.006))
        dots.append((px+.159*sign,pz-.010))
    for index,(x,z) in enumerate(dots):
        rings=[]
        for r,h in ((.0024,.00174),(.00253,.00284),(.00204,.0035),(.00164,.0036)):
            rings.append([point(x+r*cos(a),z+r*sin(a),h)for a in [j*pi/4 for j in range(8)]])
        loft.add(rings,['Flange','Roll','Dot'if index%4 else 'Rim'],-sg)

    g.clear_geometry()
    g.from_pydata(loft.points,[],[f for f,t,uv,smooth in loft.faces])
    paint=['Pale']+list(shades)
    for k in shades:g.materials.append(shades[k])
    uv=g.uv_layers.get('UV_Base') or g.uv_layers.new(name='UV_Base')
    for poly,(_,label,coords,smooth)in zip(g.polygons,loft.faces,strict=True):
        poly.material_index=paint.index(label)
        poly.use_smooth=smooth and label not in ('Base','Flange','Pale')
        for n,(u,v) in zip(poly.loop_indices,coords,strict=True):uv.data[n].uv=u,v/loft.rows
    g.update()
    assert not g.validate()
    return dict(mesh=obj.name,return_curve=edge.name,dots=len(dots))


def apply():
    s=bpy.context.scene
    body=s.objects['SM_TJ_Body'].data
    tree=BVHTree.FromPolygons([v.co for v in body.vertices],[tuple(p.vertices)for p in body.polygons])
    shades={'Base':swatch('StripSeat',(.028,.034,.035),.571,.17),
            'Roll':swatch('StripRoll',(.236,.272,.275),.341,.427),
            'Rim':swatch('StripRim',(.332,.365,.349),.465,.294),
            'Flange':swatch('StripFlange',(.058,.079,.090),.569,.247),
            'Lip':swatch('StripLip',(.063,.089,.087),.41,.258),
            'Dot':swatch('StripDot',(.546,.544,.489),.422,.423)}
    return dict(source=['0296','0841'],fixed=[redraw(s,k,sign,tree,shades)
                for k,sign in [('L',1),('R',-1)]],note='Insert colour retained. Frame and fasteners drawn by eye.')
