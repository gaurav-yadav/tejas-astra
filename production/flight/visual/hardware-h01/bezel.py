"""Upper and left edges of the pilot's left display. The test screen stays a test screen."""
from math import radians
import bpy
from hardware import model, panel, local, prefix, cut, Part, rect, disc
from surface import Finish, plain, tidy
from fasteners import turned_metal, large_slot, small_socket

group='02  /  Display frame'

def distinct(obj,index,name):
    slot=model(obj).material_slots[index]
    material=slot.material.copy()
    material.name=prefix+name
    slot.material=material
    return Finish(existing=material)

def coatings():
    f=distinct('In_Frame_left',0,'Display  /  stove enamel')
    bs=f.bsdf
    source=bs.inputs['Base Color'].links[0].from_socket
    tooth=f.noise(4697,2.55,label='Pebble finish')
    blend=f.noise(91,3.86,label='Handling')
    film=f.mul(f.wear,f.ramp(blend,-.789,1.714,clamp=True))
    paint=f.lerp(.41,source,f.lerp(tooth,(.011,.014,.019),(.041,.044,.046)))
    paint=f.lerp(f.mul(film,.38),paint,(.046,.041,.037))
    f.finish(paint,f.add(f.ramp(tooth,.432,.639),f.mul(film,-.142)),.132,
             f.relief(tooth,.28,.000052),.406)
    # Inherit the unchanged leader mask and its mapped locations.
    f=distinct('In_Frame_left',2,'Engraved references')
    ink=f.tree.nodes['Mix (Legacy)']
    line=ink.inputs[0].links[0].from_socket
    tooth=f.noise(5603,2.44)
    soil=f.mul(f.wear,f.ramp(f.noise(257,3),-.53,1.45,clamp=True))
    f.set(ink.inputs[1],f.lerp(tooth,(.008,.010,.013),(.025,.027,.03)))
    f.set(ink.inputs[2],f.lerp(soil,(.496,.54,.502),(.278,.296,.291)))
    n=f.relief(tooth,.232,.000038)
    n=f.relief(f.ramp(line,1,0),.723,.000069,n)
    f.finish(ink.outputs[0],f.add(f.ramp(tooth,.44,.617),f.mul(soil,-.119)),.108,n)
    # Keep the original UV, emission artwork, film animation and brightness.
    # The added layer only changes how the cover catches an external source.
    f=distinct('In_Display_left',0,'Display  /  optical cover')
    surf=f.bsdf
    small=f.noise(340,3.42,label='Fine residue')
    smear=f.noise(41,3.31,label='Wipe trails')
    haze=f.mul(f.wear,f.ramp(smear,-.651,1.128,clamp=True))
    f.set(surf.inputs['Roughness'],f.add(.084,f.mul(haze,.23),f.mul(.028,small)))
    f.set(surf.inputs['Base Color'],(.002,.006,.008))
    f.set(surf.inputs['Specular Tint'],(.72,.876,.995))
    f.set(surf.inputs['IOR'],1.478)
    f.set(surf.inputs['Coat Weight'],.113)
    f.set(surf.inputs['Coat Roughness'],.205)
    f.set(surf.inputs['Coat Tint'],(.834,.687,.969))
    tidy(f.tree,f.out)

def enamel(name,colour):
    f=Finish(name)
    n=f.noise(7630,1.85)
    wear=f.mul(f.wear,f.ramp(f.noise(221,4.),-.7,1.41,clamp=True))
    powder=f.lerp(n,[v*.83 for v in colour],[v*1.195 for v in colour])
    worn=f.lerp(f.mul(wear,.38),powder,[v*.61 for v in colour])
    return f.finish(worn,f.add(f.ramp(n,.38,.54),f.mul(wear,-.169)),0,
                    f.relief(n,.176,.000024),.45)

