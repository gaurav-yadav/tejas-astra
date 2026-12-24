"""V14 appearance study for the short returns behind the marked nose doors.

The clear diagonal in AW 00:30 and f01134 contradicts the horizontal
overhang of the old artwork. The two narrow returns were introduced in
r28 to give the folded underside continuity. Keep their closed faces and
the original two actions. Reorient just the axes of those art returns to
place the open faces behind the edge. Hidden motion remains illustrative.
"""
from mathutils import Matrix,Vector
import bpy
from cutline import get, clamp

def pivot(side):
    sign=1 if side=='L' else -1
    obj=get('FrontReturn_'+side)
    driver=obj.parent
    root=bpy.context.scene.objects['TJ • Root']
    assert driver.name=='CTRL_TJ_FrontReturn_'+side and driver.parent==root
    assert driver.animation_data.action==get('FrontDoor_'+side).parent.animation_data.action
    rest=root.matrix_world.inverted()@driver.matrix_world
    assert rest.to_quaternion().angle<.00001
    original=rest.translation.copy()
    assert (original-Vector((2.4055,sign*.101,1.4045967))).length<.00001
    old=root.matrix_world.inverted()@obj.matrix_world
    assert old.translation.length<.000001
    # Proper half turn about local Y. The second transform cancels
    # this change of basis exactly for the visible, closed art.
    T=Matrix.Translation
    Q=Matrix.Diagonal((-1.,1.,-1.,1.))
    new=Vector((original.x,.088*sign,1.4068))
    pre=T(new)@Q@T(-original)
    driver.matrix_parent_inverse=pre@driver.matrix_parent_inverse
    obj.matrix_parent_inverse=Q@T(-new)@rest@obj.matrix_parent_inverse
    bpy.context.view_layer.update()
    check=root.matrix_world.inverted()@obj.matrix_world
    assert max(abs(check[i][j]-old[i][j]) for i in range(4) for j in range(4))<.000001
    driver['art_note']='Short moving edge inferred for appearance only. Original action on a revised inward axis.'
    # Shorten the concealed flange to keep it out of the shoulder.
    mesh=obj.data
    for i,v in enumerate(mesh.vertices):
        p=v.co
        u=abs(p.y)
        if i>=345:
            q=mesh.vertices[i-345].co
            p.z=q.z+.0064-.0032*clamp((u-.06)/.038)
        if i%23==0:
            p.x+=.0048
            p.z+=.000163
    mesh.update()
    return dict(pivot=list(new),action=driver.animation_data.action.name)

def fit_door(side):
    """Raise the lowered edge into the lip. Preserve every stowed part."""
    sign=1 if side=='L' else -1
    driver=get('FrontDoor_'+side).parent
    root=bpy.context.scene.objects['TJ • Root']
    assert driver.name=='CTRL_TJ_FrontDoor_'+side and driver.parent==root
    basis=root.matrix_world.inverted()@driver.matrix_world
    assert basis.to_quaternion().angle<.00001
    delta=Vector((0,-sign*.0066,.0033))
    initial={o:o.matrix_world.copy() for o in driver.children_recursive}
    driver.matrix_parent_inverse=Matrix.Translation(delta)@driver.matrix_parent_inverse
    for obj in driver.children:
        obj.matrix_parent_inverse=Matrix.Translation(-delta)@obj.matrix_parent_inverse
    bpy.context.view_layer.update()
    for obj,mat in initial.items():
        assert max(abs(mat[i][j]-obj.matrix_world[i][j]) for i in range(4) for j in range(4))<1e-6
    return list(delta)

def apply():
    s=bpy.context.scene
    assert bpy.app.background and s.frame_current==1
    s.frame_set(337)
    record={side:pivot(side) for side in 'LR'}
    record['lift']={side:fit_door(side) for side in 'LR'}
    # This unmarked block behind the visible leg passed through
    # the lifted returns for a few frames. Trim its hidden side faces.
    cowl=get('FrontCowl').data
    assert len(cowl.vertices)==8 and cowl.users==1
    for v in cowl.vertices:
        assert abs(abs(v.co.y)-.087)<1e-6
        v.co.y*=.0695/.087
    cowl.update()
    s.frame_set(1)
    return record
