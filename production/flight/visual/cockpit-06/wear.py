"""Daytime handling marks on resin. No change to emission or key geometry."""
import bpy
from hardware import prefix
from surface import Finish, tidy
from finishes import incoming
from daylight import mix, pigments

def scratches(f,scale,angle):
    v=f.node('ShaderNodeVectorRotate','Scuff direction')
    v.rotation_type='X_AXIS'
    f.set(v.inputs['Vector'],f.coords)
    f.set(v.inputs['Angle'],angle)
    n=f.node('ShaderNodeVectorMath','Drawn scratch')
    n.operation='MULTIPLY'
    f.set(n.inputs[0],v.outputs[0])
    n.inputs[1].default_value=(.088,.026,1.)
    line=f.noise(scale,1,.46,n.outputs[0],'Hairline cuts')
    return f.math('MULTIPLY_ADD',line,9.,-6.49,clamp=True)

def apply(subtle=False):
    for label in [*('Window key  /  '+k for k in pigments),'Dark square insert','Grey key edging']:
        f=Finish(existing=bpy.data.materials[prefix+label])
        b=f.bsdf.inputs
        enabled=f.mul(mix(f),f.wear)
        key=label.startswith('Window')
        fleck=f.noise(1650,3,.57,label='Interrupted abrasion')
        rubbing=f.noise(205,3,.61,label='Hand polish')
        if key:
            glyph,touch,dust=f.map('key-moulds.png')
            rim=f.node('ShaderNodeAttribute','Rolled perimeter')
            rim.attribute_name='Opal'
            edge=rim.outputs['Fac']
            enabled=f.mul(enabled,f.ramp(glyph,1.,.045))
        else:
            dust=0.
            edge=.25
            touch=rubbing
        cuts=f.add(scratches(f,4100,.39),f.mul(.75,scratches(f,5400,-.84)))
        nick=f.math('MULTIPLY_ADD',fleck,5.6,-3.61,clamp=True)
        chips=f.mul(edge,nick,.68)
        local=f.noise(92,2.3,.57,label='Unequal handling')
        intensity=f.math('MULTIPLY_ADD',local,2.65,-.617,clamp=True)
        marks=f.add(f.mul(cuts,.625,intensity),chips,f.mul(dust,1.23))
        if subtle:
            # Leave quiet patches. Only isolated surfaces catch a bright scratch.
            islands=f.math('MULTIPLY_ADD',local,5.4,-2.32,clamp=True)
            exposure=f.ramp(islands,.135,.695)
            marks=f.mul(marks,exposure)
        color=incoming(b['Base Color'])
        polish=f.mul(touch,f.ramp(rubbing,.23,1.28))
        faded=f.lerp(f.mul(polish,.112),color,(.19,.169,.143))
        scratched=f.lerp(marks,faded,(.41,.388,.339))
        f.set(b['Base Color'],f.lerp(enabled,color,scratched))
        rough=incoming(b['Roughness'])
        worn=f.math('MAXIMUM',.145,f.add(rough,f.mul(polish,-.21),f.mul(marks,.25)))
        f.set(b['Roughness'],f.add(rough,f.mul(enabled,f.add(worn,f.mul(rough,-1.)))))
        f.set(b['Normal'],f.relief(f.mul(enabled,marks,-1.),.38,.000042,incoming(b['Normal'])))
        tidy(f.tree,f.out)
