"""Appearance-only illumination. Values are RGB render controls, not lamp ratings.
No simulation, mapping to an aircraft control, or NVIS spectral claim.
"""
import bpy
from hardware import model, prefix, root, cut, local, key, scene, Part, rect, uv_name
from surface import Finish,plain,tidy
from layout import placements
from keypad import press

legend_tint=(.297,1.,.55)
plate_tint=(.485,.846,.69)
controls=prefix+'Cockpit illumination'
# Key inserts, plate, LCD, other test screens, bezel marks, indicator.
channels=('Key legends','Lightplate','Keypad LCD','Other screens','Bezel marks','Lamp test')
looks={
    'off':(0.,0.,0.,0.,0.,0.),
    'day':(.346,.025,.697,.654,.027,0.),
    'lit':(1.574,.103,1.167,.715,.082,0.),
    'dark':(.633,.279,.698,.263,.205,0.),
    'low':(.227,.114,.249,.106,.089,0.),
    'check':(.633,.279,.698,.263,.205,.872),
    'keys':(.633,0.,0.,0.,0.,0.),
    'print':(0.,.279,0.,0.,.205,0.),
    'black':(0.,0.,0.,0.,0.,0.),
}
def lighting():
    if controls not in bpy.data.node_groups:
        g=bpy.data.node_groups.new(controls,'ShaderNodeTree')
        for name in channels:
            g.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocketFloat')
        output=g.nodes.new('NodeGroupOutput')
        output.location=(247.,-199.)
        for i,name in enumerate(channels):
            v=g.nodes.new('ShaderNodeValue')
            v.name=v.label=name
            v.location=(-150.,-159.*i)
            v.width=194
            v.outputs[0].default_value=looks['day'][i]
            g.links.new(v.outputs[0],output.inputs[name])
    return bpy.data.node_groups[controls]

def set_look(name):
    g=lighting()
    for control,val in zip(channels,looks[name]):
        g.nodes[control].outputs[0].default_value=val

def dial(f,key):
    if not hasattr(f,'panel'):
        f.panel=f.node('ShaderNodeGroup','Independent lighting zones')
        f.panel.node_tree=lighting()
    return f.panel.outputs[key]

def glow(f,key,mask,colour=legend_tint):
    f.set(f.bsdf.inputs['Emission Color'],colour)
    f.set(f.bsdf.inputs['Emission Strength'],f.mul(mask,dial(f,key)))

swatches={
    'M':('Wine',(.085,.039,.056)),
    'F':('Slate',(.075,.086,.079)),
    'P':('Smoke green',(.037,.064,.052)),
    'C':('Slate blue',(.031,.049,.092)),
}
def resin(letter):
    label,body=swatches[letter]
    f=Finish('Window key  /  '+label)
    glyph,touch,dirt=f.map('key-moulds.png')
    guide,halo,tail=f.map('light-guide.png')
    rolled=f.node('ShaderNodeAttribute','Rolled mould edge')
    rolled.attribute_name='Opal'
    shoulder=rolled.outputs['Fac']
    grain=f.noise(9288,1.683,.617,label='Satin top surface')
    cloud=f.noise(474,3.385,.583,label='Pigment scatter')
    rub=f.mul(f.wear,touch,f.ramp(cloud,.59,1.283))
    nick=f.mul(f.wear,dirt)
    tint=f.lerp(cloud,[v*.941 for v in body],[v*1.074 for v in body])
    tint=f.lerp(rub,tint,[v*.796 for v in body])
    tint=f.lerp(f.mul(shoulder,.593),tint,(.412,.449,.435))
    tint=f.lerp(f.mul(guide,.31),tint,(.266,.31,.295))
    legend=f.lerp(f.mul(f.wear,touch),(.635,.749,.672),(.546,.633,.553))
    c=f.lerp(glyph,tint,legend,label='Light-transmitting insert')
    c=f.lerp(f.mul(nick,.632),c,(.40,.389,.347))
    normal=f.relief(grain,f.ramp(rub,.251,.078),.000032)
    n=f.relief(f.add(f.mul(nick,-.9),f.mul(glyph,-.122)),.345,.000041,normal)
    # Feathering is confined to the key. Neither grease nor mounting sleeve
    # becomes a light source. Polished highlights come from the review lamps.
    light=f.add(f.mul(glyph,.871),f.mul(guide,.185),f.mul(halo,.144),f.mul(tail,.078))
    energy=f.mul(light,f.ramp(cloud,.927,1.058),f.ramp(nick,1.,.62))
    glow(f,'Key legends',energy)
    rough=f.add(f.ramp(grain,.361,.483),f.mul(rub,-.185),f.mul(.137,nick),
                f.mul(glyph,-.055),f.mul(shoulder,-.082))
    return f.finish(c,rough,0.,n,.424,**{'IOR':1.484,'Coat Weight':.183,'Coat Roughness':f.ramp(rub,.238,.144)})

