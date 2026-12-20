"""Mac visual checkpoint 01, nosegear and maingear, from cockpit-r04 (a0ac57f81f).

Provisional scene-linear colours and satin response based on HAL LA-5018, V05/06, 17,
Exterior-17/E and the NW/PF frames. Reuse the parent material graphs.
"""


def apply():
    import bpy

    changed = {}
    skipped = {}
    tyres = {
        f"SM_TJ_{group}_{side}Tyre"
        for group in ("Front", "Main") for side in ("L", "R")
    }
    faces = {
        f"SM_TJ_{group}_{side}{part}"
        for group in ("Front", "Main") for side in ("L", "R")
        for part in ("Centre", "Hub")
    }
    returns = {
        f"SM_TJ_Main{part}_{side}"
        for part in ("HubInner", "HubShoulder", "CuffCatch1") for side in ("L", "R")
    }
    recesses = {f"SM_TJ_MainOuterRecess_{side}" for side in ("L", "R")}
    # Exact curve assignments checked in the offline parent including both sides.
    rims = {f"SM_TJ_{g}Rim_{s}" for g in ("Front", "Main") for s in "LR"}
    recesses |= {f"SM_TJ_MainInnerCap_{s}" for s in "LR"}

    def update(name, required, settings):
        material = bpy.data.materials.get(name)
        if material is None or material.node_tree is None:
            skipped[name] = "Missing parent material or node tree"
            return
        users = {
            obj.name for obj in bpy.data.objects
            if any(slot.material == material for slot in obj.material_slots)
        }
        if users != required or material.users != len(required):
            skipped[name] = {
                "reason": "Material usage differs from dedicated gear scope",
                "objects": sorted(users),
                "users": material.users,
            }
            return

        nodes = material.node_tree.nodes
        pending = []
        for node_name, socket_name, value in settings:
            node = nodes.get(node_name)
            if node is None:
                skipped[name] = f"Missing parent node {node_name}"
                return
            sockets = node.outputs if node.type == 'RGB' else node.inputs
            socket = sockets.get(socket_name)
            if socket is None or (node.type != 'RGB' and socket.is_linked):
                skipped[name] = f"Unavailable unlinked socket {node_name}/{socket_name}"
                return
            pending.append((f"{node_name}/{socket_name}", socket, value))

        edits = {}
        for key, socket, value in pending:
            before = tuple(socket.default_value) if isinstance(value, tuple) else socket.default_value
            socket.default_value = value
            after = tuple(socket.default_value) if isinstance(value, tuple) else socket.default_value
            if after != before:
                edits[key] = value
        p = nodes["Principled BSDF"].inputs
        material.diffuse_color = (nodes["Color"].outputs[0].default_value
                                  if "Color" in nodes else p["Base Color"].default_value)
        material.metallic = p["Metallic"].default_value
        material.roughness = (sum(nodes["Map Range"].inputs[k].default_value
                                  for k in ("To Min", "To Max")) / 2 if "Map Range" in nodes
                              else p["Roughness"].default_value)
        if edits:
            changed[name] = edits

    def existing_finish(colour, metallic, roughness, specular, pigment, bump):
        return [
            ("Color", "Color", (*colour, 1.0)),
            ("Principled BSDF", "Metallic", metallic),
            ("Principled BSDF", "Specular IOR Level", specular),
            ("Mix (Legacy)", "Factor", pigment),
            ("Noise Texture", "Detail", 1.5),
            ("Map Range", "To Min", roughness[0]),
            ("Map Range", "To Max", roughness[1]),
            ("Bump", "Strength", bump),
            ("Bump", "Distance", 0.00025),
        ]

    def painted_recess(colour, roughness):
        return [
            ("Principled BSDF", "Base Color", (*colour, 1.0)),
            ("Principled BSDF", "Metallic", 0.0),
            ("Principled BSDF", "Roughness", roughness),
        ]

    # Slightly lighter and more diffuse contact band, with the existing
    # object-space variation kept very quiet across all four tyres.
    update("M_TJ_Tyre", tyres,
           existing_finish((0.024, 0.025, 0.025), 0.0, (0.56, 0.70), 0.36, 0.16, 0.10))
    update("M_TJ_ContactBand", tyres,
           existing_finish((0.030, 0.031, 0.030), 0.0, (0.66, 0.79), 0.34, 0.15, 0.12))

    # Keep the packed Wheels artwork's alpha compositing, with the paint
    # response carried by the Principled shader and existing relief muted.
    update("M_TJ_WheelFace", faces,
           existing_finish((0.275, 0.285, 0.290), 0.0, (0.33, 0.45), 0.46, 0.08, 0.06))
    update("M_TJ_Hub", rims,
           existing_finish((0.34, 0.35, 0.35), 0.0, (0.31, 0.43), 0.46, 0.07, 0.06))
    update("M_TJ_HubReturn", returns,
           painted_recess((0.15, 0.16, 0.165), 0.40))
    update("M_TJ_HubShade", recesses,
           painted_recess((0.072, 0.079, 0.082), 0.51))

    # V06 and V10 show short bright regions among quieter painted supports.
    # Do not make every band or the large cuffs chrome. M_TJ_Piston also
    # serves the landing lights, bosses and links, which keep their original finish.
    from cabin import isolate
    # Band 0 intersects the cuff and showed a small white sliver in trial 1.
    parts = ["NoseBand1"]
    steel = isolate("M_TJ_Piston", "PolishedBands", parts)
    update(steel.name, {"SM_TJ_" + n for n in parts},
           existing_finish((0.418, 0.447, 0.462), 0.94, (0.20, 0.274), 0.46, 0.064, 0.027))
    parts = [base + "_" + side for side in "LR" for base in ("Cuff","MainBand0","MainBand1","MainBand2")]
    cuff = isolate("M_TJ_Piston", "CuffEnamel", parts)
    update(cuff.name, {"SM_TJ_" + n for n in parts},
           existing_finish((0.198, 0.23, 0.236), 0.0, (0.325, 0.491), 0.44, 0.115, 0.081))
    changed[cuff.name]["low_sleeve"] = lower_highlight(cuff)
    changed.update(main_wheel())
    if skipped:
        raise ValueError(skipped)
    return {"changed": changed}


