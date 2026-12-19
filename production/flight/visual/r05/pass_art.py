"""Visual 05. Separate height, fabric and shallow material relief."""
PARENT='1b186135099876708b4b5220feaf7a237e649972f5c8bc946ef664f00a061c82'
SCOPE='Looser seat straps with a woven surface, darker control boot, rounded details on the existing main covers and local airframe seams. Geometry and texture decisions are visual estimates.'
def apply():
    import bpy
    import drape,textiles,gaiter,gear_relief,skin_relief,cover_shape
    assert bpy.context.scene['Mac study']=='mac-visual-r04'
    jet=skin_relief.apply()
    gear=gear_relief.apply()
    assert not gear['held'] and len(gear['changed'])==2,gear
    raised=cover_shape.apply()
    forms=drape.apply()
    grain=textiles.apply()
    return dict(airframe=jet,gear=gear,cover=raised,webbing=forms,grain=grain,boot=gaiter.apply())
