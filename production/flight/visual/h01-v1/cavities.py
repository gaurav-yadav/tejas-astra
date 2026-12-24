"""Address visual review of the first integrated copy. Pale brake walls in
f05350, lower plate steps in f06408 and 0270, belly grouping in f20533.
No inner well photograph resolves the bands. Use subdued tonal breaks only.
"""
import bpy
import covers, belly

def mat(name,rgb,rough=.55,metal=.14):
    m=bpy.data.materials.new('M_TJ_V1b_'+name)
    m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    m.diffuse_color=(*rgb,1.)
    b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    return m

def assign(o,k,m):
    slot=o.material_slots[k]
    slot.link='OBJECT'
    slot.material=m

def well():
    # Refinish the actual perimeter returns and back face, leaving the deep
    # edge shadow. No inserted planes or extra geometry in the swept region.
    m=mat('WellBack',(.255,.295,.31),.67,.07)
    tree=m.node_tree
    coords=tree.nodes.new("ShaderNodeTexCoord")
    axes=tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    coords.location=(-930,345)
    axes.location=(-730,345)
    ramp.location=(-500,365)
    tree.links.new(coords.outputs['Generated'],axes.inputs['Vector'])
    tree.links.new(axes.outputs['X'],ramp.inputs[0])
    r=ramp.color_ramp
    r.interpolation='LINEAR'
    r.elements.remove(r.elements[1])
    # The trim is deliberately irregular and low contrast, a suggestion of
    # separated fields only. A separate camera check is needed in deep shade.
    for t,w in [(0.,.31),(.056,.77),(.27,.87),(.275,.37),(.283,.37),(.294,1.19),
                (.304,.94),(.51,.94),(.516,.56),(.521,.56),(.529,1.13),
                (.55,.82),(.775,.82),(.784,.45),(.788,.45),(.794,1.24),(.819,.92),(.91,.79),(1.,.24)]:
        e=r.elements.new(t) if t else r.elements[0]
        e.color=(w*.443,w*.49,w*.514,1.)
    tree.links.new(ramp.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    wall=mat('WellWall',(.367,.409,.421))
    edge=mat('WellEdge',(.235,.287,.298),.47)
    for side in 'LR':
        ob=covers.model('Main_'+side+'Well')
        assert ob.data.polygons[296].material_index==3 and len(ob.data.polygons[296].vertices)==148
        # The far cap was behind the inside faces of the spine and wing at
        # multiple sight lines. Pull the existing boundary and return together
        # towards the viewer, with space retained around the stowed wheels.
        back=[v for v in ob.data.vertices if v.co.z>2.23]
        assert len(back)==148 and ob.data.users==1
        for v in back:v.co.z=2.183
        ob.data.update()
        trim=covers.model('Main_'+side+'WellBack')
        assert trim.data.users==1
        for curve in trim.data.splines:
            for pt in curve.points:
                assert abs(pt.co.z-2.243)<.001
                pt.co.z=2.171
        for i,x in enumerate((edge,None,wall,m)):
            if x:assign(ob,i,x)

def brake():
    # The black background was the body itself. Continue the side finish
    # across its original wall, with a quieter colour in the bed. A narrow
    # line around the cut remains dark. Preserve all existing cut geometry.
    ob=covers.model('Body')
    assert len(ob.material_slots)==4 and ob.data.users==1
    bed=mat('BrakeBed',(.196,.248,.258),.54)
    assign(ob,3,bed)
    wall=bpy.data.materials['M_TJ_V1_BrakeSide']
    ob.data.materials.append(wall)
    lip=mat('BrakeReveal',(.271,.333,.338),.53)
    assign(ob,2,lip)
    for side,start in zip('LR',(1762,1843)):
        for i in range(20):
            f=ob.data.polygons[start+i]
            assert f.material_index==3 and (f.center.y>0)==(side=='L')
            if 10<=i<=15:f.material_index=4
        target=covers.model('V1_BrakeSide_'+side)
        assign(target,1,lip)
        # Flatten the applied edge towards the surrounding wall. Keep the
        # rear seat unchanged. The relief coordinate is local to the left axis.
        axis=bpy.context.scene.objects['REF_TJ_AirBrakeAxis_L']
        root=bpy.context.scene.objects['TJ • Root']
        to_world=root.matrix_world.inverted()@target.matrix_world
        ref=root.matrix_world.inverted()@axis.matrix_world
        sgn=1 if side=='L' else -1
        for v in target.data.vertices:
            if v.index<37:continue
            q=to_world@v.co
            q.y*=sgn
            local=ref.inverted()@q
            # The outer and inner rim bands are 0.007 and 0.0035 from
            # the substrate. Lower the visible step, never the seating ring.
            local.x-=.0025 if v.index<233 else .0011
            q=ref@local
            q.y*=sgn
            v.co=to_world.inverted()@q
        target.data.update()
    for k,rgb in [('BrakeBed',(.192,.234,.235)),('BrakeStep',(.235,.276,.284)),
                  ('BrakeShade',(.106,.136,.142)),('BrakeSatin',(.629,.652,.636))]:
        m=bpy.data.materials['M_TJ_V1_'+k]
        m.diffuse_color=(*rgb,1.)
        b=m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value=m.diffuse_color

def corners():
    # Change both moving panels together at their common edge with a short
    # shelf blending into the original step. Keep the 97 aligned independently.
    delta=((.245,.042),(.257,.042),(.296,.026),(.336,.011),(.378,0.),(.93,0.))
    for side,sign in [('L',1),('R',-1)]:
        for prefix in ('MainDoor','MainLeaf'):
            for k in ('','Inset'):
                m=covers.model(prefix+k+'_'+side).data
                assert len(m.vertices)==690
                for i,v in enumerate(m.vertices):
                    t=(i%23)/22
                    w=(1-t) if prefix=='MainDoor' else t
                    v.co.x+=w*w*covers.interp(delta,abs(v.co.y))
                m.update()
            ring=[*range(23),*[i*23+22 for i in range(1,15)],*[14*23+i for i in reversed(range(22))],*[i*23 for i in reversed(range(1,14))]]
            outline=covers.model(prefix+'Edge_'+side)
            panel=covers.model(prefix+'Inset_'+side).data
            for p,i in zip([v for a in outline.data.splines for v in a.points],ring,strict=True):
                p.co.x=panel.vertices[i].co.x
        covers.paint(covers.model('MainDoor_'+side),sign)
    return delta

def triangles():
    # Retain the offset pair and the isolated small third accent.
    m=covers.model('V1_LowerInsets').data
    body=belly.Skin(covers.model('Body'))
    subset={i for p in m.polygons if p.material_index in (2,3) for i in p.vertices}
    count=0
    for i in subset:
        v=m.vertices[i]
        x,y,z=v.co
        if not (-3.131<x<-2.646 and (-.366<y<-.231 or .002<y<.158)):continue
        centre,wx,wy=(-.296,.801,.797) if y<0 else (.078,.73,.77)
        xx=-2.921+wx*(x+2.921)
        yy=centre+wy*(y-centre)
        v.co=(xx,yy,z+body.z(xx,yy)-body.z(x,y))
        count+=1
    m.update()
    return count

def apply():
    well()
    brake()
    return dict(corners=corners(),accent_vertices=triangles(),
        refs=['f05350','f06408','0270','f20533'],
        limits='Unresolved inner wells have estimated shading. No change to controllers or cutouts.')
