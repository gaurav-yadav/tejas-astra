"""Local paint joins with an independent height input, no colour retouching.
Uses the filtered drawing of structural marks from press_relief.py. Plate borders
are neutral. Extend keeps out-of-range and parked faces at the same neutral value.
"""
from pathlib import Path
import hashlib,bpy

PLATES={
 'Cheeks':'a527e4db9611ec11322ce57192e94c675d0c79c5e2bb07a9ad24920807827c79',
 'Deck':'3525f43e7ca46cd944fd3519f1958c29640c3e892f6dbaf11e3b66d2eaf40b2a',
 'Fin':'30b44c2b772d15ebfb63d5ecc8c54d990cd2b84b45278f3eb2b336501e38ce01',
 'Fuselage':'f03882e0068d443864851ec371af5775d991d6a254fe1846fe98d326c4142aad',
 'Wings':'60dcbf82734c866e0880ae0ede4e91f6683fbd1b1d43a8f69d9dc6889a82963e'}
# Parameters describe the shading response of the artist model only.
SURFACES={
 'Airframe': (['Body','FinBase','Spine'],['Fuselage','Deck'],.52,.0054),
 'Shoulders': (['Cheek_L','Cheek_R'],['Cheeks'],.46,.0051),
 'FinPaint': (['Fin'],['Fin'],.47,.0060),
 'Rudder': (['FinRear'],['Fin'],.47,.0060),
 'Delta': (['Wing_L','Wing_R'],['Wings'],.54,.0067),
 'EdgePanels': (['InnerEdge_L','InnerEdge_R','OuterEdge_L','OuterEdge_R'],['Wings'],.54,.0067)}
def apply():
    result={}
    images={}
    for plate,key in PLATES.items():
        path=Path.cwd()/'.research/mac-visual-r05/art'/(plate+'.png')
        name='TJ • V05 • '+plate+' relief'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==key and name not in bpy.data.images
        image=bpy.data.images.load(str(path),check_existing=False)
        image.name=name
        image.colorspace_settings.name='Non-Color'
        image.pack()
        image.filepath='//paint/V05-'+plate+'-relief.png'
        for p in image.packed_files:p.filepath=image.filepath
        assert hashlib.sha256(image.packed_file.data).hexdigest()==key
        images[plate]=image
    for m,(expected,keys,strength,depth) in SURFACES.items():
        mat=bpy.data.materials['M_TJ_'+m]
        users=sorted(o.name[6:] for o in bpy.context.scene.objects if any(slot.material==mat for slot in o.material_slots))
        assert users==sorted(expected),(m,users)
        nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
        shader=nodes['Principled BSDF']
        normal=shader.inputs['Normal']
        assert normal.is_linked and normal.links[0].from_node==nodes['Bump']
        def node(t,x,y,label):
            n=nodes.new('ShaderNode'+t)
            n.label=label;n.location=(shader.location.x+x,shader.location.y+y)
            return n
        signal=None
        for i,key in enumerate(keys):
            uv=next(k for k in nodes if k.type=='UVMAP' and k.uv_map=='UV_'+key)
            assert all(uv.uv_map in bpy.data.objects['SM_TJ_'+n].data.uv_layers for n in users)
            image=images[key]
            tex=node('TexImage',-1080,-1820-i*336,key+' · joins and fasteners')
            tex.image=image;tex.extension='EXTEND';tex.interpolation='Cubic'
            link(uv.outputs['UV'],tex.inputs['Vector'])
            if signal is None:signal=tex.outputs['Color']
            else:
                add=node('Math',-692,-1935,'Side and deck heights')
                add.operation='ADD'
                link(signal,add.inputs[0]);link(tex.outputs['Color'],add.inputs[1])
                signal=add.outputs[0]
        bump=node('Bump',-327,-1790,'Surface joins over existing grain')
        bump.inputs['Strength'].default_value=strength
        bump.inputs['Distance'].default_value=depth
        bump.inputs['Filter Width'].default_value=.233
        link(signal,bump.inputs['Height'])
        link(normal.links[0].from_socket,bump.inputs['Normal'])
        link(bump.outputs[0],normal)
        result[mat.name]=dict(plates=keys,applied=users,strength=strength,distance=depth)
    return result
