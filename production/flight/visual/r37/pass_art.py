"""Shape the short tapered ends and set the shadow back from each divider.
The rows are artist choices from oblique images. They describe no real
cross section or clearances. Keep the lips, skins, artwork and poses fixed.
"""
import bpy,bmesh,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
PARENT='12290193fd4d87ac0d2e5a987d5588b4eee5fad1b11250b9f4aadd46cc942146'
SCOPE='Shorten the lower turns of both intake dividers and recess the shadow behind each one. Add faint cross marks on separate meshes. Estimates from taxi footage and still photographs.'
RAILS=('ShoulderReturn','ShoulderShade')
PANELS=('ShoulderWeb','DividerHeel')
def names(kinds):
    return sorted('SM_TJ_'+n+'_'+side for n in kinds for side in 'LR')
# Each row pairs the visible edge with the rear edge of the web.
# x / lateral / height and rear x / lateral / height. Root art coordinates.
rows=[
    (1.929,.615,1.397,1.814,.755,1.414),
    (1.969,.659,1.448,1.828,.813,1.447),
    (2.004,.698,1.517,1.873,.776,1.520),
    (2.038,.725,1.617,1.889,.760,1.620),
    (2.051,.735,1.735,1.905,.751,1.738),
    (2.055,.733,1.856,1.911,.749,1.861),
    (2.060,.729,1.966,1.907,.757,1.971),
    (2.063,.726,2.055,1.880,.757,2.060),
    (2.071,.725,2.126,1.828,.730,2.149)]
# The old light strip turned sharply back to the fuselage on the face of
# the plate. Return it behind the plate instead. The last column is buried.
back=[
    (1.401,.236),(1.467,.333),(1.519,.468),(1.617,.568),
    (1.735,.643),(1.856,.684),(1.966,.684),(2.078,.680)]
def fair(sheet,sign):
    # Preserve the four old UV corners of each panel. A left quad and a
    # reversed right quad can be split on opposite diagonals when displayed.
    # Sample the ruled strip and give both faces the same explicit diagonals.
    assert len(sheet.uv_layers)==1 and sheet.uv_layers[0].name=='UV_Base'
    uv=sheet.uv_layers[0]
    original=[v.co.copy()for v in sheet.vertices]
    coords=[];faces=[];paint=[]
    width=4
    height=2
    stride=width+1
    def blend(q,a,b):
        return q[0].lerp(q[1],a).lerp(q[2].lerp(q[3],a),b)
    for j in range(len(rows)-1):
        face=sheet.polygons[j]
        assert set(face.vertices)==set(range(2*j,2*j+4))
        table={sheet.loops[i].vertex_index:uv.data[i].uv.copy()for i in face.loop_indices}
        patch=[table[2*j+k]for k in range(4)]
        assert face.material_index==0
        for iy in range(height+1):
            for ix in range(stride):
                if iy or j==0:
                    coords.append(blend(original[2*j:2*j+4],ix/width,iy/height))
                if iy>=height or ix>=width:continue
                idx=(j*height+iy)*stride+ix
                for part in [[(0,0),(1,0),(1,1)],[(0,0),(1,1),(0,1)]]:
                    ordered=part[::sign]
                    faces.append([idx+dy*stride+dx for dx,dy in ordered])
                    paint.extend(blend(patch,(ix+dx)/width,(iy+dy)/height)for dx,dy in ordered)
    sheet.clear_geometry()
    sheet.from_pydata(coords,[],faces)
    layer=sheet.uv_layers.get('UV_Base')or sheet.uv_layers.new(name='UV_Base')
    for l,t in zip(layer.data,paint,strict=True):l.uv=t
    for f in sheet.polygons:f.use_smooth=True
    sheet.update()
    assert len(sheet.materials)==1 and len(sheet.uv_layers)==1
    assert all(f.normal.y*sign>.35 for f in sheet.polygons)

