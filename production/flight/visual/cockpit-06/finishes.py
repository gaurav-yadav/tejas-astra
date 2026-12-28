"""Original cockpit finish layers. Dimensions and optical properties are art choices."""
import bpy
from hardware import prefix, model
from surface import Finish, tidy

def incoming(socket):
    if socket.is_linked:
        return socket.links[0].from_socket
    return socket.default_value if socket.type=='VALUE' else tuple(socket.default_value)

def stretch(f,scale):
    n=f.node('ShaderNodeVectorMath','Directional finish')
    n.operation='MULTIPLY'
    f.set(n.inputs[0],f.coords)
    n.inputs[1].default_value=scale
    return n.outputs[0]

def coat(mat,kind):
    f=Finish(existing=mat)
    b=f.bsdf.inputs
    rough=incoming(b['Roughness'])
    color=incoming(b['Base Color'])
    normal=incoming(b['Normal']) if b['Normal'].is_linked else None
    if kind=='glass':
        # Preserve the active image source, UV transform and illumination.
        swipe=f.noise(37,3.5,.54,stretch(f,(1.4,.55,2.8)),'Cleaning streaks')
        f.set(b['Roughness'],f.add(.038,f.mul(.34,rough),f.mul(.048,swipe)))
        f.set(b['Specular IOR Level'],.226)
        f.set(b['Coat Weight'],.038)
        f.set(b['Coat Roughness'],.087)
    else:
        fleck=f.noise(3200,2.35,.62,label='Finish grain')
        patch=f.noise(188,3.1,.57,label='Contact variation')
        if kind=='metal':
            cut=f.noise(5800,2.1,.59,stretch(f,(1,.081,1)),'Machined surface')
            rough=f.add(f.mul(.72,rough),f.ramp(cut,-.052,.194))
            color=f.lerp(1.,color,f.ramp(cut,.62,1.7),'MULTIPLY')
            normal=f.relief(cut,.31,.000027,normal)
            f.set(b['Anisotropic'],.31)
        elif kind=='key':
            rim=f.node('ShaderNodeAttribute','Rounded key perimeter')
            rim.attribute_name='Opal'
            face=f.ramp(rim.outputs['Fac'],1.,.28)
            # Slightly lower reflectance on the radius, a worn satin crown.
            micro=f.noise(5441,2.7,.59,label='Moulded resin')
            tint=f.mul(f.ramp(fleck,.44,1.345),f.ramp(patch,.84,1.17),f.ramp(face,.41,1.))
            color=f.lerp(1.,color,tint,'MULTIPLY')
            rough=f.add(f.mul(.71,rough),f.ramp(micro,.048,.275),f.ramp(face,.091,-.032))
            normal=f.relief(micro,.32,.000037,normal)
            f.set(b['Coat Weight'],.066)
            f.set(b['Specular IOR Level'],.37)
        elif kind=='rubber':
            color=f.lerp(1.,color,f.ramp(fleck,.58,1.23),'MULTIPLY')
            rough=f.add(.277,f.mul(.55,rough),f.mul(.135,fleck))
            normal=f.relief(fleck,.46,.000052,normal)
            f.set(b['Specular IOR Level'],.29)
        else:
            # Powder-coated parts retain the existing engraved marks.
            mottling=f.mul(f.ramp(fleck,.47,1.62),f.ramp(patch,.79,1.22))
            color=f.lerp(1.,color,mottling,'MULTIPLY')
            rough=f.add(f.mul(rough,.8),f.ramp(fleck,-.033,.214),f.ramp(patch,-.068,.079))
            normal=f.relief(fleck,.49,.000053,normal)
            if kind=='plate':
                color=f.lerp(1.,color,(.72,.735,.755),'MULTIPLY')
        f.set(b['Base Color'],color)
        f.set(b['Roughness'],f.math('MAXIMUM',.08,rough,clamp=True))
        if normal is not None:f.set(b['Normal'],normal)
    tidy(f.tree,f.out)

def apply(revision):
    assert revision=='r1'
    families={
        'metal':['Panel screws','Panel screw slot','Bushing','Warm mounting ring','Bright edge',
                 'Spun bevel','Satin fastener','Strip screw','Strip screw edge'],
        'rubber':['Black flutes','Window seal','Captive elastomer','Flange seal','Black elastomer','Strip gasket'],
        'paint':['Button apron','Instrument casting','Display trim  /  wide','Display trim  /  narrow',
                 'Blackened surround','Black cover','Strip casting','Grey key edging','Blue-grey fluting',
                 'Matt rotary crown','CON insert','Dark square insert','Ferrule  /  black'],
        'plate':['Black lightplate'],
        'key':['Window key  /  '+k for k in ('Wine','Slate blue','Smoke green','Slate')],
        'glass':['Zone Display  /  optical cover']
    }
    jobs={bpy.data.materials[prefix+name]:kind for kind,names in families.items() for name in names}
    for part in ('left','centre','right'):
        jobs[model('In_Display_'+part).material_slots[0].material]='glass'
    for mat,kind in jobs.items():coat(mat,kind)
    print('C06 material count',len(jobs),flush=True)
