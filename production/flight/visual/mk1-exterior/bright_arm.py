"""V57 silver diagonal and the narrow curve that sat across the dark patch.

Appearance only. Keep the existing moving endpoints, constraints, transforms
and UVs. The footage supports the contrasts more clearly than the lengths.
"""
from math import sin,cos,pi,atan2
import bpy
from cutline import get
from weather import grain


def finish(name,rgb,rough,metal,variation):
    label='M_TJ_V57_'+name
    assert label not in bpy.data.materials
    m=bpy.data.materials.new(label)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'].inputs
    p['Base Color'].default_value=m.diffuse_color=(*rgb,1.)
    p['Metallic'].default_value=m.metallic=metal
    p['Roughness'].default_value=m.roughness=rough
    grain(m,variation,.063,122,.000033)
    return m


def stroke(ob,paint):
    g=ob.data
    assert len(g.vertices)==888 and g.users==1 and len(g.materials)==10
    assert len(g.polygons)==866 and g.materials[4].name=='M_TJ_V5_Satin'
    for ink in paint:g.materials.append(ink)
    # Each group of 24 forms one loop of the original profile. Keep a
    # long run between the two bright collars and a quieter return.
    stops=(.102,.108,.111,.124,.134,.141,.152,.573,.579,.583,.597,
           .601,.607,.628,.633,.639,.643,.648,.664)
    sizes=(.017,.022,.024,.024,.024,.021,.02075,.02075,.022,.0245,.0245,
           .0235,.0236,.0236,.021,.018,.014,.012,.012)
    for j,(t,r) in enumerate(zip(stops,sizes,strict=True),8):
        for i in range(24):
            v=g.vertices[24*j+i]
            a=atan2(v.co.z,v.co.x)
            # Very shallow flats interrupt the glint on the collars.
            limit=1.
            if j in (10,11,12,17,18,20,21):
                limit=min(1.,.971/cos((a+.065+pi/6)%(pi/3)-pi/6))
            v.co=(r*limit*cos(a),t,r*limit*sin(a))
        if j in (10,11,13,14,15,16,17,19,20,21):
            for p in list(g.polygons)[24*j:24*(j+1)]:
                p.material_index=10 if j in (13,14,15) else 11
                p.use_smooth=True
    g.update()
    assert not g.validate()
    return [g.vertices[24*j].co.y for j in (10,14,15,17,25)]


def line(ob,sg):
    from mathutils import Vector as V
    g=ob.data
    assert g.users==1 and len(g.vertices)==3586
    # Reseat the curve and both cuffs. The feet stay where they meet
    # the existing support. Interpolate the collars on the new path.
    def position(x,y,z):return V((sg*x,y,z))
    new=[position(*q)for q in (
        (.107,.682,-.101),(.130,.678,-.092),(.145,.661,-.086),
        (.152,.636,-.085),(.153,.606,-.082),(.149,.565,-.076),
        (.144,.524,-.071),(.141,.497,-.0705),(.136,.481,-.075),(.124,.470,-.087))]
    def centre(start):
        return sum((g.vertices[i].co for i in range(start,start+8)),V())/8
    def tangent(points,i):
        return (points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
    def rows(start,stations):
        original=[centre(start+8*i) for i in range(len(stations))]
        for i,(old,next_point) in enumerate(zip(original,stations,strict=True)):
            rot=tangent(original,i).rotation_difference(tangent(stations,i))
            for j in range(8):
                v=g.vertices[start+8*i+j]
                v.co=next_point+rot@(v.co-old)
    rows(518,new)
    for start in (598,654):
        points=[]
        for j in range(7):
            y=centre(start+8*j).y
            a,b=next((a,b)for a,b in zip(new,new[1:])if a.y>=y>=b.y)
            points.append(a.lerp(b,(y-a.y)/(b.y-a.y)))
        rows(start,points)
    g.update()
    assert not g.validate()
    return 192


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    paints=[finish('WornSleeve',(.691,.633,.575),.245,.674,.087),
            finish('EdgeMetal',(.805,.763,.721),.193,.711,.087)]
    sides={}
    for sd,sg in [('L',-1),('R',1)]:
        sides[sd]=dict(profile=stroke(get('AirBrakeDiagonal_'+sd),paints),
                       curve=line(get('V5_Recess_'+sd),sg))
    return dict(sides=sides,finishes=[q.name for q in paints],
                limits='The visible silver run and accent colours follow f05350. The hidden arc and metallic response are art estimates.')