def lower_highlight(cuff):
    """Keep a short exposed highlight low on the existing painted leg.
    The mask follows this mesh's local axis through the inherited poses.
    """
    import bpy
    from mathutils import Vector
    n = cuff.node_tree.nodes
    link = cuff.node_tree.links.new
    output = n['Material Output']
    output.location = (1170,380)
    # Use the actual end loops of this artist mesh. Flip the sided coordinate
    # in the shader to carry the same fraction across both lower sleeves.
    pts = [v.co for v in bpy.data.objects['SM_TJ_Cuff_L'].data.vertices]
    assert len(pts)==32
    ends = [sum(pts[i:i+16],Vector())/16 for i in (0,16)]
    for v in ends:
        v.x = abs(v.x)
    axis = ends[1]-ends[0]
    unit = axis.normalized()
    def node(kind,label,x,y):
        ob=n.new('ShaderNode'+kind)
        ob.location,ob.label=(x,y),label
        return ob
    same=node('VectorMath','Left and right',-1190,-640)
    same.operation='ABSOLUTE'
    link(n['Texture Coordinate'].outputs['Object'],same.inputs[0])
    dot=node('VectorMath','Along painted sleeve',-903,-640)
    dot.operation='DOT_PRODUCT'
    link(same.outputs[0],dot.inputs[0])
    dot.inputs[1].default_value=unit
    # The lowest edge of the evaluated first cuff band is at 0.297 of
    # this local axis on both sides. Stop short of it to avoid a metal fleck.
    fraction=.292
    area=node('Math','Short polished return',-575,-640)
    area.operation='LESS_THAN'
    area.inputs[1].default_value=unit.dot(ends[0]+fraction*axis)
    link(dot.outputs['Value'],area.inputs[0])
    steel=node('BsdfPrincipled','Exposed metal',520,-523)
    steel.inputs['Base Color'].default_value=(.706,.728,.732,1.)
    steel.inputs['Metallic'].default_value=.91
    steel.inputs['Roughness'].default_value=.16
    mix=node('MixShader','Paint and exposed return',905,370)
    link(area.outputs[0],mix.inputs[0])
    link(n['Principled BSDF'].outputs[0],mix.inputs[1])
    link(steel.outputs[0],mix.inputs[2])
    link(mix.outputs[0],output.inputs[0])
    return dict(artist_fraction=fraction,roughness=.16,metallic=.91,
                colour=list(steel.inputs['Base Color'].default_value))