def top_button(part,loc,ring,gasket,metal,ivory,center,alt=False,terminal=False,narrow=False):
    width,height=(5.37,5.67) if terminal else (7.34,6.799)
    radius=1.57 if alt else 1.087
    def path(d):
        return rect(width+2*d,height+2*d,radius+d,10)
    # Well with its own outer roll. Narrow separation keeps the bright key
    # from reading as a white square printed straight onto the black surround.
    part.loft(loc,[(path(d),z,m) for d,z,m in [
        (.92,25.862,ring),(.91,26.53,ring),(.882,26.812,ring),
        (.803,26.92,metal),(.68,26.976,metal),(.42,26.976,ring),
        (.292,26.914,ring),(.216,26.8,gasket),(.178,26.34,gasket),
        (-.35,26.318,gasket)]])
    cap=ring if terminal else ivory
    top=29.52 if alt else 29.018
    part.loft(loc,[(path(d),z,m) for d,z,m in [
        (-.214,26.23,gasket),(-.046,26.537,ring),(.007,26.69,ring),
        (.006,27.413,ring),(-.051,top-.783,cap),(-.08,top-.52,cap),
        (-.145,top-.338,cap),(-.267,top-.191,cap),
        (-.397,top-.099,cap),(-.526,top-.058,cap),
        (-.719,top-.047,cap),(-.823,top-.049,cap)]])
    inset=1.012 if narrow else 1.587
    w=width-inset
    h=height-inset
    k=.776 if alt or narrow else .517
    part.loft(loc,[(rect(w-2*d,h-2*d,k-d),z,center) for d,z in [
        (.0,top-.086),(.013,top-.012),(.082,top+.034),(.192,top+.057),(.348,top+.066)]])

def side_button(part,loc,ring,gasket,metal,alloy,cap,alt):
    part.turned(loc,[
        (4.691,25.821,ring),(4.75,26.14,ring),(4.667,26.481,ring),
        (4.583,26.543,metal),(4.471,26.595,ring),(4.33,26.605,ring),
        (4.215,26.552,gasket),(4.191,26.485,gasket),(3.884,26.469,gasket)])
    # The pale ring stands a little below the compliant face.
    part.turned(loc,[
        (3.982,26.38,gasket),(3.973,27.004,ring),(3.941,27.548,metal),
        (3.882,27.781,alloy),(3.806,27.836,alloy),(3.708,27.881,alloy),
        (3.399,27.881,alloy),(3.337,27.794,metal),(3.296,27.658,metal),
        (3.278,27.356,gasket),(2.706,27.357,gasket)])
    z=29.951 if alt else 29.438
    part.turned(loc,[
        (2.925,27.241,gasket),(3.052,27.706,cap),(3.049,z-.72,cap),
        (2.987,z-.472,cap),(2.858,z-.274,cap),(2.69,z-.139,cap),
        (2.461,z-.046,cap),(2.173,z-.014,cap),(1.609,z+.011,cap),
        (.682,z+.025,cap)])

def wear_map(obj):
    """Separate UV projection for the paint. Keep the existing display UV intact."""
    from math import sin,cos
    from hardware import root
    xf=root.matrix_world.inverted()@obj.matrix_world
    m=obj.data
    points=[]
    a=radians(11)
    for v in m.vertices:
        x,y,z=xf@v.co
        points.append(((-y+.225)/.152,((x-3.422)*sin(a)+(z-2.38)*cos(a)+.018)/.076))
    original=m.uv_layers.active
    uv=m.uv_layers.new(name='UV_H01_Trim')
    for i,l in enumerate(m.loops):
        uv.data[i].uv=points[l.vertex_index]
    if original:
        m.uv_layers.active=original
    # UV is projected from the front. Keep the wear off edge-on side walls.
    front=m.attributes.new(name='H01 source facing',domain='FACE',type='FLOAT')
    normals=xf.to_3x3().inverted().transposed()
    for p in m.polygons:
        x,y,z=(normals@p.normal).normalized()
        alignment=-cos(a)*x+sin(a)*z
        front.data[p.index].value=max(0.,min(1.,(alignment-.212)*1.95))

