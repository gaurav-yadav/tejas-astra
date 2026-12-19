"""Visual finish of the current saved r05 branch. No change to original pictures or controls."""
PARENT='47ef95be50ddaf5267802f4a1eaeabfdb9bd568a77ad72f982683bd87e3346ff'
SCOPE='Restrained rear staining, metal reflectance, tyre and hand-contact finish, short hatch outlines and softer marks on both aft panels. Test reflections over existing static display cards. Visual estimates only.'
def apply():
    import bpy,handling,gear_wear,alloy,patina,tab_outline
    assert bpy.context.scene['Mac study']=='mac-visual-r05' and alloy.PARENT==PARENT
    gear=gear_wear.apply()
    assert not gear['held'] and len(gear['changed'])==4,gear
    return dict(gear=gear,alloy=alloy.apply(),handling=handling.apply(),glass=handling.glass(.145),
                patina=patina.apply(),outlines=tab_outline.apply())
