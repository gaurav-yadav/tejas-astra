"""V14 · The dark insert just aft of the front leg, both profiles.

The apparent drop is similar to the marked panel in f01134, V07 and
the AFP Yelahanka view. The backlit tank overlap and shadow differ.
The tip and thickness are proportional game-art choices only.
"""
import bpy
from cutline import get
from underlay import lower_skin
from chin_plate import _uv

def apply():
    s=bpy.context.scene
    assert bpy.app.background and s.frame_current==1
    plate=get('V2_ChinPlate')
    mesh=plate.data
    assert plate.parent==get('Body').parent and mesh.users==1
    blade=mesh.materials[3]
    assert blade.name=='M_TJ_V2_ChinBlade' and blade.users==1
    faces=[p for p in mesh.polygons if p.material_index==3]
    ids=sorted({i for p in faces for i in p.vertices})
    assert ids==list(range(234,254))
    # Keep the blade in the original fixed insert. Follow its lower
    # height at the attachment. Square the outer silhouette slightly
    # and keep a soft bevel at the distal corners.
    skin=lower_skin('Body')
    for i,(aft,fore,half,depth) in enumerate((
          (1.727,1.935,.010,.003), (1.728,1.934,.009,.010),
          (1.731,1.931,.007,.018), (1.746,1.911,.0042,.236),
          (1.751,1.906,.0030,.240))):
        for j,(x,y) in enumerate(((aft,half),(fore,half),(fore,-half),(aft,-half))):
            z=skin(x,y)-depth
            if i>=3:z=1.3812-depth
            mesh.vertices[ids[4*i+j]].co=(x,y,z)
    mesh.update()
    assert len(mesh.uv_layers)==1 and mesh.uv_layers.active.name=='UV_Chin'
    mesh.uv_layers.remove(mesh.uv_layers.active)
    _uv(mesh)
    # Preserve a dark cool face with a broader grazing response.
    b=blade.node_tree.nodes['Principled BSDF'].inputs
    b['Base Color'].default_value=blade.diffuse_color=(.038,.046,.055,1.)
    b['Roughness'].default_value=blade.roughness=.574
    b['Metallic'].default_value=blade.metallic=.12
    return dict(part=plate.name,vertices=len(ids),
                limits=['tank overlap','shadow','source serial and viewing angle uncertain'])
