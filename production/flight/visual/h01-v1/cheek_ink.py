"""Restore the short right cheek accents supported by 0276 and 0841.
The fictional airframe takes its sizes from the opposite-side marks in 0046.
"""
import bpy,bmesh
from marks import Print

def apply():
    s=bpy.context.scene
    p=Print(s.objects['SM_TJ_Body'],-1)
    p.stroke([(4.154,1.625),(4.145,1.677),(4.196,1.677),(4.205,1.625)],.0095,1)
    p.stroke([(4.52,1.916),(4.505,1.919),(4.486,1.912),(4.474,1.914)],.007,1)
    m=s.objects['SM_TJ_V1_Service_R'].data
    if m.materials.find('M_TJ_V1_CheekTick')==-1:m.materials.append(bpy.data.materials['M_TJ_V1_CheekTick'])
    bm=bmesh.new()
    try:
        bm.from_mesh(m)
        uv=bm.loops.layers.uv['UV_Base']
        verts=[bm.verts.new(v) for v in p.xyz]
        for idx in p.faces:
            f=bm.faces.new([verts[i] for i in idx])
            f.material_index=m.materials.find('M_TJ_V1_CheekTick')
            f.smooth=True
            for loop in f.loops:
                x,y,z=loop.vert.co
                loop[uv].uv=((x+6.6)/13.2,z/4.6)
        bm.to_mesh(m)
        m.update()
    finally:
        bm.free()
    red=bpy.data.materials['M_TJ_V1_WarningRed']
    red.diffuse_color=(.382,.028,.061,1)
    red.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=red.diffuse_color
    return dict(count=2,refs=['0276','0841','0046'],note='Right cheek on fictional LA-5097. Less saturated red for both shoulders and tail diamonds.')
