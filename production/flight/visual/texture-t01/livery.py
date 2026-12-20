"""Tejas art sources. A skin can change pigment, tail and door identity without
rebuilding a shape, another surface layer, a screen or the cockpit materials.
The JSON describes the Blender artwork. No DCS files are exported here.
"""
from pathlib import Path
import bpy,json,hashlib,re

ART=Path.cwd()/'production/art/Tejas-Mk1'
MASKS={
    'Upper paint':'Textures/Common/upper-paint.png',
    'Wing type':'Textures/Common/wing-stencils.png',
    'Flank returns':'Textures/Common/flank-returns.png',
    'Petal grain':'Textures/Common/nozzle.png',
    'Key contacts':'Cockpit/Textures/keys.png',
    'Bezel contact':'Cockpit/Textures/bezels.png',
}
FAMILIES={
    'body':'Airframe FinPaint Delta', 'edge':'EdgePanels','shoulder':'Shoulders',
    'rudder':'Rudder', 'lip':'Satin IntakeLip', 'door':'DoorPaint DoorDigits',
    'nose':'PaleNose', 'frame':'V03_FramePaint V06_SillPaint V32_MovingBow V32_Screen',
    'cuff':'V01_CuffEnamel', 'tank':'TankGrey'
}
# These layers contain service markings common to both fictional identities.
TRIM={
    'Fuselage':'TJ • V04 • Fuselage','Wings':'TJ • V04 • Wings',
    'Cheeks':'TJ • V04 • Cheeks','Intake':'TJ • V04 • Intake',
    'Covers':'TJ • Covers • LA-5097', 'Tail':'TJ • V20 • Fin'
}
PALETTE='TJ • Livery • paint'
LABEL='TJ • T01 • '
IDENTITY={'Tail':('UV_Fin',('FinPaint','Rudder')), 'Covers':('UV_Covers',('DoorDigits',))}
def sha(data):
    return hashlib.sha256(data).hexdigest()
def pack(path,title,raw):
    im=bpy.data.images.load(str(path),check_existing=False)
    im.name=LABEL+title
    im.colorspace_settings.name='Non-Color' if raw else 'sRGB'
    im.pack()
    assert sha(im.packed_file.data)==sha(path.read_bytes())
    im.filepath='//paint/'+path.relative_to(ART).as_posix()
    for p in im.packed_files:p.filepath=im.filepath
    return im

def mask(title):
    return pack(ART/MASKS[title],title,True)

def swatch(hexcode):
    assert re.fullmatch('[0-9a-fA-F]{6}',hexcode)
    def linear(v):
        s=v/255
        return s/12.92 if s<=.04045 else ((s+.055)/1.055)**2.4
    return tuple(linear(n) for n in bytes.fromhex(hexcode))+(1.,)