def trace(mat,strength=1.,metal=.0):
    f=Finish(existing=mat)
    old=f.bsdf.inputs
    def at(key):
        i=old[key]
        return i.links[0].from_socket if i.links else i.default_value
    chip,soil,touch=f.map('frame.png','UV_H01_Trim')
    facing=f.node('ShaderNodeAttribute','Face mask')
    facing.attribute_name='H01 source facing'
    use=f.mul(f.wear,facing.outputs['Fac'])
    exposed=f.mul(use,chip,strength)
    dusty=f.mul(use,soil)
    polish=f.mul(use,touch)
    n=f.noise(3457,2.61,label='Old paint')
    c=f.lerp(f.mul(dusty,.45),at('Base Color'),(.092,.081,.066))
    c=f.lerp(f.mul(polish,.31),c,(.008,.01,.013))
    c=f.lerp(exposed,c,f.lerp(n,(.083,.099,.109),(.42,.442,.46)))
    friction=f.add(at('Roughness'),f.mul(dusty,.19),f.mul(polish,-.113),f.mul(exposed,-.17))
    m=f.add(at('Metallic'),f.mul(exposed,metal))
    normal=f.relief(f.add(f.mul(exposed,-1.),f.mul(dusty,.18)),.47,.000083,
                    at('Normal') if old['Normal'].links else None)
    f.finish(c,friction,m,normal)

def corner():
    # Only the two upper-left bracket pieces take the material.
    o=model('In_EndCaps_left')
    for name,color in [('Corner casting',(.018,.022,.026)),('Keeper',(.025,.029,.034))]:
        o.data.materials.append(plain(name,color,.471,.24,.26,4510))
    for p in o.data.polygons:
        if min(p.vertices)>=78 and max(p.vertices)<108:
            p.material_index=len(o.data.materials)-(2 if min(p.vertices)<92 else 1)
    return o

def build(alt=False):
    cut('In_Keys_left',1264,[(296,380),(412,496),(564,664),(748,780),
                             (864,928),(1012,1044),(1232,1264)])
    cut('In_EndCaps_left',312,[(108,156)])
    coatings()
    metal=turned_metal('Graphite ferrules',(.057,.063,.073),(.113,.101,.084),.408,.52)
    ring=plain('Blackened surround',(.016,.019,.024),.49,.242,.28,5456)
    gasket=plain('Light trap',(.0054,.0062,.0075),.66,spec=.251)
    ivory=enamel('Smoke moulding' if alt else 'Porcelain moulding',
                 (.198,.222,.234) if alt else (.324,.357,.346))
    center=enamel('Smoked insert' if alt else 'Slate insert',
                  (.041,.049,.056) if alt else (.104,.117,.119))
    black=enamel('Black elastomer',(.0121,.0148,.0171))
    edge=turned_metal('Spun bevel',(.468,.502,.526),(.571,.443,.298),.321,.807)
    alloy=turned_metal('Satin fastener',(.149,.161,.168),(.219,.171,.131),.39,.797)
    part=Part(group,'Legend keys and square pockets')
    for i,u in enumerate((-204,-184.6,-167.8,-151,-134.2,-117.4,-98)):
        top_button(part,local(panel,u,42.68),ring,gasket,metal,ivory,center,alt,i in (0,6))
    keys=part.finish()
    sides=Part(group,'Concentric side buttons')
    def side_place(v):
        return lambda x,y,z:panel(-218.72+.891*x,v+.891*y,z)
    for v in (-12.675,11.975):
        side_button(sides,side_place(v),ring,gasket,metal,edge,black,alt)
    controls=sides.finish()
    screws=Part(group,'Slotted and socket heads')
    large_slot(screws,local(panel,-216.6,44.5,radians(39)),alloy,edge,gasket)
    small_socket(screws,local(panel,-218.72,27.,radians(17)),alloy,edge,gasket)
    heads=screws.finish()
    mount=corner()
    frame=model('In_Frame_left')
    bpy.context.view_layer.update()
    for o in (keys,controls,heads,mount,frame):
        wear_map(o)
    for mat in (mount.data.materials[-1],mount.data.materials[-2],
                frame.material_slots[0].material,frame.material_slots[2].material,ring):
        trace(mat,.72,.623)
    for mat in (ivory,center,black):
        trace(mat,.265)
    for mat in (metal,edge,alloy):
        trace(mat,.57)
