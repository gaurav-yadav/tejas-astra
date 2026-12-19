"""Mac visual checkpoint 01: provisional body and cheek satin paint trial."""


def apply():
    import bpy

    # sRGB art swatches near the inherited wing and door colours. V01/02/08,
    # guide 17 and Exterior-17 A/B/D inform the relative response in light and shade.
    # Swatch, roughness range, pigment drift, specular level, bump, coat, coat roughness.
    trials = {
        "M_TJ_Airframe": ("6d7a84", (0.36, 0.51), 0.115, 0.34, 0.065, 0.064, 0.29),
        "M_TJ_Shoulders": ("687681", (0.39, 0.54), 0.13, 0.34, 0.070, 0.064, 0.29),
        "M_TJ_IntakeLip": ("6b7983", (0.37, 0.51), 0.10, 0.34, 0.060, 0.064, 0.29),
        "M_TJ_PaleNose": ("a4a8a9", (0.48, 0.64), 0.07, 0.298, 0.040, 0.035, 0.37),
    }

    # Resolve editable sockets on all four materials before applying any edits.
    pending = {}
    for name, trial in trials.items():
        swatch, (low, high), pigment, specular, bump, coat, coat_roughness = trial
        srgb = (channel / 255.0 for channel in bytes.fromhex(swatch))
        rgba = tuple(
            c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb
        ) + (1.0,)

        material = bpy.data.materials[name]
        nodes = material.node_tree.nodes
        shader = nodes["Principled BSDF"]
        # Retain the existing UV, alpha overlays, artwork, and node layout.
        input_edits = [
            ("pigment_factor", nodes["Mix (Legacy)"].inputs["Factor"], pigment),
            ("tonal_detail", nodes["Noise Texture"].inputs["Detail"], 2.2),
            ("roughness_min", nodes["Map Range"].inputs["To Min"], low),
            ("roughness_max", nodes["Map Range"].inputs["To Max"], high),
            ("bump_strength", nodes["Bump"].inputs["Strength"], bump),
            ("specular_level", shader.inputs["Specular IOR Level"], specular),
            ("coat_weight", shader.inputs["Coat Weight"], coat),
            ("coat_roughness", shader.inputs["Coat Roughness"], coat_roughness),
        ]
        if any(socket.is_linked for _, socket, _ in input_edits):
            raise ValueError(f"Unexpected linked paint control on {name}")

        # Match the viewport colour and roughness to the editable paint controls.
        pending[name] = [(key, socket, "default_value", value)
                         for key, socket, value in input_edits] + [
            ("base_coat_linear", nodes["Color"].outputs["Color"], "default_value", rgba),
            ("viewport_color_linear", material, "diffuse_color", rgba),
            ("viewport_roughness", material, "roughness", (low + high) / 2),
        ]

    def report_value(value):
        if isinstance(value, (int, float)):
            return round(value, 6)
        return [round(float(channel), 6) for channel in value]

    # ShoulderBand serves the rear metal collar and rim; retain their finish.
    edits = {}
    for name, controls in pending.items():
        changed = {}
        for key, owner, attribute, value in controls:
            before = report_value(getattr(owner, attribute))
            if before != report_value(value):
                setattr(owner, attribute, value)
                changed[key] = report_value(getattr(owner, attribute))
        if changed:
            edits[name] = changed
    for name, key in (("M_TJ_Airframe","Fuselage"),("M_TJ_Shoulders","Cheeks")):
        edits[name]["finish_mask"] = panel_sheen(bpy.data.materials[name],key)
    return {"checkpoint": "mac-visual-r01", "materials": edits}


