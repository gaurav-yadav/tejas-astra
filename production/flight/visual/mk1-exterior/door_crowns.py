"""V79 · Feather the four pressings under the two numbered covers.

The 14:16 roll suggests a short, dim tail, a brighter crown and a
smaller tip ahead of the dark curve. All distances are model choices.
Map the previous relief to the current door triangles with the gear up.
"""
import bpy
from mathutils import Vector
from cutline import get
from door_profile import skin_z


def ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def reshape(item, door, root):
    mesh=item.data
    assert item.parent==door and mesh.users==1 and len(mesh.vertices)==756
    assert len(mesh.uv_layers)==2 and not mesh.has_custom_normals
    xf=root@item.matrix_world
    back=xf.inverted()
    assert (root@door.matrix_world).translation.length<1.e-4
    skin=skin_z(door)
    report=[]
    for outer in (0,1):
        shift=.014 if outer else .028
        distance=[]
        for j in range(21):
            offset=378*outer+j*18
            ring=mesh.vertices[offset:offset+18]
            points=[xf@v.co for v in ring]
            centre=sum(points,Vector())/len(points)
            tail=1.-ease((j-1.)/10.)
            toe=ease((j-14.4)/5.3)
            # Soften the aft end of the reflection. Keep the brightest
            # region close to the existing curved paint break.
            span=1.-(.214 if outer else .231)*tail-.398*toe
            height=1.-(.373 if outer else .452)*tail-.33*toe
            local=[]
            for v,p in zip(ring,points):
                d=skin(p.x,p.y)-p.z
                x=p.x+shift*(1.-ease((j-2.)/12.))
                y=centre.y+(p.y-centre.y)*span
                if d>0.:d*=height
                v.co=back@Vector((x,y,skin(x,y)-d))
                local.append(d)
                distance.append(x)
            assert min(local)<0.<max(local)
        report.append([min(distance),max(distance)])
    mesh.update()
    assert not mesh.validate()
    return report


def apply():
    scene=bpy.context.scene
    assert bpy.app.background and scene.frame_current==1
    scene.frame_set(337)
    bpy.context.view_layer.update()
    inv=get('Body').parent.matrix_world.inverted()
    result={side:reshape(get('V05_DoorFairing_'+side),get('MainDoor_'+side),inv)
            for side in 'LR'}
    scene.frame_set(1)
    bpy.context.view_layer.update()
    return result