def shape(s,side,sign):
    ref=s.objects['TJ • Root']
    def owned(n):
        ob=s.objects['SM_TJ_'+n+'_'+side]
        assert ob.parent==ref and not ob.animation_data and ob.data.users==1
        assert all((a-b).length<1.e-5 for a,b in zip(ob.matrix_world,ref.matrix_world))
        return ob.data
    rail,shade=map(owned,RAILS)
    web,heel=map(owned,PANELS)
    assert all(len(d.splines[0].points)==9 for d in (rail,shade))
    assert len(web.vertices)==18 and len(heel.vertices)==40
    rail.bevel_depth=.007
    shade.bevel_depth=.004
    def pt(x,y,z):
        return V((x,y*sign,z))
    for i,(x,y,z,a,b,c) in enumerate(rows):
        lead=pt(x,y,z)
        trail=pt(a,b,c)
        p=rail.splines[0].points[i]
        q=shade.splines[0].points[i]
        p.co=(*lead,1.)
        q.co=(*(lead.lerp(trail,.41)-pt(0,.0048,0)),1.)
        p.radius=[.26,.70,.94,1.,1.,1.,1.,1.,1.][i]
        q.radius=[.01,.06,.58,.8,.95,1.,1.,1.,.84][i]
        web.vertices[2*i].co=lead
        web.vertices[2*i+1].co=trail
    fair(web,sign)
    for j,(z,end) in enumerate(back):
        x,y,_,a,b,_=rows[j]
        start=[.745,.786,.772,.762,.743,.737,.732,.736][j]
        depth=[.885,1.02,1.39,1.73,1.835,1.853,1.857,1.858][j]
        for k,t in enumerate([0,.19,.44,.78,1.]):
            heel.vertices[5*j+k].co=pt(depth-.105*t,start*(1-t)+end*t,z+.004*t)
    heel.materials[0]=bpy.data.materials['M_TJ_ReturnGrey']
    for m in (web,heel):
        m.update()
        assert not m.validate() and min(p.area for p in m.polygons)>1.e-6
    bpy.context.view_layer.update()
    return dict(edge=len(rows),web_triangles=len(web.polygons),return_rows=len(back),shadow=heel.materials[0].name,
        accents=accents(s,side,sign,web))

