"""V77 · Read the pale border and small, darker centres on the fin inserts.

The V6 fairings already carry both rows of points and a dark aft opening.
Use the existing seat material for each flat centre. The slender rolled
edge around each point still catches light. Keep the moving reflection
on the rounded shell and the directional grain on all three parts.
"""
import bpy
from cutline import get


def colour(label,rgb,roughness,metal,contrast):
    paint=bpy.data.materials['M_TJ_V29Insert_V6_Scoop_'+label]
    graph=paint.node_tree.nodes
    base=graph['V29Insert · Coating and wear']
    finish=graph['V29Insert · Finish variation']
    bs=graph['Principled BSDF'].inputs
    assert not (base.inputs[1].is_linked or finish.inputs[0].is_linked)
    assert paint.users=={'Flange':2,'Shell':4,'Seat':6}[label]
    assert bs['Base Color'].links[0].from_node==base
    assert bs['Roughness'].links[0].from_node==finish
    paint.diffuse_color=base.inputs[1].default_value=(*rgb,1.)
    paint.roughness=finish.inputs[0].default_value=roughness
    paint.metallic=bs['Metallic'].default_value=metal
    base.inputs[0].default_value=contrast
    return paint.name


def faces(side):
    o=get('AftLip_'+side)
    g=o.data
    assert g.users==1 and len(g.vertices)==416 and len(g.polygons)==512
    assert [k.name.rsplit('_',1)[1] for k in g.materials]==['Seat','Shell']
    changed=[]
    for p in g.polygons:
        if not any(i%26==25 for i in p.vertices):continue
        assert p.material_index==1 and len(p.vertices)==3
        p.material_index=0
        changed.append(p.index)
    assert changed==[32*i+j for i in range(16) for j in range(24,32)]
    g.update()
    return len(changed)


def follow(side):
    from scoops import Surface
    from mathutils import Vector
    sign=1 if side=='L' else -1
    surface=Surface([get('FinBase')])
    panel=get('AftInset_'+side).data
    heads=get('AftLip_'+side).data
    assert panel.users==heads.users==1 and len(panel.vertices)==167
    assert not (panel.has_custom_normals or heads.has_custom_normals)

    def move(p,gap):
        y=sign*(surface.side(p.x,p.z,sign)+gap)
        changed=abs(y-p.y)
        p.y=y
        return changed

    # The turned front corner fell below the later V28 surface. Place
    # each existing edge ring on the current base, including its small
    # bevel. Keep the buried return and the rounded metal cover intact.
    profile=(.0018,.0031,.0036,.0036,.0036,.0036,.0036,.0036,.0036,.0031,.0018)
    delta=[]
    for j,depth in enumerate(profile):
        for k in range(15):
            rise=depth
            if k in (11,12):rise=-.003
            elif k in (10,13):rise=depth-.0013
            elif k in (9,14):rise=depth-.00043
            delta.append(move(panel.vertices[j*15+k].co,rise))
    for i,j in enumerate((0,10)):
        panel.vertices[165+i].co=sum((panel.vertices[15*j+k].co for k in range(15)),Vector())/15.

    # Retain the head positions and the V29 grain on the XZ chart.
    for i in range(16):
        for k in range(24):
            depth=(.0027,.00392,.00456)[k//8]
            delta.append(move(heads.vertices[26*i+k].co,depth))
        for k in (0,1):
            j=26*i+16*k
            heads.vertices[26*i+24+k].co=sum((heads.vertices[j+n].co for n in range(8)),Vector())/8.
    for mesh in (heads,panel):
        mesh.update()
        assert not mesh.validate()
    assert max(delta)<.01
    return dict(plate=len(panel.vertices),points=len(heads.vertices),peak=max(delta))


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    rim=colour('Flange',(.601,.616,.602),.357,.474,.593)
    skin=colour('Shell',(.457,.469,.449),.283,.805,.524)
    # The dark small centres share the narrow perimeter shadow and
    # the rear turn. Ease them toward grey under bright reflections.
    dots=colour('Seat',(.169,.181,.183),.431,.429,.526)
    return dict(metals=[rim,dots,skin],fit={s:follow(s) for s in 'LR'},centres={s:faces(s) for s in 'LR'})
