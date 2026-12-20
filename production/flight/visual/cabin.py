"""Local, editable finish samples for the three display frames, handhold and canopy.

The paired display frames in Cockpit-19 H1 carry painted highlights. B2 shows a
smoother curved control cap. Its gloved hand conceals the stem. A2 and A3 show
the deep seal alongside a brighter painted bow. Shader values are art estimates.
"""
import bpy


def isolate(base, label, objects):
    """Share just this finish. Leave every other use of the original unchanged."""
    original = bpy.data.materials[base]
    label = 'M_TJ_V01_' + label
    assert label not in bpy.data.materials
    new = original.copy()
    new.name = label
    for name in objects:
        obj = bpy.data.objects['SM_TJ_' + name]
        slots = [slot for slot in obj.material_slots if slot.material == original]
        assert len(slots) == 1, name
        # Keep mesh data, face indices, UVs and the source slot available.
        slots[0].link = 'OBJECT'
        slots[0].material = new
    return new


def finish(mat, label, colour, rough, specular, grain, height, variation, coat=0., metal=0.):
    """Reflectance breakup, a much quieter pigment variation and a fine normal."""
    srgb = [c / 255. for c in bytes.fromhex(colour)]
    rgb = [c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in srgb]
    mat.diffuse_color = (*rgb, 1)
    mat.metallic = metal
    mat.roughness = sum(rough)*.5
    n = mat.node_tree.nodes
    link = mat.node_tree.links.new
    def get(kind, name, x, y, note):
        node = n.get(name) or n.new('ShaderNode'+kind)
        node.location, node.label = (x,y), note
        return node
    p = get('BsdfPrincipled', 'Principled BSDF', 170, 310, label)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = specular
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Coat Roughness'].default_value = .207
    n['Material Output'].location = (520,310)
    uv = get('TexCoord','Texture Coordinate',-925,280,'Local scale')
    tex = get('TexNoise','Noise Texture',-686,276,'Moulded grain' if 'rubber' in label.lower() else 'Fine grain')
    tex.inputs['Scale'].default_value = grain
    tex.inputs['Detail'].default_value = 2.18
    tex.inputs['Roughness'].default_value = .57
    link(uv.outputs['Object'],tex.inputs['Vector'])
    tint = get('ValToRGB','Color Ramp',-336,503,'Pigment')
    for i, point in enumerate(tint.color_ramp.elements):
        point.position = (.25,.75)[i]
        point.color = (*(v*(1+variation*(2*i-1)) for v in rgb),1)
    link(tex.outputs['Fac'],tint.inputs[0])
    link(tint.outputs[0],p.inputs['Base Color'])
    satin = get('MapRange','Map Range',-310,153,'Finish variation')
    for i, value in enumerate([.18,.82,*rough], 1):
        satin.inputs[i].default_value = value
    link(tex.outputs['Fac'],satin.inputs[0])
    link(satin.outputs[0],p.inputs['Roughness'])
    bump = get('Bump','Bump',-277,-212,'Surface only')
    bump.inputs['Strength'].default_value = height
    bump.inputs['Distance'].default_value = .000245
    link(tex.outputs['Fac'],bump.inputs['Height'])
    link(bump.outputs[0],p.inputs['Normal'])
    return dict(label=label, swatch_srgb=colour, roughness=rough, specular=specular, metallic=metal,
                noise_scale=grain, bump_strength=height, pigment_range=variation, coat=coat)


