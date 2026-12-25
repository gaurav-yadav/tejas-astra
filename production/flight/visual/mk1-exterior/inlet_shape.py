"""V24 • Local visual fit of the two openings. Artwork-space choices only.

The projection differs across three near-front photographs. Favour the
mouth and root silhouette, preserving the existing landing gear edge, wing
and canopy. The lighting in the original footage hides the depth behind
each of the pale dividers, so the surfaces in shadow are illustrative.
"""
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from cutline import clamp, lerp, get

def smooth(x):
    t=clamp(x)
    return t*t*(3.-2.*t)

def flank(p):
    x,y,z=p
    # Hold the upper skin against the sill and the lower opening against
    # the nose covers. Ease out well before the forward cheek fittings.
    cut=.149*smooth((x+.40)/1.58)*smooth((3.42-x)/1.64)
    cut*=1.-smooth((z-2.048)/.165)
    cut*=clamp((abs(y)-.309)/.359)
    # Keep the previously covered core behind the slimmer sides. Hold
    # the cut edge of the gear opening and the crown at the wing root.
    buried=.836*max(0.,abs(y)-.925)*smooth((x+2.36)/.78)
    buried*=smooth((.53-x)/.49)*smooth((2.275-z)/.153)
    cut=max(cut,buried)
    return V((x,y-cut*(1 if y>0 else -1),z))

def fit(p,sign):
    x,y,z=p
    y*=sign
    if x<=-2.04 or y<=0:return p.copy()
    # Taper the raised outer casing into the undisturbed well rim.
    # The forward skin sweeps inward below the darker openings.
    low=smooth((1.74-z)/.39)
    outside=smooth((y-.72)/.39)
    lead=.115+.026*outside+.051*low*(1.-outside)
    lead*=smooth((y-.161)/.454)
    wide=.149*smooth((y-.633)/.578)
    front=lead+wide*(1.-smooth((x-.93)/.895))
    rear=.751*max(0.,y-.927)*smooth((x+2.04)/1.466)
    change=lerp(rear,front,smooth((x+.305)/1.016))
    # Leave the oval and the top seam above the wing undisturbed.
    # Open up the vertical slot beside the nose from mid-height, then
    # feather the divider into the underside of the upper shelf.
    change-=.047*smooth((z-1.492)/.395)*smooth((x-.43)/1.03)*smooth((1.085-y)/.32)
    change*=1.-smooth((z-2.014)/.207)
    d=(z-1.655)*.048*smooth((x-1.02)/.71)*(1.-smooth((z-1.91)/.19))
    return V((x,sign*(y-change),z+d))

def tree(ob):
    q=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=q.to_mesh()
    try:
        m.calc_loop_triangles()
        return BVHTree.FromPolygons([v.co for v in m.vertices],
               [tuple(t.vertices)for t in m.loop_triangles],all_triangles=True)
    finally:q.to_mesh_clear()