def all_keys():
    # Preserve the H01 nine-key mesh on the working branch. The new atlas
    # includes those exact positions. Only UV and cap assignments change here.
    for name in ('In_KeypadButtons','In_KeyCollars','In_KeyMarks'):
        model(name).hide_render=model(name).hide_viewport=True
    tops={k:resin(k) for k in swatches}
    orig=scene.objects[prefix+'Crowned keys A']
    for point in orig.data.uv_layers[uv_name].data:
        u,v=point.uv
        point.uv=u/3.,(1+3*v)/7.
    for slot in orig.material_slots:
        if 'Key  /  ' in slot.material.name:
            name=slot.material.name.split('  /  ')[-1]
            slot.material=tops[{'Damson':'M','Ink blue':'C','Pine':'P','Neutral':'M'}[name]]
    def packet():
        for r,c,letter,form,colour,angle in placements():
            if 3<=r<=5 and c<3:
                continue
            loc=local(key,-64+16*c,50.5-16*r,angle)
            def uv(x,y):
                return ((c+.5+x/16)/9,1-(r+.5-y/16)/7)
            yield form,colour,loc,uv
    assert len(list(placements()))==38 and len(list(packet()))==29
    press(packet(),tops,False,'Surrounding 29 keys','Outer captive wells')

def fascia():
    f=Finish('Black lightplate')
    rules,alpha,bottom=f.map('lightplate.png','UV_V04_Labels')
    text=f.math('MAXIMUM',alpha,bottom)
    letter=f.math('MAXIMUM',text,rules)
    n=f.noise(4365,2.61,label='Fine-grain plate')
    speck=f.noise(9718,2.012)
    rubbed=f.noise(161,4.31,.67)
    touch=f.mul(f.wear,f.ramp(rubbed,-.718,1.531,clamp=True))
    base=f.lerp(n,(.006,.008,.011),(.024,.026,.029))
    c=f.lerp(f.mul(touch,.391),base,(.041,.036,.033))
    c=f.lerp(f.mul(rules,.821),c,(.411,.474,.439))
    c=f.lerp(text,c,(.637,.703,.643))
    c=f.lerp(f.mul(touch,letter,f.ramp(speck,-.198,.442,clamp=True)),c,(.125,.131,.137))
    grain=f.relief(n,.297,.000036)
    grain=f.relief(letter,.44,.000027,grain)
    glow(f,'Lightplate',f.add(text,f.mul(rules,.462)),plate_tint)
    paint=f.finish(c,f.add(f.ramp(n,.428,.591),f.mul(touch,-.111)),.117,grain,.387)
    model('In_KeypadHousing').material_slots[2].material=paint

