"""V7 rear wing silhouette. Run once on the V6 branch at rest in Blender.

Offsets and control frames are visual fit choices in this particular model.
The existing action curves and local X deflections are left alone.
"""
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

X = V((1,0,0))
DOWN = V((0,0,-1))


def edge(y):
    return .669 - .141 * (abs(y)-.956)


def aft(y):
    return .302 - .084 * (abs(y)-.956)


def fade(a, b, x):
    t = max(0., min(1., (x-a)/(b-a)))
    return t*t*(3.-2.*t)


def map_x(x, y):
    """Shared field on the fixed surface, border strips and position lenses."""
    y = abs(y)
    if y < .626:
        return x
    portion = fade(.626, .946, y)
    if y < .99 and x < -5.:
        return x + portion * aft(y)
    lip = -4.60 + .150*(y-.946)
    land = -2.416 - 1.30*fade(2.8, 4., y)
    start = .176 * fade(1.55, 2.84, y)
    front = start + fade(3.40, 3.888, y) * (edge(y)-start)
    return x + portion * (front + fade(land,lip,x)*(edge(y)-front))


def carry_dots(wing, print_obj, points):
    """Transfer the old raised artwork via raw triangles, then reseat it on the evaluated surface."""
    m=wing.data
    m.calc_loop_triangles()
    triangles=[tuple(t.vertices) for t in m.loop_triangles]
    surface=BVHTree.FromPolygons(points,triangles,all_triangles=True)
    graph=bpy.context.evaluated_depsgraph_get()
    evaluated=wing.evaluated_get(graph)
    new=[v.co.copy() for v in m.vertices]
    depth=[]
    for v in print_obj.data.vertices:
        p=v.co.copy()
        p.z=3.
        hit,normal,idx,_=surface.ray_cast(p,DOWN)
        assert hit and normal.z>.60, (v.index,hit)
        tri=triangles[idx]
        q=barycentric_transform(hit,*[points[i] for i in tri],*[new[i] for i in tri])
        ok,t,n,poly=evaluated.ray_cast((q.x,q.y,3.),DOWN)
        assert ok and n.z>.60 and evaluated.data.polygons[poly].material_index==0
        v.co=t-DOWN*.00032
    print_obj.data.update()
    for f in print_obj.data.polygons:
        ok,t,n,_=evaluated.ray_cast((f.center.x,f.center.y,3.),DOWN)
        assert ok
        depth.append(f.center.z-t.z)
    assert min(depth)>.00022 and max(depth)<.00042, (min(depth),max(depth))
    return [len(depth),min(depth),max(depth)]


def register_ink(wing):
    # Keep the existing print registration across all other marks.
    # A separate projection keeps the four roundels circular through
    # the chord change without bending the fine line next to them.
    m=wing.data
    active=m.uv_layers.active
    new=m.uv_layers.new(name='UV_V7_Registration',do_init=False)
    m.uv_layers.active=active
    old=m.uv_layers['UV_Wings'].uv
    for i,loop in enumerate(m.loops):
        point=m.vertices[loop.vertex_index].co
        new.uv[i].vector=((point.x-.308+5.56)/8.46,old[i].vector.y)
    m.update()


def route_print(s):
    # The pressed r04 plate has clear space between the circular
    # artwork and the next row of fasteners. Switch inside that space.
    used=set()
    for slot in s.objects['SM_TJ_Wing_L'].material_slots:
        mat=slot.material
        if not mat or not mat.use_nodes or mat.name in used:continue
        g=mat.node_tree
        plate=next((n for n in g.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name=='TJ • V04 • Wings'),None)
        if not plate:continue
        source=plate.inputs['Vector'].links[0].from_socket
        assert source.node.uv_map=='UV_Wings'
        used.add(mat.name)
        y=min(n.location.y for n in g.nodes)-385.
        def op(node,label,x,dy=0,mode=None):
            n=g.nodes.new('ShaderNode'+node)
            n.name=n.label='V7 · '+label
            n.location=x,y+dy
            if mode:n.operation=mode
            return n
        nearest=op('Math','Nearest mark',-2020,0,'MINIMUM')
        for i,(u,v) in enumerate(((781,440),(774.5,2479.5))):
            r=op('VectorMath',('Upper disc','Lower disc')[i],-2240,-240*i,'DISTANCE')
            g.links.new(source,r.inputs[0])
            r.inputs[1].default_value=(u/4096,1-v/4096,0.)
            g.links.new(r.outputs['Value'],nearest.inputs[i])
        inside=op('Math','Clear margin',-1820,0,'LESS_THAN')
        g.links.new(nearest.outputs[0],inside.inputs[0])
        inside.inputs[1].default_value=.026
        print_uv=op('UVMap','Unstretched ink',-1810,-192)
        print_uv.uv_map='UV_V7_Registration'
        mix=op('MixRGB','Original plate and registration',-1600)
        g.links.new(inside.outputs[0],mix.inputs[0])
        g.links.new(source,mix.inputs[1])
        g.links.new(print_uv.outputs[0],mix.inputs[2])
        g.links.new(mix.outputs[0],plate.inputs['Vector'])
    assert used
    return sorted(used)


