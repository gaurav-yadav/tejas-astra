"""Whole interior finish. Visual choices from A2, A3, K, B1, H1 and B2.
Static art and glass stay separate from the surface edit. No display or pose changes.
"""
import bpy
from cabin import finish
from parts import srgb

def apply():
    scene=bpy.context.scene
    assert scene['Mac study']=='mac-visual-r02' and scene.frame_current==1
    notes={}
    def piece(base,label,condition):
        src=bpy.data.materials['M_TJ_'+base]
        name='M_TJ_V03_'+label
        assert name not in bpy.data.materials
        matches=[(o,slot) for o in scene.objects if o.name.startswith('SM_TJ_') and condition(o)
                    for slot in o.material_slots if slot.material==src]
        assert matches,base
        target=src.copy();target.name=name
        for o,slot in matches:
            slot.link='OBJECT';slot.material=target
        notes[label]=dict(derived=src.name,material=target.name,assignments=len(matches))
        return target
    def cabin(o):
        # Shoulder pads are upper-seat proxies in the second collection.
        return o.name.startswith('SM_TJ_ShoulderPad_') or any(c.name.startswith(('03  |','11A ','11B ','11C ','11D ','11E ','11F ')) for c in o.users_collection)
    def named(*k):
        return lambda o:o.name[6:] in k
    def paint(base,label,region,swatch,low,high,spec,grain,strength,tint,coat=0.,metal=0.):
        mat=piece(base,label,region)
        nodes=mat.node_tree.nodes
        assert not nodes['Principled BSDF'].inputs['Base Color'].is_linked
        notes[label]['recipe']=finish(mat,label,swatch,(low,high),spec,grain,strength,tint,coat,metal)
        return mat
    # A2 and A3. A dark upper arc against a substantially paler panel. Let
    # the shelves, console sides and ribs fall away from the lit edge.
    for sid,rgb,limits,spec,rate,bump,tint,coat,metal in [
        ('Panel','a4acae',(.39,.54),.365,132,.061,.026,.025,.06),
        ('GreyBlue','909b9e',(.41,.58),.35,122,.062,.036,.027,.09),
        ('Graphite','252d33',(.445,.62),.324,152,.073,.046,.026,.075),
        ('Edge','515d62',(.395,.55),.37,183,.082,.043,.043,.085),
        ('Ash','3a4146',(.41,.58),.345,154,.078,.037,.038,.065),
        ('Hood','20272b',(.65,.798),.28,191,.112,.061,0,.0),
        ('Floor','3b4246',(.59,.78),.292,98,.17,.09,0,.018),
        ('Bezel','1c2428',(.355,.49),.395,215,.056,.048,.055,.06),
        ('Gunmetal','293134',(.35,.505),.37,203,.079,.049,.038,.195),
        ('Oxide','394044',(.37,.52),.36,194,.073,.054,.034,.198),
        ('Key','555e61',(.346,.48),.423,248,.061,.035,.068,.015),
        ('SeatMetal','212629',(.33,.48),.408,183,.064,.047,.049,.121),
        ('BlueIron','32404b',(.34,.49),.43,178,.056,.053,.072,.28),
        ('Hide','282824',(.495,.715),.342,232,.196,.081,0,.0),
        ('Seal','151a1d',(.615,.81),.286,212,.102,.046,0,.0),
        ('RearPorcelain','b2b8b5',(.398,.525),.374,202,.065,.024,.041,.031),
        ('RearInset','717779',(.497,.649),.345,184,.083,.052,0,.033),
    ]:
        paint('Study_'+sid,sid,cabin,rgb,*limits,spec,rate,bump,tint,coat,metal)
    # The broad sill and the footwells are separate from the outer airframe.
    paint('Graphite','Tub',named('Tub','TubSide_L','TubSide_R'),'363e43',.53,.693,.33,105,.101,.068,.011,.04)
    paint('Graphite','Dash',named('Coaming','Brow','GlareShield'),'242a2c',.583,.767,.29,172,.091,.043)
    paint('Graphite','RearDeck',named('AftDeck'),'3c494f',.53,.688,.352,121,.091,.059,.022,.057)
    paint('Graphite','RubberStops',named('SillPad0','SillPad1'),'1e2427',.582,.753,.338,216,.082,.06)
    paint('Liner','SidePadding',cabin,'2b3030',.64,.817,.314,187,.175,.097)
    # Preserve the handhold B ramp as selected. The throttle is a separate material.
    paint('Study_Rubber','ThrottleRubber',named('In_PowerGrip'),'24282a',.51,.723,.362,271,.158,.079)
    # Seat pads and webbing are already grained. Use the existing object-space
    # coordinates. Vary the reflected light separately from the fabric colour.
    cloth=[
        ('HeadCloth','464740',.755,.889,.116),
        ('DeepCloth','323938',.788,.902,.123),
        ('SideCloth','40483f',.742,.878,.109),
        ('Web','535349',.63,.808,.158),
        ('WebEdge','787865',.67,.824,.148),
        ('Belt','383f39',.651,.816,.15)]
    for key,colour,lo,hi,sheen in cloth:
        mat=piece('Study_'+key,key,cabin)
        mat.diffuse_color=srgb(colour)
        nodes=mat.node_tree.nodes;links=mat.node_tree.links
        p=nodes['Principled BSDF']
        assert not p.inputs['Roughness'].is_linked
        ramp=nodes['Color Ramp'].color_ramp
        for i,pt in enumerate(ramp.elements):
            pt.color=(*(c*(.906+.188*i) for c in mat.diffuse_color[:3]),1.)
        texture=nodes['Noise Texture']
        split=nodes.new('ShaderNodeMapRange')
        split.label='Light across the material'
        split.location=(-355,-411)
        for i,value in enumerate([.185,.815,lo,hi],1):split.inputs[i].default_value=value
        links.new(texture.outputs['Fac'],split.inputs[0])
        links.new(split.outputs[0],p.inputs['Roughness'])
        p.inputs['Sheen Weight'].default_value=sheen
        p.inputs['Sheen Roughness'].default_value=.576
        p.inputs['Specular IOR Level'].default_value=.296
        nodes['Bump'].inputs['Strength'].default_value=.183
        notes[key].update(swatch=colour,roughness=[lo,hi],sheen=sheen)
    # K and the two closed sides show a painted outer frame and deep
    # inner bead. Keep the inherited procedural scale but lower its relief.
    outer=piece('CanopyFrame','FramePaint',cabin)
    n=outer.node_tree.nodes
    n['Color'].outputs[0].default_value=outer.diffuse_color=srgb('6b777f')
    n['Map Range'].inputs[3].default_value=.352
    n['Map Range'].inputs[4].default_value=.499
    n['Bump'].inputs['Strength'].default_value=.063
    n['Principled BSDF'].inputs['Specular IOR Level'].default_value=.36
    notes['FramePaint'].update(swatch='6b777f',roughness=[.352,.499])
    # Keep distinct specular values on exposed fittings compared with paint.
    for key,swatch,metal,rough in [('Aluminium','909b9e',.76,.29),('Spun','899295',.765,.286),
                                    ('Lock','566060',.618,.306)]:
        mat=piece('Study_'+key,key,cabin)
        p=mat.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value=mat.diffuse_color=srgb(swatch)
        p.inputs['Metallic'].default_value=metal
        p.inputs['Roughness'].default_value=rough
        p.inputs['Anisotropic'].default_value=.205
        notes[key].update(swatch=swatch,metallic=metal,roughness=rough)
    return notes
