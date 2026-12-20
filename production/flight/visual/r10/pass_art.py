"""Use the inspected r09 file and its existing skin, UVs and tab positions."""
import bpy,sys
PARENT='cf01caba75c25fc3f2892f718cc1b1cd06fae0e769b702997231796bf0fff502'
SCOPE='Aft air brakes. Two curved perforated plates above local recesses. Closed default, unkeyed local X for static comparison. Depth, hidden highlights and opening angle are estimates.'
def retire():
    names=['RearMark'+str(i)+str(j)for i in range(2)for j in range(3)]
    names+=['RearMarkTop','SkinBreak2','SkinBreak3','AftSeam0','AftSeam1']
    return {'SM_TJ_'+n+'_'+s for n in names for s in 'LR'}
def apply():
    scene=bpy.context.scene
    assert scene['Mac study']=='mac-visual-r09' and bpy.app.background and scene.frame_current==1
    import plate
    response=plate.build(scene)
    # The actual perforations and the two steps replace the old dark
    # patches, tab outlines and two vertical strokes per side.
    for name in sorted(retire()):
        o=scene.objects[name]
        assert o.parent.name=='TJ • Root' and not o.children and not o.animation_data
        assert o.data.users==1
        bpy.data.objects.remove(o,do_unlink=True)
    note=bpy.data.texts['MAC • Seated review']
    note.from_string(note.as_string()+'\nAIR BRAKE REVIEW   /   Both panels are closed on opening. Select both SM_TJ_AirBrake_L and SM_TJ_AirBrake_R. The local X rotation is the visual opening pose. Enter the same positive X angle on each for a raised view. Leave at 0 degrees to close. No new keys.\n')
    return dict(trial=sys.argv[-1],retired=sorted(retire()),art=response)