def accents(s,side,sign,web):
    # Four pale interruptions in the taxi sequence. The brighter lower one
    # is longer. The left appearance is a mirrored working assumption.
    key='SM_TJ_DividerMarks_'+side
    assert key not in s.objects
    near=s.objects['SM_TJ_ShoulderWeb_'+side]
    root=near.parent
    b=s.objects['SM_TJ_Body']
    assert all((a-c).length<1.e-5 for a,c in zip(b.matrix_world,root.matrix_world))
    body=BVHTree.FromPolygons([v.co for v in b.data.vertices],[list(f.vertices) for f in b.data.polygons])
    plate=BVHTree.FromPolygons([v.co for v in web.vertices],[list(f.vertices) for f in web.polygons])
    obj=near.evaluated_get(bpy.context.evaluated_depsgraph_get())
    thick=obj.to_mesh()
    thick.calc_loop_triangles()
    visible=BVHTree.FromPolygons([v.co for v in thick.vertices],
               [tuple(t.vertices) for t in thick.loop_triangles],all_triangles=True)
    obj.to_mesh_clear()
    def flank(x,z):
        # The inherited body quads have different triangulations. Match
        # visible ends on the two sides and bury both caps in the skin.
        ys=[body.ray_cast((x,t*1.2,z),(0,-t,0))[0]for t in (-1,1)]
        assert all(ys) and abs(ys[0].y+ys[1].y)<.005
        return V((x,.5*sign*(ys[1].y-ys[0].y),z))
    verts=[]; faces=[]; slots=[]; ends=[]
    for j,(x,z,rise,rx,rz)in enumerate([
        (1.953,2.023,.005,.016,.0054),
        (1.967,1.903,.003,.018,.0068),
        (1.968,1.735,.007,.018,.0068),
        (1.952,1.583,.029,.014,.0056)]):
        a=plate.ray_cast((x,0,z),(0,sign,0))[0]
        end=flank(x,z+rise)
        assert a and end and .043<abs(a.y-end.y)<.31
        ends.append([list(a),list(end)])
        # A very short pale cap and a low-contrast run in the shadow.
        # Sink the end faces into their neighbouring surfaces.
        def poly(face,mat):
            faces.append(face[::sign])
            slots.append(mat)
        for k,(t,scale)in enumerate([(0.,1.16),(.24,1.16),(.30,.74),(1.08,.74)]):
            ids=[]
            p=a.lerp(end,t)
            for l in range(8):
                ang=math.tau*(l+.5)/8.
                ids.append(len(verts))
                point=p+scale*V((rx*math.cos(ang),0,rz*math.sin(ang)))
                # The edge is angled. Put every vertex of the end ring
                # inside the web so the pale tips cannot poke through.
                if k==0:
                    lo=visible.ray_cast((point.x,0,point.z),(0,sign,0))[0]
                    hi=visible.ray_cast((point.x,sign*1.2,point.z),(0,-sign,0))[0]
                    assert lo and hi and .006<abs(hi.y-lo.y)<.023
                    point.y=(lo.y+hi.y)*.5
                if k==3:
                    skin=flank(point.x,point.z)
                    assert skin
                    point.y=skin.y-sign*.007
                verts.append(point)
            if k:
                for h in range(8):
                    q=(h+1)%8
                    poly([prev[h],prev[q],ids[q],ids[h]],int(k==3 and j!=3))
            else:poly(ids[::-1],0)
            prev=ids
        poly(ids,1)
    me=bpy.data.meshes.new(key+' • art')
    me.from_pydata(verts,[],faces)
    for n in ['PaleNose','ReturnGrey']:
        me.materials.append(bpy.data.materials['M_TJ_'+n])
    for f,ix in zip(me.polygons,slots,strict=True):
        f.material_index=ix
        f.use_smooth=len(f.vertices)==4
    me.update()
    assert not me.validate()
    bm=bmesh.new()
    bm.from_mesh(me)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert bm.calc_volume(signed=True)>0. and min(f.calc_area()for f in bm.faces)>1.e-9
    bm.free()
    ob=bpy.data.objects.new(key,me)
    near.users_collection[0].objects.link(ob)
    ob.parent=root
    ob['Visual study']='Static transverse glints. Extent, count and port appearance provisional.'
    return dict(added=key,spans=ends,vertices=len(me.vertices),faces=len(me.polygons))

def apply():
    s=bpy.context.scene
    assert bpy.app.background and s['Mac study']=='mac-visual-r36' and s.frame_current==1
    results={side:shape(s,side,sign)for side,sign in [('R',-1),('L',1)]}
    bpy.context.view_layer.update()
    return dict(edits=results,limit='Apparent contours only. Exact taper, shadow, construction and aircraft differences remain uncertain.')
def validate(a,b):
    expected=dict(shapes=names(PANELS),curves=names(RAILS),slots=names(('DividerHeel',)),
                  uvs=[k+' / UV_Base'for k in names(('ShoulderWeb',))])
    delta={}
    for name,v in a.items():
        if not isinstance(v,dict):
            assert v==b[name]
            continue
        assert not v.keys()-b[name].keys()
        added=sorted(b[name].keys()-v.keys())
        assert added==(names(('DividerMarks',))if name in ('objects','shapes','slots')else []),(name,added)
        changed=sorted(k for k,value in v.items()if value!=b[name][k])
        assert changed==expected.get(name,[]),(name,changed)
        delta[name]=dict(changed=changed,new=added,removed=[])
    return delta