def panel_sheen(mat, key):
    """Two small non-colour maps. Follow the existing authored hatch boundaries.

    Use only analytic masks in UV space. Neither the decal RGBA nor any photo
    contributes pixels. Mid grey leaves the original shader response alone.
    """
    import bpy
    import numpy as np
    if key=='Fuselage':
        width,height,start,span,bottom = 3072,1024,-6.35,11.5,1.08
        # Centres and fillets are from production/assembly/paint.py, sides().
        # Omit the aft patch at x=.085. Its mapping is shared with the spine.
        panels = [(2.424,1.826,.348,.357,.036,.067),
                  (3.003,1.640,.193,.099,.026,-.045),
                  (4.049,1.766,.216,.160,.027,.047),
                  (4.635,1.690,.152,.109,.024,-.032)]
    else:
        width,height,start,span,bottom = 1024,512,-1.92,4.,1.212
        panels = [(.369,1.705,.286,.252,.026,.074),
                  (-.893,1.747,.304,.280,.013,-.049),
                  (1.105,1.744,.183,.311,.021,-.085)]
    scale=width/span
    x=start+(np.arange(width,dtype=np.float32)[None,:]+.5)/scale
    y=bottom+(np.arange(height//2,dtype=np.float32)[:,None]+.5)/scale
    delta=np.zeros((height//2,width),dtype=np.float32)
    if key=='Cheeks':
        # Two seam-bounded patches under the wing. Keep the lip unbroken.
        shift=np.interp(y,[1.36,1.694,2.01],[0.,.035,.113])
        upper=np.interp(x,[-1.67,-.859,-.13,.423,1.01,1.68],[1.688,1.712,1.729,1.758,1.738,1.739])
        fade=np.clip((y-1.36)/.026,0,1)*np.clip((upper-y)*scale+.5,0,1)
        for left,right,value in [(-.46,.19,-.030),(.66,1.203,.036)]:
            delta+=np.clip(np.minimum(x-left-shift,right+shift-x)*scale+.5,0,1)*fade*value
    for u,v,w,h,r,offset in panels:
        # Rounded rectangle distance with a one-texel transition.
        dx=np.abs(x-u)-w/2+r
        dy=np.abs(y-v)-h/2+r
        dist=np.hypot(np.maximum(dx,0.),np.maximum(dy,0.))+np.minimum(np.maximum(dx,dy),0.)-r
        a=np.clip(.5-dist*scale,0,1)
        delta+=a*(offset-delta)
    # Map 0.0 to an exact byte of 128. The left row runs in reverse.
    neutral=128./255.
    values=np.rint(128.+np.concatenate([delta[:,::-1],delta])*1020.)/255.
    assert np.allclose(values[[0,-1],:],neutral) and np.allclose(values[:,[0,-1]],neutral)
    image=bpy.data.images.new('TJ • '+key+' sheen',width=width,height=height,alpha=False)
    image.colorspace_settings.name='Non-Color'
    rgba=np.ones((height,width,4),dtype=np.float32)
    rgba[:,:,:3]=values[:,:,None]
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.filepath_raw='//paint/'+key+'-sheen.png'
    image.file_format='PNG'
    image.pack()
    assert image.packed_file
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    uv=next(n for n in nodes if n.type=='UVMAP' and n.uv_map=='UV_'+key)
    tex=nodes.new('ShaderNodeTexImage')
    tex.image,tex.extension,tex.label,tex.location=image,'EXTEND','Packed • local sheen',(-682,-565)
    link(uv.outputs[0],tex.inputs[0])
    amount=nodes.new('ShaderNodeMath')
    amount.operation,amount.label,amount.location='MULTIPLY_ADD','Panel variation',(-344,-551)
    amount.inputs[1].default_value=.25
    amount.inputs[2].default_value=-neutral*.25
    link(tex.outputs[0],amount.inputs[0])
    add=nodes.new('ShaderNodeMath')
    add.operation,add.label,add.location='ADD','Satin + panels',(-72,13)
    link(nodes['Map Range'].outputs[0],add.inputs[0])
    link(amount.outputs[0],add.inputs[1])
    link(add.outputs[0],nodes['Principled BSDF'].inputs['Roughness'])
    return {'data':image.name,'space':'Non-Color','resolution':[width,height],
            'offsets':[round(float(delta.min()),4),round(float(delta.max()),4)]}
