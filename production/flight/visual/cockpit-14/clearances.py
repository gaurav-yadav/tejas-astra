"""Check evaluated contacts in the saved asset at rest and across the canopy sweep."""
from unittest.mock import patch
import bpy
from mathutils import Matrix, Vector

import station
import bonds
from bonds import contacts,require
from station import POWER,forms
import throttle

P=forms.PREFIX


def power_shells(scene,shape):
    """A moving shoe has no static anchor. Start at the shoe casting itself."""
    g=bpy.context.evaluated_depsgraph_get()
    local=scene.objects['TJ • Root'].matrix_world.inverted()
    obj=scene.objects[POWER].evaluated_get(g)
    pieces=dict(bonds.components(obj,shape,local))
    count=len(pieces)
    live=[pieces.pop(POWER+'#0')]
    while pieces and live:
        bounds,surface=live.pop()
        for key,(other,part) in list(pieces.items()):
            if contacts.overlaps(bounds,other) and surface.overlap(part):
                live.append(pieces.pop(key))
    require(not pieces,('Loose parts on the moving throttle',sorted(pieces)))
    return dict(anchors=[POWER+'#0'],parts=[POWER],solid_count=count)


def joined(scene,shapes):
    scene.frame_set(1)
    groups={k:v for k,v in bonds.GROUPS.items()
            if k in ('pan','left','right','tray') or (k=='boot' and P+'Boot' in shapes)}
    groups['port']=([P+'Sidebox_L',P+'ConsoleReturn_L'],[P+'SidePanel_L',P+'AftBank_L'])
    for side in 'LR':
        groups['rail_'+side]=([P+'InnerRail_'+side],[P+'RailInsert_'+side])
    fixed={name:shape for name,shape in shapes.items() if name!=POWER}
    with patch.object(bonds,'GROUPS',groups):
        report=bonds.attached(scene,fixed)
    report['moving']=power_shells(scene,shapes[POWER])
    return report


def neighbors(scene,shapes):
    """Check the local art region for unintended contact with other visible meshes."""
    scene.frame_set(1)
    g=bpy.context.evaluated_depsgraph_get()
    local=scene.objects['TJ • Root'].matrix_world.inverted()
    targets={key:contacts.surface(scene.objects[key].evaluated_get(g),local)
             for key in shapes if key.startswith(P) and key!=P+'Boot'}
    observed={key:[] for key in targets}
    for ref in scene.objects:
        if ref.type!='MESH' or ref.hide_render:
            continue
        obj=ref.evaluated_get(g)
        transform=local@obj.matrix_world
        box=contacts.bounds([transform@Vector(v) for v in obj.bound_box])
        near={k:bvh for k,(bounds,bvh) in targets.items()
              if k!=ref.name and contacts.overlaps(bounds,box)}
        if not near or not obj.data.loop_triangles:
            continue
        other=contacts.surface(obj,local)[1]
        for key,bvh in near.items():
            if other.overlap(bvh):
                observed[key].append(ref.name)
    # The heel pan lands on the tub and runs under the cushion. The back
    # of its bracket meets the display carrier, behind the display face.
    expected={POWER:[]}
    for side in 'LR':
        expected[P+'ToePad_'+side]=[P+'Footwell_'+side]
        expected[P+'Footwell_'+side]=['SM_TJ_Tub','SM_TJ_Cushion',P+'Carrier',P+'ToePad_'+side]
        expected[P+'RailInsert_'+side]=[P+'InnerRail_'+side]
        expected[P+'SidePanel_'+side]=[P+'Sidebox_'+side,P+'ConsoleReturn_'+side]
    expected[P+'AftBank_L']=[P+'Sidebox_L',P+'ConsoleReturn_L']
    expected[P+'AftBank_R']=['SM_TJ_Tub',P+'Sidebox_R']
    result={k:sorted(v) for k,v in observed.items()}
    require(result=={k:sorted(v) for k,v in expected.items()},('Check station contacts',result))
    return result


def canopy(scene,shapes):
    """Check the canopy opening with the throttle at each end of its travel."""
    obj=scene.objects[POWER]
    base=obj.matrix_basis.copy()
    report=contacts.canopy(scene,shapes)
    try:
        obj.matrix_basis=Matrix.Translation((throttle.TRAVEL_MM*.001,0,0))@base
        bpy.context.view_layer.update()
        report['full_throttle']=contacts.canopy(scene,[POWER])
    finally:
        obj.matrix_basis=base
        scene.frame_set(1)
        bpy.context.view_layer.update()
    return report