def main_wheel():
    """Art-only relief on the outer main faces. Retain r04's original wheel
    sheet on the inner faces, tyres and nose pair. The seven dark marks are
    observed on the left of HAL LA-5018. The right face is an inference.
    """
    import bpy
    import numpy as np
    from cabin import isolate
    centres=[]
    for side in 'LR':
        centres.extend(['MainInset_'+side,'MainBoss_'+side,'MainOuterBoss_'+side,
                        'MainOuterRecess_'+side]+[f'HubInset0_{i}_{side}' for i in range(8)])
    trim=bpy.data.materials['M_TJ_HubReturn'].copy()
    trim.name='M_TJ_V01_PaintedCaps'
    p=trim.node_tree.nodes['Principled BSDF']
    trim.diffuse_color=(.284,.299,.296,1.)
    trim.roughness=.425
    trim.metallic=0
    p.inputs['Base Color'].default_value=trim.diffuse_color
    p.inputs['Roughness'].default_value=trim.roughness
    p.inputs['Metallic'].default_value=0.
    for name in centres:
        o=bpy.data.objects['SM_TJ_'+name]
        assert len(o.material_slots)==1
        slot=o.material_slots[0]
        assert slot.material.name in {'M_TJ_Break','M_TJ_Piston','M_TJ_InsertMetal','M_TJ_HubShade'}
        slot.link='OBJECT'
        slot.material=trim
    groups=[f'Main_{side}{part}' for side in 'LR' for part in ['Centre','Hub']]
    main=isolate('M_TJ_WheelFace','MainDisc',groups)
    n=main.node_tree.nodes
    link=main.node_tree.links.new
    # Analytic colour and relief. In the inherited circular UV map one tyre
    # diameter is 1/1.04 of the sheet. Both channels rotate with the wheel.
    size=1024
    xy=((np.arange(size,dtype=np.float32)+.5)/size-.5)*1.04
    x,y=xy[None,:],xy[:,None]
    ring=np.hypot(x,y)
    dist=np.ones_like(ring)
    for i in range(7):
        angle=2*np.pi*i/7-np.pi/2
        dist=np.minimum(dist,np.hypot(x-.177*np.cos(angle),y-.177*np.sin(angle)))
    # Leave room for the inherited, shallow central cap on either side.
    ink=np.clip((.023-dist)*size,0.,1.)
    relief=np.clip((.025-dist)/.006,0.,1.)
    pigment=1.-(.76+.155*relief)*ink-.066*np.exp(-((ring-.242)/.004)**2)
    pixels=np.ones((size,size,4),dtype=np.float32)
    pixels[:,:,0]=pigment
    pixels[:,:,1]=1.-relief
    pixels[:,:,2]=.4+.34*ink
    image=bpy.data.images.new('TJ • Main face relief',width=size,height=size,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(pixels.ravel())
    image.update()
    image.filepath_raw='//paint/Main-disc.png'
    image.file_format='PNG'
    image.pack()
    assert image.packed_file
    def node(kind,label,x,y):
        ob=n.new('ShaderNode'+kind)
        ob.location,ob.label=(x,y),label
        return ob
    base=n['Mix (Legacy)']
    old=n['Mix (Legacy).001']
    shell=n['Principled BSDF']
    shell.location=(1250,350)
    n['Material Output'].location=(1570,350)
    tex=node('TexImage','Outside face • tone, height, roughness',-745,1225)
    tex.image=image
    tex.extension='CLIP'
    link(n['UV Map'].outputs[0],tex.inputs[0])
    split=node('SeparateColor','Smooth recesses',-362,1153)
    link(tex.outputs[0],split.inputs[0])
    separate=node('SeparateXYZ','Wheel axis',-1370,-594)
    link(n['Texture Coordinate'].outputs['Object'],separate.inputs[0])
    mag=node('Math','Either side',-1150,-590)
    mag.operation='ABSOLUTE'
    link(separate.outputs['Y'],mag.inputs[0])
    side=node('Math','Outer face',-908,-590)
    side.operation='GREATER_THAN'
    side.inputs[1].default_value=1.415
    link(mag.outputs[0],side.inputs[0])
    pigment=node('MixRGB','Painted openings',-50,861)
    pigment.blend_type='MULTIPLY'
    pigment.inputs[0].default_value=1.
    link(base.outputs[0],pigment.inputs[1])
    link(split.outputs[0],pigment.inputs[2])
    def choose(label,old,new,x,y):
        mix=node('MixRGB',label,x,y)
        link(side.outputs[0],mix.inputs[0])
        if old is None:mix.inputs[1].default_value=(1,1,1,1)
        else:link(old,mix.inputs[1])
        link(new,mix.inputs[2])
        return mix.outputs[0]
    link(choose('Inner and outer',old.outputs[0],pigment.outputs[0],795,806),shell.inputs['Base Color'])
    link(choose('Local finish',n['Map Range'].outputs[0],split.outputs[2],795,384),shell.inputs['Roughness'])
    height=choose('Outboard relief',None,split.outputs[1],335,100)
    bump=node('Bump','Shallow rim',800,-75)
    bump.inputs['Distance'].default_value=.00345
    bump.inputs['Strength'].default_value=.75
    link(height,bump.inputs['Height'])
    link(n['Bump'].outputs[0],bump.inputs['Normal'])
    link(bump.outputs[0],shell.inputs['Normal'])
    return {trim.name:{'colour':list(trim.diffuse_color),'roughness':trim.roughness},
            main.name:{'data':image.name,'count_in_painted_ring':7,'sides':'L observed, R provisional',
                       'map_size':size,'affected':'Outer main faces only'}}