def fixed(get):
    wing=get('Wing')
    dots=get('V1_SkinWing')
    original=[v.co.copy() for v in wing.data.vertices]
    assert dots.parent==wing and wing.parent.name=='TJ • Root'
    for obj in (wing,get('TipGlass'),dots):
        assert obj.data.users==1 and obj.matrix_basis.is_identity and obj.matrix_parent_inverse.is_identity
        if obj==dots:continue
        for v in obj.data.vertices:
            v.co.x=map_x(v.co.x,v.co.y)
        obj.data.update()
    register_ink(wing)
    for k in ('LeadingJoint1','LeadingJoint15','LeadingBreak24','TipCap','InnerEdgeReturn','OuterEdgeReturn'):
        curve=get(k)
        assert curve.data.users==1 and curve.matrix_basis.is_identity and curve.matrix_parent_inverse.is_identity
        for spline in curve.data.splines:
            assert len(spline.points)>1
            for p in spline.points:
                x,y=p.co.xy
                p.co.x=x+edge(y) if k.endswith('Return') else map_x(x,y)
    bpy.context.view_layer.update()
    return carry_dots(wing,dots,original)


def panel(get,k,root):
    obj=get(k)
    ctrl=obj.parent
    frame=ctrl.parent
    assert ctrl.name=='CTRL_TJ_'+obj.name[6:] and frame.name=='FRAME_TJ_'+obj.name[6:]
    assert frame.parent==root and frame.matrix_parent_inverse.is_identity
    assert ctrl.matrix_basis.is_identity and frame.rotation_mode=='XYZ'
    before=root.matrix_world.inverted() @ obj.matrix_world
    vertices=obj.data.vertices
    pts=[before @ v.co for v in vertices]
    assert len(pts)==(52 if k=='InnerEdge' else 40)
    for i,p in enumerate(pts):
        p.x+=edge(p.y) if i%4 in (0,3) else aft(p.y)
    # Turn the static parent with the new seam. Hold each child in its
    # neutral pose via its own mesh coordinates, without keying the change.
    rotation=frame.matrix_basis.to_quaternion()
    axis=rotation @ X
    y=frame.location.y
    sign=1 if y>0 else -1
    tangent=V((axis.x - .141*sign*axis.y,axis.y,axis.z)).normalized()
    frame.location.x+=edge(y)
    frame.rotation_euler=(axis.rotation_difference(tangent) @ rotation).to_euler('XYZ')
    bpy.context.view_layer.update()
    after=root.matrix_world.inverted() @ obj.matrix_world
    inv=after.inverted()
    for v,p in zip(vertices,pts,strict=True):
        v.co=inv@p
        assert (after@v.co-p).length<.000005
    # Reproject NO STEP at the original physical print scale near mid-strip.
    # Everything other than the top was parked by the r04 ink pass.
    uv=obj.data.uv_layers['UV_V04_EdgeLabel'].uv
    cy=abs(y)
    cx=(pts[0].x+pts[1].x+pts[-3].x+pts[-4].x)/4
    # Align to the shallow slope halfway between the two new edges.
    for i,loop in enumerate(obj.data.loops):
        if tuple(uv[i].vector)==(-1.,-1.):continue
        p=pts[loop.vertex_index]
        uv[i].vector=(.5-(p.y-y)/.542,.5+(p.x-cx-.038*(abs(p.y)-cy))/.124)
    obj.data.update()
    return dict(frame=frame.name,location=list(frame.location),axis=list(tangent),
                inner=[list(pts[0]),list(pts[1])],outer=[list(pts[-4]),list(pts[-3])])


def apply():
    s=bpy.context.scene
    assert s.frame_current==1
    root=s.objects['TJ • Root']
    record={}
    for side in 'LR':
        get=lambda stem:s.objects['SM_TJ_'+stem+'_'+side]
        assert get('InnerEdge').parent.parent.location.x < -4.56
        record[side]=dict(ink=fixed(get),panels=[panel(get,k,root) for k in ('InnerEdge','OuterEdge')])
    record["registration"]=route_print(s)
    return record