def refit_marks(ob,web,skin,sg):
    # Reseat the ends on the evaluated divider and the fuselage, including
    # both sides of the solidify modifier. Keep all four original accents.
    thick=tree(web)
    for j,v in enumerate(ob.data.vertices):
        p=fit(v.co,sg)
        a=thick.ray_cast((p.x,0,p.z),(0,sg,0))[0]
        b=thick.ray_cast((p.x,sg*1.4,p.z),(0,-sg,0))[0]
        c=[skin.ray_cast((p.x,t*1.31,p.z),(0,-t,0))[0]for t in (1,-1)]
        assert a and b and all(c),(j,p,a,b,c)
        p.y=lerp((a.y+b.y)*.5,sg*((c[0].y-c[1].y)*.5-.007),
                 (0.,.22,.29,1.)[(j%32)//8])
        v.co=p
    ob.data.update()

def seat_line(hull):
    # The starboard counterpart of this small painted break has always
    # been hidden on this model. Leave its transform and visibility alone.
    ob=get('SkinBreak1_L')
    assert get('SkinBreak1_R').hide_render and not ob.hide_render
    spline=ob.data.splines[0]
    assert len(spline.points)==18
    chain=[p.co.xyz for p in spline.points]
    path=[a.lerp(b,j/6.) for a,b in zip(chain,chain[1:]) for j in range(6)]+[chain[-1]]
    spline.points.add(len(path)-len(chain))
    ob.data.bevel_depth=.00194
    old=[]
    for v,p in zip(spline.points,path):
        q,n,_,d=hull.find_nearest(p)
        assert d<.08,(p,d)
        old.append(d)
        v.co=(*(q-.00042*n),1.)
    return max(old)

def soften(mesh):
    # Resample the four-by-seven spans of the return, preserving UVs
    # and the original exterior silhouette at each chosen landmark.
    import bmesh
    import math
    net=[[v.co.copy() for v in mesh.vertices[i:i+5]]for i in range(0,40,5)]
    def cubic(row,t):
        a=max(0,min(len(row)-2,math.floor(t)))
        u=clamp(t-a)
        b,c=row[a:a+2]
        m=(c-row[a-1])*.5 if a else c-b
        n=(row[a+2]-b)*.5 if a+2<len(row) else c-b
        return b+(c-b)*smooth(u)+u*(1.-u)*(m*(1.-u)-n*u)
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        assert len(bm.faces)==28 and len(bm.verts)==40
        # Temporary flat grid gives an unambiguous parameter for each new vertex.
        for v in bm.verts:v.co=(v.index%5,v.index//5,0)
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=2,use_grid_fill=True)
        assert len(bm.faces)==28*9
        for v in bm.verts:
            x,y,z=v.co
            def across(q):
                j=min(3,int(x))
                w=smooth((x-.8)/1.83)*smooth((y-1.)/.8)*smooth((4.02-y)/.7)
                return cubic(q,x).lerp(q[j].lerp(q[j+1],x-j),w*.565)
            point=cubic([across(q) for q in net],y)
            sg=1. if point.y>0 else -1.
            # Hold the inboard ridge behind the edge of the mouth, then
            # return the lower edge up and back into the arched body.
            point.y-=sg*.012*smooth(1.-x/1.32)*smooth(1.-abs(y-3.84)/.977)

            v.co=point
        bm.normal_update()
        bm.to_mesh(mesh)
    finally:bm.free()

def blend_normal(panel,hull,fairing):
    # Transfer a little of the adjacent curvature at the buried edge.
    # Keep the central ridge, visible lip and internal turns distinct.
    normals=[]
    for v in panel.vertices:
        n=v.normal.copy()
        if v.co.x<1.69:
            p,adj,_,d=min((wall.find_nearest(v.co)for wall in (hull,fairing)),key=lambda r:r[3])
            if n.dot(adj)>.12:
                w=.89*smooth(1.-d/.057)*smooth((1.64-v.co.x)/.68)
                n=n.lerp(adj,w).normalized()
        normals.append(n[:])
    panel.normals_split_custom_set_from_vertices(normals)
    panel.update()

def return_coat():
    # A powder-grey inside lip catches daylight at the leading edge.
    # The back remains dark and the shader contains no light source.
    m=get('Mouth_L').data.materials[0]
    assert get('Mouth_R').data.materials[0]==m
    users={o.name for o in bpy.context.scene.objects if any(k.material==m for k in o.material_slots)}
    assert users=={'SM_TJ_Mouth_'+s for s in 'LR'}
    nodes=m.node_tree.nodes
    node=nodes.new
    wire=m.node_tree.links.new
    bs=nodes['Principled BSDF']
    u,v=bs.location
    a=node('ShaderNodeTexCoord')
    a.location=(u-962,v+88)
    axis=node('ShaderNodeSeparateXYZ')
    axis.location=(u-754,v+88)
    wire(a.outputs['Generated'],axis.inputs[0])
    fade=node('ShaderNodeMapRange')
    fade.label='V24 · Outer rolled edge'
    fade.location=(u-552,v+88)
    fade.interpolation_type='SMOOTHERSTEP'
    fade.inputs[1].default_value=.117
    fade.inputs[2].default_value=.927
    wire(axis.outputs['X'],fade.inputs[0])
    mix=node('ShaderNodeMixRGB')
    mix.location=(u-290,v+88)
    mix.label='V24 · Pale to deep grey'
    mix.inputs[1].default_value=(.024,.034,.047,1)
    mix.inputs[2].default_value=(.193,.236,.256,1)
    wire(fade.outputs[0],mix.inputs[0])
    wire(mix.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.466

def apply():
    changed={}
    def warp(name,fn):
        obj=get(name)
        assert obj.parent.name=='TJ • Root' and obj.matrix_local.is_identity,name
        assert not obj.animation_data
        n=0
        if obj.type=='MESH':
            for v in obj.data.vertices:
                q=fn(v.co)
                if (v.co-q).length>1.e-7:
                    v.co=q
                    n+=1
            obj.data.update()
        else:
            for spline in obj.data.splines:
                assert spline.type=='POLY'
                for p in spline.points:
                    q=fn(p.co.xyz)
                    if (p.co.xyz-q).length>1.e-7:
                        p.co=(*q,p.co.w)
                        n+=1
        if n:changed[name]=n
    warp('Body',flank)
    for side,sg in [('L',1),('R',-1)]:
        if not get('SkinBreak1_'+side).hide_render:warp('SkinBreak1_'+side,flank)
        for key in ('Cheek','Lip','Mouth','CheekSeam','InletBacking','ShoulderWeb',
                    'ShoulderShade','ShoulderReturn','ShoulderTop','Gap','DividerHeel'):
            warp(key+'_'+side,lambda p:fit(p,sg))
    # The tongue below the lip blends in aft then narrows towards the
    # forward recess. The oblique boundary is clearest in the 14:16 roll.
    rows=[
        [(.262,.676,1.398),(.315,.542,1.441),(.38,.404,1.439),(.437,.274,1.39),(.493,.143,1.36)],
        [(.842,.633,1.372),(.811,.526,1.378),(.78,.409,1.38),(.743,.296,1.367),(.639,.192,1.379)],
        [(1.24,.604,1.372),(1.216,.552,1.362),(1.201,.514,1.36),(1.189,.478,1.366),(1.163,.352,1.495)],
        [(1.659,.579,1.429),(1.64,.551,1.384),(1.626,.528,1.352),(1.61,.475,1.361),(1.554,.31,1.525)],
    ]
    for side,sg in [('L',1),('R',-1)]:
        panel=get('DividerHeel_'+side).data
        for i,row in enumerate(rows):
            for j,(x,y,z) in enumerate(row):
                panel.vertices[5*i+j].co=(x,sg*y,z)
        panel.materials[0]=get('ShoulderWeb_'+side).data.materials[0]
        soften(panel)
        panel.update()
    bpy.context.view_layer.update()
    skin=tree(get('Body'))
    for side,sg in [('L',1),('R',-1)]:
        blend_normal(get('DividerHeel_'+side).data,skin,tree(get('Cheek_'+side)))
        refit_marks(get('DividerMarks_'+side),get('ShoulderWeb_'+side),skin,sg)
        changed['DividerMarks_'+side]=128
    return_coat()
    gap=seat_line(skin)
    return dict(vertices=changed,old_line_offset=gap)
