"""Visual 04. Painted control faces, wing words, fin accents, forebody and intake."""
PARENT='eb49712046d852492e5457c4184c2d1ddf78f4d854dfcdc88741ea3a98b0c220'
SCOPE='Photo-based legends and display surrounds, directional upper-wing type, fin strips and warnings. Static art. The fictional LA-5097 and both 97s remain.'
def apply():
    import bpy
    import controls,exterior,paint_layers
    assert bpy.context.scene['Mac study']=='mac-visual-r03'
    result=dict(exterior=exterior.apply(),cockpit=controls.apply(),
            gear='Matched 97 to LA-5097 on both lower covers. Existing digits, seven recesses and fasteners retained.',
            proof=paint_layers.proof)
    return result
