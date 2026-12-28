"""Day-only handling polish and tool marks on the existing H01 fittings."""
import bpy
from hardware import prefix
from surface import Finish, tidy
from finishes import incoming
from daylight import mix
from wear import scratches

families={
    'grip':('Vermilion index','Black flutes','Blue-grey fluting','Matt rotary crown'),
    'head':('Panel screws','Satin fastener','Strip screw','Strip screw edge'),
    'ring':('Bushing','Warm mounting ring','Bright edge','Spun bevel'),
    'recess':('Panel screw slot','Black oxide recess'),
}

def turning(f,radius):
    # Detect real convex shoulders and slot lips at render time. Restrict
    # polish to portions of those edges rather than whitening every outline.
    bevel=f.node('ShaderNodeBevel','Detect tool edge')
    bevel.samples=6
    f.set(bevel.inputs['Radius'],radius)
    geo=f.node('ShaderNodeNewGeometry','Unperturbed surface')
    diff=f.node('ShaderNodeVectorMath','Distance from the flat face')
    diff.operation='DISTANCE'
    f.set(diff.inputs[0],geo.outputs['Normal'])
    f.set(diff.inputs[1],bevel.outputs[0])
    return f.math('MULTIPLY_ADD',diff.outputs['Value'],3.4,-.098,clamp=True)

def change(m,kind):
    f=Finish(existing=m)
    b=f.bsdf.inputs
    day=f.mul(mix(f),f.wear)
    base=incoming(b['Base Color'])
    rough=incoming(b['Roughness'])
    normal=incoming(b['Normal']) if b['Normal'].is_linked else None
    press=f.noise(137.,3.6,.61,label='Contact patch')
    grain=f.noise(1485,2.8,.655,label='Interrupted edge')
    rub=f.math('MULTIPLY_ADD',press,3.6,-1.44,clamp=True)
    crest=turning(f,.00029 if kind=='grip' else .000132)
    high=f.mul(crest,f.ramp(grain,.1,1.1),f.ramp(rub,.33,1.))
    if kind=='recess':
        tint=f.lerp(f.mul(.57,high),base,(.143,.132,.122))
        dr=f.add(f.mul(.092,grain),f.mul(-.154,high))
        marks=f.mul(grain,.18)
    else:
        lines=f.add(scratches(f,5700,-.43),f.mul(.81,scratches(f,6510,1.07)))
        cuts=f.mul(lines,f.ramp(grain,.085,.93),f.ramp(rub,.24,.85))
        if kind=='grip':
            # Polymer stays pigmented on wear. No steel under a plastic flute.
            warm=m.name.endswith('Vermilion index')
            pale=(.46,.131,.063) if warm else (.131,.133,.135)
            polish=f.mul(rub,f.ramp(grain,.53,1.))
            satin=f.lerp(1.,base,f.ramp(polish,1.012,.818),'MULTIPLY')
            tint=f.lerp(f.add(f.mul(.61,high),f.mul(.45,cuts)),satin,pale)
            dr=f.add(f.mul(-.147,polish),f.mul(-.062,high),f.mul(.138,cuts))
            marks=f.mul(cuts,-.54)
        else:
            rim=kind=='ring'
            brush=f.lerp(1.,base,f.ramp(grain,.765,1.198),'MULTIPLY')
            tint=f.lerp(f.add(f.mul(.67 if rim else .83,high),f.mul(.53,cuts)),
                        brush,(.512,.469,.398) if rim else (.613,.601,.568))
            dr=f.add(f.mul(-.112,rub),f.mul(-.063,high),f.mul(.188,cuts))
            marks=f.mul(cuts,-.76)
    f.set(b['Base Color'],f.lerp(day,base,tint))
    adjusted=f.math('MAXIMUM',.139,f.add(rough,dr))
    f.set(b['Roughness'],f.add(rough,f.mul(day,f.add(adjusted,f.mul(rough,-1.)))))
    f.set(b['Normal'],f.relief(f.mul(day,marks),.195,.000024,normal))
    tidy(f.tree,f.out)

def apply():
    for kind,names in families.items():
        for label in names:
            mat=bpy.data.materials[prefix+label]
            users=[o.name for o in bpy.context.scene.objects if any(s.material==mat for s in o.material_slots)]
            assert users and all(n.startswith((prefix,'SM_TJ_In_')) for n in users),(label,users)
            change(mat,kind)