def bezel_edges():
    """Finish the existing key faces. A2 shows light borders and open rings.
    The count is inherited. The same scheme on all three frames is provisional.
    """
    import numpy as np
    names = ['In_Keys_'+s for s in ('left','centre','right')]
    # Normalized object Y,Z measured on r04's key assemblies, with the centre
    # assembly a little narrower. One sheet, no changes to the underlying mesh.
    size = 1024
    t = (np.arange(size,dtype=np.float32)+.5)/size
    x,y = t[None,:], t[:,None]
    face = np.ones((size,size),dtype=np.float32)
    rim = np.zeros_like(face)
    for j in range(-2,3):
        dx = abs(x-(.5+j*.1427))
        dy = np.minimum(abs(y-.0383),abs(y-.9737))
        ink = np.clip((np.minimum(.0177-dx,.0134-dy))*size+.5,0,1)
        face = np.minimum(face,1.-ink)
        a,b = abs(abs(x-.5)-.46625), y-(.5036+j*.14305)
        outside = np.hypot(a,b)
        # A gap in the paint at the foot. Preserve the small raised fasteners.
        gap = np.clip((-b-.011)*size+.5,0,1)*np.clip((.009-a)*size+.5,0,1)
        rim = np.maximum(rim,np.clip((.0297-outside)*size+.5,0,1)*(1.-gap))
    img = bpy.data.images.new('TJ • Bezel borders',width=size,height=size,alpha=False)
    img.colorspace_settings.name='Non-Color'
    rgba=np.ones((size,size,4),dtype=np.float32)
    rgba[:,:,0],rgba[:,:,1],rgba[:,:,2]=face,rim,0.
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.filepath_raw='//paint/Bezel-borders.png'
    img.file_format='PNG'
    img.pack()
    assert img.packed_file
    changed = {}
    for channel,source,label,dark,pale in (
        (0,'Pearl','KeyBorders',(.115,.132,.143),(.63,.668,.672)),
        (1,'Spun','KeyRings',None,(.72,.735,.702))):
        paint = isolate('M_TJ_Study_'+source,label,names)
        n=paint.node_tree.nodes
        link=paint.node_tree.links.new
        def node(kind,x,y):
            item=n.new('ShaderNode'+kind)
            item.location=(x,y)
            return item
        shader=n['Principled BSDF']
        shader.location=(195,320)
        n['Material Output'].location=(522,320)
        coords=node('TexCoord',-1260,290)
        split=node('SeparateXYZ',-1030,290)
        axis=node('CombineXYZ',-824,290)
        link(coords.outputs['Generated'],split.inputs[0])
        link(split.outputs['Y'],axis.inputs['X'])
        link(split.outputs['Z'],axis.inputs['Y'])
        tex=node('TexImage',-630,316)
        tex.image=img
        tex.extension='EXTEND'
        link(axis.outputs[0],tex.inputs[0])
        ink=node('SeparateColor',-317,317)
        link(tex.outputs[0],ink.inputs[0])
        shade=node('MixRGB',-92,330)
        shade.label='Key face' if not channel else 'Ring paint'
        shade.inputs[1].default_value=(*dark,1.) if dark else paint.diffuse_color
        shade.inputs[2].default_value=(*pale,1.)
        link(ink.outputs[channel],shade.inputs[0])
        link(shade.outputs[0],shader.inputs['Base Color'])
        if channel:
            metal=node('Math',-74,-18)
            metal.operation='MULTIPLY_ADD'
            metal.inputs[1].default_value=-.67
            metal.inputs[2].default_value=.72
            link(ink.outputs[channel],metal.inputs[0])
            link(metal.outputs[0],shader.inputs['Metallic'])
        changed[paint.name]=dict(data=img.name,channel='RG'[channel],
            dark=list(shade.inputs[1].default_value),pale=pale,space='Generated YZ',size=size)
    return changed


def apply():
    frames = ['In_'+part+'_'+side for part in ('Frame','EndCaps') for side in ('left','centre','right')]
    bezel = isolate('M_TJ_Study_Bezel', 'DisplayPaint', frames)
    liner = isolate('M_TJ_Study_Seal', 'SillRubber', ['In_SillLiner_L','In_SillLiner_R'])
    # Both inside and outside curve strips follow the closing rim. Select by slot.
    seal = bpy.data.materials['M_TJ_Seal']
    users = {o.name[6:] for o in bpy.data.objects if any(s.material==seal for s in o.material_slots)}
    assert users == {'BowSeal','AftFrameSeal','CanopyArchLiner','CanopyInnerBead','ScreenToe'} | {
        p+'_'+s for p in ('CanopyRail','CanopyLiner','TubEdge','Seal') for s in 'LR'}
    cap = bpy.data.materials['M_TJ_Study_GraphiteCap']
    grip = bpy.data.materials['M_TJ_Study_Bakelite']
    rubber = bpy.data.materials['M_TJ_Study_DarkRubber']
    # All dimensions here affect texture frequency only. No measured materials.
    return {
        **bezel_edges(),
        bezel.name:finish(bezel,'Painted graphite','33383A',(.299,.516),.456,692,.247,.119,.072),
        grip.name:finish(grip,'Rubber handhold','333536',(.502,.827),.345,560,.435,.13),
        rubber.name:finish(rubber,'Rubber thumb pad and collar','252729',(.479,.76),.373,644,.273,.102),
        cap.name:finish(cap,'Hard satin cap','373C3E',(.218,.314),.54,667,.067,.032,.158,.08),
        seal.name:finish(seal,'Rubber seal','222426',(.522,.766),.321,435,.185,.068),
        liner.name:finish(liner,'Rubber sill return','191D20',(.602,.838),.32,396,.153,.053),
    }