def palette():
    group=bpy.data.node_groups.new(PALETTE,'ShaderNodeTree')
    output=group.nodes.new('NodeGroupOutput')
    output.location=(520,0)
    for j,(family,names) in enumerate(FAMILIES.items()):
        group.interface.new_socket(name=family,in_out='OUTPUT',socket_type='NodeSocketColor')
        chip=group.nodes.new('ShaderNodeRGB')
        chip.name=chip.label=family
        chip.location=(-520+240*(j//5),380-232*(j%5))
        group.links.new(chip.outputs[0],output.inputs[family])
        for name in names.split():
            tree=bpy.data.materials['M_TJ_'+name].node_tree
            base,=[n for n in tree.nodes if n.type=='RGB']
            link=tree.nodes.new('ShaderNodeGroup')
            link.label='Livery • '+family
            link.node_tree=group
            link.location=base.location.copy()
            link.hide=True
            for target in [x.to_socket for x in base.outputs[0].links]:
                tree.links.new(link.outputs[family],target)
            tree.nodes.remove(base)
    return group

def overlay(material,uv_name,im):
    # Insert at the pigment output before the common surface treatment.
    tree=bpy.data.materials['M_TJ_'+material].node_tree
    shader=tree.nodes['Principled BSDF']
    uv,=[n for n in tree.nodes if n.type=='UVMAP' and n.uv_map==uv_name]
    layer=tree.nodes.new('ShaderNodeTexImage')
    layer.image=im
    layer.extension='CLIP'
    layer.name=layer.label='Livery • registration'
    ink=tree.nodes.new('ShaderNodeMixRGB')
    ink.label='Livery • variable type'
    y=min(n.location.y for n in tree.nodes)-400
    layer.location=(shader.location.x-680,y)
    ink.location=(shader.location.x-315,y)
    col=shader.inputs['Base Color']
    tree.links.new(uv.outputs['UV'],layer.inputs['Vector'])
    tree.links.new(col.links[0].from_socket,ink.inputs[1])
    tree.links.new(layer.outputs['Color'],ink.inputs[2])
    tree.links.new(layer.outputs['Alpha'],ink.inputs[0])
    tree.links.new(ink.outputs[0],col)

def replace_image(path,title):
    name=LABEL+title
    old=bpy.data.images[name]
    if sha(old.packed_file.data)==sha(path.read_bytes()):
        # Two palettes may share one registration.
        old.filepath='//paint/'+path.relative_to(ART).as_posix()
        for p in old.packed_files:p.filepath=old.filepath
        return old
    new=pack(path,title,False)
    assert new.size[:]==old.size[:]
    old.user_remap(new)
    bpy.data.images.remove(old)
    new.name=name
    return new

def select(folder,initial=False):
    assert re.fullmatch('[A-Za-z0-9-]+',folder)
    directory=ART/'Liveries'/folder
    manifest=directory/'livery.json'
    spec=json.loads(manifest.read_text())
    assert re.fullmatch('LA-[0-9]{4}',spec['registration'])
    assert spec['door_digits']==spec['registration'][-2:]
    assert set(FAMILIES)==set(spec['swatches_srgb'])
    assert re.fullmatch('[A-Za-z0-9-]+',spec['trim'])
    common=ART/'Textures'/spec['trim']
    tree=palette() if initial else bpy.data.node_groups[PALETTE]
    for family,hexcode in spec['swatches_srgb'].items():
        tree.nodes[family].outputs[0].default_value=swatch(hexcode)
    sources={manifest}
    for label,old in TRIM.items():
        source=common/(label+'.png')
        sources.add(source)
        original=bpy.data.images[old]
        if initial:
            # Share identical plates. Preserve r45 art separately if the artist
            # has revised a common marking, or stripped its serial for overlay.
            if label in IDENTITY or sha(original.packed_file.data)!=sha(source.read_bytes()):
                ink=pack(source,'Trim '+label,False)
                assert ink.size[:]==original.size[:]
                original.user_remap(ink)
                original.use_fake_user=True
        else:
            active=bpy.data.images.get(LABEL+'Trim '+label,original)
            if sha(active.packed_file.data)!=sha(source.read_bytes()):
                raise ValueError('A change of common markings needs a fresh build')
    for label,(key,names) in IDENTITY.items():
        path=directory/(label+'.png')
        sources.add(path)
        title='Livery '+label
        if initial:
            im=pack(path,title,False)
            for name in names:overlay(name,key,im)
        else:replace_image(path,title)
    bpy.context.scene['T01 livery']=folder
    sources.update(ART/n for n in MASKS.values())
    return dict(skin=folder,registration=spec['registration'],door_digits=spec['door_digits'],
                sources={p.relative_to(ART).as_posix():sha(p.read_bytes()) for p in sorted(sources)})

def check(proof):
    """Check the active shader links after reopening, including all ten swatches."""
    folder=proof['skin']
    desc=json.loads((ART/'Liveries'/folder/'livery.json').read_text())
    assert bpy.context.scene['T01 livery']==folder
    assert proof['door_digits']==desc['door_digits']==desc['registration'][-2:]
    assert proof['registration']==desc['registration']
    group=bpy.data.node_groups[PALETTE]
    for family,names in FAMILIES.items():
        rgb=group.nodes[family].outputs[0]
        target=swatch(desc['swatches_srgb'][family])
        assert rgb.is_linked and all(abs(x-y)<1e-6 for x,y in zip(rgb.default_value,target))
        for name in names.split():
            tree=bpy.data.materials['M_TJ_'+name].node_tree
            node,=[n for n in tree.nodes if n.type=='GROUP' and n.node_tree==group]
            assert node.outputs[family].is_linked, (family,name)
    for label,(key,names) in IDENTITY.items():
        img=bpy.data.images[LABEL+'Livery '+label]
        path='Liveries/'+folder+'/'+label+'.png'
        assert img.filepath=='//paint/'+path and sha(img.packed_file.data)==proof['sources'][path]
        for name in names:
            tree=bpy.data.materials['M_TJ_'+name].node_tree
            node=tree.nodes['Livery • registration']
            assert node.image==img and node.inputs['Vector'].links[0].from_node.uv_map==key
            assert node.outputs['Color'].is_linked and node.outputs['Alpha'].is_linked
    for label,old in TRIM.items():
        active=bpy.data.images.get(LABEL+'Trim '+label,bpy.data.images[old])
        assert active.users and sha(active.packed_file.data)==proof['sources']['Textures/'+desc['trim']+'/'+label+'.png']
    return dict(skin=folder,swatches=len(FAMILIES),identity_materials=[n for _,names in IDENTITY.values() for n in names])
