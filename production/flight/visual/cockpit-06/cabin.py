"""Materials for existing cabin surfaces on the copy only."""
import bpy
from surface import Finish, tidy
from finishes import stretch, incoming

classes={
    'woven':'Belt Web WebEdge SideHem Piping Linen DeepCloth',
    'rubber':'DarkRubber Rubber RubberLip Gaiter Seal RearCable',
    'grip':'Bakelite GraphiteCap Hide',
    'alloy':'Aluminium Spun SeatMetal Lock Gunmetal DeckPin',
    'paint':'Panel Ash Graphite Bezel BlueIron BlueBlack Oxide Edge GreyBlue Hood Inset Floor Black DeckRecess',
    'resin':'DustBlue Key BrickKey GreyKey Honey Red Teal Tag Pearl Marker Amber'
}

def decorate(m,kind):
    f=Finish(existing=m)
    b=f.bsdf.inputs
    color=incoming(b['Base Color'])
    patina=f.noise(58,3.5,.65,label='Broad contact polish')
    variation=f.noise(580,2.4,.57,label='Broken sheen')
    grain=f.noise(4720,1.9,.6,label='Micro finish')
    normal=incoming(b['Normal']) if b['Normal'].is_linked else None
    if kind!='woven':
        # A very small radius breaks hard highlights on low-poly shoulders.
        edge=f.node('ShaderNodeBevel','Soft tooling edge')
        edge.samples=6
        f.set(edge.inputs['Radius'],.00064 if kind in ('grip','rubber') else .00032)
        if normal is not None:
            f.set(edge.inputs['Normal'],normal)
        normal=edge.outputs['Normal']
    if kind=='alloy':
        signal=f.noise(5000,2.3,.57,stretch(f,(.07,.42,1.)),'Brushing')
        shade=f.ramp(signal,.83,1.18)
        rough=f.add(f.ramp(signal,.175,.404),f.mul(.067,patina))
        metal=.84
        relief=(signal,.13,.000018)
        f.set(b['Anisotropic'],.28)
    elif kind=='woven':
        # Keep the original woven detail. Two scales of irregular fibre
        # highlights avoid beating against the existing thread pattern.
        nap=f.noise(3150,2.2,.56,stretch(f,(1.,.88,.26)),'Fibre direction')
        rib=f.add(f.mul(.75,nap),f.mul(.25,variation))
        shade=f.ramp(rib,.935,1.064)
        rough=f.ramp(grain,.66,.92)
        relief=(rib,.15,.000044)
        f.set(b['Sheen Weight'],.19)
        metal=0.
    elif kind in ('grip','rubber'):
        grip=kind=='grip'
        pattern=f.noise(2050 if grip else 3600,2.8,.6,label='Pressed grain')
        shade=f.mul(f.ramp(pattern,.77,1.28),f.ramp(patina,.91,1.04))
        rough=f.add(f.ramp(patina,.56 if grip else .78,.29 if grip else .51),f.ramp(pattern,-.056,.071))
        relief=(pattern,.49 if grip else .26,.000089 if grip else .000052)
        metal=0.
        f.set(b['Specular IOR Level'],.34 if grip else .29)
    else:
        paint=kind=='paint'
        shade=f.mul(f.ramp(grain,.83,1.15),f.ramp(patina,.942,1.08))
        rough=f.add(f.ramp(variation,.418 if paint else .316,.588 if paint else .453),f.ramp(patina,-.062,.079))
        relief=(grain,.28 if paint else .17,.000046 if paint else .000024)
        metal=0.
    f.set(b['Base Color'],f.lerp(1.,color,shade,'MULTIPLY'))
    if not b['Metallic'].is_linked:
        f.set(b['Metallic'],metal)
    f.set(b['Roughness'],f.add(f.mul(.39,incoming(b['Roughness'])),f.mul(.61,rough)))
    f.set(b['Normal'],f.relief(*relief,normal=normal))
    tidy(f.tree,f.out)

def apply():
    groups={'M_TJ_Study_'+name:kind for kind,names in classes.items() for name in names.split()}
    # Use the resolved slot on the object. Many meshes have older defaults.
    for version,names in {
        'V03':'Graphite Panel Edge Bezel Gunmetal Oxide Spun Hood Seal GreyBlue Aluminium Key Ash Floor BlueIron Hide SeatMetal Lock Belt DeepCloth Web',
        'V05':'Belt WebEdge BuckleSeatMetal BuckleLock BuckleSpun',
        'V17':'BlueIron Gunmetal Spun Web BuckleLock BuckleSpun'
    }.items():
        for name in names.split():
            groups['M_TJ_'+version+'_'+name]=groups['M_TJ_Study_'+name.removeprefix('Buckle')]
    groups.update(M_TJ_V03_ThrottleRubber='rubber',M_TJ_V02_Handhold='grip',
                  M_TJ_V01_SillRubber='rubber',M_TJ_V03_RubberStops='rubber')
    cache={}
    for obj in bpy.context.scene.objects:
        if not obj.name.startswith('SM_TJ_In_'):continue
        for slot in obj.material_slots:
            old=slot.material
            if not old or old.name not in groups:continue
            if old not in cache:
                assert not old.node_tree.animation_data,old.name
                m=old.copy()
                m.name='C06 • '+old.name.removeprefix('M_TJ_')
                decorate(m,groups[old.name])
                cache[old]=m
            slot.link='OBJECT'
            slot.material=cache[old]
    print('CABIN',len(cache),flush=True)
