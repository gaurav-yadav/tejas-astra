"""Local, limited fin and strip edits on the saved 06 mesh. No character or systems."""
import bpy,sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
PARENT='e769e4752cbe52ccdfab03eceb4d083d6ad38453ee5a71f0d4ad02038b219960'
SCOPE='Higher crown on the existing fin, quieter rear edge, lower forward strip pair. Provisional artwork at the same eye and poses.'
def obj(k):return bpy.context.scene.objects['SM_TJ_'+k]
def xform(o):
    assert o.type=='MESH' and not o.modifiers and o.data.users==1
    return bpy.context.scene.objects['TJ • Root'].matrix_world.inverted()@o.matrix_world
def surface(name):
    # Read the evaluated skin. Body carries modifiers, so cast to the visible triangles.
    o=obj(name).evaluated_get(bpy.context.evaluated_depsgraph_get())
    T=bpy.context.scene.objects['TJ • Root'].matrix_world.inverted()@o.matrix_world
    m=o.to_mesh();m.calc_loop_triangles()
    t=BVHTree.FromPolygons([T@v.co for v in m.vertices],[tuple(t.vertices)for t in m.loop_triangles],all_triangles=True)
    o.to_mesh_clear()
    return t
def hit(tree,sg,p):
    x=tree.ray_cast(V((p.x,sg*1.8,p.z)),V((0,-sg,0)),1.8)[0]
    assert x is not None and x.y*sg>.012,tuple(p)
    return x
def fit_strips(names,tree,sg,edit):
    result={}
    for stem,offset in names.items():
        key=stem+('_L' if sg>0 else '_R')
        o=obj(key);T=xform(o);inv=T.inverted()
        assert len(o.data.vertices)==26 and len(o.data.polygons)==12
        pts=[]
        for v in o.data.vertices:
            p=edit(T@v.co)
            placed=hit(tree,sg,p)+V((0,sg*offset,0))
            v.co=inv@placed;pts.append(placed)
        o.data.update()
        result[key]=dict(centre=[round(z,7)for z in sum(pts,V())/len(pts)],standoff=offset)
    return result
def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r06' and bpy.app.background and s.frame_current==1
    trial=sys.argv[-1]
    rise=.086
    lower=.131
    pivot=2.832
    # Move along the slant of the existing oblique edge. Preserve its axis.
    # Below the fin foot none of the base or fuselage vertices move.
    def lift(p):
        dz=rise*max(0.,(p.z-pivot)/(4.400-pivot))
        return p+V((-.748/1.284*dz,0,dz))
    def drop(p):return p-V((0,0,lower))
    def transform(k,edit):
        o=obj(k);T=xform(o);inv=T.inverted()
        for v in o.data.vertices:
            p=T@v.co
            q=edit(p)
            if (q-p).length>1.e-7:v.co=inv@q
        o.data.update()
    for name in ['Fin','FinRear','FinGlint_L','FinGlint_R','CapStrip_L','CapStrip_R']:transform(name,lift)
    # One independent edge colour on six pre-existing trim meshes. Preserve
    # the centre lines and reduce the radius of the narrow dark tubing.
    radius=.48
    seam_colour=(.092,.121,.145,1)
    edge=bpy.data.materials['M_TJ_Break'].copy();edge.name='M_TJ_V09_RearEdge'
    edge.diffuse_color=seam_colour
    shader=edge.node_tree.nodes['Principled BSDF']
    assert not shader.inputs['Base Color'].is_linked
    shader.inputs['Base Color'].default_value=seam_colour
    shader.inputs['Roughness'].default_value=.58
    for side in ['_L','_R']:
        for stem in ['FinBoundary','FinFootBreak','FinTopBreak']:
            name=stem+side;o=obj(name);T=xform(o);inv=T.inverted()
            assert o.parent.name=='CTRL_TJ_FinRear' and len(o.data.vertices)==32
            assert o.material_slots[0].material.name=='M_TJ_Break'
            for start in (0,16):
                vs=o.data.vertices[start:start+16]
                centre=sum([T@v.co for v in vs],V())/16.
                for v in vs:v.co=inv@lift(centre+radius*(T@v.co-centre))
            o.material_slots[0].material=edge
            o.data.update()
    bpy.context.view_layer.update()
    fin=surface('Fin'); body=surface('Body')
    strip={}
    for sg in [1,-1]:
        strip.update(fit_strips({'FinStrip':.00168},fin,sg,lift))
        strip.update(fit_strips({'StripSeat':.0062,'ForwardStrip':.0092},body,sg,drop))
    bpy.context.view_layer.update()
    def points(name):
        o=obj(name).evaluated_get(bpy.context.evaluated_depsgraph_get())
        T=s.objects['TJ • Root'].matrix_world.inverted()@o.matrix_world
        return [T@v.co for v in o.data.vertices]
    pts=points('Fin');hi=max(p.z for p in pts)
    touch=min(p.z for p in points('Front_LTyre')+points('Main_LTyre'))
    crown=[p for p in pts if hi-p.z<.001]
    assert abs(hi-touch-4.4)<.00002
    from edge import reveal
    recessed=reveal(s,obj('Fin'),obj('FinRear'),edge,xform)
    return dict(trial=trial,return_edge=recessed,fin=dict(rise=rise,start_z=pivot,crown=[round(x,7)for x in sum(crown,V())/len(crown)],contact_to_crown=round(hi-touch,7)),
        trim=dict(radius_scale=radius,colour=seam_colour),front_drop=lower,strip=strip,
        preserved='Original actions, rig, wheel geometry, body, material maps, front layout, eye and UVs. Dimensions here are model-space choices.')