def recess():
    # Retain the original face, UV and sample film. Set the glass surface back
    # below the crown and create a sloping surround in place of two box tiers.
    housing=model('In_KeypadHousing')
    xf=root.matrix_world.inverted()@housing.matrix_world
    delta=xf.inverted().to_3x3() @ (key(0.,0.,22.482)-key(0.,0.,26.3))
    for v in housing.data.vertices[80:96]:
        v.co+=delta
    cut('In_KeypadHousing',176,[(48,80),(112,136),(152,176)])
    outer=plain('Black cover',(.008,.011,.013),.471,.115,.229,4890,.363)
    lip=plain('Lip  /  lacquered',(.019,.022,.024),.382,.148,.137,6430)
    liner=plain('Angled optical mask',(.009,.011,.013),.477,.064,.213,4440)
    shadow=plain('Window seal',(.0031,.0038,.004),.687,spec=.279)
    surround=Part('01  /  Nine keys','Recessed optical mask')
    profile=[
        (78.85,78.29,3.81,22.123,outer),(78.84,78.28,3.81,22.318,outer),
        (78.78,78.22,3.78,22.802,outer),(78.51,77.95,3.74,23.127,outer),
        (78.26,77.7,3.66,23.354,outer),(77.86,77.3,3.57,23.421,lip),
        (77.28,76.72,3.416,23.488,lip),(76.81,76.25,3.374,23.456,lip),
        (76.31,75.75,3.276,23.391,outer),(73.09,72.53,3.06,23.049,liner),
        (70.35,69.79,2.79,22.824,liner),(69.26,68.7,2.65,22.741,liner),
        (68.61,68.05,2.53,22.694,shadow),(68.28,67.72,2.5,22.414,shadow),
        (68.28,67.72,2.5,22.062,shadow)]
    surround.loft(local(key,14.84,2.5),[(rect(w,h,r,14),z,m)for w,h,r,z,m in profile],closed=True)
    surround.finish()
    slot=housing.material_slots[5]
    glass=slot.material.copy()
    glass.name=prefix+'Recessed LCD'
    slot.material=glass
    f=Finish(existing=glass)
    film=f.bsdf.inputs['Emission Color'].links[0].from_socket
    f.set(f.bsdf.inputs['Emission Color'],f.lerp(.342,film,(.61,1.,.735),'MULTIPLY'))
    f.set(f.bsdf.inputs['Emission Strength'],dial(f,'Keypad LCD'))
    trace=f.noise(187,4.045,label='Wipe pattern')
    f.set(f.bsdf.inputs['Specular Tint'],(.685,.794,.952))
    haze=f.mul(f.wear,f.ramp(trace,-.093,.207,clamp=True))
    f.finish((.0025,.0051,.0059),f.add(.147,haze),0.,None,.379,
             **{'Coat Weight':.085,'Coat Tint':(.875,.619,.814),'Coat Roughness':.237})

def attachment():
    from math import radians
    from fasteners import turned_metal,large_slot
    metal=turned_metal('Panel screws',(.278,.227,.15),(.152,.13,.098),.411,.809)
    edges=turned_metal('Panel screw slot',(.39,.358,.271),(.504,.411,.264),.356,.879)
    dark=plain('Fastener collar',(.014,.017,.018),.482,.272)
    heads=Part('01  /  Nine keys','Control head fixings')
    for sign in (-1,1):
        basis=local(key,75.261*sign,18.287,radians(44 if sign>0 else -27))
        def place(x,y,z):
            return basis(.688*x,.688*y,19.177+.799*(z-35.57))
        large_slot(heads,place,metal,edges,dark)
    heads.finish()

def surrounding_displays():
    """Keep every existing test film. Reduce the emphasis in the seat view."""
    owners={}
    for ob in scene.objects:
        if not ob.name.startswith('SM_TJ_In_'):
            continue
        if ob.name.endswith(('KeypadButtons','KeypadHousing','KeyMarks','LowerBead')):
            continue
        for slot in ob.material_slots:
            if slot.material:
                owners.setdefault(slot.material,[]).append(slot)
    for old,slots in owners.items():
        if not old.node_tree:
            continue
        targets=[]
        for n in old.node_tree.nodes:
            if n.type not in {'EMISSION','BSDF_PRINCIPLED'}:
                continue
            socket=n.inputs[1] if n.type=='EMISSION' else n.inputs['Emission Strength']
            if socket.links or socket.default_value>0.:
                targets.append(n.name)
        if not targets:
            continue
        new=old.copy()
        new.name=prefix+'Zone '+old.name.removeprefix('M_TJ_').removeprefix(prefix)
        for slot in slots:
            slot.material=new
        f=Finish(existing=new)
        for name in targets:
            n=f.tree.nodes[name]
            socket=n.inputs[1] if n.type=='EMISSION' else n.inputs['Emission Strength']
            if socket.links:
                ink=socket.links[0].from_socket
                original=ink.node
                if original.type=='MATH' and original.operation=='MULTIPLY':
                    ink=next((v.links[0].from_socket for v in original.inputs if v.links),ink)
                f.set(socket,f.mul(dial(f,'Bezel marks'),ink))
                f.set(n.inputs['Emission Color'],plate_tint)
            else:
                val=socket.default_value
                f.set(socket,f.mul(dial(f,'Other screens'),val))
            if n.type=='EMISSION':
                # Retain synthetic flight data. Keep pure whites off the glass.
                src=n.inputs[0].links[0].from_socket
                f.set(n.inputs[0],f.lerp(.26,src,(.672,.797,.798),'MULTIPLY'))
        tidy(f.tree,f.out)

def build():
    all_keys()
    fascia()
    recess()
    attachment()
    surrounding_displays()
    set_look('day')
