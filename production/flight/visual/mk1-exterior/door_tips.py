"""V60. Adjust only the four raised, moving forms on the numbered doors.

Game artwork matched to the 14:16 roll. Re-seat on the door surface in
the closed pose. Preserve the UVs so both the relief and the new dark
return follow the motion. Nothing is added to the main bay.
"""
import bpy
from mathutils import Vector
from cutline import get
from door_profile import skin_z
from wing_satin import replace


def align(part,door,sg,root):
    m=part.data
    assert len(m.vertices)==756 and m.users==1 and len(m.uv_layers)==2
    xf=root@part.matrix_world
    back=xf.inverted()
    assert (root@door.matrix_world).translation.length<1.e-4
    z=skin_z(door)
    peaks=[]
    for outer in (0,1):
        lifted=[]
        for j in range(21):
            row=m.vertices[378*outer+j*18:378*outer+(j+1)*18]
            station=[]
            centre=sum((xf@v.co).x for v in row)/len(row)
            # Ease out the old diagonal skew at the rounded tips.
            end=max(0.,1.-min(j,20-j)/6.)
            skew=.78*(end*end*(3.-2.*end))
            for vert in row:
                p=xf@vert.co
                x,y=p.x,p.y
                relief=z(x,y)-p.z
                x+=(centre-x)*skew
                if outer:
                    x=-.849+.975*(x+.849)
                    y-=sg*.039
                    if relief>0:relief*=1.083
                else:
                    x+=.054+.008*j/20.
                    y=sg*.404+(y-sg*.404)*(.862+.097*j/20.)
                    if relief>0:relief*=1.047
                surface=z(x,y)
                vert.co=back@Vector((x,y,surface-relief))
                station.append(relief)
            assert min(station)<0 and max(station)>0
            lifted.extend(station)
        peaks.append((min(lifted),max(lifted)))
    m.update()
    assert not m.validate()
    return peaks


def apply():
    s=bpy.context.scene
    assert bpy.app.background and s.frame_current==1
    s.frame_set(337)
    bpy.context.view_layer.update()
    inv=get('Body').parent.matrix_world.inverted()
    report={}
    for side,sg in [('L',1),('R',-1)]:
        part=get('V05_DoorFairing_'+side)
        door=get('MainDoor_'+side)
        assert part.parent==door
        report[side]=align(part,door,sg,inv)
    # The parent relief image contains four obsolete diagonal footprints.
    # Its green field still limits the ink. Heights should come only from
    # the selected marking, never the former red-channel silhouettes.
    mat=door.material_slots[0].material
    assert mat.users==2 and mat.name=='M_TJ_V2Lower_DoorDigits'
    g=mat.node_tree
    mask=g.nodes['Mix (Legacy).001'].inputs[0].links[0].from_socket
    assert mask.node==g.nodes['Math']
    bump=g.nodes['V05 Cover Relief Bump']
    assert bump.inputs['Height'].links[0].from_node==g.nodes['Separate Color']
    g.links.new(mask,bump.inputs['Height'])
    bump.inputs['Strength'].default_value=.244
    bump.inputs['Distance'].default_value=.00051
    report['base']=mat.name
    report['feet']=replace('TJ • V2 • Lower covers','keel.png','V60-feet.png',
                           ['MainDoor_L','MainLeaf_L'])
    report['ink']=replace('TJ • V12 • Closed belly','V12-web.png','V60-tips.png',
                          ['V1_CentreSkin','V05_DoorFairing_L','V05_DoorFairing_R'])
    report['limits']='Short visible dark returns and relief. Fitted by eye. Depth, hidden contour and hardware unverified.'
    s.frame_set(1)
    bpy.context.view_layer.update()
    return report
