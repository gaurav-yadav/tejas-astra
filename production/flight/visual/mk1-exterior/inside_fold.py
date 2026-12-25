"""V72 • Refine the interior of both raised airbrakes on the V71 copy.

The widths are art choices in the plate's local coordinates. Preserve the
existing contact points of the small heads and the roots of the ridges.
All eight slots, plate outlines, parents and actions remain untouched.
"""
import bpy
from mathutils import Vector
from cutline import get
from coating import texture, seat_rows
from plate_paint import WIDTH, HEIGHT, position
from weather import grain


def ribs(obj):
    g=obj.data
    assert g.users==1 and len(g.vertices)==592
    v=g.vertices
    for start in (176,432,512):
        for j in range(10):
            row=v[start+8*j:start+8*j+8]
            centre=(row[0].co+row[1].co)*.5
            axis=(row[1].co-row[0].co).normalized()
            # Keep the outer rim thin. Broaden the paired bands towards
            # the inner end and soften the roll into the end of each band.
            factor=(1.388 if start==512 else
                    (1.92,2.26,2.46,2.46,2.48,2.48,2.41,2.41,2.11,1.88)[j])
            for i,p in enumerate(row):
                distance=(p.co-centre).dot(axis)
                p.co+=axis*distance*(factor-1.)
    g.update()
    assert not g.validate()


def project(o):
    side=o.name[-1]
    def chart(f,points):
        if f.material_index!=1:return [(.02,.5)]*len(points)
        uv=[(a/WIDTH,1.-b/HEIGHT) for a,b in (position(side,p) for p in points)]
        assert all(0.<u<1. and 0.<v<1. for u,v in uv)
        return uv
    return chart


def apply():
    skin=[get('AirBrake_'+s) for s in 'LR']
    for o in skin:
        assert len(o.data.vertices)==684 and o.data.users==1
        assert o.material_slots[1].material.name=='M_TJ_Study_BrakeInner'
    img=texture('TJ • V72 • Plate interior','V72-inside.png')
    change=seat_rows(skin,'V72Inside',img,project,predicate=lambda ob,i:i==1,
                     contrast=.984,rough=.77,relief=.0038,strength=.535)
    assert len(change['added'])==1
    foot=bpy.data.materials['M_TJ_Study_BrakeInner'].copy()
    foot.name='M_TJ_V72_CoolEnd'
    assert foot.name=='M_TJ_V72_CoolEnd'
    for side in 'LR':
        ribs(get('V5_BrakePlate_'+side))
        block=get('AirBrakeReturn_'+side)
        assert block.data.users==1 and len(block.data.vertices)==116
        assert block.data.materials[2].name=='M_TJ_Study_BrakeInner'
        block.data.materials[2]=foot
    # Keep the V5 well palette unchanged. Only the two moving bands
    # use this paint. The adjacent short metal pad gets a paler face.
    for mat,col,rough,metal in [
          (bpy.data.materials['M_TJ_V5_BrakeFold'],(.166,.208,.225),.425,.282),
          (foot,(.456,.514,.529),.457,.182)]:
        assert mat.users==2
        mat.diffuse_color=(*col,1.)
        mat.roughness=rough
        mat.metallic=metal
        bs=mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=mat.diffuse_color
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        grain(mat,.158,.097,127.,.000164)
    change['end']=foot.name
    return change
